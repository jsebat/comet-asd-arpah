# COMET-ASD Aim 4 figure with preliminary results (Jon 2026-11-28).
# a: one causal graph per scheme (symbolic).  b: the joined structural equation model with REAL estimates; arrow width = size of
#    the standardized effect; solid = retained (selected in >= 70% of 1,000 family bootstraps with >= 90% sign agreement), dashed
#    grey = not retained.  c: carriers needed for 80% power, CNV carriers vs idiopathic autism, each from its own data.
# Sources (aggregate only, copied from Expanse jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-28/results/):
#   sem_v2/figure_edges.csv (cascade_v2_allg2mh; Tier 1 = 1,716 carriers, sleep cohort = 123)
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
# metabolism & growth = purple (grey is reserved for apnea, which is not measured in our carriers)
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
    if not keep:   # small solid head(s) on the dashed line
        ax.add_patch(FancyArrowPatch((b[0] - 0.12 * np.sign(b[0] - a[0] or 1e-9) if rad == 0 else b[0] - 0.12, b[1] - (0.12 if rad == 0 and a[0] == b[0] else 0.0)),
                                     b, arrowstyle="-|>", mutation_scale=7, color=c, lw=1.0, shrinkA=0, shrinkB=0))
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
    NODE_COL = {"BMI": COL["met"], "Brain\ngrowth": COL["met"], "Apnea": COL["unm"], "Sleep": COL["slp"],
                "Seizures": COL["szr"], "Cognition": COL["out"]}
    for i, (lab, sh) in enumerate(chain):
        node(xs[i], y - 0.1, lab, NODE_COL[lab], shared=sh, fc="#e5e7eb" if lab == "Apnea" else None)
        if i: arr((xs[i - 1], y - 0.1), (xs[i], y - 0.1), NODE_COL[chain[i - 1][0]])
ax.add_patch(FancyArrowPatch((5.42, 2.35), (5.95, 2.35), arrowstyle="simple,head_width=0.5,head_length=0.4,tail_width=0.22",
                             mutation_scale=14, color="#9ca3af", lw=0))
ax.text(5.68, 2.75, "join on\nshared\nnodes", ha="center", va="bottom", fontsize=7.5, color="#555", linespacing=0.95)

# ---------------- (b) joined SEM with our estimates
ax.text(6.25, 5.9, "b  Joined model, our data", fontsize=9, fontweight="bold", va="top")
NW[0] = 0.88
P = {"BMI": (6.8, 3.95), "Growth": (7.95, 3.95), "Apnea": (6.8, 2.5), "Sleep": (7.95, 2.5), "Szr": (7.95, 1.05)}
node(*P["BMI"], "BMI", COL["met"], shared=True); node(*P["Growth"], "Brain\ngrowth", COL["met"])
node(*P["Apnea"], "Apnea", COL["unm"], fc="#e5e7eb"); node(*P["Sleep"], "Sleep", COL["slp"], shared=True)
node(*P["Szr"], "Seizures", COL["szr"])
node(7.375, 5.05, "Genotype\n(CNV)", COL["gen"], w=1.0)
ax.add_patch(FancyBboxPatch((9.05, 0.6), 0.92, 3.95, boxstyle="round,pad=0.02,rounding_size=0.12", fc="white", ec=COL["out"], lw=1.2))
ax.text(9.51, 4.45, "Cognition", ha="center", va="top", fontsize=8, color=COL["out"], fontweight="bold")

