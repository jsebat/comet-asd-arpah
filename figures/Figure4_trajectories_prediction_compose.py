# 2026-11-28 (Jon): one self-contained Figure 4 on trajectories and outcome prediction.
#   left  = gene x BMI figure (COMET_ASD_Figure2_gxbmi.png) without its SRS row: head circumference (a-d) + SCQ (old f -> e)
#   right = autistic-trait prediction half of the models figure (COMET_ASD_Figure3_models.png, old d-g -> f-i)
# The longitudinal-model half (old a-c of the models figure) is dropped from the grant figure.
# Panels are cropped at their current pixel size (no rescaling), as in COMET_ASD_Figure2_3_split.py.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, os, matplotlib
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf", "DejaVuSans-Bold.ttf")


def relabel(im, tl, new):
    """Same routine as COMET_ASD_Figure2_3_split.py: paint the old panel letter white, draw `new` on the title baseline."""
    a = np.asarray(im.convert("L")).astype(int) < 140
    x, y = tl
    band = a[y - 12:y + 50, x - 12:x + 120]
    colsdark = band.any(0)
    c0 = int(np.argmax(colsdark))
    c = c0
    while True:
        while c < band.shape[1] and colsdark[c]: c += 1
        if c >= band.shape[1] or not colsdark[c:c + 6].any(): break
        c += 1
    R0 = x - 12 + c - 1
    ts = R0 + 1 + int(np.argmax(a[y - 12:y + 50, R0 + 1:R0 + 200].any(0)))
    L = x - 12 + c0
    rows = np.where(a[y - 12:y + 50, L:R0 + 1].any(1))[0]; T = y - 12 + rows.min(); B = y - 12 + rows.max()
    col = tuple(int(v) for v in np.asarray(im)[T:B + 1, L:R0 + 1].reshape(-1, 3).min(0))
    reg = a[T - 10:T + 45, ts:ts + 400]
    cnt = reg.sum(1); rr = np.where(cnt > 0)[0]
    base = T - 10 + max(i for i in rr if cnt[i] >= 0.25 * cnt.max()) + 1
    cap = base - (T - 10 + rr.min())
    d = ImageDraw.Draw(im); d.rectangle([L - 4, min(T, base - cap) - 10, ts - 4, max(B, base) + 4], fill="white")
    size = 8
    while ImageFont.truetype(FONT, size).getbbox("H")[3] - ImageFont.truetype(FONT, size).getbbox("H")[1] < cap: size += 1
    f = ImageFont.truetype(FONT, size)
    gap = round(0.35 * cap)
    d.text((ts - gap, base), new, font=f, fill=col, anchor="rs")
    return dict(old=(L, T, R0, B), title_x=int(ts), base=int(base), cap=int(cap), size=size)


# ---- left block: gene x BMI figure without the SRS row (rows 1090-1878 of the 2330 x 2664 file)
gx = Image.open(os.path.join(HERE, "COMET_ASD_Figure2_gxbmi.png")).convert("RGB")
assert gx.size == (2330, 2664), gx.size
top, bot = gx.crop((0, 0, 2330, 1090)), gx.crop((0, 1878, 2330, 2664))
left = Image.new("RGB", (2330, top.height + bot.height), "white")
left.paste(top, (0, 0)); left.paste(bot, (0, top.height))
print("f->e", relabel(left, (155, 1911 - 788), "e"))

