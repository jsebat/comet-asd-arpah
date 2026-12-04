# COMET-ASD Aim 4 figure with preliminary results (Jon 2026-11-28).
# a: one causal graph per scheme (symbolic).  b: the joined structural equation model with REAL estimates; arrow width = size of
#    the standardized effect; solid = retained (selected in >= 70% of 1,000 family bootstraps with >= 90% sign agreement), dashed
#    grey = not retained.  c: carriers needed for 80% power, CNV carriers vs idiopathic autism, each from its own data.
# Sources (aggregate only, copied from Expanse jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-28/results/):
#   sem_v2/figure_edges.csv (cascade_v2_allg2mh; Tier 1 = 1,716 carriers, sleep cohort = 123)
#     2026-11-30: sleep-cohort CNB rows replaced by the all-carrier rerun (Expanse integrated_sleep_model_2026-11-30_cnb_allcarriers;
#     CNB n 81 -> 103).  The earlier file is kept as sem_v2/figure_edges_wgs_limited_cnb_2026-11-28.csv.
#   sem_v2/power_by_group.csv (Wald power, effect fitted in each group's own data; n80_full = fully measured participants)
#   causal_v1/within_family_cnv.csv and within_family_hc_svip.csv: CNV -> BMI 16p11.2 del +0.94 Z; CNV -> HC 16p11.2 del +0.79 Z
#   (children, SVIP families) -- within-family estimates, typed in below.
#   causal_large_cohorts_2026-11-28/results/ukbb/mr_vs_observational.tsv: BMI -> sleep apnoea, UKBB MR log-OR 1.04 per SD.
# Brain growth = head-circumference Z (trajectory marker); neuroimaging is added in the study.
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
E = pd.read_csv(os.path.join(HERE, "sem_v2", "figure_edges.csv")); E = E[E.locus == "all"]
G = pd.read_csv(os.path.join(HERE, "sem_v2", "power_by_group.csv"))
def edge(cohort, f, t, outcome):
    r = E[(E.cohort == cohort) & (E["from"] == f) & (E.to == t) & (E.outcome == outcome)]
    assert len(r) == 1, (cohort, f, t, outcome); return r.iloc[0]

plt.rcParams.update({"font.family": "Arial", "font.size": 8})
# metabolism & growth = purple; apnea = sleep blue (Jon 2026-11-30: measured in Simons Searchlight carriers, so no longer grey)
COL = dict(met="#7C3AED", slp="#2166AC", szr="#C2410C", out="#111827", gen="#374151", ns="#b6bcc4", unm="#6B7280")
fig = plt.figure(figsize=(6.6, 4.6))
ax = fig.add_axes([0, 0.44, 1, 0.56]); ax.set_xlim(0, 10); ax.set_ylim(0, 5.95); ax.axis("off")

NW = [1.0]
def node(x, y, label, col, shared=False, w=None, h=0.62, fc=None, ls="-"):
    w = w or NW[0]
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc or ("#eef2ff" if shared else "white"), ec=col, lw=2.2 if shared else 1.2, ls=ls))
    ax.text(x, y, label, ha="center", va="center", fontsize=7.8, color=col, fontweight="bold" if shared else "normal", linespacing=0.95)
def arr(a, b, col, w=None):
    w = w if w is not None else NW[0] / 2
    ax.add_patch(FancyArrowPatch((a[0] + w, a[1]), (b[0] - w, b[1]), arrowstyle="-|>", mutation_scale=8, color=col, lw=1.2, shrinkA=1, shrinkB=1))
def data_arrow(a, b, col, est, keep, lab=None, lx=0, ly=0, rad=0.0, both=False):
    """width ~ |standardized effect|; solid + colour if retained, thin dashed grey if not"""
    lw = 0.9 + 4.5 * min(abs(est), 0.6) if keep else 1.0
    c = col if keep else COL["ns"]
    st = "<|-|>" if both and keep else "-|>"
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=st if keep else "-", mutation_scale=8 + 4 * min(abs(est), 0.6), color=c, lw=lw,
                                 ls="-" if keep else (0, (3, 2)), connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))
    if not keep:   # small solid head on the dashed line, drawn along the line (fixed 2026-11-30: it was skewed on vertical arrows)
        v = np.array(b, float) - np.array(a, float); v = v / np.hypot(*v)
        ax.add_patch(FancyArrowPatch(tuple(np.array(b) - 0.14 * v), b, arrowstyle="-|>", mutation_scale=7, color=c, lw=1.0, shrinkA=0, shrinkB=0))
    if lab: ax.text((a[0] + b[0]) / 2 + lx, (a[1] + b[1]) / 2 + ly, lab, fontsize=7.5, color=c if keep else "#8a9099",
                    ha="center", va="center", fontweight="bold" if keep else "normal")