# genotype -> BMI, brain growth: within-family (Mendelian segregation) estimates for 16p11.2 deletion
data_arrow((6.95, 4.75), (6.85, 4.28), COL["gen"], 0.94, True, "+0.94", lx=-0.3, ly=0.05)
data_arrow((7.8, 4.75), (7.9, 4.28), COL["gen"], 0.79, True, "+0.79", lx=0.32, ly=0.05)
# BMI -> brain growth (Tier 1, SRS sample)
e = edge("t1", "BMI", "HC", "SRS"); data_arrow((7.25, 3.95), (7.5, 3.95), COL["met"], e.estimate, e.retained, f"{e.estimate:.2f}", ly=0.45, lx=0.02)
# BMI -> apnea: UK Biobank MR (not measured in our carriers); apnea -> sleep not measured
data_arrow((6.8, 3.63), (6.8, 2.82), COL["met"], 0.5, True, "UKBB\nMR", lx=-0.36)
data_arrow((7.25, 2.5), (7.5, 2.5), COL["slp"], 0.0, False)
# sleep -> seizures (sleep cohort)
e = edge("t2", "Sleep", "Szr", "CNB"); data_arrow((7.95, 2.18), (7.95, 1.37), COL["szr"], e.estimate, e.retained, f"{e.estimate:.2f}", lx=0.3)
# BMI <-> seizures (Tier 1)
e = edge("t1", "BMI", "Szr", "SRS")
ax.add_patch(FancyArrowPatch((7.5, 0.95), (6.34, 3.78), arrowstyle="-", color=COL["ns"], lw=1.0, ls=(0, (3, 2)),
                             connectionstyle="arc3,rad=-0.62", shrinkA=0, shrinkB=0))
for a, b in (((7.32, 0.93), (7.5, 0.95)), ((6.22, 3.55), (6.34, 3.78))):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=7, color=COL["ns"], lw=1.0, shrinkA=0, shrinkB=0))
ax.text(6.3, 1.1, f"{e.estimate:.2f}", ha="center", fontsize=7.5, color="#8a9099")
# schemes -> cognition: the outcome with the strongest retained effect is named
for (coh, f, oc, y, col, name) in (("t1", "HC", "SCQ", 3.95, COL["met"], "SCQ"), ("t2", "Sleep", "CNB", 2.5, COL["slp"], "CNB"),
                                    ("t1", "Szr", "VABC", 1.05, COL["szr"], "Vineland")):
    e = edge(coh, f, oc, oc); data_arrow((8.4, y), (9.03, y), col, e.estimate, e.retained)
    ax.text(8.71, y + 0.13, f"{e.estimate:+.2f}", ha="center", va="bottom", fontsize=7.5, color=col, fontweight="bold")
    ax.text(9.12, y, name, ha="left", va="center", fontsize=7.5, color=col)   # outcome named inside the Cognition box
    continue
    ax.text(8.6, y, f"{e.estimate:+.2f}\n{name}", ha="center", va="bottom", fontsize=7, color=col, linespacing=0.9)

# ---------------- (c) carriers with complete data needed per link of the joined model (Jon 2026-11-29)
# One number per link: carriers with both ends of the link measured, for 80% power at two-sided P < 0.05.
# Single-link approximations (not a simulation of the whole model):
#   continuous -> continuous: Fisher z on the standardized effect r:  n = ((z_a + z_b) / atanh(r))^2 + 3
#   continuous -> binary (logistic, log-odds b per SD, prevalence p):  n = (z_a + z_b)^2 / (p (1 - p) b^2)
#   binary (prevalence p) -> continuous (difference d in SD):          n = (z_a + z_b)^2 / (p (1 - p) d^2)
# Effects: figure_edges.csv (same edges as panel b) unless typed in below with their source.
#   Apnea prevalence in 16p11.2 deletion carriers = obese-population rate (Jon: mean BMI of 16p11.2 del is +1.0 SD):
#     33%, the lower bound of 33-61% in youth with obesity (Roche et al. 2020, PMID 31911659).
#   BMI -> apnea: UK Biobank MR log-OR 1.04 per SD of BMI (causal_large_cohorts_2026-11-28/results/ukbb/mr_vs_observational.tsv).
#   Apnea -> sleep efficiency: NOT measured in carriers; assumed 0.5 SD (point) to 0.3 SD (end of bar).
#   Sleep -> seizures: log-odds -0.39 per SD (113 sleep-cohort carriers, notes/cascade_direction_literature_2026-11-28.md) = point;
#     the panel b edge (-0.105 on the probability scale, 81 carriers) = other end of the bar.
#   BMI -> sleep efficiency: -0.13 SD per SD (sleep cohort, same notes file).
#   Seizure prevalence in carriers: 0.24 (power_by_group.csv, exposure_mean of Szr).
ZZ = (1.959964 + 0.841621) ** 2
P_SZR, P_APNEA = 0.24, 0.33
def n_r(r): return ZZ / np.arctanh(abs(r)) ** 2 + 3
def n_bin(p, eff): return ZZ / (p * (1 - p) * eff ** 2)
sd_szr = np.sqrt(P_SZR * (1 - P_SZR))
e_hc, e_cnb = edge("t1", "BMI", "HC", "SRS"), edge("t2", "Sleep", "CNB", "CNB")
e_vab, e_ss, e_bs = edge("t1", "Szr", "VABC", "VABC"), edge("t2", "Sleep", "Szr", "CNB"), edge("t1", "BMI", "Szr", "SRS")
# (label, n at the point estimate, other end of the range or None, kind)   kind: det = retained in our carriers,
#  not = estimated in our carriers but not yet detected, ext = effect from outside our carriers (UK Biobank MR or assumed)
LINKS = [("BMI → brain growth", n_r(e_hc.estimate), None, "det"),
         ("Sleep → cognition", n_r(e_cnb.estimate), None, "det"),
         ("Seizures → Vineland", n_bin(P_SZR, e_vab.estimate), None, "det"),
         ("BMI → apnea", n_bin(P_APNEA, 1.04), None, "ext"),
         ("Apnea → sleep", n_bin(P_APNEA, 0.5), n_bin(P_APNEA, 0.3), "ext"),
         ("Sleep → seizures", n_bin(P_SZR, 0.39), n_r(e_ss.estimate / sd_szr), "not"),
         ("BMI → sleep", n_r(0.13), None, "not"),
         ("BMI → seizures", n_r(e_bs.estimate / sd_szr), None, "not")]
