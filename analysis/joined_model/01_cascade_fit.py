# cascade_v2_allg2mh (2026-11-28): copy of cascade_v1/01_cascade_fit.py. Changes: Tier 1 = tier1_v4.csv (ALL G2MH carriers + v3 SVIP /
# Searchlight; age_gen / bmi_gen; CNB accuracy added, age at CNB); G2MH sleep carriers = tier2_g2mh_v3.csv (unchanged data);
# node orders per J. Sebat 2026-11-28 (literature: obesity -> sleep apnea, sleep loss -> seizures): PRIMARY BMI -> Sleep -> Szr
# (Tier 1, no sleep: BMI -> Szr); sensitivity "reverse" Szr -> Sleep -> BMI (Tier 1: Szr -> BMI) and "v1order" Szr -> BMI -> Sleep
# (= v1 primary; in Tier 1 identical to reverse, so not run). Each node ~ early + all upstream nodes (unchanged machinery).
"""Cascade v1, steps 1-2.  Usage: python -I 01_cascade_fit.py <work_dir> <task> [n_jobs] [n_boot]
task = build : data/cascade_v1/{t2,t1}.csv + metabolic-flag counts
task = step1 : scheme-node models in both directions (MI m=20, Rubin pooling of family-cluster-robust SEs)
task = step2:<cohort>:<outcome>:<order> : point estimate (MI m=20, mean of effects) + family-cluster bootstrap (n_boot reps; each
         replicate resamples families, imputes ONCE with posterior draws, refits ALL equations: bootstrap-then-impute)
"""
import sys, os, json, numpy as np, pandas as pd
from joblib import Parallel, delayed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cascade_lib import Spec, fit, effects, impute_once, zscore, separated, plogit
W = sys.argv[1]; TASK = sys.argv[2]; NJ = int(sys.argv[3]) if len(sys.argv) > 3 else 8; NB = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
D3 = f'{W}/data/per_outcome_v3_seizures'; D4 = f'{W}/data/per_outcome_v4_allg2mh'; DC = f'{W}/data/cascade_v2_allg2mh'; RC = f'{W}/results/cascade_v2_allg2mh'
os.makedirs(DC, exist_ok=True); os.makedirs(RC, exist_ok=True)
SEED = 20261128; M_IMP = 20
OUT2 = {'SRS': 'y_srs', 'SCQ': 'y_scq', 'FSIQ': 'fsiq', 'ID': 'id_dx', 'CNB': 'cnb_acc'}
OUT1 = {'SRS': 'y_srs', 'SCQ': 'y_scq', 'VABC': 'vabs_abc', 'FSIQ': 'fsiq', 'ID': 'id_dx', 'CNB': 'cnb_acc'}
ORD2 = {'primary': ['bmi', 'hb_SE', 'sz_any'], 'reverse': ['sz_any', 'hb_SE', 'bmi'], 'v1order': ['sz_any', 'bmi', 'hb_SE']}
ORD1 = {'primary': ['bmi', 'sz_any'], 'reverse': ['sz_any', 'bmi']}
# FINAL PRIMARY (Jon 2026-11-28): order 'hc' = BMI <- early; HC <- early + BMI; Sleep <- early + BMI; Szr <- early + BMI + Sleep;
# outcome <- early + BMI + HC + Sleep + Szr (+ BMI x sex, BMI x ASD PGS).  HC = genomatrix HEADCIRCUM Z (45_add_hc.py).  No OSA node.
# The orders above (no HC) are sensitivity analyses.
ORD2['hc'] = ['bmi', 'hc_z', 'hb_SE', 'sz_any']; ORD1['hc'] = ['bmi', 'hc_z', 'sz_any']
HC_PAR = {'hc_z': ['bmi'], 'hb_SE': ['bmi'], 'sz_any': ['bmi', 'hb_SE']}
# 'hcl' (Tier 1 SRS / SCQ primary): + BMI x locus in the HC and outcome equations (reference 22q11.2 del)
ORD1['hcl'] = ['bmi', 'hc_z', 'sz_any']
LOC_INT = [('bmi', 'loc_16pdel'), ('bmi', 'loc_16pdup'), ('bmi', 'loc_22qdup')]

