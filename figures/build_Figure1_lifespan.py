# Figure 1 with a lifespan strip as the new panel A (Jon 2026-11-25).
# A = height trajectories of non-carrier controls by childhood/adult BMI tail, split by sex, ages 2-73 (real data: Sacks v2 main run,
#     curves from 95_control_height_bmi_by_sex.R -> lifespan_height_by_sex/ctl_height_curves_by_sex.csv; aggregate only).
# B = study design (was A), C = the model (was B). Everything below the strip is the unchanged compact Figure 1 code, shifted down.
# Usage: python build_Figure1_lifespan.py <out.html>   then headless Chrome screenshot at scale 2 (see README).
import csv, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
src = open(os.path.join(HERE, 'COMET_ASD_Figure1_compact.py'), encoding='utf-8').read()
STRIP = 330

def sub1(s, a_, b_):
    assert s.count(a_) == 1, a_
    return s.replace(a_, b_)

src = sub1(src, "W, H = 1700 + LM, TOPH + GAP + BOTH", f"STRIP = {STRIP}\nW, H = 1700 + LM, STRIP + GAP + TOPH + GAP + BOTH")
src = sub1(src, """a(f'<text x="8" y="60" font-size="50" font-weight="700" fill="{INK}">A</text>')
a(f'<text x="8" y="{BOTH + GAP + 60}" font-size="50" font-weight="700" fill="{INK}">B</text>')
a(f'<g transform="translate({LM},{BOTH + GAP})">')""",
"""a(f'<text x="8" y="60" font-size="50" font-weight="700" fill="{INK}">A</text>')
a(f'<text x="8" y="{STRIP + GAP + 60}" font-size="50" font-weight="700" fill="{INK}">B</text>')
a(f'<text x="8" y="{STRIP + GAP + BOTH + GAP + 60}" font-size="50" font-weight="700" fill="{INK}">C</text>')
a(f'<g transform="translate({LM},{STRIP + GAP + BOTH + GAP})">')""")
src = sub1(src, "a(f'<g transform=\"translate({LM},0)\">')\na(f'<rect x=\"14\" y=\"10\" width=\"1226\"",
           "a(f'<g transform=\"translate({LM},{STRIP + GAP})\">')\na(f'<rect x=\"14\" y=\"10\" width=\"1226\"")
src = sub1(src, "a('</svg>')\nhtml =", "exec(open(os.path.join(HERE, os.environ.get('STRIP_FILE', 'Figure1_lifespan_strip.py')), encoding='utf-8').read())\na('</svg>')\nhtml =")
src = "import os\nHERE = %r\n" % HERE + src
sys.argv = [sys.argv[0], out]
exec(compile(src, 'COMET_ASD_Figure1_lifespan', 'exec'))
