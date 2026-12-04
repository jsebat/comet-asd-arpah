# MODES (fix of the v1 design flaw, Jon 2026-11-28: v1 imposed MCAR missingness and refitted complete cases, so effective n was ~24-30% of
# enrolled and power was understated relative to the real (imputed) analysis):
#   full : no missingness; n = fully measured carriers (PRIMARY curve)
#   mi   : observed missingness (MCAR at observed rates) + the real analysis's stochastic imputation (IterativeImputer posterior draws over
#          every path variable incl. the outcome, m = 5 per replicate; estimates averaged, delta-method SEs pooled by Rubin's rules) (SECONDARY)
#   cc   : v1 behaviour, complete cases after MCAR missingness = WORST CASE only
# Every mode also simulates at the actual analysis n (calibration check against the observed CI).
# cascade_v2_allg2mh (2026-11-28): copy of cascade_v1/03_power_sim.py; results dir v2; key paths add Sleep -> Szr -> Y (primary order
# BMI -> Sleep -> Szr); run for carriers under the primary order.
"""Cascade v1, step 3: power simulations.
Data-generating model (DGM) = the fitted cascade (dgm_<cohort>_<outcome>_<order>.csv: coefficients pooled over m = 20 imputations, residual SDs;
standardized carrier units).  For each group, n, replicate:
  early factors: rows resampled with replacement from the group's calibration sample (carriers: the analysis sample, all or one CNV;
    idiopathic autism / siblings: SSP children, raw values converted to carrier z units; CNV / cohort dummies = 0);
  nodes and outcome generated in the cascade order from the DGM (seizures: Bernoulli(logit); others: linear + normal residual), with every
    slope multiplied by the shrink factor (1, 0.75, 0.5; an indirect path of two edges then shrinks by factor^2);
  non-carriers: seizure intercept recalibrated to the group's observed prevalence (SSP); BMI is NOT calibrated (no BMI in SSP/SPARK: carrier
    BMI equation assumed); slopes are transported from carriers (assumption);
  missingness: MCAR at each variable's observed missing fraction in the calibration sample; analysis = complete cases (MI per replicate
    is too costly at 500 replicates x 8 sizes; this is conservative for n);
  refit: the same piecewise model; CI of each path = delta method (product of edges; equations independent).
Truth of each path = effects of the DGM evaluated on one simulated sample of 200,000 (AME weights at that group's distribution).
Usage: python -I 03_power_sim.py <work_dir> <cohort> <outcome> <order> <group> [n_jobs] [n_rep]
"""
import sys, os, json, numpy as np, pandas as pd, statsmodels.api as sm, warnings
from joblib import Parallel, delayed
warnings.filterwarnings('ignore')
W, COH, OUT, ORD, GRP = sys.argv[1:6]; NJ = int(sys.argv[6]) if len(sys.argv) > 6 else 8; NREP = int(sys.argv[7]) if len(sys.argv) > 7 else 500
MODE = sys.argv[8] if len(sys.argv) > 8 else 'cc'; M_SIM = 5
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '01_cascade_fit.py')).read(); src = src[:src.index("if TASK == 'build'")]
argv0 = sys.argv; sys.argv = [argv0[0], W, 'none']; exec(src); sys.argv = argv0
from cascade_lib import fit, effects
RC = f'{W}/results/cascade_v2_allg2mh'; SEEDS = 20261128
NS = [100, 250, 500, 1000, 2500, 5000, 10000, 20000]; SHRINK = [1.0, 0.75, 0.5]

# ---------------- DGM and calibration sample
d, sp = spec(COH, OUT, ORD)                              # z-scored analysis sample (carrier units)
G = pd.read_csv(f'{RC}/dgm_{COH}_{OUT}_{ORD}.csv'); P = {eq: g.set_index('var').b for eq, g in G.groupby('eq')}
raw = pd.read_csv(f'{DC}/{COH}.csv', dtype={'family': str}); raw = raw[raw[sp.y].notna()]
mu = {c: raw[c].mean() for c in ['walk_mos', 'words_mos', 'age'] if c in raw}; sd = {c: raw[c].std() for c in mu}
early_d = prep(d, sp, SEEDS)[list(dict.fromkeys(sp.early + [m for _, m in sp.inter + [p for v in sp.node_inter.values() for p in v] if m not in sp.early and m not in sp.nodes]))].copy()      # one stochastic imputation of the calibration rows
miss = {c: float(d[c].isna().mean()) for c in sp.early + sp.nodes + [sp.y]}
loc_col = 'genotype' if COH == 't2' else 'locus'
if GRP == 'carriers':
    pool = early_d
elif GRP.startswith('cnv:'):
    key = GRP[4:].replace('_', ' '); pool = early_d[(raw[loc_col].values == key)]
