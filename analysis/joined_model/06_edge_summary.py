"""Combine edge-stability files -> results/cascade_v2_allg2mh/edge_stability.csv (all orders), pruned_cascade_summary.csv (retained edges per
cohort x outcome x order) and figure_edges.csv (FINAL PRIMARY = order 'hc': cohort, from, to, outcome, standardized estimate, bootstrap 95% CI,
select_freq, sign_agree, retained).  Usage: python -I 06_edge_summary.py <work_dir>"""
import sys, glob, numpy as np, pandas as pd
W = sys.argv[1]; RC = f'{W}/results/cascade_v2_allg2mh'
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'{RC}/edge_stability/edge_*.csv'))], ignore_index=True)
if 'order' not in E: E['order'] = 'primary'
E['order'] = E['order'].fillna('primary')
# Tier 1 SRS / SCQ primary = 'hcl' (HC structure + BMI x locus); relabel so that 'hc' always means the final primary
sl = (E.cohort == 't1') & E.outcome.isin(['SRS', 'SCQ'])
E.loc[sl & (E.order == 'hc'), 'order'] = 'hc_noloc'; E.loc[sl & (E.order == 'hcl'), 'order'] = 'hc'
E['structure'] = E.order.map({'hc': 'FINAL PRIMARY: BMI->HC, BMI->Sleep, BMI+Sleep->Szr, all->outcome', 'primary': 'sensitivity: no HC node (BMI->[Sleep->]Szr)'})
E.to_csv(f'{RC}/edge_stability.csv', index=False)
P = E.groupby(['cohort', 'outcome', 'order']).apply(lambda g: pd.Series(dict(n=g.n.iloc[0], n_edges=len(g), n_retained=int(g.retained.sum()),
        retained_edges='; '.join(g[g.retained].edge) or '(none)', dropped_edges='; '.join(g[~g.retained].edge)))).reset_index()
P.to_csv(f'{RC}/pruned_cascade_summary.csv', index=False)
F = E[E.order == 'hc'].copy()
if len(F):
    if 'edge_from' not in F: F['edge_from'], F['edge_to'] = F.edge.str.split('->').str[0], F.edge.str.split('->').str[1]
    F = F.rename(columns={'edge_from': 'from', 'edge_to': 'to', 'ci_lo': 'lo95', 'ci_hi': 'hi95'})
    F['locus'] = 'all'
    F = F[['cohort', 'locus', 'from', 'to', 'outcome', 'estimate', 'lo95', 'hi95', 'select_freq', 'sign_agree', 'retained', 'p_ci_excl0', 'n']]
    L = [pd.read_csv(f) for f in sorted(glob.glob(f'{RC}/bmi_by_locus/bmi_by_locus_*.csv'))]   # 09_bmi_by_locus.py (per-locus BMI paths; no stability refit)
    if L:
        L = pd.concat(L); L = L[L.locus != 'joint test'].copy()
        L['from'] = 'BMI'; L['to'] = np.where(L.path == 'BMI->HC', 'HC', L.outcome); L.loc[L.path.str.count('->') == 2, 'from'] = 'BMI->HC'
        F = pd.concat([F, L.assign(select_freq=np.nan, sign_agree=np.nan, retained=np.nan, p_ci_excl0=np.nan)[F.columns]], ignore_index=True)
    F.to_csv(f'{RC}/figure_edges.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 120)
print(E[['cohort', 'outcome', 'order', 'edge', 'estimate', 'ci', 'p_ci_excl0', 'sign_agree', 'select_freq', 'retained']].round(3).to_string()); print(P.to_string())
