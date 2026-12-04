# Join the Figure 2 cross-sectional panels a-g (F2f_crosssec.R on Expanse -> figures/COMET_ASD_Figure2_crosssec_preview.png)
# with the right-hand column: the longitudinal model h-j (F2m_col3_v2.R -> figures/COMET_ASD_Figure2_col3.png) and, under it,
# the multimodal model k-l (F2n_multimodal_panels.R -> figures/COMET_ASD_Figure2_multimodal.png; 2026-11-21, Jon: use the white
# space in the lower right).  Every piece is drawn at its printed size (500 dpi); this script only places them, with a thin rule.
from PIL import Image, ImageDraw
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
a = Image.open(os.path.join(F, "COMET_ASD_Figure2_crosssec_preview.png")).convert("RGB")
b = Image.open(os.path.join(F, "COMET_ASD_Figure2_col3.png")).convert("RGB")
mp = os.path.join(F, "COMET_ASD_Figure2_multimodal.png")
c = Image.open(mp).convert("RGB") if os.path.exists(mp) else None
GAP = 50; right_h = b.height + (c.height if c else 0); H = max(a.height, right_h); W = a.width + GAP + max(b.width, c.width if c else 0)
out = Image.new("RGB", (W, H), "white")
out.paste(a, (0, 0)); out.paste(b, (a.width + GAP, 0))
if c: out.paste(c, (a.width + GAP, b.height))
ImageDraw.Draw(out).line([(a.width + GAP // 2, 30), (a.width + GAP // 2, H - 30)], fill=(200, 206, 212), width=4)
out.save(os.path.join(F, "COMET_ASD_Figure2.png"))
print(out.size, os.path.getsize(os.path.join(F, "COMET_ASD_Figure2.png")))
