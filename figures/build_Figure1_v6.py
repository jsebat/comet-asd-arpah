# Figure 1 v6 (Jon 2026-11-25): A = genotype x BMI height trajectories (Figure1_genotype_strip.py), B = study design with the four
# schemes added at its far left. The old model panel (interventions -> factors -> trajectories) is dropped ("get rid of the
# interventions"; "panel C is probably redundant"). Built from the compact Figure 1 code; its helper functions are kept, the old
# model panel is not drawn.
# Usage: python build_Figure1_v6.py <out.html>, then headless Chrome screenshot at scale 2 (see README).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
src = open(os.path.join(HERE, 'COMET_ASD_Figure1_compact.py'), encoding='utf-8').read()
STRIP, KB = 400, 0.83          # panel A height; scale of the study-design panel (makes room for the schemes column)
BH = round(392 * KB)

def sub1(s, a_, b_):
    assert s.count(a_) == 1, a_
    return s.replace(a_, b_)

src = sub1(src, "W, H = 1700 + LM, TOPH + GAP + BOTH", f"STRIP, KB, BH = {STRIP}, {KB}, {BH}\nW, H = 1700 + LM, STRIP + GAP + BH + 6")
src = sub1(src, """a(f'<text x="8" y="60" font-size="50" font-weight="700" fill="{INK}">A</text>')
a(f'<text x="8" y="{BOTH + GAP + 60}" font-size="50" font-weight="700" fill="{INK}">B</text>')
a(f'<g transform="translate({LM},{BOTH + GAP})">')""",
"""a(f'<text x="8" y="60" font-size="50" font-weight="700" fill="{INK}">A</text>')
a(f'<text x="8" y="{STRIP + GAP + 60}" font-size="50" font-weight="700" fill="{INK}">B</text>')
a('<g display="none">')""")
# study design panel: schemes column at the far left, the rest scaled into the remaining width
SCHEMES = """
a(f'<g transform="translate({LM},{STRIP + GAP})">')
a(f'<rect x="14" y="10" width="276" height="{BH - 14}" rx="26" fill="url(#pd)"/>')
a(f'<text x="34" y="54" font-size="{FT}" font-weight="700" fill="{INK}">Schemes</text>')
for i, (kind, l1, l2) in enumerate([('bolt', '1 Epilepsy', ''), ('moon', '2 Sleep', ''), ('scale', '3 Metab./growth', '')]):   # Jon 2026-11-30: three schemes; "4 Dev. milestones" removed
    yc = 116 + i * 78
    badge4(48, yc, kind, '#5c6b7a', r=22)
    if l2:
        a(f'<text x="86" y="{yc - 4}" font-size="{FL - 4}" font-weight="700" fill="{INK}">{l1}</text>')
        a(f'<text x="86" y="{yc + 21}" font-size="{FL - 4}" font-weight="700" fill="{INK}">{l2}</text>')
    else:
        a(f'<text x="78" y="{yc + 8}" font-size="{FL - 6}" font-weight="700" fill="{INK}">{l1}</text>')
a('</g>')
a(f'<g transform="translate({LM + 296 - 14 * KB:.1f},{STRIP + GAP}) scale({KB})">')
a(f'<rect x="14" y="10" width="1226" height="{BOTH - 14}" rx="26\""""
src = sub1(src, "a(f'<g transform=\"translate({LM},0)\">')\na(f'<rect x=\"14\" y=\"10\" width=\"1226\" height=\"{BOTH - 14}\" rx=\"26\"",
           SCHEMES.lstrip("\n"))
src = sub1(src, "a('</svg>')\nhtml =", "exec(open(os.path.join(HERE, 'Figure1_genotype_strip.py'), encoding='utf-8').read())\na('</svg>')\nhtml =")
# 2026-11-26 (Jon): study design redrawn as four steps x two arms (Figure1_designB.py); cut the old Discovery / Longitudinal
# validation drawing from the start of the scaled panel's background rect to the end of the scaled group.
i0 = src.index("""a(f'<rect x="14" y="10" width="1226" height="{BOTH - 14}" rx="26\"""")
i1 = src.index("a('</g>')\nexec(open(os.path.join(HERE, 'Figure1_genotype_strip.py')")
src = src[:i0] + "exec(open(os.path.join(HERE, 'Figure1_designB.py'), encoding='utf-8').read())\n" + src[i1:]
src = "import os\nHERE = %r\n" % HERE + src
sys.argv = [sys.argv[0], out]
exec(compile(src, 'COMET_ASD_Figure1_v6', 'exec'))
