#!/bin/bash
#SBATCH --account=ddp195
#SBATCH --partition=ind-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/expanse/projects/sebat1/jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-28/logs/cascade_v2_allg2mh/%x_%j.out
# usage: sbatch --job-name=... run_cascade_v2.sbatch <frozen code dir> <command lines file>   (each line = script + arguments after the work dir)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
W=/expanse/projects/sebat1/jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-28; PY=~/micromamba/envs/actig/bin/python
cd $W
while read -r script args; do [ -z "$script" ] && continue; $PY -I $1/$script $W $args || echo "FAILED $script $args"; done < $2