cx = fig.add_axes([0.24, 0.065, 0.5, 0.285])
STY = dict(det=dict(color="#111827"), no=None)
for i, (lab, n, n2, kind) in enumerate(LINKS):
    if n2 is not None: cx.plot([n, n2], [i, i], color="#9ca3af", lw=2.2, zorder=1, solid_capstyle="butt")
    if kind == "det": cx.scatter([n], [i], s=34, color="#111827", zorder=3)
    elif kind == "not": cx.scatter([n], [i], s=34, facecolor="white", edgecolor="#111827", lw=1.2, zorder=3)
    else: cx.scatter([n], [i], s=30, marker="s", color="#6B7280", zorder=3)
    cx.text(n * 1.18 if n2 is None or n2 < n else max(n, n2) * 1.18, i, f"{n:,.0f}" if n2 is None else f"{min(n, n2):,.0f}–{max(n, n2):,.0f}",
            fontsize=7, va="center", ha="left", color="#374151")
    print(f"{lab:22s} {n:8.0f}" + (f"  to {n2:8.0f}" if n2 is not None else "") + f"  [{kind}]")
cx.set_yticks(range(len(LINKS)), [r[0] for r in LINKS]); cx.set_ylim(len(LINKS) - 0.5, -0.6)
cx.set_xscale("log"); cx.set_xlim(20, 12000); cx.set_xticks([30, 100, 300, 1000, 3000], ["30", "100", "300", "1k", "3k"]); cx.minorticks_off()
for x, t in ((123, "sleep\nnow"), (323, "with\nPart 2"), (1413, "G2MH")):
    cx.axvline(x, color="#9ca3af", lw=0.8, ls=":"); cx.text(x, -0.75, t, fontsize=7, ha="center", va="bottom", color="#555", linespacing=0.9)
cx.set_xlabel("Carriers with complete data needed for 80% power", labelpad=1)
cx.spines[["top", "right"]].set_visible(False); cx.tick_params(axis="y", length=0)
cx.scatter([], [], s=34, color="#111827", label="detected in\nour carriers")
cx.scatter([], [], s=34, facecolor="white", edgecolor="#111827", label="not yet\ndetected")
cx.scatter([], [], s=30, marker="s", color="#6B7280", label="UK Biobank or\nassumed effect")
cx.legend(frameon=False, fontsize=7.5, loc="center left", bbox_to_anchor=(1.04, 0.5), handletextpad=0.3, labelspacing=0.7)
fig.text(0.01, 0.425, "c  Carriers with complete data needed per link", fontsize=9, fontweight="bold", va="top")

OUT = os.path.join(HERE, "COMET_ASD_Figure_aim4_results.png")
fig.savefig(OUT, dpi=400, facecolor="white", bbox_inches="tight", pad_inches=0.04); print(OUT)
