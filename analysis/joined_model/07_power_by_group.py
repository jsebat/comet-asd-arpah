"""cascade_v2_allg2mh step 7: power by group (J. Sebat 2026-11-28): is power greater in CNV carriers than in idiopathic autism, and why?
Paths chosen deliberately in two classes, each fitted in EACH GROUP'S OWN DATA:
 (1) effects seen in idiopathic autism (Simons Sleep Project, SSP): sleep efficiency -> SRS, sleep efficiency -> Vineland ABC.
     Groups: SSP autistic, SSP siblings (data/per_outcome_v2/tier2_ssp.csv: headband SE, SRS-2 T score, Vineland ABC), G2MH sleep carriers
     (data/per_outcome_v3_seizures/tier2_g2mh_v3.csv: headband SE, SRS Box-Cox Z; Vineland only 7 -> not estimable).
     Model: y ~ SE + age + male (+ CNV group dummies in carriers).
 (2) effects seen in CNV carriers: BMI -> SRS / FSIQ / Vineland (average marginal effect at the sample means of sex and ASD PGS, with BMI x sex
     and BMI x ASD PGS in the model) and Szr -> SRS / FSIQ / Vineland.  Groups: carriers (Tier 1 v4), SSC probands, SSC siblings (SRS only;
     no readable seizure / FSIQ / Vineland data for siblings).  Model (= cascade outcome equation without milestones, which SSC lacks):
     y ~ BMI + Szr + BMI x male + BMI x ASD-PGS + ASD / IQ / EA PGS + age + age^2 + male (+ SRS adult form) (+ cohort x CNV cell, carriers).
     SSC: hub copy of SSC v15 (canonical s3 folder is not readable by jsebat); roles / family from 'SSC IDs Sanders.csv' (not SSC.ped), family
     12970 excluded, SSC 16p/22q carriers excluded; SRS (Box-Cox Z vs SSC relatives = the carriers' scale), BMI Z, age, sex from the Sacks cache
     combined_srs_scq.rds; probands: FSIQ, Vineland-II composite, seizures any = febrile or non-febrile > 0 (ssc_core_descriptive.csv; FSIQ /
     Vineland use the BMI Z of the single SSC visit and age_at_ados); PGS asd_loSSC_z / iq_2018_z / edu_2022_z (assembled_children.parquet).
For every path x group: effect with 95% CI (family-cluster-robust), natural units and standardized (beta x SD_exposure / SD_outcome);
exposure and outcome SDs; heterogeneity of the slope between loci (carriers; DerSimonian-Laird tau^2 over 16p del/dup, 22q del/dup) or between
autistic / sibling SSP groups (sleep paths); between-family slope variance is not estimable (1-2 children per family).
Power (two-sided 0.05, 80%), Wald-based with the fitted effect taken as the truth (optimistic where the estimate is noisy):
  full: n80 = n_cc x ((1.96 + 0.84) / z_cc)^2 from the complete-case fit (n in fully measured people);
  mi  : n80 = n_enrolled x ((1.96 + 0.84) / z_mi)^2 from the multiple-imputation fit (m = 20, everyone with the outcome; n enrolled).
Decomposition (carriers vs SSC probands, CNV paths): n80 is proportional to (SD_resid / (beta x SD_exposure))^2, so n80 is recomputed with
  (a) carrier slope in SSC (SSC SD_exposure, SD_resid, i.e. SSC variance and seizure prevalence) and (b) SSC slope with carrier SDs.
Class: "seen in ASD" = CI excludes 0 in an idiopathic-autism group (SSP autistic or SSC probands); "CNV only" = excludes 0 in carriers only;
"neither".  Usage: python -I 07_power_by_group.py <work_dir>
"""
import sys, os, io, subprocess, numpy as np, pandas as pd, statsmodels.api as sm, warnings
from sklearn.experimental import enable_iterative_imputer  # noqa
from sklearn.impute import IterativeImputer
warnings.filterwarnings('ignore')
W = sys.argv[1]; RC = f'{W}/results/cascade_v2_allg2mh'; os.makedirs(RC, exist_ok=True)
HUB = '/expanse/projects/sebat1/jsebat/cnv_bmi_autistic_traits'; SSCD = f'{HUB}/inputs/Autism/SSC_Version_15_Phenotype_Data_Set_9'
SEED = 20261128; M = 20; K80 = (1.959964 + 0.841621) ** 2
def rd(p):
    t = open(p, encoding='latin-1').read().replace('\r\n', '\n').replace('\r', '\n'); return pd.read_csv(io.StringIO(t), low_memory=False)