else:                                                        # idiopathic autism / siblings from SSP
    s = pd.read_csv(f'{W}/data/model2_ssp.csv'); s = s[s.autistic == (1 if GRP == 'autism' else 0)]
    s = s.rename(columns={'pgs_iq_2018': 'pgs_iq', 'pgs_edu_2022': 'pgs_edu', 'pgs_asd_ipsych_dbs': 'pgs_asd2026'})
    pool = pd.DataFrame(0.0, index=range(len(s)), columns=sp.early)
    for c in ['walk_mos', 'words_mos', 'age']:
        if c in pool: pool[c] = ((s[c].values - mu[c]) / sd[c])
    if 'age2' in pool: pool['age2'] = pool.age ** 2 - 1
    for c in ['pgs_asd2026', 'pgs_iq', 'pgs_edu', 'male']:
        if c in pool: pool[c] = s[c].values
    miss.update({c: float(np.isnan(pool[c]).mean()) for c in ['walk_mos', 'words_mos', 'pgs_asd2026', 'pgs_iq', 'pgs_edu'] if c in pool})
pool = pool.reset_index(drop=True)
TARGET_SZ = {'autism': 1 / 102, 'siblings': 1 / 98}.get(GRP)          # SSP observed (Medical Update form)

def gen(n, shrink, rng, sz_icpt=None):
    E = pool.sample(n, replace=True, random_state=int(rng.integers(1 << 31))).reset_index(drop=True)
    E = E.fillna(0.0)                                              # missing early values in the calibration rows -> carrier mean (z = 0)
    D = E.copy()
    for j, nd in enumerate(sp.nodes):
        b = P[nd]; lin = b['const'] + shrink * sum(b.get(c, 0) * D[c] for c in sp.early + sp.nodes[:j])
        lin = lin + shrink * sum(b.get(f'{x_}_x_{y_}', 0) * D[x_] * D[y_] for x_, y_ in sp.node_inter.get(nd, []))   # node interactions (HC ~ BMI x locus)
        if nd == 'sz_any':
            if sz_icpt is not None: lin = lin - b['const'] + sz_icpt
            D[nd] = (rng.random(n) < 1 / (1 + np.exp(-lin))).astype(float)
        else:
            D[nd] = lin + rng.normal(0, b['__resid_sd'], n)
    b = P['Y']; lin = b['const'] + shrink * sum(b.get(c, 0) * D[c] for c in sp.early + sp.nodes)
    for a_, c_ in sp.inter: lin = lin + shrink * b.get(f'{a_}_x_{c_}', 0) * D[a_] * D[c_]
    D[sp.y] = lin + rng.normal(0, b['__resid_sd'], n)
    if sp.ybin: D[sp.y] = (D[sp.y] > np.quantile(D[sp.y], 1 - d[sp.y].mean())).astype(float)   # binary outcome: threshold at observed prevalence
    D['family'] = np.arange(n).astype(str)
    return D

def calib_sz(shrink):
    if TARGET_SZ is None: return None
    rng = np.random.default_rng(7); E = pool.sample(20000, replace=True, random_state=7).fillna(0.0)
    b = P['sz_any']; lin = shrink * sum(b.get(c, 0) * E[c] for c in sp.early)
    lo, hi = -15, 5
    for _ in range(60):
        m = (lo + hi) / 2; p = np.mean(1 / (1 + np.exp(-(lin + m))))
        lo, hi = (m, hi) if p < TARGET_SZ else (lo, m)
    return (lo + hi) / 2

def path_se(F, p):
    """Delta-method SE of the product of edges along path p (equations independent; logit AME weight treated as fixed)."""
    from cascade_lib import edge
    ed = [edge(F, sp, a, b) for a, b in zip(p[:-1], p[1:])]; v = 0.0
    for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
        e = F[b]; C = e['cov']
        prs = sp.inter if b == 'Y' else sp.node_inter.get(b, [])
        if a == sp.bmi and prs:
            w = pd.Series(0.0, index=C.index); w[a] = 1.0
            for x, c in prs:
                if f'{x}_x_{c}' in w.index: w[f'{x}_x_{c}'] = e['means'][c]
            var = float(w.values @ C.values @ w.values)
        else:
            var = float(C.loc[a, a]) * (e['ame_w'] ** 2 if (b != 'Y' and e['kind'] == 'logit') else 1.0)
        v += (np.prod([x for j, x in enumerate(ed) if j != i]) ** 2) * var
    return np.sqrt(v)

