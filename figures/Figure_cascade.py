# COMET-ASD grant figure (Jon 2026-11-28): how the cascade ("model of models") works, plus how many carriers it needs.
# A: the cascade drawn as its equations (one model per scheme; each scheme is an outcome of the schemes before it and an input to
#    the ones after it). Edge labels = carriers needed for 80% power for that path to SRS (primary order, full observed effect).
# B: power vs number of carriers for the same paths, with the sample sizes we have (sleep cohort, carriers analysed now, G2MH enrolled).
# Source (aggregate only): Expanse jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-28/results/cascade_v1/power_all.csv,
# filtered to carriers / primary order / SRS -> cascade_power_selected.csv. G2MH enrolled carriers = 1,403
# (a1sriniv/g2mh/report_pipeline/clinical/full_sample_manifest.csv). Seizures abbreviated "Szr" (never "Sz": reads as schizophrenia).
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
P = pd.read_csv(os.path.join(HERE, "cascade_power_selected.csv"))
plt.rcParams.update({"font.family": "Arial", "font.size": 8})

def n80(g):
    g = g.sort_values("n"); x, y = np.log10(g.n.values), g.power.values
    if y.max() < 0.8: return np.nan
    i = int(np.argmax(y >= 0.8))
    return float(g.n.values[0]) if i == 0 else float(10 ** np.interp(0.8, [y[i - 1], y[i]], [x[i - 1], x[i]]))
N = {(c, p): n80(g) for (c, s, p), g in P[P.shrink == 1].groupby(["cohort", "shrink", "path"])}
def fmt(v):
    if np.isnan(v): return ">20k"
    r = int(round(v, -2)); return f"{r/1000:.1f}k".replace(".0k", "k") if r >= 1000 else str(r)

C = dict(sleep="#2166AC", szr="#C2410C", bmi="#6B7280", walk="#15803D")
fig = plt.figure(figsize=(6.6, 2.75))

# ---------------- A: the cascade as equations
ax = fig.add_axes([0.0, 0.0, 0.6, 1.0]); ax.set_xlim(0, 10); ax.set_ylim(0, 6.6); ax.axis("off")
ax.text(0.05, 6.55, "A  Structural equation model across schemes", fontsize=9, fontweight="bold", va="top")
def box(x, y, w, h, title, eq, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc="white", ec=col, lw=1.4))
    ax.text(x + w / 2, y + h - 0.18, title, ha="center", va="top", fontsize=8.5, fontweight="bold", color=col)
    ax.text(x + w / 2, y + 0.14, eq, ha="center", va="bottom", fontsize=8, color="#333", linespacing=1.0)
# arrow width = strength of published causal evidence (notes/cascade_arrow_evidence_2026-11-28.md):
# causal (MR or genotype) 3.2; moderate 1.9; association only 1.0, dashed
W = {"causal": (3.2, "-", 12), "moderate": (1.9, "-", 10), "assoc": (1.0, (0, (3, 2)), 8)}
def arrow(a, b, col, lab=None, rad=0.0, lx=0, ly=0, ev="moderate"):
    lw, ls, ms = W[ev]
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=col, lw=lw, ls=ls, connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=0, shrinkB=0))
    if lab: ax.text((a[0] + b[0]) / 2 + lx, (a[1] + b[1]) / 2 + ly, lab, fontsize=8, color=col, ha="center", va="center", fontweight="bold")