# ================= data
t = pd.read_csv(f'{W}/data/per_outcome_v4_allg2mh/tier1_v4.csv', dtype={'family': str, 'rarecnv_id': str})
for c in sorted(t.cg.unique()):
    if c != 'G2MH 22q11.2 del': t['cg_' + c.replace(' ', '_').replace('.', '')] = (t.cg == c).astype(float)
t['form_adult'] = (t.form2 == 'adult').astype(float)
CG = [c for c in t if c.startswith('cg_')]
def car(out):
    d = t.copy(); d['y'] = {'SRS': d.y_srs, 'FSIQ': d.fsiq, 'VABC': d.vabs_abc}[out]
    d['age'] = d.age_srs if out == 'SRS' else d.age_gen; d['bmi'] = d.bmi_srs if out == 'SRS' else d.bmi_gen
    return d[d.y.notna()]
tmp = f'{RC}/_ssc_srs_tmp.csv'
subprocess.run([os.path.expanduser('~/micromamba/envs/dnmt3a-r/bin/Rscript'), '-e',
                f"library(data.table); a<-as.data.table(readRDS('{HUB}/derived/Jon/Claude/CNV_growth_trajectories_data/combined_srs_scq.rds'))[cohort=='SSC' & pheno=='SRS' & is_cnv==0]; fwrite(a, '{tmp}')"],
               check=True, env=dict(os.environ, OPENBLAS_NUM_THREADS='1'))
S = pd.read_csv(tmp); os.remove(tmp)
ID = pd.read_csv(f'{SSCD}/SSC IDs Sanders.csv', encoding='utf-8-sig', dtype=str)
S = S.merge(ID[['individual', 'family', 'relation']].rename(columns={'individual': 'id'}), on='id', how='left').rename(columns={'BMI': 'bmi', 'y': 'y_srs'})
cd = rd(f'{SSCD}/Proband Data/ssc_core_descriptive.csv')
cd = pd.DataFrame({'id': cd.individual, 'fsiq': pd.to_numeric(cd.ssc_diagnosis_full_scale_iq, errors='coerce'), 'vabs': pd.to_numeric(cd.vineland_ii_composite_standard_score, errors='coerce'),
                   'sz_any': np.where(cd.febrile_seizures.notna() | cd.non_febrile_seizures.notna(), ((cd.febrile_seizures > 0) | (cd.non_febrile_seizures > 0)).astype(float), np.nan),
                   'age_ados': pd.to_numeric(cd.age_at_ados, errors='coerce') / 12, 'sex_cd': cd.sex})
PQ = pd.read_parquet('/expanse/projects/sebat1/jsebat/pgs_rare_h2_drift/assembled_children.parquet'); PQ = PQ[PQ.cohort == 'ssc']
PQ = PQ.merge(ID[['SS_RUID', 'individual']], left_on='sample', right_on='SS_RUID')[['individual', 'asd_loSSC_z', 'iq_2018_z', 'edu_2022_z']]
PQ.columns = ['id', 'pgs_asd2026', 'pgs_iq', 'pgs_edu']; PQ = PQ.drop_duplicates('id')
S['form_adult'] = (S.form2 == 'adult').astype(float)
# --- SSC probands are NOT in the Sacks SRS cache (relatives only): SRS raw total -> Box-Cox Z exactly as 00_boxcox_srs_scq.R (lambda by profile
# likelihood in the child-form SSC relatives, raw + 1 ~ age + age^2 + sex, grid -2..2 by 0.01; z vs those relatives), checked on the relatives.
rel = S[(S.form2 == 'child') & S.raw.notna()].copy()
Xr = np.column_stack([np.ones(len(rel)), rel.age, rel.age ** 2, rel.male]); yy = rel.raw.values + 1.0; slog = np.log(yy).sum()
def bc(x, L): return np.log(x) if abs(L) < 1e-8 else (x ** L - 1) / L
def pll(L):
    z = bc(yy, L); r = z - Xr @ np.linalg.lstsq(Xr, z, rcond=None)[0]; return -len(z) / 2 * np.log(np.sum(r ** 2) / len(z)) + (L - 1) * slog
