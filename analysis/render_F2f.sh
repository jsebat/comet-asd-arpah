#!/bin/bash
# Send F2f_crosssec.R to Expanse, draw the three-row cross-sectional figure from the band results of F2h_bands.R (light, login node),
# then bring the PNG back (run from WSL).
D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_bands3_2026-11-21
A="/mnt/c/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
ssh -o BatchMode=yes expanse "mkdir -p $D" && scp -q "$A/analysis/F2f_crosssec.R" expanse:$D/ || exit 1
ssh -o BatchMode=yes expanse "cd $D && export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 R_LIBS_USER=\$HOME/R/dnmt3a-r && /home/jsebat/micromamba/envs/dnmt3a-r/bin/Rscript F2f_crosssec.R > F2f.log 2>&1; cut -c1-200 F2f.log | tail -30; chmod -R g+rX ."
scp -q expanse:$D/fig2_crosssec_3row.png "$A/figures/COMET_ASD_Figure2_crosssec_preview.png" && echo COPIED
