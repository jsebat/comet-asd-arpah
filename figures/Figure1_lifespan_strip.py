# Panel A strip of Figure 1 (exec'd inside the compact Figure 1 namespace: a(), pill(), child(), INK, HI, LO, FT, FL, LM, STRIP ...).
# Real curves: non-carrier controls, height Z by BMI tail (>= 70th vs <= 30th centile), females and males, ages 2-73.
import csv as _csv, math as _m
_rows = [r for r in _csv.DictReader(open(os.path.join(HERE, 'lifespan_height_by_sex', 'sacks96_model', 'ctl96_model_curves_height.csv'), encoding='utf-8')) if float(r['age']) >= 3]   # model-based curves (Sacks 96: BMI Z +/-1.16, same model as the BMI-effect-by-age panel), from age 3
_n = {}
for r in _rows:
    pass
NTOT = 55852
a(f'<g transform="translate({LM},0)">')
a(f'<rect x="14" y="10" width="1672" height="{STRIP - 14}" rx="26" fill="url(#pd)"/>')
a(f'<text x="40" y="58" font-size="{FT}" font-weight="700" fill="{INK}">Across the</text>')
a(f'<text x="40" y="96" font-size="{FT}" font-weight="700" fill="{INK}">lifespan</text>')
_txt = [('Controls (n = 55,852):', 400), ('SSC, Simons VIP,', 400), ('UK Biobank', 400),
        ('High BMI:', 700), ('taller as a child', 400), ('(boys = girls),', 400), ('shorter as an adult', 400), ('(women > men)', 400)]
for i, (t, wgt) in enumerate(_txt):
    a(f'<text x="40" y="{132 + i * 25 + (8 if i >= 3 else 0)}" font-size="{FL - 3}" font-weight="{wgt}" fill="{INK}">{t}</text>')
AGES = [3, 5, 10, 20, 40, 70]
lx = lambda age, x0, x1: x0 + (_m.log(age) - _m.log(2.8)) / (_m.log(73) - _m.log(2.8)) * (x1 - x0)
YMIN, YMAX = -0.35, 0.75
def card(x, y, w, h, sex, title):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="white" stroke="#c9d3dd" stroke-width="2" filter="url(#sh)"/>')
    a(f'<text x="{x + 20}" y="{y + 36}" font-size="{FL}" font-weight="700" fill="{INK}">{title}</text>')
    x0, x1, yb, yt = x + 84, x + w - 128, y + h - 46, y + 52
    ly = lambda z: yb - (z - YMIN) / (YMAX - YMIN) * (yb - yt)
    a(f'<rect x="{lx(19, x0, x1):.0f}" y="{yt - 4:.0f}" width="{x1 - lx(19, x0, x1):.0f}" height="{yb - yt + 4:.0f}" fill="#eef2f6"/>')
    a(f'<text x="{(lx(19, x0, x1) + x1) / 2:.0f}" y="{yb - 10:.0f}" font-size="{FL - 6}" font-weight="600" fill="#5c6b7a" text-anchor="middle">adult</text>')
    a(f'<text x="{(x0 + lx(19, x0, x1)) / 2:.0f}" y="{yb - 10:.0f}" font-size="{FL - 6}" font-weight="600" fill="#5c6b7a" text-anchor="middle">child</text>')
    a(f'<line x1="{x0}" y1="{ly(0):.1f}" x2="{x1}" y2="{ly(0):.1f}" stroke="#7f8c99" stroke-width="2" stroke-dasharray="7,6"/>')
    a(f'<path d="M{x0},{yt - 6} L{x0},{yb} L{x1 + 10},{yb}" fill="none" stroke="#5c6b7a" stroke-width="2.5"/>')
    for ag in AGES:
        px = lx(ag, x0, x1)
        a(f'<line x1="{px:.1f}" y1="{yb}" x2="{px:.1f}" y2="{yb + 7}" stroke="#5c6b7a" stroke-width="2"/>')
        a(f'<text x="{px:.1f}" y="{yb + 30}" font-size="{FL - 6}" fill="#5c6b7a" text-anchor="middle">{ag}</text>')
    a(f'<text x="{x1 + 18}" y="{yb + 30}" font-size="{FL - 5}" font-weight="600" fill="#5c6b7a">age</text>')
    for zt in (0, 0.5):
        a(f'<text x="{x0 - 10}" y="{ly(zt) + 8:.1f}" font-size="{FL - 6}" fill="#5c6b7a" text-anchor="end">{zt:+.1f}</text>' if zt else
          f'<text x="{x0 - 10}" y="{ly(zt) + 8:.1f}" font-size="{FL - 6}" fill="#5c6b7a" text-anchor="end">0</text>')
    a(f'<text x="{x + 20}" y="{(yt + yb) / 2:.0f}" font-size="{FL - 6}" fill="#5c6b7a" text-anchor="middle" transform="rotate(-90 {x + 20} {(yt + yb) / 2:.0f})">height (SD)</text>')
    for tail, col, lab in (('BMI ≥ 70th centile', HI, 'high BMI'), ('BMI ≤ 30th centile', LO, 'low BMI')):
        pts = [(lx(float(r['age']), x0, x1), ly(min(max(float(r['fit']), YMIN), YMAX))) for r in _rows if r['sex'] == sex and r['tail'] == tail]
        lo = [(lx(float(r['age']), x0, x1), ly(min(max(float(r['lo']), YMIN), YMAX))) for r in _rows if r['sex'] == sex and r['tail'] == tail]
        hi = [(lx(float(r['age']), x0, x1), ly(min(max(float(r['hi']), YMIN), YMAX))) for r in _rows if r['sex'] == sex and r['tail'] == tail]
        band = 'M' + ' L'.join(f'{px:.1f},{py:.1f}' for px, py in hi) + ' L' + ' L'.join(f'{px:.1f},{py:.1f}' for px, py in lo[::-1]) + ' Z'
        a(f'<path d="{band}" fill="{col}" fill-opacity=".10" stroke="none"/>')
        a('<path d="M' + ' L'.join(f'{px:.1f},{py:.1f}' for px, py in pts) + f'" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        ex, ey = pts[-1]
        a(f'<text x="{ex + 12:.0f}" y="{ey + 9:.0f}" font-size="{FL - 4}" font-weight="700" fill="{col}">{lab}</text>')
card(300, 22, 685, STRIP - 38, 'female', 'Girls and women')
card(1000, 22, 685, STRIP - 38, 'male', 'Boys and men')
a('</g>')