LAM = max(np.round(np.arange(-2, 2.001, 0.01), 2), key=pll); ref = bc(yy, LAM)
bcz = lambda raw: (bc(np.asarray(raw, float) + 1.0, LAM) - ref.mean()) / ref.std(ddof=1)
chk = float(np.nanmax(np.abs(bcz(rel.raw.values) - rel.y_srs.values)))
cd2 = rd(f'{SSCD}/Proband Data/ssc_core_descriptive.csv')[['individual', 'srs_parent_raw_total']].rename(columns={'individual': 'id'})
PR = cd.merge(cd2, on='id', how='left')
PR['y_srs'] = bcz(pd.to_numeric(PR.srs_parent_raw_total, errors='coerce')); PR['form_adult'] = 0.0
PR['age'] = PR.age_ados; PR['male'] = (PR.sex_cd == 'male').astype(float)
# --- proband BMI: Molly's growth genomatrix (SSC probands; single visit), scored with 40_bmi_z.R (= Sacks bmiZ_bc)
GM = pd.read_csv(f'{HUB}/inputs/G2MH/NetworkPaper/AnalysisByMolly/Clinical/genomatrix/genomatrix.Clinical.02092026.csv', low_memory=False)
gs = GM[(GM.cohort == 'SSC') & GM.sampleID.astype(str).str.contains(r'\.p') & GM.BMI_raw.between(10, 70)].drop_duplicates('sampleID')
gs = pd.DataFrame({'rarecnv_id': gs.sampleID, 'bmi_raw': gs.BMI_raw, 'age_bmi': gs.age, 'sex': gs.sex_numeric.map({1: 'male', 2: 'female'})})
fi, fo = f'{RC}/_ssc_bmi_in.csv', f'{RC}/_ssc_bmi_out.csv'; gs.to_csv(fi, index=False)
subprocess.run([os.path.expanduser('~/micromamba/envs/dnmt3a-r/bin/Rscript'), f'{W}/code/per_outcome_v4_allg2mh/40_bmi_z.R', fi, fo], check=True, env=dict(os.environ, OPENBLAS_NUM_THREADS='1'))
bz = pd.read_csv(fo).rename(columns={'rarecnv_id': 'id', 'bmi_z_rc': 'bmi'})[['id', 'bmi']]; os.remove(fi); os.remove(fo)
PR = PR.merge(bz, on='id', how='left')
PR = PR.merge(ID[['individual', 'family']].rename(columns={'individual': 'id'}), on='id', how='left')
PR['family'] = PR.family.fillna(PR.id.str.split('.').str[0])
PR = PR.merge(PQ, on='id', how='left'); PR = PR[PR.family != '12970']
SSC_LOG = (f'SSC probands: n {len(PR)}; SRS Box-Cox lambda {LAM} (child-form relatives n {len(rel)}; reproduces cached relative Z, max |diff| {chk:.2e}); '
           f'SRS {int(PR.y_srs.notna().sum())}, BMI Z {int(PR.bmi.notna().sum())}, seizures {int(PR.sz_any.notna().sum())} ({int(PR.sz_any.sum())} +), FSIQ {int(PR.fsiq.notna().sum())}, '
           f'Vineland {int(PR.vabs.notna().sum())}, ASD PGS {int(PR.pgs_asd2026.notna().sum())}')
print(SSC_LOG)
SB = S[S.relation.isin(['s1', 's2', 's'])].merge(PQ, on='id', how='left'); SB = SB[SB.family != '12970']
def ssc(d, out):
    d = d.copy()
    if out == 'SRS': d['y'] = d.y_srs
    elif {'fsiq', 'vabs'} <= set(d.columns): d['y'] = d.fsiq if out == 'FSIQ' else d.vabs
    else: return d.iloc[0:0]
    return d[d.y.notna()]
SSP = pd.read_csv(f'{W}/data/per_outcome_v2/tier2_ssp.csv', dtype={'family': str})
G2 = pd.read_csv(f'{W}/data/per_outcome_v3_seizures/tier2_g2mh_v3.csv', dtype={'family': str})
for k in ['16pDup', '22qDel', '22qDup']: G2['cnv_' + k] = (G2.genotype == k).astype(float)

# ================= fitting
def wald_term(m, X, term_w):
    w = pd.Series(0.0, index=X.columns)
    for k, v in term_w.items():
        if k in w.index: w[k] = v
    b = float(w @ m.params); se = float(np.sqrt(w.values @ np.asarray(m.cov_params()) @ w.values)); return b, se
def fit_one(d, y, cols, term_w, binary_cols=()):
    X = sm.add_constant(d[cols].loc[:, d[cols].std() > 0], has_constant='add')
    m = sm.OLS(d[y], X).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(d.family)[0]}); return wald_term(m, X, term_w)
