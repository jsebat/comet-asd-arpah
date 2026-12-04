# Panel A of Figure 1 (Jon 2026-11-25, v4): height trajectories by BMI tail in five genotype groups, real curve fits (no points).
# Curves: lifespan_height_by_sex/genotype/geno_height_curves.csv (98_height_bmi_curves_by_genotype.R on the Sacks v2 main run),
# drawn only where >= 5 people of that group and tail lie within +/- 5 years ('support').
# Significance marks: CNV x BMI vs controls within age band (main_with_ukbb_bmi_slope_by_band.csv, v13 main):
#   16p11.2 del 2-9 y P 0.012 (*), 16p11.2 dup 2-9 y P 5e-6 (***); all other genotype x band tests P > 0.1.
# Exec'd inside the compact Figure 1 namespace (a(), INK, HI, LO, FT, FL, LM, STRIP, os, HERE).
import csv as _csv, math as _m
_rows = list(_csv.DictReader(open(os.path.join(HERE, 'lifespan_height_by_sex', 'genotype_k4', 'geno_height_curves.csv'), encoding='utf-8')))
# Controls: joint model (BMI paper Fig. 1a model, 100_height_bmi_model_curves_by_group.R) at BMI Z +/-1.159, which keeps the adult decline
# of the high-BMI curve; carriers keep their per-group curve fits (98, k = 4).
_TMAP = {'high': 'BMI ≥ 70th centile', 'low': 'BMI ≤ 30th centile'}
# 2026-11-25 (Sacks session, group_model_d): per-BMI-group model (bottom 30 / middle 40 / top 30%), age smooth by group, fixed knots;
# removes the hump the linear-in-BMI model put on the low-BMI curve.
_mod = [dict(group='Controls', tail=_TMAP[r['tail']], age=r['age'], fit=r['fit'], lo=r['lo'], hi=r['hi'], support='TRUE', n=r['n_controls'])
        for r in _csv.DictReader(open(os.path.join(HERE, 'lifespan_height_by_sex', 'model', 'ctl99_group_model_d.csv'), encoding='utf-8')) if r['kind'] == 'group_model']
_rows = [r for r in _rows if r['group'] != 'Controls'] + _mod
_asd = list(_csv.DictReader(open(os.path.join(HERE, 'lifespan_height_by_sex', 'asd', 'asd_height_curves.csv'), encoding='utf-8')))
# Idiopathic ASD (SSC probands, children only; 99_height_bmi_curves_asd.R): observed to age 18. Adult part PROJECTED (Jon 2026-11-25):
# the control curve plus the ASD-minus-control difference at age 18, drawn dashed, no CI.
A_END = 18.0
_ctl = {(r['tail'], float(r['age'])): float(r['fit']) for r in _rows if r['group'] == 'Controls'}
_obs = [dict(r, group='ASD') for r in _asd if r['group'] == 'ASD' and float(r['age']) <= A_END]
_d18 = {t: [float(r['fit']) for r in _obs if r['tail'] == t and float(r['age']) == A_END][0] - _ctl[(t, A_END)] for t in {r['tail'] for r in _obs}}
_proj = [dict(group='ASD_proj', tail=t, age=str(ag), fit=str(f + _d18[t]), lo='', hi='', support='FALSE', n='0')
         for (t, ag), f in sorted(_ctl.items()) if ag >= A_END]
_rows = _rows + _obs + _proj
# Jon 2026-11-25: NO pooled model ("don't force trajectories to be similar"). Every group is its own separate fit: controls = per-BMI-group
# fixed-knot model on controls only (group_model_d); CNVs = 98 per-group gam(s(log age), k = 4); autism = 99 per-group fit (SSC probands).
# "Airbrush" for the schematic: the plotted fit, lo and hi are smoothed with a Gaussian kernel on log(age) (display only, sd 0.15 log units)
# for every group except controls (already smooth); this removes small wiggles without pulling any group toward another.
def _airbrush(rows, sd=0.15):
    from collections import defaultdict
    by = defaultdict(list)
    for r in rows: by[(r['group'], r['tail'])].append(r)
    out = []
    for (g, t), rs in by.items():
        rs = sorted(rs, key=lambda r: float(r['age']))
        if g in ('Controls', 'ASD', 'ASD_proj'):   # already smooth; autism kept exact so it meets its projection
            out += rs; continue
        la = [_m.log(float(r['age'])) for r in rs]
        new = []
        for i, r in enumerate(rs):
            w = [_m.exp(-0.5 * ((la[k] - la[i]) / sd) ** 2) for k in range(len(rs))]
            r2 = dict(r)
            for col in ('fit', 'lo', 'hi'):
                if r[col] not in ('', None):
                    r2[col] = str(sum(wk * float(rk[col]) for wk, rk in zip(w, rs)) / sum(w))
            new.append(r2)
        out += new
    return out
