#!/bin/bash
# Send F2c_render.R to Expanse, draw the compact discovery panels (light, login node) and bring the PNG back (run from WSL).
D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_unaffctl_2026-11-20
A="/mnt/c/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
scp -q "$A/analysis/F2c_render.R" expanse:$D/ || exit 1
ssh -o BatchMode=yes expanse "cd $D && ls -la compact_inputs.RData && export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 R_LIBS_USER=\$HOME/R/dnmt3a-r && /home/jsebat/micromamba/envs/dnmt3a-r/bin/Rscript F2c_render.R 2>&1 | tail -15; tail -30 fig2d.*.log | grep -A12 'group *est' | head -40"
scp -q expanse:$D/fig2_discovery_compact.png "$A/figures/COMET_ASD_Figure2_discovery.png" && echo COPIED