def analyse(d, y, base, exposure, inter=False, binary_cols=('sz_any',)):
    """complete-case and MI (m=20) estimates of the exposure effect (AME at the means for BMI with interactions)."""
    cols = list(dict.fromkeys(base + [exposure] + (['bmi', 'sz_any'] if inter else [])))
    cols = [c for c in cols if c in d and d[c].notna().any()]
    D = d[cols + [y, 'family']].copy()
    def design(E):
        E = E.copy(); tw = {exposure: 1.0}; extra = []
        if inter and exposure == 'bmi':
            for c in ['male', 'pgs_asd2026']:
                if c in E and E[c].notna().any():
                    E[f'bmi_x_{c}'] = E.bmi * (E[c] - E[c].mean()); extra.append(f'bmi_x_{c}')       # centred: bmi main = AME at the means
        elif inter:
            for c in ['male', 'pgs_asd2026']:
                if c in E and 'bmi' in E and E[c].notna().any(): E[f'bmi_x_{c}'] = E.bmi * (E[c] - E[c].mean()); extra.append(f'bmi_x_{c}')
        return E, cols + extra, tw
    cc = D.dropna()
    out = dict(n_enrolled=len(D), n_cc=len(cc))
    if len(cc) >= 30:
        E, cl, tw = design(cc); b, se = fit_one(E, y, cl, tw); out.update(b_cc=b, se_cc=se, sd_x_cc=cc[exposure].std(), sd_y_cc=cc[y].std())
    num = D.drop(columns='family'); res = []
    if num.isna().any().any():
        for k in range(M):
            X = IterativeImputer(max_iter=10, sample_posterior=True, random_state=SEED + k).fit_transform(num.values.astype(float))
            E = pd.DataFrame(X, columns=num.columns, index=D.index); E['family'] = D.family.values
            for c in binary_cols:
                if c in E: E[c] = (E[c] > 0.5).astype(float)
            E, cl, tw = design(E); res.append(fit_one(E, y, cl, tw))
        q = np.array([r[0] for r in res]); u = np.array([r[1] ** 2 for r in res]); se = np.sqrt(u.mean() + (1 + 1 / M) * q.var(ddof=1))
        out.update(b_mi=q.mean(), se_mi=se)
    elif 'b_cc' in out:
        out.update(b_mi=out['b_cc'], se_mi=out['se_cc'])
    out.update(sd_x=D[exposure].std(), sd_y=D[y].std(), mean_x=D[exposure].mean())
    return out

def tau2(bs, ses):
    bs, ses = np.asarray(bs, float), np.asarray(ses, float); ok = np.isfinite(bs) & np.isfinite(ses) & (ses > 0); bs, ses = bs[ok], ses[ok]
    if len(bs) < 2: return np.nan, np.nan
    w = 1 / ses ** 2; mu = np.sum(w * bs) / w.sum(); Q = np.sum(w * (bs - mu) ** 2); df = len(bs) - 1
    t2 = max(0.0, (Q - df) / (w.sum() - np.sum(w ** 2) / w.sum())); from scipy.stats import chi2
    return t2, float(1 - chi2.cdf(Q, df))

rows = []
def add(path, cls_hint, group, units, r, het=(np.nan, np.nan), het_kind=''):
    b, se = r.get('b_mi', np.nan), r.get('se_mi', np.nan); bc, sec = r.get('b_cc', np.nan), r.get('se_cc', np.nan)
    z_cc, z_mi = (bc / sec if sec and np.isfinite(sec) else np.nan), (b / se if se and np.isfinite(se) else np.nan)
    rows.append(dict(path=path, path_class_hint=cls_hint, group=group, units=units, n_enrolled=r.get('n_enrolled'), n_complete=r.get('n_cc'),
                     estimate=b, lo95=b - 1.96 * se, hi95=b + 1.96 * se, P=float(2 * (1 - __import__('scipy').stats.norm.cdf(abs(z_mi)))) if np.isfinite(z_mi) else np.nan,
                     estimate_cc=bc, lo95_cc=bc - 1.96 * sec, hi95_cc=bc + 1.96 * sec, std_effect=b * r.get('sd_x', np.nan) / r.get('sd_y', np.nan),
                     sd_exposure=r.get('sd_x'), sd_outcome=r.get('sd_y'), exposure_mean=r.get('mean_x'),
                     sd_resid_cc=(sec * np.sqrt(r.get('n_cc', np.nan)) * r.get('sd_x_cc', np.nan)) if np.isfinite(sec) else np.nan,
                     heterogeneity_tau2=het[0], heterogeneity_P=het[1], heterogeneity_kind=het_kind,
                     n80_full=r.get('n_cc') * K80 / z_cc ** 2 if np.isfinite(z_cc) and z_cc != 0 else np.nan,
                     n80_mi=r.get('n_enrolled') * K80 / z_mi ** 2 if np.isfinite(z_mi) and z_mi != 0 else np.nan))