# ---------------- (a) three scheme graphs
ax.text(0.05, 5.9, "a  One causal graph per scheme", fontsize=9, fontweight="bold", va="top")
rows = [("Metabolism & growth", COL["met"], 3.9, [("BMI", True), ("Brain\ngrowth", False), ("Cognition", False)]),
        ("Sleep", COL["slp"], 2.35, [("BMI", True), ("Apnea", False), ("Sleep", True), ("Cognition", False)]),
        ("Seizures", COL["szr"], 0.8, [("Sleep", True), ("Seizures", False), ("Cognition", False)])]
for title, col, y, chain in rows:
    ax.add_patch(FancyBboxPatch((0.05, y - 0.62), 5.3, 1.32, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#fafafa", ec="#e5e7eb", lw=0.8))
    ax.text(0.15, y + 0.6, title, fontsize=7.8, color=col, fontweight="bold", va="top")
    xs = [0.75 + 1.35 * i for i in range(len(chain))]
    # colour = node identity (same in both panels); arrows take the colour of the node they leave
    NODE_COL = {"BMI": COL["met"], "Brain\ngrowth": COL["met"], "Apnea": COL["slp"], "Sleep": COL["slp"],
                "Seizures": COL["szr"], "Cognition": COL["out"]}
    for i, (lab, sh) in enumerate(chain):
        node(xs[i], y - 0.1, lab, NODE_COL[lab], shared=sh)
        if i: arr((xs[i - 1], y - 0.1), (xs[i], y - 0.1), NODE_COL[chain[i - 1][0]])
ax.add_patch(FancyArrowPatch((5.42, 2.35), (5.95, 2.35), arrowstyle="simple,head_width=0.5,head_length=0.4,tail_width=0.22",
                             mutation_scale=14, color="#9ca3af", lw=0))
ax.text(5.68, 2.75, "join on\nshared\nnodes", ha="center", va="bottom", fontsize=7.5, color="#555", linespacing=0.95)

# ---------------- (b) joined SEM with our estimates
ax.text(6.25, 5.9, "b  Joined model, our data", fontsize=9, fontweight="bold", va="top")
NW[0] = 0.88
P = {"BMI": (6.8, 3.95), "Growth": (7.95, 3.95), "Apnea": (6.8, 2.5), "Sleep": (7.95, 2.5), "Szr": (7.95, 1.05)}
node(*P["BMI"], "BMI", COL["met"], shared=True); node(*P["Growth"], "Brain\ngrowth", COL["met"])
node(*P["Apnea"], "Apnea", COL["slp"]); node(*P["Sleep"], "Sleep", COL["slp"], shared=True)
node(*P["Szr"], "Seizures", COL["szr"])
node(7.375, 5.05, "Genotype\n(CNV)", COL["gen"], w=1.0)
ax.add_patch(FancyBboxPatch((9.05, 0.6), 0.92, 3.95, boxstyle="round,pad=0.02,rounding_size=0.12", fc="white", ec=COL["out"], lw=1.2))
ax.text(9.51, 4.45, "Cognition", ha="center", va="top", fontsize=8, color=COL["out"], fontweight="bold")

# genotype -> BMI, brain growth: within-family (Mendelian segregation) estimates for 16p11.2 deletion
data_arrow((6.95, 4.75), (6.85, 4.28), COL["gen"], 0.94, True, "+0.94", lx=-0.3, ly=0.05)
data_arrow((7.8, 4.75), (7.9, 4.28), COL["gen"], 0.79, True, "+0.79", lx=0.32, ly=0.05)
# BMI -> brain growth (Tier 1, SRS sample)
e = edge("t1", "BMI", "HC", "SRS"); data_arrow((7.25, 3.95), (7.5, 3.95), COL["met"], e.estimate, e.retained, f"{e.estimate:.2f}", ly=0.45, lx=0.02)
# BMI -> apnea and apnea -> sleep: Simons Searchlight carriers, parent report (analysis/A13_searchlight_grey_links.py;
#   figures/searchlight_grey_links/searchlight_grey_links.csv), adjusted for age, sex and diagnosis.  Not part of the bootstrap.
#   BMI -> apnea is an odds ratio per SD of BMI (arrow width from the log odds).  Apnea -> sleep is the difference in the
#   sleep-problem score without its breathing items, in SD; sign reversed so that negative = worse sleep, as for the Sleep node.
SLK = pd.read_csv(os.path.join(HERE, "searchlight_grey_links", "searchlight_grey_links.csv")).set_index("link")
o = SLK.loc["BMI -> apnea"]; data_arrow((6.8, 3.63), (6.8, 2.82), COL["met"], float(np.log(o.estimate)), True, f"OR {o.estimate:.2f}", lx=0.45, ly=0.16)
o = SLK.loc["Apnea -> sleep (no breathing items)"]; data_arrow((7.25, 2.5), (7.5, 2.5), COL["slp"], float(o.estimate), True, f"{-o.estimate:.2f}", ly=0.45, lx=0.02)
# sleep -> seizures (sleep cohort)
# sleep -> seizures: Simons Searchlight (Jon 2026-11-30), odds ratio of seizures per SD of BETTER sleep (1 / OR per SD of the sleep-problem score).
#   The model estimate in the 123-carrier sleep cohort (figure_edges.csv t2: -0.11, not retained) was drawn dashed grey before.
o = SLK.loc["Sleep -> seizures"]; data_arrow((7.95, 2.18), (7.95, 1.37), COL["slp"], float(np.log(o.estimate)), True, f"OR {1 / o.estimate:.2f}", lx=0.42)
# BMI <-> seizures: link dropped (Jon 2026-11-30). Not retained in the model, and null in 1,952 Searchlight carriers
#   (analysis/A13_searchlight_grey_links.py: odds ratio 1.02 per SD of BMI, 95% CI 0.92-1.12); stated in the legend.
# schemes -> cognition: the outcome with the strongest retained effect is named
for (coh, f, oc, y, col, name) in (("t1", "HC", "SCQ", 3.95, COL["met"], "SCQ"), ("t2", "Sleep", "CNB", 2.5, COL["slp"], "CNB"),
                                    ("t1", "Szr", "VABC", 1.05, COL["szr"], "Vineland")):
    e = edge(coh, f, oc, oc); data_arrow((8.4, y), (9.03, y), col, e.estimate, e.retained)
    ax.text(8.71, y + 0.13, f"{e.estimate:+.2f}", ha="center", va="bottom", fontsize=7.5, color=col, fontweight="bold")
    ax.text(9.12, y, name, ha="left", va="center", fontsize=7.5, color=col)   # outcome named inside the Cognition box
    continue
    ax.text(8.6, y, f"{e.estimate:+.2f}\n{name}", ha="center", va="bottom", fontsize=7, color=col, linespacing=0.9)

# ---------------- (c) lower left: single-scheme effects, CNV carriers vs idiopathic autism (each from its own data)
cx = fig.add_axes([0.185, 0.065, 0.265, 0.27])
ROWS = [("Sleep->SRS", "G2MH sleep carriers", "SSP autistic", "Sleep → SRS"),
        ("BMI->SRS", "CNV carriers", "SSC probands", "BMI → SRS"),
        ("Szr->SRS", "CNV carriers", "SSC probands", "Seizures → SRS"),
        ("Szr->VABC", "CNV carriers", "SSC probands", "Seizures → Vineland"),
        ("Szr->FSIQ", "CNV carriers", "SSC probands", "Seizures → IQ"),
        ("BMI->FSIQ", "CNV carriers", "SSC probands", "BMI → IQ")]
def n80(p, g):
    r = G[(G.path == p) & (G.group == g)]; assert len(r) == 1, (p, g); return float(r.n80_full.iloc[0])
for i, (p, gc, ga, lab) in enumerate(ROWS):
    a, b = n80(p, gc), n80(p, ga)
    cx.plot([a, b], [i, i], color="#d1d5db", lw=1.5, zorder=1)
    cx.scatter([a], [i], s=30, color="#111827", zorder=3); cx.scatter([b], [i], s=30, facecolor="white", edgecolor="#111827", lw=1.2, zorder=3)
cx.set_yticks(range(len(ROWS)), [r[3] for r in ROWS]); cx.set_ylim(len(ROWS) - 0.5, -1.55)
cx.set_xscale("log"); cx.set_xlim(30, 8000); cx.set_xticks([30, 100, 300, 1000, 3000], ["30", "100", "300", "1k", "3k"]); cx.minorticks_off()
cx.set_xlabel("Subjects needed", labelpad=1)
cx.spines[["top", "right"]].set_visible(False); cx.tick_params(axis="y", length=0)
cx.scatter([], [], s=30, color="#111827", label="CNV carriers"); cx.scatter([], [], s=30, facecolor="white", edgecolor="#111827", label="idiopathic autism")
cx.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.56, 1.04), ncol=2, handletextpad=0.1, columnspacing=0.8, borderpad=0)
fig.text(0.01, 0.425, "c  Subjects needed for 80% power", fontsize=9, fontweight="bold", va="top")