def build():
    num = lambda s: pd.to_numeric(s, errors='coerce'); log = []
    g = pd.read_csv(f'{D3}/tier2_g2mh_v3.csv', dtype={'family': str})
    for k in ['16pDup', '22qDel', '22qDup']: g['cnv_' + k] = (g.genotype == k).astype(float)       # reference 16pDel
    g = g.rename(columns={'pgs_iq_2018': 'pgs_iq', 'pgs_edu_2022': 'pgs_edu'})
    for c in ['walk_mos', 'words_mos']:                 # FIX 2026-11-28: ADI-R codes 994/996/997 (>= 990) are not months
        log.append(f'milestone code fix (sleep carriers): {c} >= 990 set missing: {int((g[c] >= 990).sum())}'); g.loc[g[c] >= 990, c] = np.nan
    g['age2'] = (g.age - g.age.mean()) ** 2; g['form_adult'] = (g.form2 == 'adult').astype(float)
    # metabolic flags (REDCap medical history)
    RCx = '/expanse/projects/sebat1/g2mh_data/redcap_exports/RareCNVG2MHPhenotypi_DATA_2026-10-12_1754.csv'
    R = pd.read_csv(RCx, usecols=['rarecnv_id', 'med_metabolic', 'med_metabolic_text', 'med_endocrinology_3', 'med_endocrinology_text'], dtype=str, low_memory=False)
    R = R.groupby('rarecnv_id').agg(lambda s: s.dropna().iloc[0] if s.notna().any() else np.nan).reset_index()
    txt = (R.med_metabolic_text.fillna('') + ' ' + R.med_endocrinology_text.fillna('')).str.lower()
    R['metab_any'] = np.where(R.med_metabolic.notna() | R.med_endocrinology_3.notna(),
                              ((R.med_endocrinology_3 == '1') | txt.str.contains('obes|diabet|lipid|cholest|insulin|metabolic syndrome')).astype(float), np.nan)
    R['metabolic_yes_any_kind'] = num(R.med_metabolic)
    g = g.merge(R[['rarecnv_id', 'metab_any', 'metabolic_yes_any_kind']], on='rarecnv_id', how='left')
    t = pd.read_csv(f'{D4}/tier1_v4.csv', dtype={'family': str, 'rarecnv_id': str})
    t = t.merge(R[['rarecnv_id', 'metab_any', 'metabolic_yes_any_kind']], on='rarecnv_id', how='left')
    cgs = sorted(t.cg.unique()); ref = 'G2MH 22q11.2 del'
    for c in cgs:
        if c != ref: t['cg_' + c.replace(' ', '_').replace('.', '')] = (t.cg == c).astype(float)
    t['age'] = t.age_gen; t['bmi'] = t.bmi_gen
    assert not ((t.walk_mos >= 990) | (t.words_mos >= 990)).any()   # tier1_v4 fixed in 41_build_v4.py
    t['age2'] = (t.age - t.age.mean()) ** 2; t['form_adult'] = (t.form2 == 'adult').astype(float)
    H = pd.read_csv(f'{D4}/hc_v4.csv', dtype={'rarecnv_id': str})   # 45_add_hc.py
    for k, L in [('loc_16pdel', '16p11.2 del'), ('loc_16pdup', '16p11.2 dup'), ('loc_22qdup', '22q11.2 dup')]: t[k] = (t.locus == L).astype(float)
    t = t.merge(H[['id', 'hc_z', 'hc_age']], on='id', how='left')
    g = g.merge(H[H.cohort == 'G2MH'][['rarecnv_id', 'hc_z', 'hc_age']].drop_duplicates('rarecnv_id'), on='rarecnv_id', how='left')
    log.append(f'HC Z: T1 {t.hc_z.notna().sum()} of {len(t)} ({t[t.hc_z.notna()].cohort.value_counts().to_dict()}); sleep carriers {g.hc_z.notna().sum()} of {len(g)}')
    g.to_csv(f'{DC}/t2.csv', index=False); t.to_csv(f'{DC}/t1.csv', index=False)
    log.append(f"metabolic flag (T1D / text obesity-diabetes-lipid): G2MH sleep carriers known {g.metab_any.notna().sum()}, positive {int(g.metab_any.sum())}; "
               f"Tier 1 G2MH known {t.metab_any.notna().sum()}, positive {int(t.metab_any.sum())}; any 'metabolic' yes (any kind): sleep {int(g.metabolic_yes_any_kind.sum())}, Tier 1 {int(t.metabolic_yes_any_kind.sum())}"
               " -> <20 positives: metabolic node NOT included")
    log.append(f"T2 n {len(g)}; T1 n {len(t)}")
    open(f'{RC}/build_log.txt', 'w').write('\n'.join(log) + '\n'); print('\n'.join(log))