# ---- (1) sleep paths
for out, ys, yc in [('SRS', 'srs_t', 'y_srs'), ('VABC', 'vabs_abc', 'vabs_abc')]:
    per = {}
    for g, d, y, unit in [('SSP autistic', SSP[SSP.autistic == 1], ys, 'SRS-2 T' if out == 'SRS' else 'Vineland ABC'), ('SSP siblings', SSP[SSP.autistic == 0], ys, 'SRS-2 T' if out == 'SRS' else 'Vineland ABC'),
                          ('SSP pooled (autistic + siblings, status-adjusted)', SSP, ys, 'SRS-2 T' if out == 'SRS' else 'Vineland ABC'),
                          ('G2MH sleep carriers', G2, yc, 'SRS Box-Cox Z' if out == 'SRS' else 'Vineland')]:
        d = d[d[y].notna()]
        base = ['age', 'male'] + (['cnv_16pDup', 'cnv_22qDel', 'cnv_22qDup'] if g.startswith('G2MH') else []) + (['autistic'] if g.startswith('SSP pooled') else [])
        if len(d) < 30 or d.hb_SE.notna().sum() < 30:
            rows.append(dict(path=f'Sleep->{out}', path_class_hint='seen in ASD (SSP)', group=g, n_enrolled=len(d), n_complete=int(d.hb_SE.notna().sum()), note='not estimable (< 30 with outcome and SE)')); continue
        r = analyse(d, y, base, 'hb_SE'); per[g] = r
        add(f'Sleep->{out}', 'seen in ASD (SSP)', g, f'{unit} per unit SE (0-1)', r)
    if 'SSP autistic' in per and 'SSP siblings' in per:
        t2 = tau2([per[k]['b_mi'] for k in ['SSP autistic', 'SSP siblings']], [per[k]['se_mi'] for k in ['SSP autistic', 'SSP siblings']])
        for rr in rows:
            if rr.get('path') == f'Sleep->{out}' and rr['group'].startswith('SSP'): rr.update(heterogeneity_tau2=t2[0], heterogeneity_P=t2[1], heterogeneity_kind='autistic vs siblings (DL)')
    if 'G2MH sleep carriers' in per:
        G2l = G2.assign(locus=G2.genotype)
        bl = [analyse(G2l[(G2l.locus == L) & G2l[yc].notna()], yc, ['age', 'male'], 'hb_SE') if ((G2l.locus == L) & G2l[yc].notna() & G2l.hb_SE.notna()).sum() >= 15 else {} for L in G2l.locus.unique()]
        t2 = tau2([x.get('b_mi', np.nan) for x in bl], [x.get('se_mi', np.nan) for x in bl])
        for rr in rows:
            if rr.get('path') == f'Sleep->{out}' and rr['group'] == 'G2MH sleep carriers': rr.update(heterogeneity_tau2=t2[0], heterogeneity_P=t2[1], heterogeneity_kind='between CNV groups with >= 15 (DL)')

