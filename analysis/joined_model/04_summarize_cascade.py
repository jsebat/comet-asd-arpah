"""cascade_v2_allg2mh summaries + figure.  Usage: python -I 04_summarize_cascade.py <work_dir>
Seizures are labelled 'Szr' (never 'Sz', which reads as schizophrenia; Jon 2026-11-28).
Orders: primary BMI -> Sleep -> Szr (Tier 1: BMI -> Szr); reverse Szr -> Sleep -> BMI (Tier 1: Szr -> BMI); v1order Szr -> BMI -> Sleep (sleep cohort).
Comparison with cascade_v1 by STRUCTURE (v1 'primary' = Szr -> BMI [-> Sleep]; v1 'sensitivity' = BMI -> Szr in Tier 1, Szr -> Sleep -> BMI in the sleep cohort).
"""
import sys, glob, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
W = sys.argv[1]; RC = f'{W}/results/cascade_v2_allg2mh'; R1 = f'{W}/results/cascade_v1'; FG = f'{W}/figures/cascade_v2_allg2mh'; os.makedirs(FG, exist_ok=True)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30); pd.set_option('display.max_rows', 500)
PRIM = 'hc'   # FINAL PRIMARY (Jon 2026-11-28): BMI -> HC, BMI -> Sleep, BMI + Sleep -> Szr, all -> outcome; 'primary' = no-HC sensitivity
LAB = {'sz_any': 'Szr', 'bmi': 'BMI', 'hb_SE': 'Sleep', 'hc_z': 'HC', 'walk_mos': 'Walk', 'words_mos': 'Words', 'pgs_asd2026': 'ASD-PGS', 'pgs_iq': 'IQ-PGS', 'pgs_edu': 'EA-PGS', 'male': 'Male'}
def plab(p):
    parts = p.split('->'); return '→'.join(LAB.get(x, x) for x in parts)

S = pd.concat([pd.read_csv(f) for f in glob.glob(f'{RC}/step2_t[12]_*_*.csv')], ignore_index=True)
def relabel(D):   # Tier 1 SRS / SCQ final primary = 'hcl' (HC structure + BMI x locus): call it 'hc'; the HC run without locus terms = 'hc_noloc'
    sl = (D.cohort == 't1') & D.outcome.isin(['SRS', 'SCQ']); D = D.copy()
    D.loc[sl & (D.order == 'hc'), 'order'] = 'hc_noloc'; D.loc[sl & (D.order == 'hcl'), 'order'] = 'hc'; return D
S = relabel(S)
S['path_label'] = S.path.apply(plab); S.to_csv(f'{RC}/step2_all_paths.csv', index=False)
# ---- order dependence (each sensitivity order vs primary)
pv = S.pivot_table(index=['cohort', 'outcome', 'path'], columns='order', values='estimate').reset_index(); od = []
for sens in ['reverse', 'v1order']:
    if sens not in pv: continue
    b = pv.dropna(subset=['primary', sens])[['cohort', 'outcome', 'path', 'primary', sens]].rename(columns={sens: 'sensitivity'}).assign(sensitivity_order=sens)
    b['sign_flip'] = np.sign(b.primary) != np.sign(b.sensitivity); b['ratio'] = b.sensitivity / b.primary
    b['order_dependent'] = b.sign_flip | (b.ratio.abs() > 2) | (b.ratio.abs() < 0.5); od.append(b)
OD = pd.concat(od); OD.to_csv(f'{RC}/step2_order_dependence.csv', index=False)
# ---- key paths
key = S[(S.kind == 'direct') & S.source.isin(['sz_any', 'bmi', 'hb_SE', 'hc_z']) | (S.kind == 'indirect') & S.path.str.count('->').eq(2) & S.source.isin(['bmi', 'hb_SE', 'sz_any', 'hc_z', 'walk_mos', 'pgs_asd2026'])
        | (S.kind == 'total') & S.source.isin(['walk_mos', 'sz_any', 'bmi', 'hb_SE', 'hc_z']) | (S.kind == 'mediation')]
