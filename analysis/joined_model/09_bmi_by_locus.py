"""cascade_v2_allg2mh step 9: per-locus BMI paths in the Tier 1 primary SEM with BMI x locus (order 'hcl'; J. Sebat 2026-11-28).
Per locus L (16p11.2 del / dup, 22q11.2 del [reference] / dup), standardized units as the cascade:
  BMI -> HC     = b_bmi + b_{bmi x L}  (HC equation);
  BMI -> outcome = b_bmi + b_{bmi x L} + b_{bmi x male} * mean(male) + b_{bmi x PGS} * mean(PGS)  (outcome equation; sex / PGS at the sample means);
  BMI -> HC -> outcome = (BMI -> HC)_L x b_{HC -> outcome}.
Point estimate = mean over 20 imputations; 95% CI = 1,000 family-cluster bootstraps (step-2 seeds, impute once per replicate).
Joint tests that the four BMI slopes are equal (3 interaction terms = 0) in the HC and in the outcome equation: Wald chi-square (3 df) with the
bootstrap covariance of the three interaction coefficients.  Usage: python -I 09_bmi_by_locus.py <work_dir> <outcome SRS|SCQ> [n_jobs] [n_boot]
Output: results/cascade_v2_allg2mh/bmi_by_locus/bmi_by_locus_<outcome>.csv
"""
import sys, os, numpy as np, pandas as pd
from joblib import Parallel, delayed
from scipy.stats import chi2
W, OUT = sys.argv[1], sys.argv[2]; NJ = int(sys.argv[3]) if len(sys.argv) > 3 else 8; NB = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '01_cascade_fit.py')).read(); src = src[:src.index("if TASK == 'build'")]
argv0 = sys.argv; sys.argv = [argv0[0], W, 'none']; exec(src); sys.argv = argv0
from cascade_lib import fit
d, sp = spec('t1', OUT, 'hcl')
LOCS = {'22q11.2 del': None, '16p11.2 del': 'loc_16pdel', '16p11.2 dup': 'loc_16pdup', '22q11.2 dup': 'loc_22qdup'}
def stats(F):
    h, y = F['hc_z'], F['Y']; bh = h['params'].get('bmi', 0.0); by = y['params'].get('bmi', 0.0); hy = y['params'].get('hc_z', 0.0)
    base_y = by + sum(y['params'].get(f'bmi_x_{c}', 0.0) * y['means'][c] for c in ['male', 'pgs_asd2026'])
    out = []
    for L, k in LOCS.items():
        a = bh + (h['params'].get(f'bmi_x_{k}', 0.0) if k else 0.0); c = base_y + (y['params'].get(f'bmi_x_{k}', 0.0) if k else 0.0)
        out += [a, c, a * hy]
    out += [h['params'].get(f'bmi_x_{k}', 0.0) for k in LOCS.values() if k] + [y['params'].get(f'bmi_x_{k}', 0.0) for k in LOCS.values() if k] + [hy]
    return np.array(out)
pt = np.mean([stats(fit(prep(d, sp, SEED + k), sp)) for k in range(M_IMP)], axis=0)
fams = d.family.unique()
def one(b):
    rng = np.random.default_rng(SEED + 50000 + b); pick = rng.choice(fams, len(fams), replace=True)
    bd = pd.concat([d[d.family == f].assign(family=f'{f}#{i}') for i, f in enumerate(pick)], ignore_index=True)
    try: return stats(fit(prep(bd, sp, SEED + 90000 + b), sp))
    except Exception: return np.full(len(pt), np.nan)
B = np.array(Parallel(n_jobs=NJ)(delayed(one)(b) for b in range(NB))); ok = ~np.isnan(B).any(axis=1); B = B[ok]
rows = []; i = 0
nL = {L: int((d.locus == L).sum()) for L in LOCS}
for L in LOCS:
    for path in ['BMI->HC', f'BMI->{OUT}', f'BMI->HC->{OUT}']:
        v = B[:, i]; rows.append(dict(cohort='t1', outcome=OUT, locus=L, n_locus=nL[L], path=path, estimate=pt[i], lo95=np.percentile(v, 2.5), hi95=np.percentile(v, 97.5),
                                      p_boot=min(1.0, 2 * min(np.mean(v <= 0), np.mean(v >= 0))))); i += 1
for eq, sl in [('HC equation', slice(i, i + 3)), (f'{OUT} equation', slice(i + 3, i + 6))]:
    est = pt[sl]; V = np.cov(B[:, sl].T); X2 = float(est @ np.linalg.solve(V, est))
    rows.append(dict(cohort='t1', outcome=OUT, locus='joint test', path=f'equal BMI slopes across 4 loci ({eq})', estimate=X2, lo95=np.nan, hi95=np.nan, p_boot=float(1 - chi2.cdf(X2, 3)),
                     note='Wald chi-square, 3 df, bootstrap covariance'))
R = pd.DataFrame(rows); R['n'] = len(d); R['n_boot_ok'] = int(ok.sum())
os.makedirs(f'{RC}/bmi_by_locus', exist_ok=True); R.to_csv(f'{RC}/bmi_by_locus/bmi_by_locus_{OUT}.csv', index=False)
pd.set_option('display.width', 250); print(R.round(4).to_string())