KEY = [p for p in [('walk_mos', 'sz_any', 'Y'), ('words_mos', 'sz_any', 'Y'), ('pgs_asd2026', 'bmi', 'Y'), ('pgs_asd2026', 'sz_any', 'Y'),
                   ('sz_any', 'bmi', 'Y'), ('bmi', 'sz_any', 'Y'), ('sz_any', 'hb_SE', 'Y'), ('bmi', 'hb_SE', 'Y'), ('hb_SE', 'bmi', 'Y'),
                   ('walk_mos', 'hb_SE', 'Y'), ('hb_SE', 'sz_any', 'Y'), ('bmi', 'hb_SE', 'sz_any', 'Y'), ('bmi', 'hc_z', 'Y'), ('hc_z', 'Y'), ('sz_any', 'Y'), ('bmi', 'Y'), ('hb_SE', 'Y')]
       if all(x in sp.early + sp.nodes + ['Y'] for x in p) and all(sp.nodes.index(a) < sp.nodes.index(b) for a, b in zip(p[:-1], p[1:]) if a in sp.nodes and b in sp.nodes)
       and all(sp.allowed(a, b) for a, b in zip(p[:-1], p[1:]))]

def one(n, shrink, r, icpt):
    rng = np.random.default_rng(SEEDS + 1000003 * r + n + int(shrink * 100))
    D = gen(n, shrink, rng, icpt)
    if MODE in ('mi', 'cc'):
        for c, f in miss.items():
            if f > 0 and c in D: D.loc[rng.random(n) < f, c] = np.nan
    if MODE == 'cc':
        D = D.dropna(subset=sp.early + sp.nodes + [sp.y])
    from cascade_lib import separated, edge, impute_once
    def est_se(Dk):
        F = fit(Dk, sp)
        if separated(F): raise ValueError('seizure logit separation')
        return {p: (np.prod([edge(F, sp, a, b) for a, b in zip(p[:-1], p[1:])]), path_se(F, p)) for p in KEY}
    try:
        if len(D) < len(sp.early) + 10 or D.sz_any.nunique() < 2: raise ValueError('degenerate')
        if MODE == 'mi' and D[sp.early + sp.nodes + [sp.y]].isna().any().any():
            R = []
            for k in range(M_SIM):
                Dk = impute_once(D, sp.early + sp.nodes + [sp.y], int(rng.integers(1 << 31))); Dk['sz_any'] = (Dk.sz_any > 0.5).astype(float)
                try: R.append(est_se(Dk))
                except Exception: pass
            if not R: raise ValueError('all imputations failed')
            out = []
            for p in KEY:
                q = np.array([x[p][0] for x in R]); u = np.array([x[p][1] ** 2 for x in R]); m = len(R)
                T = u.mean() + ((1 + 1 / m) * q.var(ddof=1) if m > 1 else 0.0)
                out.append((p, q.mean(), np.sqrt(T), len(D), 0))
        else:
            E = est_se(D); out = [(p, E[p][0], E[p][1], len(D), 0) for p in KEY]
    except Exception:
        out = [(p, np.nan, np.nan, len(D), 1) for p in KEY]
    return out

N_ACTUAL = len(d)
NS = sorted(set(NS + [N_ACTUAL]))
if MODE == 'mi': SHRINK = [1.0]
rows = []
for shrink in SHRINK:
    icpt = calib_sz(shrink)
    from cascade_lib import edge
    big = gen(200000, shrink, np.random.default_rng(11), icpt); Ft = fit(big, sp)
    truth = {p: float(np.prod([edge(Ft, sp, a, b) for a, b in zip(p[:-1], p[1:])])) for p in KEY}
    sz_prev = float(big.sz_any.mean())
    for n in NS:
        res = Parallel(n_jobs=NJ)(delayed(one)(n, shrink, r, icpt) for r in range(NREP))
        for p in KEY:
            v = np.array([[x[1], x[2], x[3], x[4]] for rr in res for x in rr if x[0] == p], float)
            ok = ~np.isnan(v[:, 0]); est, se = v[ok, 0], v[ok, 1]; t = truth[p]
            lo, hi = est - 1.96 * se, est + 1.96 * se
            rows.append(dict(cohort=COH, outcome=OUT, order=ORD, group=GRP, mode=MODE, n_actual=N_ACTUAL, shrink=shrink, n=n, path='->'.join(p).replace('->Y', '->' + OUT), truth=t,
                             power=float(np.mean((lo > 0) | (hi < 0))) if ok.any() else np.nan, bias=float(est.mean() - t) if ok.any() else np.nan,
                             rel_bias=float((est.mean() - t) / t) if ok.any() and t != 0 else np.nan,
                             coverage=float(np.mean((lo <= t) & (hi >= t))) if ok.any() else np.nan,
                             rel_se=float(se.mean() / est.std()) if ok.sum() > 2 and est.std() > 0 else np.nan,
                             fail_rate=float(1 - ok.mean()), mean_n_complete=float(v[:, 2].mean()), sz_prev=sz_prev, n_rep=NREP))
os.makedirs(f'{RC}/power', exist_ok=True)
pd.DataFrame(rows).to_csv(f'{RC}/power/power_{COH}_{OUT}_{ORD}_{GRP.replace(":", "-")}_{MODE}.csv', index=False)
print('done', COH, OUT, ORD, GRP, len(rows))