key = key[['cohort', 'outcome', 'order', 'n', 'n_pos_seizure', 'path', 'path_label', 'kind', 'estimate', 'boot_lo95', 'boot_hi95', 'boot_se', 'excludes_0', 'p_boot', 'boot_seizure_logit_separation_rate']]
key.to_csv(f'{RC}/step2_key_paths.csv', index=False)
print(key[(key.order == PRIM) & (key.kind == 'direct')].round(3).to_string())
# HC (final primary 'hc'): BMI -> HC, HC -> outcome, indirect BMI -> HC -> outcome, share of the BMI total; HC vs no-HC primary
HCM = S[(S.order == PRIM) & (S.path.str.startswith('bmi->hc_z') | S.path.str.startswith('hc_z->') | S.path.isin(['bmi total']) | S.kind.eq('mediation')
        | (S.kind.eq('direct') & S.source.eq('bmi')))][['cohort', 'outcome', 'n', 'path', 'path_label', 'kind', 'estimate', 'boot_lo95', 'boot_hi95', 'excludes_0', 'p_boot']]
HCM.to_csv(f'{RC}/hc_paths.csv', index=False); print(HCM.round(4).to_string())
HvN = S[S.order.isin([PRIM, 'primary'])].pivot_table(index=['cohort', 'outcome', 'path'], columns='order', values='estimate').dropna().reset_index()
HvN.to_csv(f'{RC}/hc_vs_nohc.csv', index=False)
ep = S[S.kind == 'indirect'].assign(cv=lambda d: d.boot_se / d.estimate.abs())
E = ep.groupby(['cohort', 'order']).agg(n_paths=('cv', 'size'), n_excl0=('excludes_0', 'sum'), share_excl0=('excludes_0', 'mean'), median_cv=('cv', 'median'),
                                       sep_rate=('boot_seizure_logit_separation_rate', 'mean')).reset_index()
E.to_csv(f'{RC}/step2_error_propagation.csv', index=False); print(E.round(3).to_string())
print(ep[ep.excludes_0][['cohort', 'outcome', 'order', 'path_label', 'estimate', 'boot_lo95', 'boot_hi95']].round(4).to_string())
# ---- vs cascade_v1, matched by structure
V1 = pd.read_csv(f'{R1}/step2_all_paths.csv')
V1['order_v2'] = np.where(V1.cohort == 't1', V1.order.map({'primary': 'reverse', 'sensitivity': 'primary'}), V1.order.map({'primary': 'v1order', 'sensitivity': 'reverse'}))
V1['v1_order'] = V1.order
M = S.merge(V1[['cohort', 'outcome', 'order_v2', 'v1_order', 'path', 'estimate', 'boot_lo95', 'boot_hi95', 'excludes_0', 'n']].rename(columns={'order_v2': 'order'}),
            on=['cohort', 'outcome', 'order', 'path'], how='left', suffixes=('', '_v1'))
M.to_csv(f'{RC}/compare_v1_same_structure.csv', index=False)
P1 = S[S.order == 'primary'].merge(V1[V1.order == 'primary'][['cohort', 'outcome', 'path', 'estimate', 'boot_lo95', 'boot_hi95', 'excludes_0']], on=['cohort', 'outcome', 'path'], how='left', suffixes=('', '_v1primary'))
P1.to_csv(f'{RC}/compare_v2primary_vs_v1primary.csv', index=False)
chg = P1[P1.excludes_0.astype(bool) != P1.excludes_0_v1primary.fillna(False).astype(bool)]
print('\npaths whose "CI excludes 0" status differs between v2 primary and v1 primary:'); print(chg[['cohort', 'outcome', 'path_label', 'estimate', 'boot_lo95', 'boot_hi95', 'estimate_v1primary', 'boot_lo95_v1primary', 'boot_hi95_v1primary']].round(4).to_string())
t2chk = M[(M.cohort == 't2')].dropna(subset=['estimate_v1'])
print('\nsleep cohort (data unchanged) same-structure reproduction: max |v2 - v1| estimate', float((t2chk.estimate - t2chk.estimate_v1).abs().max()) if len(t2chk) else 'n/a')

