# Preliminary results: code, datasets and sample sizes

Analysis and figure code behind the preliminary results in the COMET-ASD solution summary (ARPA-H SPECTRA Technical
Area 1). It is released so that the results can be reproduced independently. For the project as a whole and the planned
layout of this repository, see [README.md](README.md).

This repository holds code and the frozen model specification only. It holds **no participant-level data**, and no figures or
result tables: the figures appear in the solution summary, and the scripts regenerate them from the source data.

## Datasets and sample sizes

Numbers are those used in the solution summary (cohort table and figure legends).

### Gene-first cohorts

| Dataset | Participants | Used for |
|---|---|---|
| Genes to Mental Health (G2MH) network | 1,403 carriers of 16p11.2 or 22q11.2 CNVs; 204 with sleep recordings (123 of them carriers) | Growth, BMI, head circumference, cognition (Penn CNB), SRS, Vineland, sleep |
| Simons Searchlight and Simons VIP (v14) | 6,156 carriers of 145 CNV and single-gene disorders; 2,534 with a sleep questionnaire | Seizures, growth, Vineland, SCQ, SRS, sleep |
| Dup15q natural history study (**UCLA**) | 150 children with Dup15q syndrome (90 cross-sectional, 60 longitudinal); 50 with sleep EEG | Epilepsy and cognition; sleep EEG |

Carriers by genotype: 16p11.2 deletion 432, duplication 258; 22q11.2 deletion 1,050, duplication 196; SCN2A 261;
STXBP1 237; CTNNB1 235; PPP2R5D 229; SLC6A1 191; SYNGAP1 169; GRIN2B 162; MED13L 148; CSNK2A1 145; MEF2C 130.

### Autism and population cohorts (phenotype-first)

| Dataset | Participants | Used for |
|---|---|---|
| SPARK | 197,261 people sequenced (exome or genome; 57,683 genomes), about 79,000 autistic, plus parents and siblings | Idiopathic autism: questionnaires, polygenic scores |
| Simons Simplex Collection (SSC) | 2,760 autistic children and their families (9,385 genomes) | Growth, IQ, Vineland, SRS |
| Simons Sleep Project | 200 children | Sleep EEG headband and wristband |
| ABCD | 8,877 sequenced children; 5,339 with wristband sleep | Longitudinal cognition, sleep |
| UK Biobank and All of Us | 490,640 and 94,861 whole genomes | Mendelian randomization; adult outcomes |

### Sample sizes behind each figure

| Figure | Analysis | N |
|---|---|---|
| 1A | Height by age and BMI | 55,852 non-carrier controls; 2,074 children with idiopathic autism; 380–971 carriers per CNV group |
| 3A | Dup15q: developmental quotient by epilepsy | UCLA, published (DiStefano et al. 2020) |
| 3B | Seizures and Vineland composite, by genetic diagnosis | 2,921 Simons Searchlight carriers; diagnoses with 90 or more carriers shown |
| 3C | Dup15q: sleep spindles | UCLA, published (Saravanapandian et al. 2021): 15 children with Dup15q, 12 typically developing |
| 3D | Sleep efficiency and cognitive accuracy | 76 G2MH carriers with EEG headband recordings and Penn CNB scores |
| 3E | Sleep efficiency and Vineland | Simons Sleep Project (200 children enrolled) |
| 4A–D | Head circumference by age and BMI | CNV carriers and non-carrier controls from G2MH, Simons VIP and hospital growth records |
| 4F–H | Longitudinal model: BMI at one visit predicts head growth by the next | 518 carrier children, 2,103 pairs of visits (sources below) |
| 4E, I–L | BMI and autistic traits | SRS in 797 carriers (G2MH, Simons VIP, Simons Searchlight) |
| 5B | Joined model | 1,716 CNV carriers; sleep paths in 123 G2MH carriers with home EEG |
| 5B | BMI → apnea; apnea → sleep; sleep → seizures | 1,814; 1,663; 2,477 Simons Searchlight carriers (parent report) |

