"""Piecewise path model (cascade) for the COMET-ASD schemes (2026-11-28).
cascade_v2_allg2mh additions (backward compatible; without `parents` / `node_inter` the model is exactly cascade_v1):
  parents    : {node or 'Y': [upstream nodes]} restricts each equation's scheme parents (default: all upstream nodes in the order);
  node_inter : {node: [(a, b), ...]} interaction terms in a NODE equation (e.g. HC ~ BMI + BMI x sex + BMI x ASD PGS); the BMI -> node edge is
               then the average marginal effect at the sample means of the moderators (as for BMI -> outcome);
  effects()  : extra rows when an HC node exists: BMI effect carried via HC (sum of all BMI paths through HC) and its share of the BMI total;
               when HC and Sleep both exist: BMI -> HC -> Sleep vs BMI -> Sleep (direct) effects on sleep and the share via HC.
Equations are fitted one at a time in a fixed node ORDER (no cycles): each node ~ early + its scheme parents; outcome ~ early + its parents +
BMI x sex + BMI x ASD PGS.  Binary node (seizures): logistic regression; its incoming edges enter path products as average marginal effects
(AME, probability per unit of the parent).  Binary final outcome (ID): linear probability model (effects in probability units).
Continuous early factors, nodes and outcomes are z-scored on the analysis sample (standardized coefficients); seizures stay 0/1.
Path effect = product of edge effects along the path; total = direct + sum of all indirect paths.
"""
import itertools, warnings, numpy as np, pandas as pd
import statsmodels.api as sm
from sklearn.experimental import enable_iterative_imputer  # noqa
from sklearn.impute import IterativeImputer
warnings.filterwarnings('ignore')

def zscore(d, cols):
    d = d.copy()
    for c in cols:
        s = d[c].std()
        if s > 0: d[c] = (d[c] - d[c].mean()) / s
    return d

def impute_once(d, cols, seed):
    """One stochastic imputation (posterior draws) over all path-model variables; binary nodes rounded to 0/1."""
    X = d[cols].values.astype(float)
    if np.isnan(X).any():
        X = IterativeImputer(max_iter=10, sample_posterior=True, random_state=seed).fit_transform(X)
    o = d.copy(); o[cols] = X
    return o

class Spec:
    def __init__(self, early, nodes, node_types, outcome, y_binary, bmi='bmi', inter=(('bmi', 'male'), ('bmi', 'pgs_asd2026')), cluster='family',
                 parents=None, node_inter=None):
        self.early, self.nodes, self.types, self.y, self.ybin = list(early), list(nodes), dict(node_types), outcome, y_binary
        self.bmi, self.inter, self.cluster = bmi, [p for p in inter if p[0] in nodes], cluster
        self.parents = dict(parents) if parents else {}
        self.node_inter = {k: [p for p in v if p[0] in nodes] for k, v in (node_inter or {}).items()}
    def par(self, nd):
        if nd == 'Y': return [n for n in self.nodes if n in self.parents.get('Y', self.nodes)]
        j = self.nodes.index(nd); return [n for n in self.nodes[:j] if n in self.parents.get(nd, self.nodes[:j])]
    def allowed(self, a, b):
        if a not in self.nodes: return True                    # early factors enter every equation
        return a in self.par(b)
    def cont_cols(self):
        return [c for c in self.early + self.nodes + [self.y] if not (c in self.types and self.types[c] == 'bin') and not (c == self.y and self.ybin)
                and not c.startswith(('cnv_', 'cg_', 'male', 'form_', 'loc_'))]

PRIOR_SD = 2.5
def plogit(X, y, sd=PRIOR_SD, iters=100):
    pen = np.full(X.shape[1], 1 / sd ** 2); pen[0] = 0.0                     # column 0 = intercept (sm.add_constant)
    b = np.zeros(X.shape[1]); conv = False
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); w = p * (1 - p)
        H = X.T @ (X * w[:, None]) + np.diag(pen); g = X.T @ (y - p) - pen * b
        step = np.linalg.solve(H, g); b = b + step
        if np.max(np.abs(step)) < 1e-8: conv = True; break
    p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); w = p * (1 - p)
    return b, np.linalg.inv(X.T @ (X * w[:, None]) + np.diag(pen)), conv

def _nz(d, cols):
    return [c for c in cols if d[c].std() > 0]          # constant columns (e.g. CNV dummies in non-carriers) are dropped

