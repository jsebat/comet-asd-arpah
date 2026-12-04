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





W, H = 1500, 840
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Avenir Next, Avenir, Segoe UI, Arial">')
markers = ''.join(
    f'<marker id="ah_{c[1:]}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.6" markerHeight="3.6" orient="auto-start-reverse">'
    f'<path d="M0,0 L10,5 L0,10 Z" fill="{c}"/></marker>' for c in (INK, BLUE, ORNG, GREEN, '#5c6b7a', '#6b4fc3', '#2e9a62'))
a(f"""<defs>{markers}
<filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="3" stdDeviation="3.5" flood-color="#1b2a3a" flood-opacity=".18"/></filter>
<linearGradient id="bld" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e3e9ef"/></linearGradient>
<linearGradient id="db" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cdd7e1"/><stop offset=".5" stop-color="#eef2f6"/><stop offset="1" stop-color="#cdd7e1"/></linearGradient>
<linearGradient id="chip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b6ff0"/><stop offset="1" stop-color="#4b33a8"/></linearGradient>
<linearGradient id="pd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6f8fa"/><stop offset="1" stop-color="#eef2f5"/></linearGradient>
<linearGradient id="pv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eef8f2"/><stop offset="1" stop-color="#e1f2e8"/></linearGradient>
</defs>""")