def spec(cohort, outcome, order):
    if cohort == 't2':
        d = pd.read_csv(f'{DC}/t2.csv', dtype={'family': str}); y = OUT2[outcome]
        early = ['age', 'age2', 'male', 'cnv_16pDup', 'cnv_22qDel', 'cnv_22qDup', 'walk_mos', 'words_mos', 'pgs_asd2026', 'pgs_iq', 'pgs_edu'] + (['form_adult'] if outcome == 'SRS' else [])
        nodes = list(ORD2[order])
    else:
        d = pd.read_csv(f'{DC}/t1.csv', dtype={'family': str}); y = OUT1[outcome]
        if outcome == 'SRS': d['age'], d['bmi'] = d.age_srs, d.bmi_srs
        if outcome == 'SCQ': d['age'], d['bmi'] = d.age_scq, d.bmi_scq
        if outcome == 'CNB': d['age'] = d.age_cnb
        d['age2'] = (d.age - d.age.mean()) ** 2
        early = ['age', 'age2', 'male'] + [c for c in d.columns if c.startswith('cg_')] + ['walk_mos', 'words_mos', 'pgs_asd2026', 'pgs_iq', 'pgs_edu'] + (['form_adult'] if outcome == 'SRS' else [])
        nodes = list(ORD1[order])
    d = d[d[y].notna()].reset_index(drop=True)
    early = [c for c in early if d[c].nunique() > 1]
    sp = Spec(early, nodes, {'sz_any': 'bin', 'bmi': 'cont', 'hb_SE': 'cont', 'hc_z': 'cont'}, y, outcome == 'ID',
              parents={k: v for k, v in HC_PAR.items() if k in nodes} if order in ('hc', 'hcl') else None,
              node_inter={'hc_z': LOC_INT} if order == 'hcl' else None,
              inter=(('bmi', 'male'), ('bmi', 'pgs_asd2026')) + (tuple(LOC_INT) if order == 'hcl' else ()))
    d = zscore(d, sp.cont_cols())
    return d, sp

def prep(d, sp, seed):
    o = impute_once(d, sp.early + sp.nodes + [sp.y], seed)
    o['sz_any'] = (o.sz_any > 0.5).astype(float)
    return o

SOURCES = lambda sp: [c for c in ['walk_mos', 'words_mos', 'pgs_asd2026', 'pgs_iq', 'pgs_edu', 'male'] if c in sp.early] + sp.nodes

