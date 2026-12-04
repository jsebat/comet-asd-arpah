# COMET-ASD grant figure, panel A (Jon 2026-11-28): the structural equation model across schemes, drawn as the mechanisms
# probably work. BMI reaches autistic traits through brain growth (head circumference, HC). BMI reaches sleep by two routes that
# the model can tell apart: obstructive sleep apnea, or growth (HC). Sleep -> seizures; sleep and seizures act on outcomes.
# Early factors (CNV, PGS, sex, milestones) enter every equation. Arrow width = strength of published causal evidence
# (notes/cascade_arrow_evidence_2026-11-28.md): causal = MR, genotype or established physiology; moderate; association only
# (dashed). BMI -> HC is our own G2MH result (+1.05 Z in children with BMI > 90th centile), drawn as an association;
# HC -> sleep is a hypothesis (dashed). Seizures are "Szr" (never "Sz").
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.family": "Arial", "font.size": 8})
C = dict(bmi="#6B7280", sleep="#2166AC", osa="#0E7490", szr="#C2410C", hc="#7C3AED", out="#111827")
W = {"causal": (3.0, "-", 12), "moderate": (1.8, "-", 10), "assoc": (1.0, (0, (3, 2)), 8)}

fig = plt.figure(figsize=(6.6, 3.0))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 10); ax.set_ylim(-0.75, 6.25); ax.axis("off")
ax.text(0.02, 6.2, "A  Structural equation model across schemes", fontsize=9, fontweight="bold", va="top")

def box(x, y, w, h, title, eq, col, fc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=col, lw=1.4))
    ax.text(x + w / 2, y + h - 0.15, title, ha="center", va="top", fontsize=8.5, fontweight="bold", color=col)
    if eq: ax.text(x + w / 2, y + 0.12, eq, ha="center", va="bottom", fontsize=8, color="#333", linespacing=1.0)
def arrow(a, b, col, ev="moderate", rad=0.0):
    lw, ls, ms = W[ev]
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=col, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))

# early factors (enter every equation)
box(0.05, 0.6, 1.2, 5.0, "Early\nfactors", "", "#6b7280", fc="#f3f4f6")
ax.text(0.65, 4.25, "CNV\n\nPGS\n\nsex\n\nmile-\nstones", ha="center", va="top", fontsize=8, color="#333")
ax.text(0.65, 0.78, "→ every\nequation", ha="center", va="bottom", fontsize=7.5, color="#555")
# column 2: BMI, sleep apnea, seizures
box(1.9, 4.3, 2.0, 1.3, "Metabolic (BMI)", "BMI ← early", C["bmi"])
box(1.9, 2.45, 2.0, 1.3, "Sleep apnea", "OSA ← BMI", C["osa"])
box(1.9, 0.6, 2.0, 1.3, "Seizures (Szr)", "Szr ← BMI\n+ Sleep", C["szr"])
# column 3: brain growth, sleep
box(4.6, 4.3, 2.0, 1.3, "Brain growth", "HC ← BMI", C["hc"])
box(4.6, 2.45, 2.0, 1.3, "Sleep", "Sleep ← OSA\n+ HC", C["sleep"])
# column 4: outcomes, split by mechanism
box(7.65, 3.55, 2.3, 2.05, "Autistic traits", "SRS, SCQ\n← HC + Sleep\n+ Szr", C["out"])
box(7.65, 0.6, 2.3, 2.3, "Cognition,\nadaptive", "IQ, CNB, Vineland\n← Sleep + Szr", C["out"])

# BMI -> sleep: two routes
arrow((2.9, 4.28), (2.9, 3.77), C["bmi"], "causal")          # BMI -> OSA (MR)
arrow((3.92, 3.1), (4.58, 3.1), C["osa"], "causal")          # OSA -> sleep (fragmentation)
arrow((3.92, 4.95), (4.58, 4.95), C["bmi"], "assoc")         # BMI -> HC (our G2MH result)
arrow((5.6, 4.28), (5.6, 3.77), C["hc"], "assoc")            # HC -> sleep (hypothesis)
# sleep -> seizures; BMI -> seizures
arrow((4.85, 2.43), (3.92, 1.6), C["sleep"], "causal")       # sleep -> seizures (MR)
arrow((1.88, 4.6), (1.88, 1.6), C["bmi"], "moderate", rad=0.35)   # BMI -> seizures (maternal BMI, modest MR)
# to outcomes
arrow((6.62, 4.95), (7.63, 4.95), C["hc"], "assoc")          # HC -> autistic traits
arrow((6.62, 3.4), (7.63, 4.05), C["sleep"], "assoc")
arrow((6.62, 2.8), (7.63, 2.2), C["sleep"], "assoc")
arrow((3.92, 1.1), (7.63, 1.3), C["szr"], "assoc")
arrow((3.92, 0.8), (7.63, 3.7), C["szr"], "assoc", rad=0.32)

# key
ax.text(0.05, -0.38, "Published evidence:", fontsize=7.5, color="#444", va="center", fontweight="bold")
x0 = 1.75
for ev, t in (("causal", "causal (MR, genotype, physiology)"), ("moderate", "moderate"), ("assoc", "association / hypothesis")):
    ax.add_patch(FancyArrowPatch((x0, -0.38), (x0 + 0.5, -0.38), arrowstyle="-", color="#444", lw=W[ev][0], ls=W[ev][1]))
    ax.text(x0 + 0.6, -0.38, t, fontsize=7.5, color="#444", va="center"); x0 += 3.6 if ev == "causal" else 1.6

OUT = os.path.join(HERE, "COMET_ASD_Figure_sem_panelA.png")
fig.savefig(OUT, dpi=400, facecolor="white", bbox_inches="tight", pad_inches=0.04); print(OUT)
