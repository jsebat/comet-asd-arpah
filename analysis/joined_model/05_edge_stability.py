"""cascade_v2_allg2mh step 5: literature-constrained edge stability (J. Sebat 2026-11-28).
Prior structure = PRIMARY order BMI -> Sleep -> Szr -> outcome (Tier 1: BMI -> Szr -> outcome); BMI -> Szr kept.
Per cohort x outcome, 1,000 family-cluster bootstraps (step-2 seeds: resample families with SEED + 50000 + b, impute once with SEED + 90000 + b;
the step-2 run saved only bootstrap quantiles, so the replicates are regenerated here identically), and in each replicate:
  (a) the cascade equations are refitted exactly as step 2 (OLS with family-cluster-robust SEs; Szr = penalized logit, weak N(0, 2.5^2)
      prior, covariance = inverse penalized information); for every scheme->scheme and scheme->outcome edge the Wald 95% CI of the edge
      (logit edges as AME, BMI -> outcome as average marginal effect at the sample means of sex and ASD PGS, delta-method variance) is
      checked for excluding 0;
  (b) penalized refit: lasso on the EDGE terms only, early factors unpenalized, lambda by family-grouped 5-fold CV (min CV error).
      Linear equations (BMI, Sleep, continuous outcomes, ID as linear probability): early factors partialled out (Frisch-Waugh; exact for
      unpenalized covariates), LassoCV on standardized residualized edge terms.  Szr: L1 logistic (LogisticRegressionCV, liblinear,
      neg log-loss) with early factors multiplied by 100 after standardization (penalty on them negligible).  Edge selected = nonzero.
Columns: estimate = point estimate (mean over 20 imputations of the full data, as step 2); ci = bootstrap 2.5-97.5 percentile;
p_ci_excl0 = share of replicates whose Wald CI excludes 0; sign_agree = share of replicates with the same sign as the estimate;
select_freq = share of replicates where the lasso keeps the edge.
PRE-SPECIFIED rule (stated before results): an edge is RETAINED if select_freq >= 0.70 AND sign_agree >= 0.90.
Interaction terms BMI x sex and BMI x ASD PGS are reported as their own outcome edges (raw coefficients).
Usage: python -I 05_edge_stability.py <work_dir> <cohort t1|t2> <outcome> [n_jobs] [n_boot]
"""
import sys, os, numpy as np, pandas as pd, warnings
from joblib import Parallel, delayed
warnings.filterwarnings('ignore')
W, COH, OUT = sys.argv[1:4]; NJ = int(sys.argv[4]) if len(sys.argv) > 4 else 8; NB = int(sys.argv[5]) if len(sys.argv) > 5 else 1000
ORDER = sys.argv[6] if len(sys.argv) > 6 else 'primary'   # 'hc' = final primary with the HC node
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '01_cascade_fit.py')).read(); src = src[:src.index("if TASK == 'build'")]
argv0 = sys.argv; sys.argv = [argv0[0], W, 'none']; exec(src); sys.argv = argv0
from cascade_lib import fit, edge, _nz
from sklearn.linear_model import LassoCV, LogisticRegressionCV
from sklearn.model_selection import GroupKFold
SELECT_MIN, SIGN_MIN = 0.70, 0.90

d, sp = spec(COH, OUT, ORDER)
INTER = [f'{a}_x_{b}' for a, b in sp.inter]
EDGES = [(a, b) for b in sp.nodes for a in sp.par(b)] + [(n, 'Y') for n in sp.par('Y')] + [(c, 'Y') for c in INTER]

def edge_val_var(F, a, b):
    e = F[b]; C = e['cov']
    if a in INTER:
        return float(e['params'].get(a, np.nan)), float(C.loc[a, a]) if a in C.index else np.nan
    v = edge(F, sp, a, b)
    prs = sp.inter if b == 'Y' else sp.node_inter.get(b, [])
    if a == sp.bmi and prs:
        w = pd.Series(0.0, index=C.index); w[a] = 1.0
        for x, c in prs:
            if f'{x}_x_{c}' in w.index: w[f'{x}_x_{c}'] = e['means'][c]
        var = float(w.values @ C.values @ w.values)
    else:
        var = float(C.loc[a, a]) * (e['ame_w'] ** 2 if (b != 'Y' and e['kind'] == 'logit') else 1.0)
    return v, var

