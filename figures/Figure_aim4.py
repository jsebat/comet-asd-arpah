# COMET-ASD Aim 4 concept figure (Jon 2026-11-28). Symbolic, not fitted.
# (a) One causal graph per scheme, built and validated separately, keeping only paths with causal support
#     (e.g. BMI -> growth -> autistic traits; BMI -> apnea -> sleep). (b) The scheme graphs are joined on the nodes they share
#     (BMI, sleep), so the combined structural equation model adds no links that lack causal support. Seizures = "Szr".
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.family": "Arial", "font.size": 8})
COL = dict(met="#6B7280", slp="#2166AC", szr="#C2410C", out="#111827")
fig = plt.figure(figsize=(6.6, 2.6))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 10); ax.set_ylim(0, 5.95); ax.axis("off")

NW = [1.0]
def node(x, y, label, col, shared=False, w=None, h=0.62):
    w = w or NW[0]
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="#eef2ff" if shared else "white", ec=col, lw=2.2 if shared else 1.2))
    ax.text(x, y, label, ha="center", va="center", fontsize=7.8, color=col, fontweight="bold" if shared else "normal", linespacing=0.95)
def arr(a, b, col, w=None):
    w = w if w is not None else NW[0] / 2
    ax.add_patch(FancyArrowPatch((a[0] + w, a[1]), (b[0] - w, b[1]), arrowstyle="-|>", mutation_scale=8, color=col, lw=1.2,
                                 shrinkA=1, shrinkB=1))
def arr2(a, b, col):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=8, color=col, lw=1.2, shrinkA=0, shrinkB=0))

# ---------------- (a) three scheme graphs
ax.text(0.05, 5.9, "a  One causal graph per scheme", fontsize=9, fontweight="bold", va="top")
rows = [("Metabolism & growth", COL["met"], 3.9, [("BMI", True), ("Brain\ngrowth", False), ("Cognition", False)]),
        ("Sleep", COL["slp"], 2.35, [("BMI", True), ("Apnea", False), ("Sleep", True), ("Cognition", False)]),
        ("Seizures", COL["szr"], 0.8, [("Sleep", True), ("Seizures", False), ("Cognition", False)])]
for title, col, y, chain in rows:
    ax.add_patch(FancyBboxPatch((0.05, y - 0.62), 5.3, 1.32, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#fafafa", ec="#e5e7eb", lw=0.8))
    ax.text(0.15, y + 0.6, title, fontsize=7.8, color=col, fontweight="bold", va="top")
    xs = [0.75 + 1.35 * i for i in range(len(chain))]
    for i, (lab, sh) in enumerate(chain):
        node(xs[i], y - 0.1, lab, COL["out"] if lab in ("Autistic\ntraits", "Cognition") else col, shared=sh)
        if i: arr((xs[i - 1], y - 0.1), (xs[i], y - 0.1), col)

# ---------------- join arrow
ax.add_patch(FancyArrowPatch((5.42, 2.35), (5.95, 2.35), arrowstyle="simple,head_width=0.5,head_length=0.4,tail_width=0.22",
                             mutation_scale=14, color="#9ca3af", lw=0))
ax.text(5.68, 2.75, "join on\nshared\nnodes", ha="center", va="bottom", fontsize=7.5, color="#555", linespacing=0.95)

# ---------------- (b) integrated SEM
ax.text(6.25, 5.9, "b  Integrated across schemes", fontsize=9, fontweight="bold", va="top")
NW[0] = 0.88
# one outcome node, "Cognition" (Jon 2026-11-28: one umbrella term; covers IQ, CNB, Vineland and autistic traits)
P = {"BMI": (6.8, 3.95), "Growth": (7.95, 3.95), "Apnea": (6.8, 2.5), "Sleep": (7.95, 2.5), "Szr": (7.95, 1.05)}
node(*P["BMI"], "BMI", COL["met"], shared=True); node(*P["Growth"], "Brain\ngrowth", COL["met"])
node(*P["Apnea"], "Apnea", COL["slp"]); node(*P["Sleep"], "Sleep", COL["slp"], shared=True)
node(*P["Szr"], "Seizures", COL["szr"])
ax.add_patch(FancyBboxPatch((8.75, 0.75), 1.2, 3.5, boxstyle="round,pad=0.02,rounding_size=0.12", fc="white", ec=COL["out"], lw=1.2))
ax.text(9.35, 2.5, "Cognition", ha="center", va="center", fontsize=8, color=COL["out"], fontweight="bold")
arr(P["BMI"], P["Growth"], COL["met"])
arr2((6.8, 3.63), (6.8, 2.82), COL["slp"]); arr(P["Apnea"], P["Sleep"], COL["slp"])
arr2((7.95, 2.18), (7.95, 1.37), COL["szr"])
for y, c in ((3.95, COL["met"]), (2.5, COL["slp"]), (1.05, COL["szr"])):
    arr2((8.4, y), (8.73, y), c)
# genotype node: some paths run through genotype (BMI -> brain growth -> cognition differs by CNV; Sacks CNV x BMI result)
node(7.375, 5.05, "Genotype\n(CNV)", "#374151", w=1.0)
arr2((6.95, 4.78), (6.85, 4.29), "#374151"); arr2((7.8, 4.78), (7.9, 4.29), "#374151")
# a cross-scheme link not in any single-scheme graph, tested after joining (tests of directed separation):
# seizures <-> BMI: direction not established (maternal BMI and UKBB MR suggest BMI -> seizures, FinnGen MR null;
# antiseizure drugs and childhood absence epilepsy suggest seizures -> BMI), so heads at both ends.
ax.add_patch(FancyArrowPatch((7.5, 0.95), (6.34, 3.78), arrowstyle="-", color="#9ca3af", lw=1.2,
                             ls=(0, (3, 2)), connectionstyle="arc3,rad=-0.62", shrinkA=0, shrinkB=0))
for a, b in (((7.32, 0.93), (7.5, 0.95)), ((6.22, 3.55), (6.34, 3.78))):   # solid heads at both ends
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=8, color="#9ca3af", lw=1.0, shrinkA=0, shrinkB=0))
ax.text(6.45, 1.05, "tested\nlink", ha="center", va="center", fontsize=7.5, color="#6b7280", linespacing=0.95)
ax.text(8.05, 0.02, "shared nodes (bold) join the schemes;\ngenotype modifies BMI paths; dashed grey = tested link", ha="center", va="bottom",
        fontsize=7.5, color="#555", linespacing=1.0)

OUT = os.path.join(HERE, "COMET_ASD_Figure_aim4_concept.png")
fig.savefig(OUT, dpi=400, facecolor="white", bbox_inches="tight", pad_inches=0.04); print(OUT)