# ---- power
pf = glob.glob(f'{RC}/power/power_*.csv')
if not pf: sys.exit()
Pw = relabel(pd.concat([pd.read_csv(f) for f in pf], ignore_index=True)); Pw['path_label'] = Pw.path.apply(plab)
if 'mode' not in Pw: Pw['mode'] = np.nan
Pw['mode'] = Pw['mode'].fillna('cc_worst_case').replace({'cc': 'cc_worst_case'})   # frozen_run1 files = v1 complete-case design (worst case only)
Pw.to_csv(f'{RC}/power_all.csv', index=False)
# calibration: simulated power at the actual n vs whether the observed (imputed, step 2) CI excludes 0
cal = Pw[Pw.n == Pw.n_actual] if 'n_actual' in Pw else Pw.iloc[0:0]
cal = cal[(cal.shrink == 1) & (cal.order == PRIM)][['cohort', 'outcome', 'mode', 'path', 'path_label', 'n', 'truth', 'power']]
ob = S[S.order == PRIM][['cohort', 'outcome', 'path', 'estimate', 'boot_lo95', 'boot_hi95', 'excludes_0']].copy()
YV = {'SRS': 'y_srs', 'SCQ': 'y_scq', 'FSIQ': 'fsiq', 'ID': 'id_dx', 'VABC': 'vabs_abc', 'CNB': 'cnb_acc'}
ob['path'] = [p[:-len(YV[o])] + o if p.endswith('->' + YV[o]) else p for p, o in zip(ob.path, ob.outcome)]   # step-2 paths end in the variable name, power paths in the outcome name
cal = cal.merge(ob, on=['cohort', 'outcome', 'path'], how='left'); cal.to_csv(f'{RC}/power_calibration_check.csv', index=False)
print('\nCALIBRATION (simulated power at the actual n vs observed CI):'); print(cal[cal.path.str.count('->') == 1].round(3).to_string())
def n80(g):
    g = g.sort_values('n'); x, y = np.log10(g.n.values), g.power.values
    if np.nanmax(y) < 0.8: return np.nan
    i = int(np.argmax(y >= 0.8))
    if i == 0: return float(g.n.values[0])
    return float(10 ** np.interp(0.8, [y[i - 1], y[i]], [x[i - 1], x[i]]))
N80 = Pw.groupby(['cohort', 'outcome', 'order', 'group', 'mode', 'shrink', 'path', 'path_label']).apply(lambda g: pd.Series(dict(
    truth=g.truth.iloc[0], n_for_80pct=n80(g),
    power_at_n100=g[g.n == 100].power.iloc[0], power_at_n1000=g[g.n == 1000].power.iloc[0], power_at_n20000=g[g.n == 20000].power.iloc[0],
    coverage_n1000=g[g.n == 1000].coverage.iloc[0], rel_bias_n1000=g[g.n == 1000].rel_bias.iloc[0], fail_rate_n100=g[g.n == 100].fail_rate.iloc[0],
    mean_n_complete_n1000=g[g.n == 1000].mean_n_complete.iloc[0]))).reset_index()
N80['units'] = N80['mode'].map({'full': 'fully measured carriers', 'mi': 'enrolled carriers (observed missingness, imputed m = 5)', 'cc_worst_case': 'enrolled carriers, complete-case refit (worst case)'})
N80.to_csv(f'{RC}/power_n_for_80pct.csv', index=False)
W80 = N80[N80.shrink == 1].pivot_table(index=['cohort', 'outcome', 'order', 'path_label'], columns='mode', values='n_for_80pct').reset_index(); W80.to_csv(f'{RC}/power_n_for_80pct_wide.csv', index=False)
print(W80.round(0).to_string())

