# 2026-11-23 (Jon): split the combined Figure 2 (COMET_ASD_Figure2.png, 3650 x 3450 px) into
#   Figure 2 = gene x BMI interactions (old panels a-d, f, g; panel e removed)  -> COMET_ASD_Figure2_gxbmi.png
#   Figure 3 = models (old h-j longitudinal model and k-n autistic-trait prediction, set side by side) -> COMET_ASD_Figure3_models.png
# Panels are cropped at their current pixel size (no rescaling), so neither figure prints larger than before at the same
# points per pixel. Panel letters baked into the image are painted over and redrawn in the new order, on the baseline and
# at the cap height of the panel title that follows each letter.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, os, matplotlib
HERE = os.path.dirname(os.path.abspath(__file__))
src = Image.open(os.path.join(HERE, "COMET_ASD_Figure2.png")).convert("RGB")
W, H = src.size
FONT = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf", "DejaVuSans-Bold.ttf")

def relabel(im, tl, new, title=True):
    """tl = approximate top-left of the old letter (incl. any dot). Paint the letter white; draw `new` on the same baseline.
    If title, baseline and cap height come from the text to the right; else from the old glyph itself (letter with ascender)."""
    a = np.asarray(im.convert("L")).astype(int) < 140
    x, y = tl
    band = a[y - 12:y + 50, x - 12:x + 120]
    colsdark = band.any(0)
    c0 = int(np.argmax(colsdark))                    # first dark column = left edge of the old letter
    c = c0
    while True:                                      # old glyph ends at the first blank gap of >= 6 columns
        while c < band.shape[1] and colsdark[c]: c += 1
        if c >= band.shape[1] or not colsdark[c:c + 6].any(): break
        c += 1
    R0 = x - 12 + c - 1
    ts = R0 + 1 + int(np.argmax(a[y - 12:y + 50, R0 + 1:R0 + 200].any(0)))   # first column of the title text
    L = x - 12 + c0
    rows = np.where(a[y - 12:y + 50, L:R0 + 1].any(1))[0]; T = y - 12 + rows.min(); B = y - 12 + rows.max()
    col = tuple(int(v) for v in np.asarray(im)[T:B + 1, L:R0 + 1].reshape(-1, 3).min(0))
    # baseline / cap height from the title text to the right of the letter
    reg = a[T - 10:T + 45, ts:ts + 400]
    cnt = reg.sum(1); rr = np.where(cnt > 0)[0]
    base = T - 10 + max(i for i in rr if cnt[i] >= 0.25 * cnt.max()) + 1
    cap = base - (T - 10 + rr.min())
    d = ImageDraw.Draw(im); d.rectangle([L - 4, min(T, base - cap) - 10, ts - 4, max(B, base) + 4], fill="white")
    size = 8
    while ImageFont.truetype(FONT, size).getbbox("H")[3] - ImageFont.truetype(FONT, size).getbbox("H")[1] < cap: size += 1
    f = ImageFont.truetype(FONT, size)
    gap = round(0.35 * cap)
    d.text((ts - gap, base), new, font=f, fill=col, anchor="rs")   # right edge a fixed gap before the title
    return dict(old=(L, T, R0, B), title_x=int(ts), base=int(base), cap=int(cap), size=size)

# ---------------- Figure 2: left half without panel e (rows 1090-1876 hold panel e and its legend)
left = src.crop((0, 0, 2330, H))
top, bot = left.crop((0, 0, 2330, 1090)), left.crop((0, 1876, 2330, H))
f2 = Image.new("RGB", (2330, top.height + bot.height), "white"); f2.paste(top, (0, 0)); f2.paste(bot, (0, top.height))
print("f->e", relabel(f2, (154, 1123), "e")); print("g->f", relabel(f2, (155, 1911), "f"))
f2.save(os.path.join(HERE, "COMET_ASD_Figure2_gxbmi.png")); print("Figure 2", f2.size)

# ---------------- Figure 3: right half, two blocks side by side
right = src.crop((2380, 0, W, H))
b1, b2 = right.crop((0, 0, right.width, 1880)), right.crop((0, 1900, right.width, H))
GAP = 50
f3 = Image.new("RGB", (2 * right.width + GAP, max(b1.height, b2.height)), "white")
f3.paste(b1, (0, 0)); f3.paste(b2, (right.width + GAP, 0))
ImageDraw.Draw(f3).line([(right.width + GAP // 2, 30), (right.width + GAP // 2, f3.height - 30)], fill=(200, 206, 212), width=4)
X2 = right.width + GAP - 2380
for old, new, (x, y) in [("i", "b", (2430 - 2380, 310)), ("j", "c", (2428 - 2380, 1082)),
                         ("k", "d", (2429 + X2, 2094 - 1900)), ("l", "e", (2468 + X2, 2541 - 1900)),
                         ("m", "f", (3031 + X2, 2550 - 1900)), ("n", "g", (2430 + X2, 2998 - 1900))]:
    print(old, "->", new, relabel(f3, (x, y), new))
# h sits beside a box diagram, not a text title: use its own glyph (ascender letter) for baseline and size
a = np.asarray(f3.convert("L")).astype(int) < 140
win = a[140:200, 2600 - 2380:2640 - 2380]; ys, xs = np.where(win)
L, T, R, B = xs.min() + 220, ys.min() + 140, xs.max() + 220, ys.max() + 140
d = ImageDraw.Draw(f3); col = tuple(int(v) for v in np.asarray(f3)[T:B + 1, L:R + 1].reshape(-1, 3).min(0))
d.rectangle([L - 3, T - 3, R + 3, B + 3], fill="white")
s = 8
while ImageFont.truetype(FONT, s).getbbox("h")[3] - ImageFont.truetype(FONT, s).getbbox("h")[1] < B - T + 1: s += 1
d.text((L, B + 1), "a", font=ImageFont.truetype(FONT, s), fill=col, anchor="ls"); print("h -> a", (L, T, R, B), s)
f3.save(os.path.join(HERE, "COMET_ASD_Figure3_models.png")); print("Figure 3", f3.size)