### Where the longitudinal data in Figure 4 come from

The longitudinal model (Figure 4F–H) combines two kinds of data:

- **Research data already in hand.** Repeated growth measurements collected by research studies: Simons VIP (16p11.2
  carriers) and the G2MH network (Cardiff).
- **Data newly extracted from electronic health records.** Growth measurements (height, weight, head circumference) taken
  at routine clinic visits of children with a 22q11.2 deletion or duplication, extracted from the hospital record at a
  G2MH clinical site in November 2026. These make up about 62% of the children and about three quarters of the pairs of
  visits in the model.

The model was fitted and frozen (`spec/`) on the research data, then tested on the newly extracted records, which it had
not seen. The figure shows the combined dataset. This is the same sequence the proposal applies at scale: fit on data in
hand, freeze, then test on newly extracted clinical records.

### Data that are not ours

The Dup15q data come from **UCLA** (S. Jeste and colleagues). Figure 3, panels A and C, are redrawn from their
published figures:

- DiStefano C, et al. Behavioral characterization of dup15q syndrome: toward meaningful endpoints for clinical trials.
  Am J Med Genet A. 2020;182:71–84. PMID 31654560.
- Saravanapandian V, et al. Abnormal sleep physiology in children with 15q11.2-13.1 duplication (Dup15q) syndrome.
  Mol Autism. 2021;12:54. PMID 34344470.

The source images for those two panels are not redistributed here, so `figures/Figure3_seizure_sleep_milestones.py`
needs them supplied locally to run.

All other analyses were run by the Sebat lab on data it holds under existing agreements: G2MH network data; SPARK, SSC,
Simons Searchlight and the Simons Sleep Project through SFARI Base; ABCD; UK Biobank; and All of Us (analysed inside its
Researcher Workbench).

## What is in the repository

| Path | Contents |
|---|---|
| `spec/` | Frozen primary model specification, committed before held-out data were used |
| `analysis/` | Analysis scripts (`A*`: models and tests; `F*`: figure panels) |
| `figures/` | Figure scripts (the figure files themselves are not distributed) |

Scripts for the three preliminary-results figures added most recently:

| Figure | Script |
|---|---|
| 3 (seizures and sleep predict outcome) | `figures/Figure3_seizure_sleep_milestones.py`, `analysis/A12_seizure_effect_by_gene.py` |
| 5 (joined model across schemes) | `figures/Figure_aim4_results.py`, `analysis/A13_searchlight_grey_links.py` |
| 5B (model fit and bootstrap stability of each link) | `analysis/joined_model/01_cascade_fit.py`, `05_edge_stability.py`, `06_edge_summary.py` |
| 5C (subjects needed for 80% power, by group) | `analysis/joined_model/07_power_by_group.py` |
| 5D (carriers needed to join the schemes) | `figures/Figure_aim4_results.py` (formulas and inputs in the script) |

`analysis/joined_model/` is the code as run on the SDSC Expanse cluster; its inputs are participant-level tables that stay
on that system.

## Data access

Participant-level data are controlled and are never placed in this repository. Result tables and figure files are also
excluded, so scripts that read them need the tables regenerated from the source data.

- SPARK, SSC, Simons Searchlight, Simons Sleep Project: SFARI Base (https://base.sfari.org).
- ABCD: NIH Brain Development Cohorts Data Hub.
- UK Biobank and All of Us: each programme's own application and analysis platform.
- G2MH and Dup15q (UCLA): by request to the study investigators.

## Independent reproduction

Each model is frozen in `spec/` before its held-out data are opened. A scheme can then be reproduced by three routes:

1. **Controlled-access cohorts.** Obtain access to the same data release and run this code on the held-out participants
   listed in advance.
2. **Hospital records.** Run the same pipeline inside the site; only summary results leave.
3. **Synthetic data.** A synthetic dataset with the same structure, for running the pipeline end to end (planned).
