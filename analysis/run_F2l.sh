#!/bin/bash
# Send F2l_results_table.R to Expanse, build the Figure 2 results table (light, login node) and bring it back (run from WSL).
D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_bands3_2026-11-21
A="/mnt/c/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
scp -q "$A/analysis/F2l_results_table.R" expanse:$D/ || exit 1
ssh -o BatchMode=yes expanse "cd $D && export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 R_LIBS_USER=\$HOME/R/dnmt3a-r && /home/jsebat/micromamba/envs/dnmt3a-r/bin/Rscript F2l_results_table.R > F2l.log 2>&1; grep -i 'rror' F2l.log; sed -n '/## Row 3/,/## Not in/p' F2l.log | cut -c1-200; chmod -R g+rX ."
scp -q expanse:$D/Figure2_results_table.md "$A/figures/Figure2_results_table.md" && echo TABLE