a(f'<rect width="{W}" height="{H}" fill="white"/>')
def pill(x, y, text, fill, fg='white', size=17, h=32):
    w = len(text) * size * 0.58 + 26
    a(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{h/2}" fill="{fill}" filter="url(#sh)"/>')
    a(f'<text x="{x + w/2:.0f}" y="{y + h*0.68:.0f}" font-size="{size}" font-weight="700" fill="{fg}" text-anchor="middle">{text}</text>')
    return w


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




def doc(cx, cy, kind, s=1.0):
    g = f'<g transform="translate({cx},{cy}) scale({s})" filter="url(#sh)">'
    g += '<path d="M-34,-44 L18,-44 L34,-28 L34,44 L-34,44 Z" fill="white" stroke="#5c6b7a" stroke-width="2.5" stroke-linejoin="round"/>'
    g += '<path d="M18,-44 L18,-28 L34,-28" fill="#dfe5eb" stroke="#5c6b7a" stroke-width="2" stroke-linejoin="round"/>'
    a(g)
    if kind == 'dna':
        a('</g>'); helix(cx, cy + 4 * s, 56 * s, 22 * s, lw=4 * s, turns=1.2)
    else:
        a(f'<rect x="-7" y="-30" width="14" height="30" rx="2" fill="{RED}"/><rect x="-15" y="-22" width="30" height="14" rx="2" fill="{RED}"/>')
        for dy in (12, 24, 36):
            a(f'<line x1="-22" y1="{dy - 2}" x2="22" y2="{dy - 2}" stroke="#b7c6d6" stroke-width="4" stroke-linecap="round"/>')
        a('</g>')


def group(x, y, w, h, title, col):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="white" fill-opacity=".75" stroke="{col}" stroke-width="2.5"/>')
    pill(x + 18, y + 16, title, col, size=19, h=34)
    lock(x + w - 34, y + 36, 0.9)


a('<rect x="14" y="14" width="1472" height="812" rx="26" fill="url(#pd)"/>')
GREY = '#5c6b7a'
HX, HY = 750, 380

def codebadge(cx, cy, r=17):
    a(f'<g filter="url(#sh)"><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="#6b4fc3" stroke="white" stroke-width="2.5"/></g>')
    a(f'<text x="{cx:.0f}" y="{cy + r*0.38:.0f}" font-size="{r*0.95:.0f}" font-weight="800" fill="white" text-anchor="middle" font-family="Consolas, monospace">&lt;/&gt;</text>')


def sigmabadge(cx, cy, r=17):
    a(f'<g filter="url(#sh)"><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="#2e9a62" stroke="white" stroke-width="2.5"/></g>')
    a(f'<text x="{cx:.0f}" y="{cy + r*0.45:.0f}" font-size="{r*1.25:.0f}" font-weight="800" fill="white" text-anchor="middle">Σ</text>')


def duplex(x1, y1, x2, y2, badges=True):
    """hub at (x1,y1) -> node at (x2,y2): code out (purple dashed), summary results back (green solid)."""
    import math
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    o = 9
    a(f'<path d="M{x1 + nx*o:.0f},{y1 + ny*o:.0f} L{x2 + nx*o:.0f},{y2 + ny*o:.0f}" stroke="#6b4fc3" stroke-width="4.5" stroke-dasharray="11,7" stroke-linecap="round" marker-end="url(#ah_6b4fc3)"/>')
    a(f'<path d="M{x2 - nx*o:.0f},{y2 - ny*o:.0f} L{x1 - nx*o:.0f},{y1 - ny*o:.0f}" stroke="#2e9a62" stroke-width="4.5" stroke-linecap="round" marker-end="url(#ah_2e9a62)"/>')
    if badges:
        codebadge(x1 + dx*0.4 + nx*30, y1 + dy*0.4 + ny*30, 19)
        sigmabadge(x1 + dx*0.6 - nx*30, y1 + dy*0.6 - ny*30, 19)


def spoke(x, y, r=80):
    import math
    dx, dy = x - HX, y - HY; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    duplex(HX + ux*80, HY + uy*80, x - ux*r, y - uy*r, badges=False)


def site(x, y, name, side='below'):
    a(f'<g filter="url(#sh)"><circle cx="{x}" cy="{y}" r="70" fill="white" stroke="{GREY}" stroke-width="2.5"/></g>')
    hospital(x - 12, y + 2, 0.5)
    database(x + 36, y + 14, 0.34)
    lock(x + 44, y - 46, 0.6)
    tx, ty, anc = {'below': (x, y + 108, 'middle'), 'left': (x - 84, y + 12, 'end'), 'right': (x + 84, y + 12, 'start'), 'above': (x, y - 86, 'middle')}[side]
    a(f'<text x="{tx}" y="{ty}" font-size="36" font-weight="700" fill="{INK}" text-anchor="{anc}" stroke="#f3f5f8" stroke-width="7" paint-order="stroke">{name}</text>')

sites = [(200, 390, 'RCHSD', 'below'), (370, 185, 'UCLA', 'left'), (620, 140, 'Baylor / TCH', 'above'), (880, 140, 'SickKids', 'above'), (1130, 185, 'CHU-SJ', 'right'), (1300, 390, 'LRRI', 'below')]
CY = 690
for x, y, n, sd in sites:
    spoke(x, y, 80)
duplex(HX - 40, HY + 70, HX - 40, CY - 130)
# 23andMe: its own locked node
TX, TY = 125, 650
spoke(TX, TY, 80)
# hub
a(f'<g filter="url(#sh)"><circle cx="{HX}" cy="{HY}" r="74" fill="white" stroke="{PURP}" stroke-width="4"/></g>')
chip(HX, HY - 20, 0.5)
a(f'<text x="{HX}" y="{HY + 56}" font-size="29" font-weight="700" fill="{PURP}" text-anchor="middle">UCSD</text>')
for x, y, n, sd in sites:
    site(x, y, n, sd)
a(f'<g filter="url(#sh)"><circle cx="{TX}" cy="{TY}" r="70" fill="white" stroke="{GREY}" stroke-width="2.5"/></g>')
database(TX - 14, TY + 4, 0.62)
helix(TX + 30, TY + 8, 46, 17, lw=3.4, turns=1.1)
lock(TX + 44, TY - 46, 0.6)
a(f'<text x="{TX}" y="{TY + 108}" font-size="36" font-weight="700" fill="{INK}" text-anchor="middle" stroke="#f3f5f8" stroke-width="7" paint-order="stroke">23andMe</text>')
# research cohorts node
X0, X1 = 352, 1180
a(f'<g filter="url(#sh)"><rect x="{X0}" y="{CY - 122}" width="{X1 - X0}" height="240" rx="30" fill="white" stroke="{GREY}" stroke-width="2.5"/></g>')
pill(X0 + 22, CY - 106, 'Research Cohorts', GREY, size=34, h=54)
names = ['G2MH', 'Searchlight', 'ABCD', 'HBCD', 'MoBa', 'Biobanks']
step = (X1 - X0 - 170) / (len(names) - 1)
for k, nm in enumerate(names):
    x = X0 + 80 + k * step
    database(x, CY + 12, 0.5)
    a(f'<text x="{x:.0f}" y="{CY + 98}" font-size="29" font-weight="600" fill="{INK}" text-anchor="middle">{nm}</text>')
# outputs to other technical areas
a(f'<path d="M{HX + 72},{HY + 28} C1080,{HY + 60} 1215,520 1240,{CY + 10}" fill="none" stroke="#2e9a62" stroke-width="7" stroke-linecap="round"/>')
sigmabadge(1150, 500, 20)
for k, t in enumerate(('TA2', 'TA3', 'TA4')):
    y = CY - 62 + k * 72
    a(f'<path d="M1240,{CY + 10} L1296,{y}" stroke="#2e9a62" stroke-width="5" stroke-linecap="round" marker-end="url(#ah_2e9a62)"/>')
    a(f'<rect x="1312" y="{y - 29}" width="150" height="58" rx="29" fill="white" stroke="#2e9a62" stroke-width="3" filter="url(#sh)"/>')
    a(f'<text x="1387" y="{y + 13}" font-size="38" font-weight="700" fill="#22774c" text-anchor="middle">{t}</text>')
# key
KX, KY = 45, 62
a(f'<path d="M{KX},{KY} L{KX + 90},{KY}" stroke="#6b4fc3" stroke-width="4.5" stroke-dasharray="11,7" marker-end="url(#ah_6b4fc3)"/>')
codebadge(KX + 45, KY - 28, 18)
a(f'<text x="{KX + 108}" y="{KY + 12}" font-size="34" font-weight="700" fill="{INK}">Code</text>')
a(f'<path d="M{KX + 90},{KY + 70} L{KX},{KY + 70}" stroke="#2e9a62" stroke-width="4.5" marker-end="url(#ah_2e9a62)"/>')
sigmabadge(KX + 45, KY + 42, 18)
a(f'<text x="{KX + 108}" y="{KY + 82}" font-size="34" font-weight="700" fill="{INK}">Results</text>')
a('</svg>')
html = '<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:white}</style></head><body>' + ''.join(S) + '</body></html>'
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out)
