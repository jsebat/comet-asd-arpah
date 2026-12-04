#!/bin/bash
# Send F2k_srs_mean_adjust.R to Expanse and run it (light, login node; run from WSL).
D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_srs_meanadj_2026-11-21
A="/mnt/c/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
ssh -o BatchMode=yes expanse "mkdir -p $D" && scp -q "$A/analysis/F2k_srs_mean_adjust.R" expanse:$D/ || exit 1
ssh -o BatchMode=yes expanse "cd $D && export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 R_LIBS_USER=\$HOME/R/dnmt3a-r && /home/jsebat/micromamba/envs/dnmt3a-r/bin/Rscript F2k_srs_mean_adjust.R > F2k.log 2>&1; cut -c1-250 F2k.log; chmod -R g+rX ."