# ---------------- (d) lower right: power to join the schemes (Jon 2026-11-29)
# The schemes are joined by the links between them (the vertical arrows of panel b). For each link: the range of carriers with
# both ends measured that are needed for 80% power at two-sided P < 0.05. Single-link approximations, not a simulation of the model:
#   continuous -> continuous: Fisher z on the standardized effect r:  n = ((z_a + z_b) / atanh(r))^2 + 3
#   continuous -> binary (logistic, log-odds b per SD, prevalence p):  n = (z_a + z_b)^2 / (p (1 - p) b^2)
#   binary (prevalence p) -> continuous (difference d in SD):          n = (z_a + z_b)^2 / (p (1 - p) d^2)
# Ranges:
#   BMI -> apnea: log-OR per SD of BMI 1.04 (UK Biobank MR) to 0.69 (FinnGen replication); apnea prevalence 33-61%
#     (obese-population rate, Jon: mean BMI of 16p11.2 del is +1.0 SD; Roche et al. 2020, PMID 31911659).
#   Apnea -> sleep efficiency: not measured in carriers; assumed 0.5 to 0.3 SD; same prevalence range.
#   BMI -> sleep efficiency: -0.13 SD per SD (113 sleep-cohort carriers, notes/cascade_direction_literature_2026-11-28.md) to
#     -0.175 (figure_edges.csv, t2 FSIQ sample, 59 carriers).
#   BMI -> seizures: figure_edges.csv t1, probability scale / SD of seizures (prevalence 0.24): VABC sample (-0.040) to FSIQ sample (-0.013).
ZZ = (1.959964 + 0.841621) ** 2
P_SZR = 0.24; sd_szr = np.sqrt(P_SZR * (1 - P_SZR))
def n_r(r): return ZZ / np.arctanh(abs(r)) ** 2 + 3
def n_bin(p, eff): return ZZ / (p * (1 - p) * eff ** 2)
bs = [edge("t1", "BMI", "Szr", oc).estimate / sd_szr for oc in ("VABC", "FSIQ")]
#   Sleep -> seizures (added 2026-11-30): from the model estimate in the sleep cohort (figure_edges.csv t2, CNB sample; -0.066 after the 2026-11-30 correction that takes CNB scores for all carriers, not only sequenced ones (was -0.105); on the
#     probability scale / SD of seizures, EEG sleep efficiency; not retained) to the Simons Searchlight log odds per SD of the parent
#     sleep-problem score (searchlight_grey_links.csv, OR 1.31) at the seizure prevalence of the model carriers (0.24).
SS_MODEL = edge("t2", "Sleep", "Szr", "CNB").estimate / sd_szr
SS_SL = float(np.log(SLK.loc["Sleep -> seizures"].estimate))
LINKS = [("BMI → apnea", n_bin(0.5, 1.04), n_bin(0.33, 0.69)),
         ("Apnea → sleep", n_bin(0.5, 0.5), n_bin(0.33, 0.3)),
         ("BMI → sleep", n_r(0.175), n_r(0.13)),
         ("Sleep → seizures", n_r(SS_MODEL), n_bin(P_SZR, SS_SL))]
