# COMET-ASD Figure 3 (Jon 2026-11-29): one compact figure showing how schemes 1 (seizures) and 2 (sleep) predict cognitive
# performance, with one developmental-milestone panel.  No new statistics.
#   A  Dup15q (isodicentric): verbal and non-verbal standard scores by epilepsy.  Plot area taken from the UCLA figure
#      (dup15q_ucla/image3.png, from Dup15q_ARPA.docx, S. Jeste; DiStefano et al. 2020); axes and labels redrawn here.
#   B  Dup15q sleep EEG: spindles per minute, automated detection, against neurotypical children.  Plot area from
#      dup15q_ucla/image2.png (Saravanapandian et al. 2021); axes and labels redrawn here.
#   C  G2MH carriers: Penn CNB accuracy per 10 points of sleep efficiency (Dreem EEG headband, n = 76; corrected 2026-11-30, see panel code).
#   D  Simons Sleep Project (Dreem EEG headband): Vineland points per SD of sleep efficiency; numbers as in analysis/F3_compact.R (dD).
#   E  22q11.2 deletion carriers (G2MH): cognitive impairment by age at walking; numbers as in Figure6_prediction_compact.py (Bourque et al., in prep.).
# Output 7.8 x 2.3 in; inserted at 468 pt wide, so the 9.6 pt text prints at 8 pt.
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
from scipy.stats import norm as NORM
from matplotlib.transforms import offset_copy
STAR_DROP = 2.3   # points
HERE = os.path.dirname(os.path.abspath(__file__))
FS = 9.0
plt.rcParams.update({"font.family": "Arial", "font.size": FS, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7, "xtick.major.size": 2.5,
                     "ytick.major.size": 2.5, "axes.labelpad": 2, "xtick.major.pad": 2, "ytick.major.pad": 2})
INK, MUTE, GRID = "#1b2a3a", "#6b7785", "#e6eaee"
SEI, SEI_L, GENE, GENE_D, GENE_L, PHE, PHE_D, MIL, MIL_L = "#8c1c13", "#f8e9e7", "#3b82d6", "#24599c", "#e6f0fb", "#ef8a2b", "#b8610f", "#D55E00", "#f1f3f5"

fig = plt.figure(figsize=(7.8, 2.6))
Y0, H = 0.185, 0.56                      # panel bottom and height (figure fraction)
X = {"A": (0.052, 0.140), "G": (0.305, 0.110), "B": (0.490, 0.105), "C": (0.690, 0.095), "D": (0.878, 0.105)}
ax = {k: fig.add_axes([x, Y0, w, H]) for k, (x, w) in X.items()}

LET = {"A": "A", "G": "B", "B": "C", "C": "D", "D": "E"}   # printed panel letters (G = Searchlight genes, added 2026-11-29)
def title(k, txt, dx=0.0):
    x = X[k][0] - dx
    fig.text(x, Y0 + H + 0.045, LET[k], fontsize=FS + 0.6, fontweight="bold", color=INK, va="bottom")
    fig.text(x + 0.017, Y0 + H + 0.045, txt, fontsize=FS, fontweight="bold", color=INK, va="bottom")

def strip(x0, x1, txt, fc, ec):
    fig.patches.append(Rectangle((x0, 0.915), x1 - x0, 0.075, transform=fig.transFigure, facecolor=fc, edgecolor=ec, lw=0.7))
    fig.text((x0 + x1) / 2, 0.952, txt, ha="center", va="center", fontsize=FS, fontweight="bold", color=ec)