_rows = _airbrush(_rows)
GROUPS = [('Controls', 'Controls'), ('ASD', 'Idiopathic ASD'), ('16p11.2 del', '16p11.2 deletion'), ('16p11.2 dup', '16p11.2 duplication'),
          ('22q11.2 del', '22q11.2 deletion'), ('22q11.2 dup', '22q11.2 duplication')]
SIG = {'ASD': (3, 10, '*'), '16p11.2 del': (3, 10, '*'), '16p11.2 dup': (3, 10, '***')}
NG = {}
for r in _rows:
    NG[r['group']] = NG.get(r['group'], 0) + (int(r['n']) if float(r['age']) == 2.0 else 0)
a(f'<g transform="translate({LM},0)">')
a(f'<rect x="14" y="10" width="1672" height="{STRIP - 14}" rx="26" fill="url(#pd)"/>')
a(f'<text x="40" y="54" font-size="{FT}" font-weight="700" fill="{INK}">Genetic and metabolic modifiers of trajectories across the lifespan</text>')
a(f'<text x="40" y="90" font-size="{FL - 4}" fill="{INK}">Real trajectories from preliminary results on scheme 3 (growth by BMI; curve fits, ages 3–73)'
  f'<tspan dx="40" font-weight="700">*</tspan><tspan> effect of BMI on trajectory differs from controls</tspan></text>')