# ---- figure 6.5 x 2.1 in, >= 8 pt
plt.rcParams.update({'font.size': 8, 'axes.titlesize': 8, 'axes.labelsize': 8, 'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8,
                     'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False})
cols = ['#2166AC', '#E08214', '#1B7837', '#762A83', '#B2182B']
def nnow(c, o): return int(S[(S.cohort == c) & (S.outcome == o) & (S.order == PRIM)].n.iloc[0])
fig, ax = plt.subplots(1, 3, figsize=(6.5, 2.1), gridspec_kw=dict(width_ratios=[1, 1, 1.05]))
TK = [100, 1000, 10000]; TL = ['100', '1k', '10k']
pan = [('t2', 'SRS', ['hb_SE->SRS', 'bmi->hb_SE->SRS', 'hb_SE->sz_any->SRS', 'bmi->sz_any->SRS'], 'A  Sleep carriers → SRS'),
       ('t1', 'SRS', ['sz_any->SRS', 'bmi->SRS', 'bmi->hc_z->SRS', 'bmi->sz_any->SRS'], 'B  All carriers → SRS')]
for k, (c, o, paths, title) in enumerate(pan):
    a = ax[k]
    for j, p in enumerate(paths):
        for md, ls in [('full', '-'), ('mi', '--')]:       # solid = fully measured carriers; dashed = enrolled with observed missingness + imputation
            h = Pw[(Pw.cohort == c) & (Pw.outcome == o) & (Pw.order == PRIM) & (Pw.group == 'carriers') & (Pw.shrink == 1) & (Pw['mode'] == md) & (Pw.path == p)].sort_values('n')
            if len(h): a.plot(h.n, h.power, ls, lw=1.2, color=cols[j], label=plab(p).rsplit('→', 1)[0] if md == 'full' else None)
    a.set_xscale('log'); a.set_xlim(90, 22000); a.set_ylim(0, 1.02); a.axhline(0.8, color='grey', lw=0.6, ls='--')
    a.xaxis.set_major_locator(FixedLocator(TK)); a.xaxis.set_major_formatter(FixedFormatter(TL)); a.xaxis.set_minor_locator(NullLocator())
    nc = nnow(c, o); a.axvline(nc, color='k', lw=0.8); a.text(nc * 1.08, 0.03, 'now', fontsize=8)
    a.set_xlabel('Carriers (n)'); a.set_ylabel('Power' if k == 0 else ''); a.set_title(title, loc='left')
    a.legend(frameon=False, loc='upper left', handlelength=1, borderpad=0.1, labelspacing=0.15, fontsize=8)
a = ax[2]; outs = ['SRS', 'SCQ', 'FSIQ', 'ID', 'VABC', 'CNB']
pp = ['sz_any->{}', 'bmi->{}', 'bmi->hc_z->{}']
for j, p in enumerate(pp):
    for i, o in enumerate(outs):
        for md, fc in [('full', None), ('mi', 'none')]:     # filled = fully measured; open = enrolled with imputation
            r = N80[(N80.cohort == 't1') & (N80.outcome == o) & (N80.order == PRIM) & (N80.group == 'carriers') & (N80.shrink == 1) & (N80['mode'] == md) & (N80.path == p.format(o))]
            v = r.n_for_80pct.iloc[0] if len(r) else np.nan
            a.plot(i + (j - 1) * 0.22, v if np.isfinite(v) else 3.2e4, 'o' if np.isfinite(v) else 'x', color=cols[j], mfc=fc if fc else cols[j], ms=4,
                   label=plab(p.format('Y')).rsplit('→', 1)[0] if (i == 0 and md == 'full') else None)
a.set_yscale('log'); a.set_ylim(70, 4e5); a.set_xticks(range(len(outs))); a.set_xticklabels(['SRS', 'SCQ', 'FSIQ', 'ID', 'VABC', 'CNB'], rotation=45)
a.set_ylabel('n for 80% power'); a.yaxis.set_major_locator(FixedLocator([100, 1000, 10000])); a.yaxis.set_major_formatter(FixedFormatter(['100', '1k', '10k'])); a.yaxis.set_minor_locator(NullLocator())
a.axhline(2.2e4, color='grey', lw=0.6, ls=':'); a.text(5.4, 2.6e4, '>20k', fontsize=8, ha='right'); a.set_title('C  n for 80% (all carriers)', loc='left')
a.legend(frameon=False, fontsize=8, loc='upper left', handlelength=0.6, borderpad=0, labelspacing=0.1, ncol=3, columnspacing=0.4, handletextpad=0.3)
fig.tight_layout(pad=0.3, w_pad=0.6)
for ext in ('png', 'pdf'): fig.savefig(f'{FG}/cascade_power.{ext}', dpi=300)
print('figure written')
