# Figure 1B study design (Jon 2026-11-26): four numbered steps as columns, with the gene-first and phenotype-first arms as two lanes
# running through every step: 1 model data in hand; 2 extend factors and add long-term adult outcomes; 3 held-out validation;
# 4 prospective sampling of longitudinal data; hand-off to TA2-TA4 at the right.
# Exec'd by build_Figure1_v6.py inside the scaled study-design group (coordinates 0-1700 x 0-392, helpers from the compact figure).
GY, PY, LH = 164, 300, 112          # lane centres and height
LX0, LX1 = 214, 1580                # lanes span the four step columns
COLS = [(214, 610, '1  Early trajectories', 'from data in hand'), (610, 960, '2  Expand and extend', 'new factors and data'),
        (960, 1225, '3  Held-out', 'validation'), (1225, 1580, '4  Prospective', 'sampling')]
a(f'<rect x="14" y="10" width="1672" height="{BOTH - 14}" rx="26" fill="url(#pd)"/>')
# lanes
for yc, col, cl in [(GY, BLUE, BLUE_L), (PY, ORNG, ORNG_L)]:
    a(f'<rect x="{LX0}" y="{yc - LH / 2}" width="{LX1 - LX0}" height="{LH}" rx="22" fill="{cl}" stroke="{col}" stroke-width="3"/>')
# step headers and column separators (chevrons on the lanes)
for i, (x0, x1, t, t2) in enumerate(COLS):
    a(f'<text x="{x0 + 14}" y="46" font-size="{FT - 4}" font-weight="700" fill="{INK}">{t}</text>')
    a(f'<text x="{x0 + 50}" y="{46 + 29}" font-size="{FT - 6}" font-weight="700" fill="{INK}">{t2}</text>')
    if i:
        for yc, col in [(GY, BLUE), (PY, ORNG)]:
            a(f'<path d="M{x0 - 10},{yc - LH / 2 + 8} L{x0 + 6},{yc} L{x0 - 10},{yc + LH / 2 - 8}" fill="none" stroke="{col}" stroke-width="4" stroke-linejoin="round" stroke-opacity=".7"/>')
# data sources and model at the far left, forking into the two lanes
a(f'<g filter="url(#sh)"><circle cx="56" cy="96" r="24" fill="white" stroke="#5c6b7a" stroke-width="2.5"/></g>')
hospital(56, 100, 0.26)
a(f'<g filter="url(#sh)"><circle cx="118" cy="96" r="24" fill="white" stroke="#5c6b7a" stroke-width="2.5"/></g>')
helix(118, 96, 32, 12, lw=3.2, turns=1.1)
database(87, 196, 0.95)
chip(87, 318, 0.62)
arrow('M87,250 L87,282', '#5c6b7a', 5)
arrow(f'M128,300 C170,300 165,{GY} 206,{GY}', '#5c6b7a', 5)
arrow(f'M128,322 C170,322 170,{PY} 206,{PY}', '#5c6b7a', 5)
# lane labels
for yc, col, name in [(GY, BLUE, 'Gene first'), (PY, ORNG, 'Phenotype first')]:
    w = len(name) * 14.2 + 24
    a(f'<rect x="{LX0 + 12}" y="{yc - LH / 2 + 8}" width="{w:.0f}" height="34" rx="17" fill="{col}"/>')
    a(f'<text x="{LX0 + 24}" y="{yc - LH / 2 + 32}" font-size="{FL - 4}" font-weight="700" fill="white">{name}</text>')
# 1 model data in hand: carriers (gene first) / autistic children (phenotype first), diverging trajectories
helix(LX0 + 40, GY + 22, 48, 18, lw=4)
for dx, h, sk, sh in [(-16, 34, SKINS[3], ORNG), (2, 40, SKINS[0], ORNG_D), (20, 32, SKINS[2], '#f2a65e')]:
    child(LX0 + 46 + dx, PY + 50, h, sh, sk)