A0, A1 = 3, 73
lx = lambda age, x0, x1: x0 + (_m.log(age) - _m.log(A0)) / (_m.log(A1) - _m.log(A0)) * (x1 - x0)
YMIN, YMAX = -2.2, 1.0
def card(x, y, w, h, g, title):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="white" stroke="#c9d3dd" stroke-width="2" filter="url(#sh)"/>')
    a(f'<text x="{x + w / 2:.0f}" y="{y + 32}" font-size="{FL - 4}" font-weight="700" fill="{INK}" text-anchor="middle">{title}</text>')
    x0, x1, yb, yt = x + (58 if g == 'Controls' else 40), x + w - 14, y + h - 40, y + 46
    ly = lambda z: yb - (min(max(z, YMIN), YMAX) - YMIN) / (YMAX - YMIN) * (yb - yt)
    if g == 'Controls':
        a(f'<text x="{x + 18}" y="{(yt + yb) / 2:.0f}" font-size="{FL - 6}" fill="#5c6b7a" text-anchor="middle" transform="rotate(-90 {x + 18} {(yt + yb) / 2:.0f})">outcome (Z)</text>')  # Jon 2026-11-26: generic labels (outcome = height here)
    if g in SIG:
        s0, s1, star = SIG[g]
        a(f'<rect x="{lx(s0, x0, x1):.1f}" y="{yt:.0f}" width="{lx(s1, x0, x1) - lx(s0, x0, x1):.1f}" height="{yb - yt:.0f}" fill="#efe6c8" fill-opacity=".55"/>')
        a(f'<text x="{(lx(s0, x0, x1) + lx(s1, x0, x1)) / 2:.1f}" y="{yt + 26:.0f}" font-size="{FL}" font-weight="700" fill="{INK}" text-anchor="middle">{star}</text>')
    a(f'<line x1="{x0}" y1="{ly(0):.1f}" x2="{x1}" y2="{ly(0):.1f}" stroke="#7f8c99" stroke-width="1.6" stroke-dasharray="6,5"/>')
    a(f'<path d="M{x0},{yt - 4} L{x0},{yb} L{x1},{yb}" fill="none" stroke="#5c6b7a" stroke-width="2"/>')
    for ag in (5, 20, 60):
        px = lx(ag, x0, x1)
        a(f'<line x1="{px:.1f}" y1="{yb}" x2="{px:.1f}" y2="{yb + 6}" stroke="#5c6b7a" stroke-width="2"/>')
        a(f'<text x="{px:.1f}" y="{yb + 27}" font-size="{FL - 7}" fill="#5c6b7a" text-anchor="middle">{ag}</text>')
    for zt in (-2, -1, 0, 1):
        if YMIN <= zt <= YMAX:
            a(f'<text x="{x0 - 7}" y="{ly(zt) + 7:.1f}" font-size="{FL - 8}" fill="#5c6b7a" text-anchor="end">{zt:+d}</text>' if zt else
              f'<text x="{x0 - 7}" y="{ly(zt) + 7:.1f}" font-size="{FL - 8}" fill="#5c6b7a" text-anchor="end">0</text>')
    if g == 'ASD':
        a(f'<text x="{x1 - 4}" y="{ly(-1.75):.0f}" font-size="{FL - 8}" font-style="italic" fill="#5c6b7a" text-anchor="end">adults: projected</text>')
    if g == 'Controls':
        for j, (lab, col) in enumerate((('high modifier', HI), ('low modifier', LO))):  # Jon 2026-11-26: modifier = BMI here
            yk = ly(-1.25) + j * 30
            a(f'<line x1="{x0 + 14}" y1="{yk:.0f}" x2="{x0 + 42}" y2="{yk:.0f}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>')
            a(f'<text x="{x0 + 50}" y="{yk + 8:.0f}" font-size="{FL - 7}" font-weight="700" fill="{col}">{lab}</text>')
    for tail, col in (('BMI ≥ 70th centile', HI), ('BMI ≤ 30th centile', LO)):
        ALL = [r for r in _rows if r['group'] == g and r['tail'] == tail and float(r['age']) >= A0]
        R = [r for r in ALL if r['support'] in ('TRUE', 'True', 'true')]
        # CI band only where the data support the fit; the fitted line is drawn continuously across gaps (Jon 2026-11-25)
        runs, cur = [], [R[0]] if R else []
        for r0, r1 in zip(R, R[1:]):
            step = 0.5 if float(r0['age']) >= 20 else 0.25
            if float(r1['age']) - float(r0['age']) > step + 1e-6: runs.append(cur); cur = []
            cur.append(r1)
        if cur: runs.append(cur)
        sup = [float(r['age']) for r in R]
        L = [r for r in ALL if sup and min(sup) <= float(r['age']) <= max(sup)]
        if L:
            # Jon 2026-11-25: band also drawn continuously across data gaps ("airbrush the white break")
            hi = [(lx(float(r['age']), x0, x1), ly(float(r['hi']))) for r in L]
            lo = [(lx(float(r['age']), x0, x1), ly(float(r['lo']))) for r in L]
            a('<path d="M' + ' L'.join(f'{px:.1f},{py:.1f}' for px, py in hi) + ' L' + ' L'.join(f'{px:.1f},{py:.1f}' for px, py in lo[::-1]) + f' Z" fill="{col}" fill-opacity=".13" stroke="none"/>')
            a('<path d="M' + ' L'.join(f'{lx(float(r["age"]), x0, x1):.1f},{ly(float(r["fit"])):.1f}' for r in L) + f'" fill="none" stroke="{col}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')
        if g == 'ASD':
            P = [r for r in _rows if r['group'] == 'ASD_proj' and r['tail'] == tail]
            a('<path d="M' + ' L'.join(f'{lx(float(r["age"]), x0, x1):.1f},{ly(float(r["fit"])):.1f}' for r in P) + f'" fill="none" stroke="{col}" stroke-width="4" stroke-dasharray="9,7" stroke-linecap="round"/>')
CW, GAPX, X0 = 266, 10, 30
for i, (g, title) in enumerate(GROUPS):  # six groups
    card(X0 + i * (CW + GAPX), 106, CW, STRIP - 122, g, title)
a('</g>')