strip(0.004, 0.425, "Scheme 1: seizures", SEI_L, SEI)
strip(0.435, 0.996, "Scheme 2: sleep", GENE_L, GENE_D)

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
def stars(p): return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""   # key printed at the bottom left of the figure
def pill(axx, x, y, p, col):
    # Jon 2026-11-30: to save room, white asterisks sit on the data point itself (the point is drawn as a coloured pill that holds them)
    # The pill is centred on the error bar; the asterisk glyph sits high in its text box, so the white asterisks are drawn
    # separately and shifted down (STAR_DROP points) until they are level with the bar.
    if stars(p):
        axx.text(x, y, stars(p), color=col, fontsize=FS - 0.5, fontweight="bold", ha="center", va="center", zorder=5,
                 bbox=dict(boxstyle="round,pad=0.10,rounding_size=0.45", fc=col, ec="none"))
        axx.text(x, y, stars(p), color="white", fontsize=FS - 0.5, fontweight="bold", ha="center", va="center", zorder=6,
                 transform=offset_copy(axx.transData, fig=fig, y=-STAR_DROP, units="points"))
# 2026-11-30: the scores are developmental quotients (verbal DQ, non-verbal DQ), not IQ (DiStefano et al. 2020, Methods and Table 5).
# P values, epilepsy vs no epilepsy within idic(15), ANCOVA adjusted for age (same Table 5): verbal DQ P = 0.001, non-verbal DQ P = 0.032.
a.set_yticks([0, 25, 50, 75]); a.set_ylabel("Developmental quotient", fontsize=FS - 0.6)
for x0, x1, p in ((120, 188, 0.001), (258, 322, 0.032)):
    a.plot([x0, x1], [77, 77], color=INK, lw=0.7); a.text((x0 + x1) / 2, 76.3, stars(p), ha="center", va="bottom", fontsize=FS, color=INK)
a.set_xticks([156, 288], ["Verbal", "Non-verb."])
a.text(84, 96, "No epilepsy", color="#000080", fontsize=FS - 1.5, fontweight="bold", va="top")
a.text(262, 96, "Epilepsy", color="#7f1a1a", fontsize=FS - 1.5, fontweight="bold", va="top")
title("A", "Dup15q", 0.048)

# B  y: 0 at row 345, 6 at row 99 (41 px per unit)
b = ax["B"]
top, bot = 135, 344
raster(b, "image2.png", (839, top, 1016, bot), (839, 1016), ((345 - bot) / 41, (345 - top) / 41), 6.2, one_colour)
b.set_yticks([0, 2, 4]); b.set_ylabel("Spindles per min")
b.set_xticks([887, 962], ["Dup15q", "Typical"], fontsize=FS - 1.6)
b.plot([887, 962], [5.5, 5.5], color=INK, lw=0.7); b.text(924.5, 5.45, "***", ha="center", va="bottom", fontsize=FS, color=INK)
title("B", "Dup15q: spindles", 0.045)

# C
c = ax["C"]
labs = ["16p del", "16p dup", "22q del", "22q dup", "All"]
# 2026-11-30 correction: CNB accuracy composite for ALL carriers (clinical table), not only sequenced participants; n = 76 (was 58):
#   16p del 16, 16p dup 10, 22q del 23, 22q dup 27.  Expanse: jsebat/comet_asd_arpah/sleep_cnb_allcarriers_2026-11-30
#   (code/46_aim3_stratified_allcarriers.py -> results/aim3_SE_cnb_by_group_allcarriers.csv).  The old run is reproduced exactly there.
est = [0.2968, 0.0421, 0.0288, 0.3041, 0.2851]; lo = [0.0384, -0.8413, -0.4650, 0.1297, 0.1449]; hi = [0.5552, 0.9254, 0.5226, 0.4786, 0.4253]
PD = [0.0281, 0.9073, 0.9039, 0.0015, 0.00013]   # P values from the same table
c.axvline(0, color=MUTE, lw=0.6)
for i, (e, l, h) in enumerate(zip(est, lo, hi)):
    y = 4 - i
    if e is None: c.text(0.02, y, "n = 3", va="center", fontsize=FS - 1.2, color=MUTE); continue
    c.plot([l, h], [y, y], color=GENE, lw=1.6, solid_capstyle="butt")
    pz = PD[i]
    if not stars(pz): c.scatter([e], [y], s=26, marker="o", color=GENE, edgecolor=GENE_D, lw=0.7, zorder=3)   # significant rows: the pill is the point
    pill(c, e, y, pz, GENE_D)