# ---- models figure (2590 x 1880): left half = longitudinal model (old a-c), right half = autistic-trait prediction (old d-g)
# 2026-11-29 (Jon): the longitudinal half goes back in, as the middle section. Three sections:
#   left trajectories (a-e) | middle longitudinal (old a-c -> f-h) | right prediction model (old d-g -> i-l)
mo = Image.open(os.path.join(HERE, "COMET_ASD_Figure3_models.png")).convert("RGB")
assert mo.size == (2590, 1880), mo.size
mid = mo.crop((0, 0, 1280, 1880))
rb = relabel(mid, (45, 300), "g"); print("b -> g", rb)
print("c -> h", relabel(mid, (52, 1075), "h"))
# panel a has a box, not a title, after its letter: repaint it by hand in the same font and colour
am = np.asarray(mid.convert("L")).astype(int) < 140
sub = am[130:215, 215:275]
ys, xs = np.where(sub)
L, T, R0, B = 215 + xs.min(), 130 + ys.min(), 215 + xs.max(), 130 + ys.max()
col = tuple(int(v) for v in np.asarray(mid)[T:B + 1, L:R0 + 1].reshape(-1, 3).min(0))
d = ImageDraw.Draw(mid); d.rectangle([L - 4, T - 30, R0 + 4, B + 4], fill="white")
d.text((R0, B), "f", font=ImageFont.truetype(FONT, rb["size"]), fill=col, anchor="rs")
print("a -> f", (L, T, R0, B))

# 2026-11-30 (Jon): middle section title "Longitudinal model" -> "Longitudinal EHR analysis". The title is baked into the
# column image (F2m_col3_v2.R), so it is painted over and redrawn here at the same centre, cap height and colour.
am = np.asarray(mid.convert("L")).astype(int) < 140
rule = int(np.argmax(am[:200].sum(1) > 600))                    # the long rule under the title
tr = np.where(am[:rule - 2].any(1))[0]; t0, t1 = int(tr.min()), int(tr.max())   # title text rows, above the rule
cols = np.where(am[t0:t1 + 1].any(0))[0]; xl, xr = int(cols.min()), int(cols.max())
capr = np.where(am[t0:t1 + 1, xl:xl + 30].any(1))[0]            # the leading "L" gives cap top and baseline
capT, base = t0 + int(capr.min()), t0 + int(capr.max()) + 1
tcol = tuple(int(v) for v in np.asarray(mid)[t0:t1 + 1, xl:xr + 1].reshape(-1, 3).min(0))
ARIALBD = "C:/Windows/Fonts/arialbd.ttf"
ts_ = 8
while ImageFont.truetype(ARIALBD, ts_).getbbox("L")[3] - ImageFont.truetype(ARIALBD, ts_).getbbox("L")[1] < base - capT: ts_ += 1
ts_ = round(ts_ * 0.9); base -= 4                             # longer title: slightly smaller, descenders clear of the rule
d = ImageDraw.Draw(mid); d.rectangle([xl - 6, t0 - 4, xr + 6, rule - 1], fill="white")
d.text(((xl + xr) // 2, base), "Longitudinal EHR analysis", font=ImageFont.truetype(ARIALBD, ts_), fill=tcol, anchor="ms")
print("title rows", t0, t1, "cols", xl, xr, "cap", base - capT, "size", ts_)

right = mo.crop((1320, 0, 2590, 1880))
for old, new, xy in [("d", "i", (49, 194)), ("e", "j", (88, 641)), ("f", "k", (651, 650)), ("g", "l", (50, 1098))]:
    print(old, "->", new, relabel(right, xy, new))
# trim the empty band under the last panel
a = np.asarray(right.convert("L")) < 250
last = int(np.where(a.any(1))[0].max())
right = right.crop((0, 0, right.width, min(right.height, last + 40)))

GAP = 60
H = max(left.height, mid.height, right.height)
out = Image.new("RGB", (left.width + GAP + mid.width + GAP + right.width, H), "white")
x = 0
for i, blk in enumerate((left, mid, right)):
    out.paste(blk, (x, (H - blk.height) // 2 if blk is right else 0))
    x += blk.width
    if i < 2:
        ImageDraw.Draw(out).line([(x + GAP // 2, 30), (x + GAP // 2, H - 30)], fill=(200, 206, 212), width=4)
        x += GAP
dst = os.path.join(HERE, "COMET_ASD_Figure4_trajectories_prediction.png")
out.save(dst)
print("Figure 4", out.size, "height at 468 pt wide: %.1f pt" % (468 * out.height / out.width), dst)
