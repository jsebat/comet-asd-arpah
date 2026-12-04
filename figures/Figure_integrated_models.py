# COMET-ASD grant figure (Jon 2026-11-28): integrated multi-scheme prediction models. Sleep-cohort models first (A), then the larger
# carrier cohort without sleep (B), then how BMI enters (C). Source: aggregate results only,
# /expanse/projects/sebat1/jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-28/results/per_outcome_v2/summary.csv (copied as
# po_summary.csv; v3 adds seizures: per_outcome_v3_seizures/summary.csv). Values = out-of-sample incremental gain of each factor block (mean of 20 repeats of family-grouped nested CV),
# R² (continuous outcomes) or AUROC (binary), x100. Learner = the better of ridge / XGBoost per outcome (column `better`).
import sys, os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
S = pd.read_csv(sys.argv[1]); S = S[S.better]
plt.rcParams.update({"font.family": "Arial", "font.size": 8.5})
cmap = LinearSegmentedColormap.from_list("g", ["#f4f7fb", "#2166AC"])
COLS = [("inc_milestones", "Mile-\nstones"), ("inc_sleep_eff", "Sleep\neff."), ("inc_pgs", "PGS"), ("inc_bmi", "BMI"), ("inc_seizures", "Seiz-\nures")]
A_ROWS = [("T2G_SRS", "Autistic traits (SRS)"), ("T2G_CNB", "Cognition (CNB)"), ("T2G_ID", "Intellectual disability"), ("T2G_SZ", "Seizures (outcome)")]
B_ROWS = [("T1_SRS", "Autistic traits (SRS)"), ("T1_SCQ", "Social comm. (SCQ)"), ("T1_FSIQ", "IQ"),
          ("T1_ID", "Intellectual disability"), ("T1_VABC", "Adaptive (Vineland)"), ("T1_SZ", "Seizures (outcome)")]
VMAX = 15
def heat(ax, rows, title, sleep=True):
    M = np.full((len(rows), 5), np.nan); OUTC = np.zeros((len(rows), 5), bool)
    for i, (k, _) in enumerate(rows):
        r = S[S.analysis == k].iloc[0]
        for j, (c, _) in enumerate(COLS):
            v = r[c]
            if k.endswith('_SZ') and c == 'inc_seizures': OUTC[i, j] = True
            elif not (c == "inc_sleep_eff" and not sleep) and pd.notna(v): M[i, j] = 100 * v
    for i in range(len(rows)):
        for j in range(5):
            v = M[i, j]
            if OUTC[i, j]:
                ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color='#5b6770')); ax.text(j, i, 'out-\ncome', ha='center', va='center', fontsize=6.5, color='white')
            elif np.isnan(v):
                ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color="#e9ecef")); ax.text(j, i, "n/a", ha="center", va="center", fontsize=7.5, color="#888")
            elif v <= 0.05:
                ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color="white", ec="#e9ecef")); ax.text(j, i, "–", ha="center", va="center", fontsize=9, color="#999")
            else:
                ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color=cmap(min(v, VMAX) / VMAX), ec="white"))
                ax.text(j, i, f"+{v:.1f}", ha="center", va="center", fontsize=8.5, color="white" if v > 7 else "#1b2a3a", fontweight="bold")
    labs = []
    for k, lab in rows:
        r = S[S.analysis == k].iloc[0]; labs.append(f"{lab}  n={int(r.n)}")
    ax.set_xlim(-.5, 4.5); ax.set_ylim(len(rows) - .5, -.5)
    ax.set_xticks(range(5), [c[1] for c in COLS]); ax.xaxis.tick_top(); ax.tick_params(length=0)
    ax.set_yticks(range(len(rows)), labs)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_title(title, loc="left", fontsize=9, fontweight="bold", pad=24)

fig = plt.figure(figsize=(6.9, 2.7))
axA = fig.add_axes([0.23, 0.30, 0.24, 0.46]); axB = fig.add_axes([0.70, 0.08, 0.24, 0.68]); axC = fig.add_axes([1.02, 0.16, 0.09, 0.50])
heat(axA, A_ROWS, "A  With sleep (G2MH carriers, home EEG)")
heat(axB, B_ROWS, "B  Without sleep (3 carrier cohorts)", sleep=False)
r = S[S.analysis == "T1_SRS"].iloc[0]
axC.bar([0, 1], [100 * r.bmi_alone_gain, 100 * r.inc_bmi], color=["#9aa3ab", "#2166AC"], width=0.7)
for x, v in enumerate([100 * r.bmi_alone_gain, 100 * r.inc_bmi]): axC.text(x, v + 0.05, f"+{v:.1f}", ha="center", fontsize=8)
axC.set_xticks([0, 1], ["alone", "with\ninter-\nactions"], fontsize=7.5); axC.set_ylim(0, 2.2); axC.set_yticks([0, 1, 2])
axC.spines[["top", "right"]].set_visible(False); axC.set_ylabel("SRS gain (R²×100)", fontsize=7.5)
axC.set_title("C  BMI → SRS", loc="left", fontsize=9, fontweight="bold", pad=6)
fig.text(0.01, 0.02, "Cells: out-of-sample gain from adding each factor (R² or AUROC ×100); – no gain; n/a not measured.", fontsize=7.5, color="#444")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "COMET_ASD_Figure_integrated_models.png")
fig.savefig(OUT, dpi=400, facecolor="white", bbox_inches="tight", pad_inches=0.05); print(OUT)