c.set_yticks([4, 3, 2, 1, 0], labs); c.get_yticklabels()[4].set_fontweight("bold")
c.set_ylim(-0.6, 5.5); c.set_xlim(-0.95, 1.0); c.set_xticks([-0.6, 0, 0.6], ["−0.6", "0", "0.6"]); c.set_xlabel("CNB accuracy (Z)")
c.spines["left"].set_visible(False); c.tick_params(axis="y", length=0)
# "P = 0.0002" label removed 2026-11-30 (Jon): the asterisks carry it
title("C", "Sleep, cognition", 0.068)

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
        if not stars(2 * NORM.sf(abs(e) / s)): d.scatter([e], [y + dy], s=sz, marker=mk, color=col, zorder=3)
        pill(d, e, y, 2 * NORM.sf(abs(e) / s), col)   # P from estimate / SE
d.set_yticks([3, 2, 1, 0], dom); d.set_ylim(-0.6, 4.4); d.set_xlim(-1.2, 6.6); d.set_xticks([0, 3, 6]); d.set_xlabel("Vineland points")
d.spines["left"].set_visible(False); d.tick_params(axis="y", length=0)
# "P = 0.01" label removed 2026-11-30 (Jon): the asterisks carry it
title("D", "Sleep, adaptive skills", 0.095)

# Searchlight genes (printed as panel B): Vineland composite, carriers with seizures vs without, by genetic diagnosis.
# Numbers from seizure_by_gene/seizure_vineland_by_diagnosis.csv (analysis/A12_seizure_effect_by_gene.py); shown: diagnoses with >= 90 carriers, and all carriers.
g = ax["G"]
r = pd.read_csv(os.path.join(HERE, "seizure_by_gene", "seizure_vineland_by_diagnosis.csv"))
r = r[((r.n_szr + r.n_no) >= 90)].reset_index(drop=True)
short = lambda t: "All carriers" if t.startswith("All") else t.replace("duplication", "dup").replace("deletion", "del")
g.axvline(0, color=MUTE, lw=0.6)
for i, q in r.iterrows():
    y = len(r) - 1 - i; pooled = q.diagnosis.startswith("All"); col = INK if pooled else (SEI if q.hi < 0 else "#9aa3ab")
    g.plot([q.lo, q.hi], [y, y], color=col, lw=1.5, solid_capstyle="butt")
    if not stars(q.p): g.scatter([q["diff"]], [y], s=20, marker="o", color=col, zorder=3)
    pill(g, q["diff"], y, q.p, col)   # P from the per-diagnosis regression (A12)
g.set_yticks(range(len(r) - 1, -1, -1), [short(t) for t in r.diagnosis], fontsize=FS - 0.8); g.get_yticklabels()[-1].set_fontweight("bold")
g.set_ylim(-0.6, len(r) - 0.4); g.set_xlim(-30, 6); g.set_xticks([-20, -10, 0]); g.set_xlabel("Vineland points")
g.spines["left"].set_visible(False); g.tick_params(axis="y", length=0)
title("G", "Seizures, by gene", 0.090)

for k in "AB": ax[k].set_xlabel(" ")
fig.text(0.004, 0.012, "* P < 0.05   ** P < 0.01   *** P < 0.001", ha="left", fontsize=FS - 1.6, color=INK)   # key for all panels
fig.text(X["G"][0] + 0.03, 0.012, "Simons Searchlight", ha="center", fontsize=FS - 1.6, color=MUTE)
fig.text(X["C"][0] + 0.03, 0.012, "CNV carriers (G2MH)", ha="center", fontsize=FS - 1.6, color=MUTE)
fig.text(X["D"][0] + 0.02, 0.012, "Simons Sleep Project", ha="center", fontsize=FS - 1.6, color=MUTE)
OUT = os.path.join(HERE, "COMET_ASD_Figure3_seizure_sleep_milestones.png")
fig.savefig(OUT, dpi=600, facecolor="white")
print(OUT)
