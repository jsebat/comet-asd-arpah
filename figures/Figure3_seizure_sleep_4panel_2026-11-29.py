# COMET-ASD Figure 3 (Jon 2026-11-29): one compact figure showing how schemes 1 (seizures) and 2 (sleep) predict cognitive
# performance, with one developmental-milestone panel.  No new statistics.
#   A  Dup15q (isodicentric): verbal and non-verbal standard scores by epilepsy.  Plot area taken from the UCLA figure
#      (dup15q_ucla/image3.png, from Dup15q_ARPA.docx, S. Jeste; DiStefano et al. 2020); axes and labels redrawn here.
#   B  Dup15q sleep EEG: spindles per minute, automated detection, against neurotypical children.  Plot area from
#      dup15q_ucla/image2.png (Saravanapandian et al. 2021); axes and labels redrawn here.
#   C  G2MH carriers: Penn CNB accuracy per 10 points of sleep efficiency (Dreem EEG headband, n = 58); numbers as in analysis/F3_compact.R (dC).
#   D  Simons Sleep Project (Dreem EEG headband): Vineland points per SD of sleep efficiency; numbers as in analysis/F3_compact.R (dD).
#   E  22q11.2 deletion carriers (G2MH): cognitive impairment by age at walking; numbers as in Figure6_prediction_compact.py (Bourque et al., in prep.).
# Output 7.8 x 2.3 in; inserted at 468 pt wide, so the 9.6 pt text prints at 8 pt.
import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
FS = 9.6
plt.rcParams.update({"font.family": "Arial", "font.size": FS, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7, "xtick.major.size": 2.5,
                     "ytick.major.size": 2.5, "axes.labelpad": 2, "xtick.major.pad": 2, "ytick.major.pad": 2})
INK, MUTE, GRID = "#1b2a3a", "#6b7785", "#e6eaee"
SEI, SEI_L, GENE, GENE_D, GENE_L, PHE, PHE_D, MIL, MIL_L = "#8c1c13", "#f8e9e7", "#3b82d6", "#24599c", "#e6f0fb", "#ef8a2b", "#b8610f", "#D55E00", "#f1f3f5"

fig = plt.figure(figsize=(7.8, 2.2))
Y0, H = 0.215, 0.50                      # panel bottom and height (figure fraction)
X = {"A": (0.062, 0.185), "B": (0.318, 0.140), "C": (0.578, 0.150), "D": (0.848, 0.145)}
ax = {k: fig.add_axes([x, Y0, w, H]) for k, (x, w) in X.items()}

def title(k, txt, dx=0.0):
    x = X[k][0] - dx
    fig.text(x, Y0 + H + 0.045, k, fontsize=FS + 0.6, fontweight="bold", color=INK, va="bottom")
    fig.text(x + 0.017, Y0 + H + 0.045, txt, fontsize=FS, fontweight="bold", color=INK, va="bottom")

def strip(x0, x1, txt, fc, ec):
    fig.patches.append(Rectangle((x0, 0.905), x1 - x0, 0.085, transform=fig.transFigure, facecolor=fc, edgecolor=ec, lw=0.7))
    fig.text((x0 + x1) / 2, 0.947, txt, ha="center", va="center", fontsize=FS, fontweight="bold", color=ec)

strip(0.004, 0.262, "Scheme 1: seizures", SEI_L, SEI)
strip(0.272, 0.996, "Scheme 2: sleep", GENE_L, GENE_D)

def one_colour(im):
    # Jon 2026-11-29: the epilepsy / no-epilepsy split of the Dup15q spindle points is not needed; cyan points are drawn orange.
    a = np.asarray(im).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    t = np.clip((np.minimum(g, b) - r) / 170.0, 0, 1)[..., None]          # 1 = pure cyan, 0 = not cyan
    white = np.minimum(g, b)[..., None] / 255.0                           # keeps dark outlines / error bars dark
    orange = np.array([247.0, 148.0, 29.0]) * white
    return Image.fromarray(np.clip(a * (1 - t) + orange * t, 0, 255).astype("uint8"))

def raster(a, path, box, xlim, ylim, ymax, fix=None):
    im = Image.open(os.path.join(HERE, "dup15q_ucla", path)).convert("RGB").crop(box)
    if fix: im = fix(im)
    im = im.resize((im.width * 6, im.height * 6), Image.LANCZOS)
    a.imshow(np.asarray(im), extent=(xlim[0], xlim[1], ylim[0], ylim[1]), aspect="auto", interpolation="lanczos", zorder=0)
    a.set_xlim(*xlim); a.set_ylim(ylim[0], ymax)