def lasso_select(D):
    """Selection indicator per edge (dict)."""
    out = {}; grp = pd.factorize(D[sp.cluster])[0]; Dx = D.copy()
    for a, b in sp.inter: Dx[f'{a}_x_{b}'] = Dx[a] * Dx[b]
    eqs = [(nd, sp.par(nd)) for nd in sp.nodes if sp.par(nd)] + [('Y', sp.par('Y') + INTER)]
    for nd, ecols in eqs:
        early = _nz(Dx, sp.early); ecols = _nz(Dx, ecols)
        if not ecols: continue
        y = Dx[sp.y if nd == 'Y' else nd].values.astype(float)
        E = Dx[ecols].values.astype(float); E = (E - E.mean(0)) / E.std(0)
        Z = np.column_stack([np.ones(len(Dx)), Dx[early].values.astype(float)])
        splits = list(GroupKFold(5).split(E, y, grp))
        if nd != 'Y' and sp.types[nd] == 'bin':
            Zs = Dx[early].values.astype(float); Zs = (Zs - Zs.mean(0)) / np.where(Zs.std(0) > 0, Zs.std(0), 1) * 100
            m = LogisticRegressionCV(Cs=20, penalty='l1', solver='liblinear', cv=splits, scoring='neg_log_loss', intercept_scaling=100, max_iter=500)
            m.fit(np.column_stack([Zs, E]), (y > 0.5).astype(int)); coef = m.coef_[0][Zs.shape[1]:]
        else:
            P = Z @ np.linalg.lstsq(Z, np.column_stack([y, E]), rcond=None)[0]; R = np.column_stack([y, E]) - P
            Er = R[:, 1:]; sd = Er.std(0); Er = Er / np.where(sd > 0, sd, 1)
            m = LassoCV(alphas=50, cv=splits, max_iter=5000).fit(Er, R[:, 0]); coef = m.coef_
        for c, v in zip(ecols, coef): out[(c, nd)] = float(abs(v) > 1e-10)
    return out

# point estimates: mean over the 20 imputations (as step 2)
pts = []
for k in range(M_IMP):
    F = fit(prep(d, sp, SEED + k), sp, robust=True); pts.append([edge_val_var(F, a, b)[0] for a, b in EDGES])
est = np.mean(pts, axis=0)
fams = d.family.unique()
def one(b):
    rng = np.random.default_rng(SEED + 50000 + b); pick = rng.choice(fams, len(fams), replace=True)
    bd = pd.concat([d[d.family == f].assign(family=f'{f}#{i}') for i, f in enumerate(pick)], ignore_index=True)
    try:
        D = prep(bd, sp, SEED + 90000 + b); F = fit(D, sp, robust=True)
        vv = [edge_val_var(F, a, c) for a, c in EDGES]
        sel = lasso_select(D)
        return np.array([[v, (abs(v) - 1.96 * np.sqrt(var)) > 0 if np.isfinite(var) else np.nan, sel.get((a, c), np.nan)] for (v, var), (a, c) in zip(vv, EDGES)], float)
    except Exception:
        return np.full((len(EDGES), 3), np.nan)
B = np.array(Parallel(n_jobs=NJ)(delayed(one)(b) for b in range(NB)))      # NB x edges x 3
LAB = {'sz_any': 'Szr', 'bmi': 'BMI', 'hb_SE': 'Sleep', 'hc_z': 'HC', 'bmi_x_loc_16pdel': 'BMIx16pDEL', 'bmi_x_loc_16pdup': 'BMIx16pDUP', 'bmi_x_loc_22qdup': 'BMIx22qDUP', 'bmi_x_male': 'BMIxSex', 'bmi_x_pgs_asd2026': 'BMIxASD-PGS'}
rows = []
for i, (a, c) in enumerate(EDGES):
    v, ex, se = B[:, i, 0], B[:, i, 1], B[:, i, 2]; ok = np.isfinite(v)
    sa = float(np.mean(np.sign(v[ok]) == np.sign(est[i]))); sf = float(np.nanmean(se))
    rows.append(dict(cohort=COH, outcome=OUT, order=ORDER, edge_from=LAB.get(a, a), edge_to=OUT if c == 'Y' else LAB.get(c, c), edge=f"{LAB.get(a, a)}->{OUT if c == 'Y' else LAB.get(c, c)}", edge_kind='scheme->outcome' if c == 'Y' else 'scheme->scheme',
                     estimate=est[i], ci=f'[{np.nanpercentile(v, 2.5):.4f}, {np.nanpercentile(v, 97.5):.4f}]', ci_lo=np.nanpercentile(v, 2.5), ci_hi=np.nanpercentile(v, 97.5),
                     p_ci_excl0=float(np.nanmean(ex)), sign_agree=sa, select_freq=sf, retained=bool(sf >= SELECT_MIN and sa >= SIGN_MIN),
                     n=len(d), n_families=len(fams), n_boot_ok=int(ok.sum()), rule=f'retained = select_freq >= {SELECT_MIN} and sign_agree >= {SIGN_MIN} (pre-specified)'))
os.makedirs(f'{RC}/edge_stability', exist_ok=True)
pd.DataFrame(rows).to_csv(f'{RC}/edge_stability/edge_{COH}_{OUT}' + ('' if ORDER == 'primary' else f'_{ORDER}') + '.csv', index=False)
print(pd.DataFrame(rows)[['edge', 'estimate', 'ci', 'p_ci_excl0', 'sign_agree', 'select_freq', 'retained']].round(3).to_string())
