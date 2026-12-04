import math, sys
out = sys.argv[1]

INK = '#1b2a3a'
BLUE, BLUE_D, BLUE_L = '#3b82d6', '#24599c', '#e6f0fb'
ORNG, ORNG_D, ORNG_L = '#ef8a2b', '#b8610f', '#fdf0e3'
GREEN, GREEN_D, GREEN_L = '#34a26a', '#22774c', '#e6f5ec'
RED = '#e05252'
YEL = '#f6bd3c'
PURP = '#6b4fc3'
SKINS = ['#f3cfae', '#d9a47c', '#a9714b', '#7b4d2f', '#e8b896']

S = []
a = S.append


def helix(cx, cy, h, w, c1=BLUE, c2=RED, lw=7, turns=1.6):
    n = 120
    p1, p2, rungs = [], [], []
    for i in range(n + 1):
        t = i / n
        y = cy - h / 2 + t * h
        ph = t * turns * 2 * math.pi
        p1.append((cx + w / 2 * math.sin(ph), y))
        p2.append((cx - w / 2 * math.sin(ph), y))
        if i % 10 == 5:
            rungs.append((p1[-1], p2[-1]))
    for (x1, y1), (x2, y2) in rungs:
        a(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#b7c6d6" stroke-width="{lw*0.55:.1f}" stroke-linecap="round"/>')
    for pts, c in [(p1, c1), (p2, c2)]:
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        a(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{lw}" stroke-linecap="round"/>')


def hospital(cx, cy, s=1.0):
    g = f'<g transform="translate({cx},{cy}) scale({s})" filter="url(#sh)">'
    g += '<rect x="-60" y="-35" width="120" height="85" rx="6" fill="url(#bld)" stroke="#5c6b7a" stroke-width="2.5"/>'
    g += '<path d="M-72,-30 L0,-78 L72,-30 Z" fill="#9fb0c2" stroke="#5c6b7a" stroke-width="2.5" stroke-linejoin="round"/>'
    g += f'<rect x="-9" y="-68" width="18" height="34" rx="3" fill="{RED}"/><rect x="-17" y="-60" width="34" height="18" rx="3" fill="{RED}"/>'
    for wx in (-45, -25, 13, 33):
        for wy in (-22, 2):
            g += f'<rect x="{wx}" y="{wy}" width="12" height="14" rx="2" fill="#bcdcf5"/>'
    g += '<rect x="-12" y="18" width="24" height="32" rx="3" fill="#5c6b7a"/>'
    a(g + '</g>')


def database(cx, cy, s=1.0):
    g = f'<g transform="translate({cx},{cy}) scale({s})" filter="url(#sh)">'
    for dy in (30, 0, -30):
        g += f'<path d="M-45,{dy} v24 a45,13 0 0 0 90,0 v-24" fill="url(#db)" stroke="#5c6b7a" stroke-width="2.5"/>'
        g += f'<ellipse cx="0" cy="{dy}" rx="45" ry="13" fill="#e9eef3" stroke="#5c6b7a" stroke-width="2.5"/>'
    g += '<circle cx="28" cy="10" r="3.5" fill="#3fc27a"/><circle cx="28" cy="40" r="3.5" fill="#3fc27a"/>'
    a(g + '</g>')


def chip(cx, cy, s=1.0):
    g = f'<g transform="translate({cx},{cy}) scale({s})" filter="url(#sh)">'
    for i in (-27, -9, 9, 27):
        for sx in (-1, 1):
            g += f'<line x1="{sx*48}" y1="{i}" x2="{sx*64}" y2="{i}" stroke="#5c6b7a" stroke-width="5" stroke-linecap="round"/>'
            g += f'<line x1="{i}" y1="{sx*48}" x2="{i}" y2="{sx*64}" stroke="#5c6b7a" stroke-width="5" stroke-linecap="round"/>'
    g += '<rect x="-50" y="-50" width="100" height="100" rx="16" fill="url(#chip)"/>'
    g += '<rect x="-34" y="-34" width="68" height="68" rx="10" fill="none" stroke="#ffffff" stroke-opacity=".45" stroke-width="2.5"/>'
    # tiny neural net
    nodes = [(-18, -16), (-18, 16), (0, -22), (0, 0), (0, 22), (18, -10), (18, 12)]
    for (x1, y1) in nodes[:2]:
        for (x2, y2) in nodes[2:5]:
            g += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="white" stroke-opacity=".7" stroke-width="1.6"/>'
    for (x1, y1) in nodes[2:5]:
        for (x2, y2) in nodes[5:]:
            g += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="white" stroke-opacity=".7" stroke-width="1.6"/>'
    for x, y in nodes:
        g += f'<circle cx="{x}" cy="{y}" r="4.2" fill="white"/>'
    a(g + '</g>')


def badge(cx, cy, kind, ring, r=30):
    g = f'<g transform="translate({cx},{cy})" filter="url(#sh)"><circle r="{r}" fill="white" stroke="{ring}" stroke-width="4"/>'
    if kind == 'moon':
        g += f'<path d="M6,-17 A18,18 0 1 0 15,12 A14,14 0 1 1 6,-17 Z" fill="{YEL}" stroke="#d99a16" stroke-width="1.5"/>'
        g += f'<text x="9" y="-6" font-size="13" font-weight="700" fill="{PURP}" font-family="Arial">z</text>'
        g += f'<text x="17" y="-14" font-size="9" font-weight="700" fill="{PURP}" font-family="Arial">z</text>'
    elif kind == 'scale':
        g += '<rect x="-17" y="-15" width="34" height="32" rx="7" fill="#f1f4f7" stroke="#5c6b7a" stroke-width="2.5"/>'
        g += '<path d="M-10,-1 A10,10 0 0 1 10,-1 Z" fill="#dbe3ea" stroke="#5c6b7a" stroke-width="1.8"/>'
        g += f'<line x1="0" y1="-1" x2="6" y2="-8" stroke="{RED}" stroke-width="2.5" stroke-linecap="round"/>'
    elif kind == 'bolt':
        g += f'<path d="M4,-20 L-11,2 L-1,2 L-5,20 L12,-4 L2,-4 L8,-20 Z" fill="{YEL}" stroke="#c98a0c" stroke-width="2" stroke-linejoin="round"/>'
    a(g + '</g>')


def child(x, base, h, shirt, skin, pants='#44546a'):
    hr = h * .16
    g = '<g filter="url(#sh)">'
    g += f'<rect x="{x - h*.09:.1f}" y="{base - h*.42:.1f}" width="{h*.07:.1f}" height="{h*.42:.1f}" rx="{h*.03:.1f}" fill="{pants}"/>'
    g += f'<rect x="{x + h*.02:.1f}" y="{base - h*.42:.1f}" width="{h*.07:.1f}" height="{h*.42:.1f}" rx="{h*.03:.1f}" fill="{pants}"/>'
    g += f'<rect x="{x - h*.17:.1f}" y="{base - h*.78:.1f}" width="{h*.34:.1f}" height="{h*.42:.1f}" rx="{h*.1:.1f}" fill="{shirt}"/>'
    g += f'<circle cx="{x}" cy="{base - h*.78 - hr*.9:.1f}" r="{hr:.1f}" fill="{skin}"/>'
    a(g + '</g>')


def lock(cx, cy, s=1.0):
    a(f'<g transform="translate({cx},{cy}) scale({s})" filter="url(#sh)">'
      f'<path d="M-12,-2 v-10 a12,12 0 0 1 24,0 v10" fill="none" stroke="#5c6b7a" stroke-width="5"/>'
      f'<rect x="-19" y="-4" width="38" height="30" rx="6" fill="{YEL}" stroke="#c98a0c" stroke-width="2"/>'
      f'<circle cx="0" cy="9" r="4" fill="#8a5a00"/></g>')


def check(cx, cy, r=22):
    a(f'<g filter="url(#sh)"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{GREEN}" stroke="white" stroke-width="3"/>'
      f'<path d="M{cx - r*.45:.1f},{cy:.1f} L{cx - r*.1:.1f},{cy + r*.35:.1f} L{cx + r*.5:.1f},{cy - r*.35:.1f}" fill="none" stroke="white" stroke-width="{r*.22:.1f}" stroke-linecap="round" stroke-linejoin="round"/></g>')


def clinician(x, base, h):
    g = '<g filter="url(#sh)">'
    g += f'<rect x="{x - h*.08}" y="{base - h*.4}" width="{h*.07}" height="{h*.4}" rx="4" fill="#2c3e50"/>'
    g += f'<rect x="{x + h*.01}" y="{base - h*.4}" width="{h*.07}" height="{h*.4}" rx="4" fill="#2c3e50"/>'
    g += f'<path d="M{x - h*.2},{base - h*.33} L{x - h*.17},{base - h*.8} Q{x},{base - h*.86} {x + h*.17},{base - h*.8} L{x + h*.2},{base - h*.33} Z" fill="white" stroke="#9aa8b6" stroke-width="2.5"/>'
    g += f'<path d="M{x - h*.06},{base - h*.82} L{x},{base - h*.66} L{x + h*.06},{base - h*.82}" fill="#3aa6a0"/>'
    g += f'<path d="M{x - h*.07},{base - h*.8} Q{x - h*.1},{base - h*.6} {x - h*.02},{base - h*.56}" fill="none" stroke="#33414f" stroke-width="3"/>'
    g += f'<circle cx="{x - h*.02}" cy="{base - h*.55}" r="5" fill="#33414f"/>'
    g += f'<circle cx="{x}" cy="{base - h*.94}" r="{h*.12}" fill="{SKINS[1]}"/>'
    g += f'<path d="M{x - h*.12},{base - h*.97} Q{x},{base - h*1.12} {x + h*.12},{base - h*.97} Q{x},{base - h*1.02} {x - h*.12},{base - h*.97} Z" fill="#3b2a20"/>'
    # clipboard
    cx, cy = x + h * .22, base - h * .58
    g += f'<rect x="{cx - 22}" y="{cy - 28}" width="44" height="58" rx="5" fill="#c49a6c" stroke="#7a5a35" stroke-width="2"/>'
    g += f'<rect x="{cx - 16}" y="{cy - 20}" width="32" height="44" rx="2" fill="white"/>'
    g += f'<rect x="{cx - 9}" y="{cy - 33}" width="18" height="9" rx="3" fill="#8a96a3"/>'
    for dy in (-11, 1, 13):
        g += f'<path d="M{cx - 12},{cy + dy} l4,4 l7,-8" fill="none" stroke="{GREEN}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
        g += f'<line x1="{cx + 2}" y1="{cy + dy}" x2="{cx + 12}" y2="{cy + dy}" stroke="#b7c6d6" stroke-width="2.4" stroke-linecap="round"/>'
    a(g + '</g>')


def arrow(d, color=INK, w=6, op=1.0):
    a(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-opacity="{op}" marker-end="url(#ah_{color[1:]})"/>')


def fan(x0, y0, x1, spread, col):
    ends = []
    for k, dy in enumerate((-spread, 0, spread)):
        c = [col, '#9aa8b6', col][k]
        op = [1, .9, .55][k]
        d = f'M{x0},{y0} C{x0 + (x1 - x0)*.45},{y0} {x0 + (x1 - x0)*.55},{y0 + dy} {x1},{y0 + dy}'
        a(f'<path d="{d}" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="7" stroke-linecap="round"/>')
        ends.append((x1, y0 + dy))
    a(f'<circle cx="{x0}" cy="{y0}" r="9" fill="{col}"/>')
    return ends




TOPH, GAP, BOTH = 480, 20, 720
LM = 64
W, H = 1700 + LM, TOPH + GAP + BOTH
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Avenir Next, Avenir, Segoe UI, Arial">')
markers = ''.join(
    f'<marker id="ah_{c[1:]}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.6" markerHeight="3.6" orient="auto-start-reverse">'
    f'<path d="M0,0 L10,5 L0,10 Z" fill="{c}"/></marker>' for c in (INK, BLUE, ORNG, GREEN, '#5c6b7a', PURP, RED))
a(f"""<defs>{markers}
<filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="3" stdDeviation="3.5" flood-color="#1b2a3a" flood-opacity=".18"/></filter>
<linearGradient id="bld" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e3e9ef"/></linearGradient>
<linearGradient id="db" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cdd7e1"/><stop offset=".5" stop-color="#eef2f6"/><stop offset="1" stop-color="#cdd7e1"/></linearGradient>
<linearGradient id="chip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b6ff0"/><stop offset="1" stop-color="#4b33a8"/></linearGradient>
<linearGradient id="pd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6f8fa"/><stop offset="1" stop-color="#eef2f5"/></linearGradient>
<linearGradient id="pv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eef8f2"/><stop offset="1" stop-color="#e1f2e8"/></linearGradient>
</defs>""")

a(f'<rect width="{W}" height="{H}" fill="white"/>')
a(f'<text x="14" y="58" font-size="44" font-weight="700" fill="{INK}">A</text>')
a(f'<text x="14" y="{TOPH + GAP + 58}" font-size="44" font-weight="700" fill="{INK}">B</text>')
a(f'<g transform="translate({LM},0)">')

def pill(x, y, text, fill, fg='white', size=17, h=32):
    w = len(text) * size * 0.58 + 26
    a(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{h/2}" fill="{fill}" filter="url(#sh)"/>')
    a(f'<text x="{x + w/2:.0f}" y="{y + h*0.68:.0f}" font-size="{size}" font-weight="700" fill="{fg}" text-anchor="middle">{text}</text>')
    return w


def kid(x, base, h, shirt, skin, wide=1.0):
    a(f'<g transform="translate({x},0) scale({wide},1) translate({-x},0)">')
    child(x, base, h, shirt, skin)
    a('</g>')


def chromosome(x, y, kind):
    w, h = 150, 24
    segx, segw = x + 88, 30
    total = w + (segw if kind == 'dup' else 0)
    a(f'<g filter="url(#sh)"><rect x="{x}" y="{y}" width="{total}" height="{h}" rx="12" fill="#dfe5eb" stroke="#5c6b7a" stroke-width="2"/></g>')
    a(f'<path d="M{x + 45},{y} q5,{h/2} 0,{h}" fill="none" stroke="#5c6b7a" stroke-width="2"/>')
    if kind == 'del':
        a(f'<rect x="{segx}" y="{y - 3}" width="{segw}" height="{h + 6}" fill="white" stroke="{RED}" stroke-width="2.5" stroke-dasharray="5,4"/>')
    else:
        a(f'<rect x="{segx}" y="{y + 2}" width="{segw}" height="{h - 4}" fill="{BLUE}"/>')
        a(f'<rect x="{segx + segw}" y="{y + 2}" width="{segw}" height="{h - 4}" fill="{BLUE}" fill-opacity=".55"/>')


def miniplot(x, y, w, h, curves, icon=None, bracket=False):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="white" stroke="#c9d3dd" stroke-width="2" filter="url(#sh)"/>')
    if icon:
        chromosome(x + 22, y + 18, icon)
    x0, y0, x1, y1 = x + 34, y + h - 26, x + w - 85, y + 70
    a(f'<path d="M{x0},{y1 - 6} L{x0},{y0} L{x1 + 50},{y0}" fill="none" stroke="#5c6b7a" stroke-width="2.5" marker-end="url(#ah_5c6b7a)"/>')
    ends = []
    for f, col, wide in curves:
        pts = [(x0 + 10 + t / 40 * (x1 - x0 - 10), y0 - 12 - f(t / 40) * (y0 - y1 - 20)) for t in range(41)]
        d = 'M' + ' L'.join(f'{px:.1f},{py:.1f}' for px, py in pts)
        a(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round"/>')
        ends.append((pts[-1], col, wide))
    if bracket:
        xb = x1 - 12
        a(f'<line x1="{xb}" y1="{y0 - 12 - curves[0][0](0.93)*(y0 - y1 - 20):.0f}" x2="{xb}" y2="{y0 - 12 - curves[1][0](0.93)*(y0 - y1 - 20):.0f}" stroke="{PURP}" stroke-width="3" stroke-dasharray="6,5"/>')
    for (px, py), col, wide in ends:
        lvl = 'high' if wide > 1 else 'low'
        a(f'<text x="{px + 12:.0f}" y="{py - 3:.0f}" font-size="16" font-weight="700" fill="{col}">{lvl}</text>')
        a(f'<text x="{px + 12:.0f}" y="{py + 15:.0f}" font-size="14" font-weight="600" fill="{col}">factor</text>')
    a(f'<text x="{x1 + 46:.0f}" y="{y0 + 18:.0f}" font-size="13" font-weight="600" fill="#5c6b7a" text-anchor="end">age</text>')


HI, LO = '#c4513a', '#2a8a80'
# top panel background
a('<rect x="14" y="14" width="1672" height="452" rx="26" fill="url(#pd)"/>')
a('<g transform="translate(0,-120)">')

# Panel A (2026-11-19, Jon): the model as a three-step chain.
#   Interventions change comorbidity factors; the factors modify trajectories; the size of that effect depends on the
#   genetic group (gene first) and is then tested in idiopathic autism (phenotype first).
def colhead(x, text, sub, col):
    a(f'<text x="{x}" y="176" font-size="25" font-weight="700" fill="{col}">{text}</text>')
    a(f'<text x="{x}" y="200" font-size="15.5" font-weight="600" fill="#5c6b7a">{sub}</text>')

colhead(40, 'Interventions', 'change a factor', PURP)
colhead(292, 'Comorbidity factors', 'modify the trajectory', INK)
colhead(640, 'Trajectories', 'brain growth, brain activity, cognition, adaptive function', INK)
YJ = 395
for y, drug, kind, name in [(290, 'GLP-1 drugs', 'scale', 'Obesity'), (YJ, 'Sleep treatment', 'moon', 'Sleep'), (500, 'Antiseizure drugs', 'bolt', 'Seizures')]:
    a(f'<rect x="40" y="{y - 24}" width="200" height="48" rx="24" fill="white" stroke="{PURP}" stroke-width="3" filter="url(#sh)"/>')
    a(f'<text x="140" y="{y + 6}" font-size="18" font-weight="700" fill="{PURP}" text-anchor="middle">{drug}</text>')
    arrow(f'M250,{y} L296,{y}', PURP, 5)
    badge(342, y, kind, '#5c6b7a', r=33)
    a(f'<text x="386" y="{y + 7}" font-size="20" font-weight="700" fill="{INK}">{name}</text>')
    a(f'<path d="M486,{y} C540,{y} 530,{YJ} 572,{YJ}" fill="none" stroke="#5c6b7a" stroke-width="5" stroke-linecap="round"/>')
arrow(f'M572,{YJ} L612,{YJ}', '#5c6b7a', 6)
# factors also modify each other: obesity -> sleep (sleep apnea)
arrow('M342,327 L342,353', RED, 4)
a(f'<text x="354" y="346" font-size="13.5" font-style="italic" font-weight="600" fill="{RED}">sleep apnea</text>')
a(f'<text x="342" y="566" font-size="15" font-style="italic" font-weight="600" fill="#5c6b7a" text-anchor="middle">each is also</text>')
a(f'<text x="342" y="584" font-size="15" font-style="italic" font-weight="600" fill="#5c6b7a" text-anchor="middle">an outcome</text>')

# gene-first card
a(f'<rect x="632" y="216" width="570" height="358" rx="24" fill="{BLUE_L}" stroke="{BLUE}" stroke-width="3"/>')
pill(648, 228, 'Gene first', BLUE, size=20, h=34)
lock(1166, 248, 0.85)
helix(1126, 247, 50, 19, lw=4, turns=1.2)
a(f'<text x="800" y="251" font-size="15.5" font-weight="600" fill="{BLUE_D}">effect depends on the genetic group</text>')
miniplot(646, 276, 266, 284,
         [(lambda t: 0.25 + 0.75 * t ** 1.5, HI, 1.7), (lambda t: 0.25 - 0.2 * t, LO, 1.0)], icon='del', bracket=True)
miniplot(922, 276, 266, 284,
         [(lambda t: 0.6 + 0.3 * t, HI, 1.7), (lambda t: 0.25 + 0.3 * t, LO, 1.0)], icon='dup')

# phenotype-first card
a(f'<rect x="1216" y="216" width="444" height="358" rx="24" fill="{ORNG_L}" stroke="{ORNG}" stroke-width="3"/>')
pill(1232, 228, 'Phenotype first', ORNG, size=20, h=34)
for dx, h, sk, sh in [(-26, 48, SKINS[3], ORNG), (0, 58, SKINS[0], ORNG_D), (26, 46, SKINS[2], '#f2a65e')]:
    child(1604 + dx, 268, h, sh, sk)
miniplot(1230, 276, 416, 284,
         [(lambda t: 0.55 + 0.35 * t, HI, 1.7), (lambda t: 0.3 + 0.3 * t, LO, 1.0)])
a('</g>')

a('</g>')
a(f'<g transform="translate({LM},{TOPH + GAP})">')
# panels
a('<rect x="14" y="14" width="1268" height="692" rx="26" fill="url(#pd)"/>')
a('<rect x="1298" y="14" width="388" height="692" rx="26" fill="url(#pv)"/>')
a(f'<text x="44" y="62" font-size="30" font-weight="700" fill="{INK}">1 Discover</text>')
a(f'<text x="1326" y="62" font-size="30" font-weight="700" fill="{GREEN_D}">2 Validate</text>')

# start: data -> AI
YM = 385
database(105, YM, 1.25)
# badges on the database: hospital + DNA
a(f'<g filter="url(#sh)"><circle cx="72" cy="{YM-78}" r="25" fill="white" stroke="#5c6b7a" stroke-width="2.5"/></g>')
hospital(72, YM - 74, 0.27)
a(f'<g filter="url(#sh)"><circle cx="140" cy="{YM-78}" r="25" fill="white" stroke="#5c6b7a" stroke-width="2.5"/></g>')
helix(140, YM - 78, 34, 13, lw=3.2, turns=1.1)
arrow(f'M180,{YM} L250,{YM}', '#5c6b7a', 7)
chip(330, YM, 1.0)

# branch to the two arms
YG, YP = 245, 525
arrow(f'M395,{YM - 25} C430,{YM - 60} 420,{YG} 452,{YG}', '#5c6b7a', 6)
arrow(f'M395,{YM + 25} C430,{YM + 60} 420,{YP} 452,{YP}', '#5c6b7a', 6)

X0 = 465
for (yc, col, cl, name) in [(YG, BLUE, BLUE_L, 'Gene first'), (YP, ORNG, ORNG_L, 'Phenotype first')]:
    a(f'<rect x="{X0}" y="{yc - 98}" width="790" height="196" rx="24" fill="{cl}" stroke="{col}" stroke-width="3"/>')
    a(f'<rect x="{X0 + 18}" y="{yc - 84}" width="{len(name)*13.5 + 26}" height="34" rx="17" fill="{col}"/>')
    a(f'<text x="{X0 + 31}" y="{yc - 60}" font-size="21" font-weight="700" fill="white">{name}</text>')

FX0, FX1 = X0 + 215, X0 + 640
BX = X0 + 395
# gene first
helix(X0 + 105, YG + 18, 120, 40, lw=6.5)
lock(X0 + 151, YG + 48, 0.9)
ends = fan(FX0, YG + 10, FX1, 66, BLUE)
badge(BX, YG - 20, 'moon', BLUE); badge(BX + 80, YG + 12, 'scale', BLUE); badge(BX, YG + 46, 'bolt', BLUE)
for (x, y), h, sk, sh in zip(ends, (58, 47, 37), (SKINS[0], SKINS[2], SKINS[4]), (BLUE, '#7f93a8', BLUE_D)):
    child(x + 34, y + h * .52, h, sh, sk)
# phenotype first
for dx, h, sk, sh in [(-38, 74, SKINS[3], ORNG), (0, 88, SKINS[0], ORNG_D), (38, 70, SKINS[2], '#f2a65e')]:
    child(X0 + 85 + dx, YP + 48, h, sh, sk)
helix(X0 + 160, YP - 14, 56, 18, c1=ORNG, c2=RED, lw=4, turns=1.2)
ends = fan(FX0, YP + 10, FX1, 66, ORNG)
badge(BX, YP - 20, 'moon', ORNG); badge(BX + 80, YP + 12, 'scale', ORNG); badge(BX, YP + 46, 'bolt', ORNG)
for (x, y), h, sk, sh in zip(ends, (58, 47, 37), (SKINS[1], SKINS[0], SKINS[3]), (ORNG, '#9aa8b6', ORNG_D)):
    child(x + 34, y + h * .52, h, sh, sk)

# into validation
arrow(f'M1262,{YG} C1300,{YG} 1300,{YM - 40} 1335,{YM - 40}', BLUE, 7)
arrow(f'M1262,{YP} C1300,{YP} 1300,{YM + 40} 1335,{YM + 40}', ORNG, 7)

# validation panel
clinician(1405, 345, 185)
child(1530, 345, 92, BLUE, SKINS[2])
child(1610, 345, 82, '#9aa8b6', SKINS[0])
check(1612, 175, 26)
database(1420, 540, 1.0)
check(1458, 580, 22)
for i, t in enumerate(('TA2', 'TA3', 'TA4')):
    y = 490 + i * 58
    a(f'<rect x="1560" y="{y - 20}" width="84" height="40" rx="20" fill="white" stroke="{GREEN}" stroke-width="3" filter="url(#sh)"/>')
    a(f'<text x="1602" y="{y + 7}" font-size="19" font-weight="700" fill="{GREEN_D}" text-anchor="middle">{t}</text>')
    arrow(f'M1485,{540 + (i - 1) * 18} L1550,{y}', GREEN, 4)


a('</g>')
a('</svg>')
html = '<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:white}</style></head><body>' + ''.join(S) + '</body></html>'
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, W, H)