def fit(d, sp, robust=False):
    """Fit all equations; returns dict eq -> (params Series, cov DataFrame or None, extras)."""
    out = {}
    for j, nd in enumerate(sp.nodes):
        D = d; ic = []
        for a, b in sp.node_inter.get(nd, []):
            if D is d: D = d.copy()
            D[f'{a}_x_{b}'] = D[a] * D[b]; ic.append(f'{a}_x_{b}')
        X = sm.add_constant(D[_nz(D, sp.early + sp.par(nd) + ic)], has_constant='add'); y = D[nd]
        means = {b: float(D[b].mean()) for a, b in sp.node_inter.get(nd, [])}
        if sp.types[nd] == 'bin':
            y = (y > 0.5).astype(float)
            # Penalized logistic regression (weak N(0, 2.5^2) prior on every slope, intercept free): finite estimates under the
            # (quasi-)separation that occurs with 9-22 seizure cases; covariance = inverse penalized information.
            b, cov, conv = plogit(X.values.astype(float), y.values.astype(float))
            p = 1 / (1 + np.exp(-(X.values @ b))); ame_w = float(np.mean(p * (1 - p)))
            out[nd] = dict(params=pd.Series(b, index=X.columns), cov=pd.DataFrame(cov, index=X.columns, columns=X.columns), ame_w=ame_w, kind='logit',
                           converged=conv, means=means)
        else:
            m = sm.OLS(y, X).fit()
            if robust: m = m.get_robustcov_results('cluster', groups=pd.factorize(d[sp.cluster])[0])
            out[nd] = dict(params=pd.Series(np.asarray(m.params), index=X.columns), cov=pd.DataFrame(np.asarray(m.cov_params()), index=X.columns, columns=X.columns),
                           ame_w=1.0, kind='ols', resid_sd=float(np.sqrt(np.asarray(m.mse_resid))), means=means)
    D = d.copy(); ic = []
    for a, b in sp.inter:
        D[f'{a}_x_{b}'] = D[a] * D[b]; ic.append(f'{a}_x_{b}')
    X = sm.add_constant(D[_nz(D, sp.early + sp.par('Y') + ic)], has_constant='add')
    m = sm.OLS(D[sp.y], X).fit()
    if robust: m = m.get_robustcov_results('cluster', groups=pd.factorize(d[sp.cluster])[0])
    out['Y'] = dict(params=pd.Series(np.asarray(m.params), index=X.columns), cov=pd.DataFrame(np.asarray(m.cov_params()), index=X.columns, columns=X.columns),
                    kind='ols', resid_sd=float(np.sqrt(np.asarray(m.mse_resid))), means={b: float(D[b].mean()) for a, b in sp.inter})
    return out

def edge(F, sp, src, dst):
    """Effect of src on dst (dst a node or 'Y'), holding other parents fixed."""
    e = F[dst]; b = e['params'].get(src, 0.0)
    pairs = sp.inter if dst == 'Y' else sp.node_inter.get(dst, [])
    if src == sp.bmi:
        for a, c in pairs:
            b = b + e['params'].get(f'{a}_x_{c}', 0.0) * e['means'][c]
    if dst != 'Y' and e['kind'] == 'logit':
        b = b * e['ame_w']
    return float(b)

def paths(sp, src):
    """All directed paths src -> ... -> Y through nodes downstream of src, using only edges allowed by the parent sets."""
    start = sp.nodes.index(src) + 1 if src in sp.nodes else 0
    down = sp.nodes[start:]; P = []
    for r in range(len(down) + 1):
        for comb in itertools.combinations(down, r):
            p = (src,) + comb + ('Y',)
            if all(sp.allowed(a, b) for a, b in zip(p[:-1], p[1:])): P.append(p)
    return P

def effects(F, sp, sources):
    rows = []
    for s in sources:
        tot = 0.0; via_hc = 0.0
        for p in paths(sp, s):
            v = np.prod([edge(F, sp, a, b) for a, b in zip(p[:-1], p[1:])]); tot += v
            if 'hc_z' in p[1:-1]: via_hc += v
            rows.append(dict(source=s, path='->'.join(p).replace('->Y', '->' + sp.y), kind='direct' if len(p) == 2 else 'indirect', effect=v))
        rows.append(dict(source=s, path=f'{s} total', kind='total', effect=tot))
        rows.append(dict(source=s, path=f'{s} indirect (sum)', kind='indirect_sum', effect=tot - edge(F, sp, s, 'Y')))
        if s == sp.bmi and 'hc_z' in sp.nodes:
            rows.append(dict(source=s, path='bmi via hc_z (sum of paths through HC)', kind='mediation', effect=via_hc))
            rows.append(dict(source=s, path='bmi share via hc_z (of BMI total)', kind='mediation', effect=via_hc / tot if tot != 0 else np.nan))
            if 'hb_SE' in sp.nodes and sp.allowed('hc_z', 'hb_SE'):
                a1 = edge(F, sp, 'bmi', 'hc_z') * edge(F, sp, 'hc_z', 'hb_SE'); a2 = edge(F, sp, 'bmi', 'hb_SE') if sp.allowed('bmi', 'hb_SE') else 0.0
                rows.append(dict(source=s, path='bmi->hc_z->hb_SE (effect on Sleep)', kind='route_to_sleep', effect=a1))
                rows.append(dict(source=s, path='bmi->hb_SE direct (effect on Sleep)', kind='route_to_sleep', effect=a2))
                rows.append(dict(source=s, path='bmi share of Sleep effect via hc_z', kind='route_to_sleep', effect=a1 / (a1 + a2) if (a1 + a2) != 0 else np.nan))
    return pd.DataFrame(rows)

def separated(F):
    """Quasi-separation of the seizure logit on a PATH variable (early factors other than CNV / cohort dummies, upstream nodes)."""
    e = F['sz_any']; pr = e['params'][[c for c in e['params'].index if c != 'const' and not c.startswith(('cnv_', 'cg_'))]]
    return (not e['converged']) or bool((pr.abs() > 10).any()) or bool(np.isnan(e['cov'].values).all())
