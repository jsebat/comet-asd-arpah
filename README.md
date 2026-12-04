# COMET-ASD

**Clinical Outcomes, Modifiers and Evolving Trajectories in Autism.** A proposal to ARPA-H SPECTRA
Technical Area 1 (multi-factor analysis and trajectory identification), led by the Sebat lab at UC San Diego with
partners at UCLA, Rady Children's Hospital San Diego, Family Health Centers of San Diego, Baylor College of Medicine and
Texas Children's Hospital, SickKids, CHU Sainte-Justine and 23andMe.

This repository is where COMET-ASD releases its code, model specifications and deliverables. It holds **no
participant-level data**.

## The concept

Autistic children follow very different developmental paths, and the common medical conditions that travel with autism
shape those paths. COMET-ASD asks how three of them (epilepsy, disrupted sleep, and obesity and altered growth) combine
with genetic, health and environmental factors to change a child's development and clinical outcome, and which of those
factors can be acted on.

- **Three trajectory schemes, one per condition.** Each scheme defines at least three divergent paths from infancy to
  adulthood: epilepsy, sleep, and metabolism and growth.
- **Genes as the anchor.** Each scheme runs in two arms. The gene-first arm studies carriers of copy number variants and
  single-gene disorders, where effects are larger and more uniform. The phenotype-first arm tests whether what is found
  there holds in idiopathic autism.
- **Many data sources, one workflow.** Research cohorts, electronic health records at six clinical sites, biobanks and
  wearable recordings are analysed with the same code. Patient-level records stay inside each site; only results leave.
- **A joined model.** The three conditions affect one another (obesity affects sleep, sleep affects seizures), so the
  schemes are joined on their shared factors into one model that identifies which factors drive a child's outcome, and
  at which ages.

Every model follows the same four steps:

1. **Build.** Fit each scheme in data in hand and freeze the specification.
2. **Expand and test.** Test the frozen model in newly extracted clinical records; add genes, factors and adult outcomes.
3. **Prospective sampling.** Follow a core sample for 12 months so that every factor, treatment received and outcome is
   measured in the same person, and test the frozen models on outcomes that have not yet happened.
4. **Causal inference.** Ask whether each factor is a cause or a marker, and nominate drivers and responder subgroups.

## Planned structure of this repository

COMET-ASD hands its results to the other SPECTRA technical areas (TAs) and to the program's independent evaluators. The
layout below follows those handoffs. Folders marked *planned* hold a README only; they will be filled as each milestone
is reached, and their formats will be agreed with the receiving TA.

| Folder | What it will hold | Goes to | Status |
|---|---|---|---|
| [`spec/`](spec/) | Model specifications, frozen and committed before held-out data are opened | Independent evaluators | in use |
| [`schemes/`](schemes/) | For each scheme (`epilepsy/`, `sleep/`, `growth/`) and the joined model (`joined/`): the model code, trajectory definitions with their uncertainty, marker sets, and definitions that did not hold | TA2 | planned |
| [`strata/`](strata/) | For each trajectory: the nominated driver, the subgroup in which it acts and its expected effect | TA3 | planned |
| [`gaps/`](gaps/) | Yearly statement of measurement gaps | TA4 | planned |
| [`extraction/`](extraction/) | Pipeline that extracts clinical variables from health records, and its chart-review benchmark | Clinical sites, TA2 | planned |
| [`reproduce/`](reproduce/) | What an evaluator needs to reproduce a scheme: held-out participant lists, instructions for running inside a site, and a synthetic dataset | Independent evaluators | planned |
| [`analysis/`](analysis/), [`figures/`](figures/) | Code for the preliminary results in the solution summary (figures are in the solution summary, not here) | Reviewers | in use |

When each handoff is due, as stated in the solution summary:

| When | Handoff |
|---|---|
| Month 3 | Balance table across cohorts |
| Month 6 | Three schemes to TA2 and TA3 |
| Month 12 | Markers tested in held-out data |
| Year 1, then yearly | Provisional strata to TA3; measurement-gap statement to TA4 |
| From Month 18, every 6 months | An expanded scheme, with the definitions that did not hold |
| By Year 2 | A scheme reproduced from this code by the program's independent evaluators |
| By Year 4 | Intervention-ready strata to TA3 |

## What is here now

The code and figures behind the preliminary results, the frozen specification of the first model, and the datasets and
sample sizes used. See [PRELIMINARY_RESULTS.md](PRELIMINARY_RESULTS.md).

## Data

Participant-level data are controlled and are never placed in this repository. Models are run where the data live (on
approved research systems or inside each hospital), and only code, specifications and summary results are released here.
How to request each dataset is listed in [PRELIMINARY_RESULTS.md](PRELIMINARY_RESULTS.md#data-access).
