#!/bin/bash
# Copy the Figure 2 inputs of fig2_unaffctl_2026-11-20 to a new Expanse folder and submit F2e_prepare.R (ages < 18; run from WSL).
set -e
S=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_unaffctl_2026-11-20
D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_under18_2026-11-21
A="/mnt/c/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH/analysis"
ssh -o BatchMode=yes expanse "mkdir -p $D && cd $S && cp -p 17_main_with_ukbb.R 38_fig6_numbers.R 82_growth_blocks_v2.R 00_select_visit.R 00_scoring.R 00_era_bmi_slope.R analysis_table_g2mh22q_unaffctl_2026-11-20.rds supp_bars_results.csv growth_refs_lms.csv cog_panels_boxcox_combined.RData within_vs_controls_tests.csv $D/ && cd $D && md5sum *.R *.rds *.csv *.RData > inputs.md5"
scp -q "$A/F2e_prepare.R" "$A/runF2e.sbatch" "$A/F2c_render.R" expanse:$D/
ssh -o BatchMode=yes expanse "cd $D && /cm/shared/apps/slurm/current/bin/sbatch --parsable runF2e.sbatch; ls"
