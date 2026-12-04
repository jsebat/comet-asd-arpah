# COMET-ASD grant Figure 6, compact version (Jon 2026-11-28: "very small with large fonts"). Redrawn from numbers stated in the
# Results text of the G2MH prediction manuscript (Bourque, ..., Sebat, Vorstman*, Jacquemont*; in preparation). No new statistics.
#   A  22q11.2 deletion carriers (G2MH): % with cognitive impairment by age at walking (overall 58%; walked <12 mo 1/12 = 8%;
#      PPV 64%, 78%, 81% for walking at >=18, >=24, >=36 months)
#   B  Mean PPV (thresholds flagging ~25% of affected carriers) vs baseline prevalence, models with all predictor domains:
#      cognitive impairment 46 -> 80, ADHD 45 -> 71, psychosis spectrum 26 -> 41
#   C  AUROC of developmental models for cognitive impairment, internal vs external testing (linear/ridge):
#      tested in G2MH: trained in G2MH (other variants) 0.62, Searchlight 0.60, SSC 0.63; tested in SSC: trained in SSC 0.72,
#      trained in carriers 0.65-0.67 (text gives the range; G2MH-trained 0.67 and Searchlight-trained 0.65 as read off manuscript Fig. 2C bars)
# The full-panel version assembled from the manuscript figures is Figure6_prediction_compose.py.
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "Arial", "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6})
INK, GREY, CAR, AUT = "#222222", "#9aa3ab", "#D55E00", "#009E73"
fig, ax = plt.subplots(1, 3, figsize=(6.5, 1.9), gridspec_kw={"width_ratios": [1.0, 1.1, 1.0], "wspace": 0.75})

# A
a = ax[0]
labs = ["<12", "all", "≥18", "≥24", "≥36"]; vals = [8, 58, 64, 78, 81]
cols = [GREY, GREY, CAR, CAR, CAR]
a.bar(range(5), vals, color=cols, width=0.7)
for i, v in enumerate(vals): a.text(i, v + 2, f"{v}", ha="center", va="bottom", fontsize=8, color=INK)
a.set_xticks(range(5), labs); a.set_ylim(0, 100); a.set_yticks([0, 50, 100])
a.set_xlabel("age at walking (months)"); a.set_ylabel("cognitive\nimpairment (%)")
a.set_title("A  Late walking, 22q11.2 del", loc="left", fontsize=9, fontweight="bold", pad=6)

# B
b = ax[1]
outs = ["Cognitive\nimpairment", "ADHD", "Psychosis\nspectrum"]; base = [46, 45, 26]; mod = [80, 71, 41]
for i, (o, x0, x1) in enumerate(zip(outs, base, mod)):
    y = 2 - i
    b.plot([x0, x1], [y, y], color=GREY, lw=1.2, zorder=1)
    b.scatter([x0], [y], s=28, color="white", edgecolor=INK, lw=0.8, zorder=2)
    b.scatter([x1], [y], s=34, color=CAR, zorder=3)
    b.text(x1 + 3, y, f"{x1}%", va="center", fontsize=8)
    b.text(x0 - 3, y, f"{x0}%", va="center", ha="right", fontsize=8, color="#555555")
b.set_yticks([2, 1, 0], outs); b.set_xlim(0, 100); b.set_xticks([25, 50, 75, 100]); b.set_ylim(-0.6, 2.6)
b.set_xlabel("positive predictive value (%)")
b.set_title("B  Combined predictors", loc="left", fontsize=9, fontweight="bold", pad=6)
b.text(97, -0.55, "○ base rate   ● model", ha="right", va="bottom", fontsize=7.5, color="#555555")

# C
c = ax[2]
grp = [("Tested in\ncarriers\n(G2MH)", CAR, 0.62, [0.60, 0.63]), ("Tested in\nautism\n(SSC)", AUT, 0.72, [0.67, 0.65])]
for i, (lab, col, inn, ext) in enumerate(grp):
    y = 1 - i
    c.plot([min(ext + [inn]), max(ext + [inn])], [y, y], color=GREY, lw=1.0, zorder=1)
    c.scatter(ext, [y] * len(ext), s=34, facecolor="white", edgecolor=col, lw=1.2, zorder=2)
    c.scatter([inn], [y], s=40, color=col, zorder=3)
c.set_yticks([1, 0], [g[0] for g in grp], fontsize=8); c.set_ylim(-0.6, 1.6)
c.set_xlim(0.5, 0.8); c.set_xticks([0.5, 0.6, 0.7, 0.8]); c.set_xlabel("AUROC, cognitive impairment")
c.text(0.8, -0.55, "● same   ○ other cohort", ha="right", va="bottom", fontsize=7.5, color="#555555")
c.set_title("C  Models transfer", loc="left", fontsize=9, fontweight="bold", pad=6)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "COMET_ASD_Figure6_prediction_compact.png")
fig.savefig(OUT, dpi=400, bbox_inches="tight", facecolor="white")
print(OUT)
