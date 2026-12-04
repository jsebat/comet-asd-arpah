#!/bin/bash
# Refresh the group-readable code copy on Expanse (comet_asd_arpah/code) from the local repository: analysis scripts, figure scripts
# and aggregate text/markdown outputs, spec, README; SOURCE.txt records the commit.  No participant-level files (run from WSL).
set -e
A="/mnt/c/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"; D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/code
cd "$A"; C=$(git rev-parse --short HEAD)
ssh -o BatchMode=yes expanse "mkdir -p $D/analysis $D/figures $D/spec"
scp -q analysis/*.R analysis/*.py analysis/*.sh analysis/*.sbatch expanse:$D/analysis/
scp -q figures/*.py figures/*.txt figures/*.md expanse:$D/figures/
scp -q spec/* README.md expanse:$D/ 2>/dev/null || true; scp -q spec/* expanse:$D/spec/ 2>/dev/null || true
ssh -o BatchMode=yes expanse "echo 'github jsebat/comet-asd-arpah commit $C, synced $(date -I)' > $D/SOURCE.txt && chmod -R g+rX $D && cat $D/SOURCE.txt && ls $D/analysis | wc -l"