def step2(cohort, outcome, order):
    d, sp = spec(cohort, outcome, order)
    pts = []
    for k in range(M_IMP):
        F = fit(prep(d, sp, SEED + k), sp); pts.append(effects(F, sp, SOURCES(sp)).effect.values)
    E = effects(fit(prep(d, sp, SEED), sp), sp, SOURCES(sp))[['source', 'path', 'kind']]; E['estimate'] = np.mean(pts, axis=0)
    fams = d.family.unique()
    def one(b):
        rng = np.random.default_rng(SEED + 50000 + b); pick = rng.choice(fams, len(fams), replace=True)
        bd = pd.concat([d[d.family == f].assign(family=f'{f}#{i}') for i, f in enumerate(pick)], ignore_index=True)
        try:
            F = fit(prep(bd, sp, SEED + 90000 + b), sp)
            sep = float(separated(F))   # quasi-separation of the seizure logit on a path variable
            return np.append(effects(F, sp, SOURCES(sp)).effect.values, sep)
        except Exception:
            return np.full(len(E) + 1, np.nan)
    B = np.array(Parallel(n_jobs=NJ)(delayed(one)(b) for b in range(NB)))
    sep_rate = float(np.nanmean(B[:, -1])); B = B[:, :-1]
    ok = ~np.isnan(B).any(1)
    E['boot_lo95'], E['boot_hi95'] = np.nanpercentile(B, 2.5, 0), np.nanpercentile(B, 97.5, 0)
    E['boot_se'] = np.nanstd(B, 0); E['excludes_0'] = (E.boot_lo95 > 0) | (E.boot_hi95 < 0)
    E['p_boot'] = [min(1.0, 2 * min(np.mean(B[ok, i] <= 0), np.mean(B[ok, i] >= 0))) for i in range(len(E))]
    E['n'] = len(d); E['n_families'] = d.family.nunique(); E['n_complete'] = int(d[sp.early + sp.nodes].notna().all(1).sum())
    E['n_boot_ok'] = int(ok.sum()); E['boot_seizure_logit_separation_rate'] = sep_rate; E['cohort'], E['outcome'], E['order'] = cohort, outcome, order
    E['n_pos_seizure'] = int(d.sz_any.sum()); E['missing_frac_nodes'] = json.dumps({c: round(float(d[c].isna().mean()), 3) for c in sp.nodes})
    E.to_csv(f'{RC}/step2_{cohort}_{outcome}_{order}.csv', index=False)
    # coefficients of the fitted equations (for the simulation's data-generating model): pooled over the m imputations
    P = []
    for k in range(M_IMP):
        F = fit(prep(d, sp, SEED + k), sp)
        for eq, e in F.items():
            for v, b in e['params'].items(): P.append(dict(eq=eq, var=v, b=b, imp=k))
            if 'resid_sd' in e: P.append(dict(eq=eq, var='__resid_sd', b=e['resid_sd'], imp=k))
    pd.DataFrame(P).groupby(['eq', 'var']).b.mean().reset_index().to_csv(f'{RC}/dgm_{cohort}_{outcome}_{order}.csv', index=False)

def step1():
    """Scheme-node models, both directions, in the G2MH sleep carriers (all three nodes) and Tier 1 (seizures, BMI)."""
    import statsmodels.api as sm
    rows = []
    for cohort in ['t2', 't1']:
        d, sp = spec(cohort, 'SRS' if cohort == 't1' else 'ID', 'primary')        # largest outcome sample of each cohort; outcome not used here
        nodes = sp.nodes
        for nd in nodes:
            others = [c for c in nodes if c != nd]
            res = []
            for k in range(M_IMP):
                o = prep(d, sp, SEED + k); X = sm.add_constant(o[sp.early + others])
                grp = pd.factorize(o.family)[0]
                if nd == 'sz_any':                                   # penalized logit (weak N(0, 2.5^2) prior), as in the cascade
                    b, cv, _ = plogit(X.values.astype(float), (o[nd] > 0.5).values.astype(float))
                    params = pd.Series(b, index=X.columns); se = pd.Series(np.sqrt(np.diag(cv)), index=X.columns)
                else:
                    m = sm.OLS(o[nd], X).fit().get_robustcov_results('cluster', groups=grp)
                    params = pd.Series(np.asarray(m.params), index=X.columns); se = pd.Series(np.sqrt(np.diag(np.asarray(m.cov_params()))), index=X.columns)
                res.append((params, se))
            for v in others + [c for c in ['walk_mos', 'words_mos', 'pgs_asd2026', 'pgs_iq', 'pgs_edu', 'male'] if c in sp.early]:
                q = np.array([r[0][v] for r in res]); u = np.array([r[1][v] ** 2 for r in res])
                T = u.mean() + (1 + 1 / M_IMP) * q.var(ddof=1); est, se = q.mean(), np.sqrt(T)
                rows.append(dict(cohort=cohort, node=nd, model='penalized logit (log-odds per SD / 0-1)' if nd == 'sz_any' else 'OLS (SD per SD / 0-1)', predictor=v,
                                 estimate=est, lo95=est - 1.96 * se, hi95=est + 1.96 * se, n=len(d)))
    pd.DataFrame(rows).to_csv(f'{RC}/step1_node_models.csv', index=False); print(pd.DataFrame(rows).round(3).to_string())

if TASK == 'build': build()
elif TASK == 'step1': step1()
elif TASK.startswith('step2:'):
    _, c, o, r = TASK.split(':'); step2(c, o, r)
