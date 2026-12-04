# COMET-ASD grant Figure 6 (Jon 2026-11-28): early-life prediction of cognitive impairment in CNV carriers, assembled from
# panels of the G2MH prediction manuscript (Bourque, ..., Sebat, Vorstman*, Jacquemont*; in preparation). No new statistics.
#   A  <- manuscript Fig. 2A, "Age at walking" chart (22q11.2 del G2MH, SSC autism, ABCD), with its shared axes re-attached
#   B  <- manuscript Fig. 3B, cognitive impairment: PPV vs sensitivity as predictor domains are added (46% -> 80%)
#   C  <- manuscript Fig. 2C, AUROC of linear (ridge) and XGBoost developmental models, internal vs external testing
# Input: the manuscript .docx (word/media/image3.png = Fig. 2, image2.png = Fig. 3). Output: figures/COMET_ASD_Figure6_prediction.png
import sys, zipfile, io, os
from PIL import Image, ImageDraw, ImageFont

DOCX = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "COMET_ASD_Figure6_prediction.png")
z = zipfile.ZipFile(DOCX)
F2 = Image.open(io.BytesIO(z.read("word/media/image3.png"))).convert("RGB")   # 1602 x 2048
F3 = Image.open(io.BytesIO(z.read("word/media/image2.png"))).convert("RGB")   # 1714 x 2048
s2, s3 = F2.size[0] / 1252, F3.size[0] / 1339          # crop boxes were read off 1252- and 1339-px-wide previews

def crop(im, s, box): return im.crop(tuple(int(round(v * s)) for v in box))
def white(im, box): ImageDraw.Draw(im).rectangle(box, fill="white"); return im
FONT, BOLD = "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"
f = lambda n, b=False: ImageFont.truetype(BOLD if b else FONT, n)
def stack(ims, gap=8, align="left"):
    W = max(i.size[0] for i in ims); H = sum(i.size[1] for i in ims) + gap * (len(ims) - 1)
    c = Image.new("RGB", (W, H), "white"); y = 0
    for i in ims:
        c.paste(i, (0 if align == "left" else (W - i.size[0]) // 2, y)); y += i.size[1] + gap
    return c
def side(ims, gap=30, valign="top"):
    H = max(i.size[1] for i in ims); W = sum(i.size[0] for i in ims) + gap * (len(ims) - 1)
    c = Image.new("RGB", (W, H), "white"); x = 0
    for i in ims:
        c.paste(i, (x, 0 if valign == "top" else (H - i.size[1]) // 2)); x += i.size[0] + gap
    return c

# ---- A: walking chart + y ticks (row 1, left edge) + x ticks (bottom row, column 4) + own axis labels and legend
walk = crop(F2, s2, (963, 42, 1250, 305)); ytk = crop(F2, s2, (52, 42, 98, 305)); xtk = crop(F2, s2, (963, 567, 1250, 590))
L = 40
A = Image.new("RGB", (L + ytk.size[0] + walk.size[0], walk.size[1] + xtk.size[1] + 34), "white")
A.paste(ytk, (L, 0)); A.paste(walk, (L + ytk.size[0], 0)); A.paste(xtk, (L + ytk.size[0], walk.size[1]))
d = ImageDraw.Draw(A)
d.text((L + ytk.size[0] + walk.size[0] // 2, walk.size[1] + xtk.size[1] + 4), "sensitivity (%)", font=f(22), fill="black", anchor="mt")
lab = Image.new("RGB", (walk.size[1], 34), "white")
ImageDraw.Draw(lab).text((walk.size[1] // 2 + 20, 2), "PPV, cognitive impairment (%)", font=f(19), fill="black", anchor="mt")
A.paste(lab.rotate(90, expand=True), (0, 0))
leg = Image.new("RGB", (A.size[0], 3 * 30 + 6), "white"); dl = ImageDraw.Draw(leg)
for k, (col, txt) in enumerate([("#D55E00", "22q11.2 deletion (G2MH)"), ("#009E73", "Idiopathic autism (SSC)"),
                                 ("#7f7f7f", "General population (ABCD)")]):
    y = 14 + 30 * k; dl.line((L + 10, y, L + 50, y), fill=col, width=4); dl.ellipse((L + 24, y - 6, L + 36, y + 6), outline=col, width=3, fill="white")
    dl.text((L + 62, y), txt, font=f(21), fill="black", anchor="lm")
dl.text((L + 62, 14 + 90), "", font=f(4))
A = stack([A, leg], gap=10)

# ---- B: cognitive impairment PPV curves (paint out manuscript letter) + legend below
B = crop(F3, s3, (5, 893, 462, 1392)); B = white(B, (0, 0, 30, 30))
Bx = Image.new("RGB", (B.size[0], B.size[1] + 32), "white"); Bx.paste(B, (0, 0))
ImageDraw.Draw(Bx).text((B.size[0] // 2 + 50, B.size[1] + 2), "sensitivity (%)", font=f(22), fill="black", anchor="mt")
legB = crop(F3, s3, (390, 1438, 1005, 1590)); legB = legB.resize((int(legB.size[0] * 0.78), int(legB.size[1] * 0.78)), Image.LANCZOS)
Bf = stack([Bx, legB], gap=6)

# ---- C: AUROC panels (paint out letter) with their legend at the right
C = crop(F2, s2, (5, 990, 742, 1478)); C = white(C, (0, 0, 40, 40))
legC = crop(F2, s2, (165, 1487, 707, 1600))
Cf = side([C, legC], gap=30, valign="middle")

TITLE = 48
def titled(img, letter, title):
    t = Image.new("RGB", (max(img.size[0], 60 + int(f(26, True).getlength(title))), img.size[1] + TITLE), "white")
    dd = ImageDraw.Draw(t); dd.text((0, 4), letter, font=f(34, True), fill="black"); dd.text((42, 9), title, font=f(26, True), fill="black")
    t.paste(img, (0, TITLE)); return t
row1 = side([titled(A, "A", "Late walking predicts cognitive impairment"), titled(Bf, "B", "Combining domains raises PPV from 46% to 80%")], gap=40)
row2 = titled(Cf, "C", "Ridge and XGBoost models transfer across variants and cohorts")
fig = stack([row1, row2], gap=30)
PAD = 24
out = Image.new("RGB", (fig.size[0] + 2 * PAD, fig.size[1] + 2 * PAD), "white"); out.paste(fig, (PAD, PAD))
out.save(OUT, dpi=(300, 300))
print(OUT, out.size)
