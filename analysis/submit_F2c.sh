#!/bin/bash
# Copy the Figure 2 inputs to a new Expanse folder and submit F2c_prepare.R (run from WSL).
set -e
S=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_cnvxbmi_pvals_2026-11-19
D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_compact_2026-11-20
A="/mnt/c/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH/analysis"
ssh -o BatchMode=yes expanse "mkdir -p $D && cd $S && cp -p 17_main_with_ukbb.R 00_select_visit.R 00_scoring.R 00_era_bmi_slope.R analysis_table_g2mh22q_2026-11-19.rds cog_panels_boxcox_combined.RData within_vs_controls_tests.csv supp_bars_results.csv growth_refs_lms.csv $D/"
scp -q "$A/F2c_prepare.R" "$A/runF2c.sbatch" expanse:$D/
ssh -o BatchMode=yes expanse "cd $D && /cm/shared/apps/slurm/current/bin/sbatch --parsable runF2c.sbatch; ls"