dx = fig.add_axes([0.655, 0.065, 0.3, 0.27])
for i, (lab, lo, hi) in enumerate(LINKS):
    dx.plot([lo, hi], [i, i], color="#111827", lw=5, solid_capstyle="butt", zorder=2)
    dx.text(hi * 1.2 if hi < 2500 else lo / 1.2, i, f"{lo:,.0f}–{hi:,.0f}", fontsize=7.5, va="center", ha="left" if hi < 2500 else "right", color="#111827",
            bbox=dict(fc="white", ec="none", pad=0.6), zorder=4)
    print(f"{lab:16s} {lo:8.0f} to {hi:8.0f}")
dx.set_yticks(range(len(LINKS)), [r[0] for r in LINKS]); dx.set_ylim(len(LINKS) - 0.5, -1.2)
dx.set_xscale("log"); dx.set_xlim(20, 12000); dx.set_xticks([30, 100, 300, 1000, 3000], ["30", "100", "300", "1k", "3k"]); dx.minorticks_off()
for x, t in ((123, "sleep\nnow"), (323, "  core\n   sample"), (1413, "G2MH")):
    dx.axvline(x, color="#9ca3af", lw=0.8, ls=":", zorder=1); dx.text(x, -0.62, t, fontsize=7, ha="center", va="bottom", color="#555", linespacing=0.9)
dx.set_xlabel("Carriers with complete data needed", labelpad=1)
dx.spines[["top", "right"]].set_visible(False); dx.tick_params(axis="y", length=0)
fig.text(0.50, 0.425, "d  CNV carriers needed", fontsize=9, fontweight="bold", va="top")

OUT = os.path.join(HERE, "COMET_ASD_Figure_aim4_results.png")
fig.savefig(OUT, dpi=400, facecolor="white", bbox_inches="tight", pad_inches=0.04); print(OUT)
