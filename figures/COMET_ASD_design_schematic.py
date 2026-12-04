import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams['font.family'] = 'Arial'
out = sys.argv[1]

INK = '#1b2a3a'
GREY = ('#eef1f4', '#8a96a3')
TITLE = {'#8a96a3': '#3d4a57'}
BLUE = ('#e3eefa', '#2f6db3')
ORNG = ('#fdeee0', '#c96a12')
GREEN = ('#e5f3ea', '#2e8b57')
PURP = ('#efeaf7', '#6b4fa3')

fig = plt.figure(figsize=(7.5, 5.0), dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 15); ax.set_ylim(0, 10); ax.axis('off')


def box(x, y, w, h, col, title=None, body=None, tsize=7.6, bsize=6.6, bold_body=False, align='center'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.18',
                                fc=col[0], ec=col[1], lw=1.1))
    cx = x + w / 2 if align == 'center' else x + 0.15
    if title and body:
        ax.text(cx, y + h - 0.2, title, ha=align, va='top', fontsize=tsize, fontweight='bold', color=TITLE.get(col[1], col[1]))
        ax.text(cx, y + h - 0.2 - 0.34, body, ha=align, va='top', fontsize=bsize, color=INK, linespacing=1.25)
    elif title:
        ax.text(cx, y + h / 2, title, ha=align, va='center', fontsize=tsize, fontweight='bold', color=col[1])


def arrow(x1, y1, x2, y2, col=INK, lw=1.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=8,
                                 color=col, lw=lw, shrinkA=0, shrinkB=0))


def band(y, h, label, col):
    ax.add_patch(FancyBboxPatch((0.15, y), 0.75, h, boxstyle='round,pad=0.02,rounding_size=0.15',
                                fc=col[1], ec='none'))
    ax.text(0.525, y + h / 2, label, rotation=90, ha='center', va='center', fontsize=7.4,
            fontweight='bold', color='white')


# left phase bands
band(3.0, 6.8, 'Stage 1 — Discovery from existing data (Year 1)', GREY)
band(0.25, 2.15, 'Stage 2 — Validation', GREEN)

X0, X1 = 1.1, 14.85
W = X1 - X0

# Row A: data sources
yA, hA = 8.45, 1.35
wA = (W - 0.4) / 3
box(X0, yA, wA, hA, GREY, 'EHR at six clinical sites',
    'Structured fields first (Months 0–6);\nAI-extracted notes added (Months 6–18)')
box(X0 + wA + 0.2, yA, wA, hA, GREY, 'Research cohorts and biobanks',
    'SSC, SPARK, G2MH, Simons VIP,\nSearchlight, UK Biobank (genomes)')
box(X0 + 2 * (wA + 0.2), yA, wA, hA, GREY, '23andMe',
    'Adult carriers; genotype and\nhealth surveys')
ax.text(X0 + W / 2, yA - 0.1, 'Analysis code runs at each site; only aggregate results leave',
        ha='center', va='top', fontsize=6.3, style='italic', color='#5b6b7a')

# Row B: define groups
yB, hB = 6.45, 1.2
wB = (W - 0.6) / 4
labels = [
    ('Genetic groups', 'CNV and single-gene carriers;\ntested without a finding; untested'),
    ('At-risk groups', 'Sleep, growth and obesity,\nepilepsy'),
    ('Comparison groups', 'Factor-matched\nnon-autistic people'),
    ('Held-out data', 'Sites and cohorts set aside\nfor Month 12 validation'),
]
for i, (t, b) in enumerate(labels):
    box(X0 + i * (wB + 0.2), yB, wB, hB, PURP, t, b)
ax.text(X0, yB + hB + 0.1, 'Month 3: define groups and check balance (sex, race, income, support needs, communication)',
        ha='left', va='bottom', fontsize=6.5, fontweight='bold', color=PURP[1])

# Row C: two parallel arms
yC, hC = 4.75, 1.2
wC = (W - 0.3) / 2
box(X0, yC, wC, hC, BLUE, 'Gene-first arm',
    'Genotype held fixed; modifiers vary\n→ gene × modifier interactions on trajectories')
box(X0 + wC + 0.3, yC, wC, hC, ORNG, 'Phenotype-first arm',
    'Idiopathic autism and developmental and cognitive\noutcomes; genotype is a stratifier, not the start')
arrow(X0 + wB / 2, yB - 0.05, X0 + wB / 2, yC + hC + 0.05)
arrow(X0 + 1.5 * wB + 0.2, yB - 0.05, X1 - wC / 2 - 1.2, yC + hC + 0.05)
arrow(X0 + 2.5 * wB + 0.4, yB - 0.05, X0 + wC - 0.6, yC + hC + 0.05)
arrow(X0 + 2.5 * wB + 0.4, yB - 0.05, X1 - wC / 2 + 0.4, yC + hC + 0.05)

# Row D: shared joint model
yD, hD = 3.0, 1.2
box(X0, yD, W, hD, GREY, 'Longitudinal trajectories and joint interaction model (both arms)',
    'Comorbidities × genetics × exposures, nonlinear and time-dependent; causal designs: sibling comparison,\n'
    'target-trial emulation, negative controls.  Month 6: three schemes vs. non-autistic comparators, five or more candidate markers')
arrow(X0 + wC / 2, yC - 0.05, X0 + wC / 2, yD + hD + 0.05)
arrow(X1 - wC / 2, yC - 0.05, X1 - wC / 2, yD + hD + 0.05)

# Row E: validation + outputs
yE, hE = 0.25, 2.15
wE1 = 4.1
box(X0, yE, wE1, hE, GREEN, 'Retrospective validation',
    'Month 12: three or more markers\nvalidated in held-out sites,\n23andMe and biobanks', align='left')
wE2 = 5.2
box(X0 + wE1 + 0.2, yE, wE2, hE, GREEN, 'Prospective validation study',
    'Gold-standard assessments; autistic and\nmatched non-autistic participants;\npre-registered plan. Baseline by Month 12,\nfollow-up Year 2; interaction sets\nvalidated Years 3 and 4', align='left')
wE3 = W - wE1 - wE2 - 0.4
box(X1 - wE3, yE, wE3, hE, GREY, 'Program outputs',
    'Trajectory definitions and\ninteraction sets → TA2, TA3\nMeasurement gaps → TA4\nTA4 measures in from Year 2', align='left')
arrow(X0 + wE1 / 2, yD - 0.05, X0 + wE1 / 2, yE + hE + 0.05)
arrow(X0 + wE1 + 0.2 + wE2 / 2, yD - 0.05, X0 + wE1 + 0.2 + wE2 / 2, yE + hE + 0.05)
arrow(X0 + wE1 + 0.2 + wE2 + 0.02, yE + hE / 2, X1 - wE3 - 0.02, yE + hE / 2)
fig.savefig(out, dpi=300, facecolor='white')
print('saved', out)