# ---- (2) CNV paths
LOCI = ['16p11.2 del', '16p11.2 dup', '22q11.2 del', '22q11.2 dup']; DEC = []
for out in ['SRS', 'FSIQ', 'VABC']:
    unit = {'SRS': 'SRS Box-Cox Z', 'FSIQ': 'IQ points', 'VABC': 'Vineland points'}[out]
    base0 = ['pgs_asd2026', 'pgs_iq', 'pgs_edu', 'age', 'age2', 'male'] + (['form_adult'] if out == 'SRS' else [])
    groups = [('CNV carriers', car(out), CG), ('SSC probands', ssc(PR, out), []), ('SSC siblings', ssc(SB, out) if out == 'SRS' else SB.iloc[0:0], [])]
    for exp in ['bmi', 'sz_any']:
        path = f"{'BMI' if exp == 'bmi' else 'Szr'}->{out}"; res = {}
        for g, d, extra in groups:
            d = d.copy()
            if len(d): d['age2'] = (d.age - 12.0) ** 2
            if len(d) < 30 or exp not in d or d[exp].notna().sum() < 30 or (exp == 'sz_any' and d[exp].sum() < 10):
                rows.append(dict(path=path, path_class_hint='seen in CNV carriers', group=g, n_enrolled=len(d), note='not estimable (no readable data or < 30 / < 10 seizure cases)')); continue
            base = base0 + extra + ([] if g == 'SSC siblings' else (['sz_any'] if exp == 'bmi' else ['bmi']))
            r = analyse(d, 'y', base, exp, inter=True); res[g] = r
            het = (np.nan, np.nan); kind = ''
            if g == 'CNV carriers':
                bl = []
                for L in LOCI:
                    dl = d[d.locus == L]
                    if len(dl) >= 40 and (exp != 'sz_any' or dl.sz_any.sum() >= 10):
                        bl.append(analyse(dl, 'y', [c for c in base if not c.startswith('cg_')], exp, inter=True))
                het = tau2([x.get('b_mi', np.nan) for x in bl], [x.get('se_mi', np.nan) for x in bl]); kind = 'between 4 loci (DL)'
            add(path, 'seen in CNV carriers', g, f"{unit} per {'1 BMI Z' if exp == 'bmi' else 'Szr yes vs no'}", r, het, kind)
        if 'CNV carriers' in res and 'SSC probands' in res:
            c, a = res['CNV carriers'], res['SSC probands']
            def n80(b, sdx, sdres): return K80 * (sdres / (b * sdx)) ** 2 if b else np.nan
            rc = c['se_cc'] * np.sqrt(c['n_cc']) * c['sd_x_cc']; ra = a['se_cc'] * np.sqrt(a['n_cc']) * a['sd_x_cc']   # residual SD implied by the complete-case SE
            DEC.append(dict(path=path, carrier_slope=c['b_cc'], ssc_slope=a['b_cc'], carrier_sd_exposure=c['sd_x_cc'], ssc_sd_exposure=a['sd_x_cc'],
                            carrier_sd_resid=rc, ssc_sd_resid=ra, carrier_szr_prev=car(out).sz_any.mean(), ssc_szr_prev=ssc(PR, out).sz_any.mean(),
                            n80_carriers_own=n80(c['b_cc'], c['sd_x_cc'], rc), n80_ssc_own=n80(a['b_cc'], a['sd_x_cc'], ra),
                            n80_carrier_slope_with_ssc_sds=n80(c['b_cc'], a['sd_x_cc'], ra), n80_ssc_slope_with_carrier_sds=n80(a['b_cc'], c['sd_x_cc'], rc)))
R = pd.DataFrame(rows)
def cls(p):
    g = R[(R.path == p) & R.lo95.notna()]; ex = lambda gg: bool(((g[g.group == gg].lo95 > 0) | (g[g.group == gg].hi95 < 0)).any())
    asd = ex('SSP autistic') or ex('SSC probands') or ex('SSP pooled (autistic + siblings, status-adjusted)'); cnv = ex('CNV carriers') or ex('G2MH sleep carriers')
    return 'seen in ASD' if asd else ('CNV only' if cnv else 'neither')
R['path_class'] = R.path.map({p: cls(p) for p in R.path.unique()})
R.to_csv(f'{RC}/power_by_group.csv', index=False); D = pd.DataFrame(DEC); D.to_csv(f'{RC}/power_by_group_decomposition.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
cols = ['path', 'group', 'path_class', 'n_enrolled', 'n_complete', 'estimate', 'lo95', 'hi95', 'P', 'std_effect', 'sd_exposure', 'sd_outcome', 'heterogeneity_tau2', 'heterogeneity_P', 'n80_full', 'n80_mi', 'note']
print(R[[c for c in cols if c in R]].round(4).to_string()); print(D.round(3).to_string())
L = ['# Power by group (07_power_by_group.py)', SSC_LOG, '']
for p in R.path.unique():
    g = R[R.path == p]; L.append(f"{p}: {g.path_class.iloc[0]}")
    for _, r in g.iterrows():
        L.append(f"  {r.group}: " + (f"{r.estimate:.3f} [{r.lo95:.3f}, {r.hi95:.3f}] (std {r.std_effect:.3f}), n {int(r.n_enrolled)}, n80 full {r.n80_full:.0f} / imputed {r.n80_mi:.0f}" if pd.notna(r.get('estimate')) else str(r.get('note'))))
open(f'{RC}/power_by_group_summary.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