# A  y: 0 at pixel row 258, 100 at row 103 (1.55 px per point); x in pixels
a = ax["A"]
top, bot = 140, 257                                    # rows shown: values (258 - row) / 1.55
raster(a, "image3.png", (82, top, 366, bot), (82, 366), ((258 - bot) / 1.55, (258 - top) / 1.55), 96)
a.set_yticks([0, 25, 50, 75]); a.set_ylabel("Standard score")
a.set_xticks([156, 288], ["Verbal", "Non-verbal"])
a.text(90, 96, "No epilepsy", color="#000080", fontsize=FS - 0.6, fontweight="bold", va="top")
a.text(250, 96, "Epilepsy", color="#7f1a1a", fontsize=FS - 0.6, fontweight="bold", va="top")
title("A", "Dup15q: epilepsy", 0.055)

# B  y: 0 at row 345, 6 at row 99 (41 px per unit)
b = ax["B"]
top, bot = 135, 344
raster(b, "image2.png", (839, top, 1016, bot), (839, 1016), ((345 - bot) / 41, (345 - top) / 41), 6.2, one_colour)
b.set_yticks([0, 2, 4]); b.set_ylabel("Spindles per min")
b.set_xticks([887, 962], ["Dup15q", "Typical"], fontsize=FS - 0.8)
b.plot([887, 962], [5.5, 5.5], color=INK, lw=0.7); b.text(924.5, 5.45, "***", ha="center", va="bottom", fontsize=FS, color=INK)
title("B", "Dup15q: sleep EEG", 0.045)

# C
c = ax["C"]
labs = ["16p del", "16p dup", "22q del", "22q dup", "All carriers"]
est = [0.2591, None, 0.0493, 0.3504, 0.3239]; lo = [-0.0428, None, -0.4400, 0.1369, 0.1606]; hi = [0.5610, None, 0.5387, 0.5638, 0.4871]
c.axvline(0, color=MUTE, lw=0.6)
for i, (e, l, h) in enumerate(zip(est, lo, hi)):
    y = 4 - i
    if e is None: c.text(0.02, y, "n = 3", va="center", fontsize=FS - 1.2, color=MUTE); continue
    c.plot([l, h], [y, y], color=GENE, lw=1.6, solid_capstyle="butt")
    c.scatter([e], [y], s=70 if i == 4 else 26, marker="D" if i == 4 else "o", color=GENE, edgecolor=GENE_D, lw=0.7, zorder=3)
c.set_yticks([4, 3, 2, 1, 0], labs); c.get_yticklabels()[4].set_fontweight("bold")
c.set_ylim(-0.6, 4.6); c.set_xlim(-0.5, 1.15); c.set_xticks([-0.4, 0, 0.4]); c.set_xlabel("Cognitive accuracy (Z)")
c.spines["left"].set_visible(False); c.tick_params(axis="y", length=0)
c.text(0.56, 0, "P = 0.0002", fontsize=FS - 1.0, fontweight="bold", color=INK, va="center")
title("C", "Sleep and cognition", 0.088)

# D
d = ax["D"]
dom = ["Composite", "Communic.", "Daily living", "Social"]
allc = [(2.513, 0.999), (2.420, 0.891), (2.376, 1.169), (3.058, 1.171)]
aut = [(2.117, 1.367), (3.290, 1.268), (2.640, 1.564), (2.156, 1.598)]
d.axvline(0, color=MUTE, lw=0.6)
for i in range(4):
    y = 3 - i
    for (e, s), col, dy, mk, sz in ((allc[i], PHE_D, 0.0, "D", 44),):   # all children only (Jon 2026-11-29); autistic and sibling estimates are similar, stated in the legend
        d.plot([e - 1.96 * s, e + 1.96 * s], [y + dy, y + dy], color=col, lw=1.5, solid_capstyle="butt")
        d.scatter([e], [y + dy], s=sz, marker=mk, color=col, zorder=3)
d.set_yticks([3, 2, 1, 0], dom); d.set_ylim(-0.6, 3.9); d.set_xlim(-1.2, 10.6); d.set_xticks([0, 3, 6]); d.set_xlabel("Vineland points")
d.spines["left"].set_visible(False); d.tick_params(axis="y", length=0)
d.text(5.3, 3.0, "P = 0.01", color=INK, fontsize=FS - 1.0, fontweight="bold", va="center")
title("D", "Sleep and adaptive function", 0.105)

for k in "AB": ax[k].set_xlabel(" ")
fig.text(X["C"][0] + 0.045, 0.012, "CNV carriers (G2MH)", ha="center", fontsize=FS - 1.6, color=MUTE)
fig.text(X["D"][0] + 0.04, 0.012, "Simons Sleep Project", ha="center", fontsize=FS - 1.6, color=MUTE)
OUT = os.path.join(HERE, "COMET_ASD_Figure3_seizure_sleep_milestones.png")
fig.savefig(OUT, dpi=600, facecolor="white")
print(OUT)