# early factors
ax.add_patch(FancyBboxPatch((0.05, 0.6), 1.75, 5.05, boxstyle="round,pad=0.02,rounding_size=0.15", fc="#f3f4f6", ec="#9ca3af", lw=1))
ax.text(0.92, 5.45, "Early\nfactors", ha="center", va="top", fontsize=8.5, fontweight="bold")
ax.text(0.92, 4.3, "milestones\n(walk,\nwords)\n\nPGS\n\nsex, CNV", ha="center", va="top", fontsize=8, color="#333")
# scheme nodes: each is the outcome of the schemes above it and an input to those below
# order follows the literature: BMI -> sleep (obesity -> sleep apnea) -> seizures (sleep loss lowers seizure threshold)
box(2.5, 4.3, 2.9, 1.35, "Metabolic (BMI)", "BMI ← early", C["bmi"])
box(2.5, 2.45, 2.9, 1.35, "Sleep", "Sleep ← early\n+ BMI", C["sleep"])
box(2.5, 0.6, 2.9, 1.35, "Seizures (Szr)", "Szr ← early\n+ BMI + Sleep", C["szr"])
# outcome
box(7.0, 1.6, 2.95, 2.9, "Outcome", "", "#111827")
ax.text(8.47, 4.0, "SRS, SCQ, IQ,\nVineland, CNB", ha="center", va="top", fontsize=8, color="#333")
ax.text(8.47, 1.75, "← early + Szr\n+ BMI + Sleep\n+ BMI×sex\n+ BMI×PGS", ha="center", va="bottom", fontsize=8, color="#333")
# early -> nodes (grey)
for y in (4.97, 3.12, 1.27): arrow((1.82, y), (2.48, y), "#9ca3af", ev="causal")   # CNV -> each scheme (genotype)
# between schemes
arrow((3.95, 4.28), (3.95, 3.82), C["bmi"], ev="causal")       # BMI -> sleep (MR)
arrow((3.95, 2.43), (3.95, 1.97), C["sleep"], ev="causal")     # sleep -> seizures (MR)
arrow((5.42, 4.5), (5.42, 1.75), C["bmi"], rad=-0.45, ev="moderate")   # BMI -> seizures (maternal BMI, modest MR)
# schemes -> outcome: associations in the literature (to be tested causally here)
arrow((5.42, 5.2), (6.98, 4.2), C["bmi"], ev="assoc")
arrow((5.42, 3.12), (6.98, 3.12), C["sleep"], ev="assoc")
arrow((5.42, 1.1), (6.98, 1.95), C["szr"], ev="assoc")
# key
for i, (ev, t) in enumerate((("causal", "causal"), ("moderate", "moderate"), ("assoc", "association only"))):
    y = 1.05 - i * 0.32
    ax.add_patch(FancyArrowPatch((7.0, y), (7.6, y), arrowstyle="-", color="#444", lw=W[ev][0], ls=W[ev][1]))
    ax.text(7.75, y, t, fontsize=7.5, color="#444", va="center")
ax.text(7.0, 1.38, "Published evidence", fontsize=7.5, color="#444", va="center", fontweight="bold")

# ---------------- B: power vs carriers
bx = fig.add_axes([0.69, 0.36, 0.3, 0.5])
CUR = [("t2", "hb_SE->SRS", "Sleep→SRS", C["sleep"], "-"), ("t2", "bmi->hb_SE->SRS", "BMI→Sleep→SRS", C["sleep"], "--"),
       ("t1", "sz_any->SRS", "Szr→SRS", C["szr"], "-"), ("t1", "bmi->SRS", "BMI→SRS", C["bmi"], "-"),
       ("t1", "walk_mos->sz_any->SRS", "Walk→Szr→SRS", C["walk"], "--")]
for c, p, lab, col, ls in CUR:
    g = P[(P.cohort == c) & (P.path == p) & (P.shrink == 1)].sort_values("n")
    bx.plot(g.n, g.power, color=col, ls=ls, lw=1.6, label=lab)
bx.set_xscale("log"); bx.set_xlim(100, 20000); bx.set_ylim(0, 1.02)
bx.set_xticks([100, 1000, 10000], ["100", "1k", "10k"]); bx.minorticks_off()
bx.axhline(0.8, color="#999", lw=0.8, ls=":")
for x, t, ha in ((123, "sleep\n123", "center"), (798, "now\n798", "right"), (1403, "G2MH\n1,403", "left")):
    bx.axvline(x, color="#111", lw=0.8, alpha=0.6)
    bx.text(x, 1.04, t, fontsize=7.5, va="bottom", ha=ha, linespacing=0.95)
bx.set_xlabel("Carriers (n)", labelpad=1); bx.set_ylabel("Power")
bx.spines[["top", "right"]].set_visible(False)
bx.set_title("B  Carriers needed", loc="left", fontsize=9, fontweight="bold", pad=26, x=-0.28)
bx.legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.4, -0.3), ncol=2, handlelength=1.6,
          columnspacing=0.8, labelspacing=0.2)
OUT = os.path.join(HERE, "COMET_ASD_Figure_cascade.png")
fig.savefig(OUT, dpi=400, facecolor="white", bbox_inches="tight", pad_inches=0.04); print(OUT)
print({k: fmt(v) for k, v in N.items()})
