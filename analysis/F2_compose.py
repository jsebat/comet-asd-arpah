# Join the Figure 2 discovery panels (a-h; F2c_prepare.R + F2c_render.R on Expanse -> figures/COMET_ASD_Figure2_discovery.png)
# with the longitudinal-model column (i-k; F2c_col3.R -> figures/COMET_ASD_Figure2_col3.png).
# 2026-11-20 (Jon): compact figure. Each half is drawn at its printed size and carries its own header
# ("Discovery", "Longitudinal model"), so this script only places them side by side with a thin rule between.
from PIL import Image, ImageDraw
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
a = Image.open(os.path.join(F, os.environ.get("F2_DISCOVERY", "COMET_ASD_Figure2_discovery.png"))).convert("RGB")
b = Image.open(os.path.join(F, os.environ.get("F2_COL3", "COMET_ASD_Figure2_col3.png"))).convert("RGB")
assert a.height == b.height, (a.size, b.size)
GAP = 50
out = Image.new("RGB", (a.width + GAP + b.width, a.height), "white")
out.paste(a, (0, 0)); out.paste(b, (a.width + GAP, 0))
ImageDraw.Draw(out).line([(a.width + GAP // 2, 30), (a.width + GAP // 2, a.height - 30)], fill=(200, 206, 212), width=4)
out.save(os.path.join(F, os.environ.get("F2_OUT", "COMET_ASD_Figure2.png")))
print(out.size)
