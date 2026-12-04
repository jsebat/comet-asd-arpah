#!/bin/bash
#SBATCH --account=ddp195
#SBATCH --partition=ind-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/expanse/projects/sebat1/jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-28/logs/cascade_v2_allg2mh/%x_%j.out
# usage: sbatch --job-name=... run_small.sbatch <script> [args...]   (small single-process job; the work dir is passed as the first argument)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
W=/expanse/projects/sebat1/jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-28; PY=~/micromamba/envs/actig/bin/python
cd $W
s=$1; shift; $PY -I $s $W "$@"