for yc, col, skins, shirts in [(GY, BLUE, (SKINS[0], SKINS[2], SKINS[4]), (BLUE, '#7f93a8', BLUE_D)), (PY, ORNG, (SKINS[1], SKINS[0], SKINS[3]), (ORNG, '#9aa8b6', ORNG_D))]:
    for (x, y), c in zip(fan(LX0 + 112, yc + 14, LX0 + 330, 26, col), (col, '#9aa8b6', col)):
        a(f'<circle cx="{x}" cy="{y}" r="8" fill="{c}"/>')
# 2 extend: new factors (scheme badges) and adults
for yc, col in [(GY, BLUE), (PY, ORNG)]:
    for k, kind in enumerate(('bolt', 'moon', 'scale')):   # Jon 2026-11-30: three scheme badges (milestones badge removed)
        badge4(663 + k * 46, yc + 14, kind, col, r=18)
    a(f'<text x="{640 + 69}" y="{yc + 52}" font-size="{FL - 9}" font-weight="700" fill="{col}" text-anchor="middle">{'+ factors, new disorders' if col == BLUE else '+ factors'}</text>')
    for k, (h, sk) in enumerate([(64, SKINS[1]), (70, SKINS[0]), (62, SKINS[3])]):
        child(838 + k * 40, yc + 50, h, '#6b7c8f' if k != 1 else col, sk)
    a(f'<text x="878" y="{yc + 70 - LH / 2 - 8 + LH - 4}" font-size="1" fill="none"> </text>')
a(f'<text x="785" y="{PY + LH / 2 + 26}" font-size="{FL - 7}" font-weight="600" fill="{INK}" text-anchor="middle">+ adult outcomes (biobanks, 23andMe)</text>')
# 3 held-out validation: data rows with a dashed held-out block and a check
for yc, col in [(GY, BLUE), (PY, ORNG)]:
    for r in range(4):
        yy = yc - 30 + r * 18
        held = r == 3
        a(f'<rect x="1000" y="{yy}" width="130" height="13" rx="4" fill="{"white" if held else "#dfe5eb"}" '
          f'stroke="{GREEN if held else "#9aa8b6"}" stroke-width="{2.5 if held else 1.5}"{" stroke-dasharray=\"6,4\"" if held else ""}/>')
    check(1172, yc + 8, 20)
a(f'<text x="1092" y="{PY + LH / 2 + 26}" font-size="{FL - 7}" font-weight="600" fill="{INK}" text-anchor="middle">held-out cohorts</text>')
# 4 prospective sampling: repeat visits of the same child
for yc, col, sk in [(GY, BLUE, SKINS[2]), (PY, ORNG, SKINS[0])]:
    for i, x in enumerate((1290, 1350, 1410, 1470)):
        a(f'<circle cx="{x}" cy="{yc + 4}" r="9" fill="{GREEN}"/>')
        if i: a(f'<line x1="{x - 51}" y1="{yc + 4}" x2="{x - 9}" y2="{yc + 4}" stroke="{GREEN}" stroke-width="4"/>')
    child(1530, yc + 48, 56, col, sk)
a(f'<text x="1380" y="{PY + LH / 2 + 26}" font-size="{FL - 7}" font-weight="600" fill="{INK}" text-anchor="middle">repeat visits, existing cohorts</text>')
# hand-off
for i, t in enumerate(('TA2', 'TA3', 'TA4')):
    yy = 128 + i * 66
    arrow(f'M1584,{GY if i == 0 else (PY if i == 2 else (GY + PY) / 2)} L1600,{yy + 22}', GREEN, 3)
    a(f'<rect x="1602" y="{yy}" width="74" height="44" rx="22" fill="white" stroke="{GREEN}" stroke-width="3" filter="url(#sh)"/>')
    a(f'<text x="1639" y="{yy + 31}" font-size="{FL - 4}" font-weight="700" fill="{GREEN_D}" text-anchor="middle">{t}</text>')
