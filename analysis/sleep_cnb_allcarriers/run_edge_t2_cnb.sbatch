#!/bin/bash
#SBATCH --account=ddp195
#SBATCH --partition=ind-shared
#SBATCH --qos=ind-shared-normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --job-name=edge_t2_cnb_all
#SBATCH --output=/expanse/projects/sebat1/jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-30_cnb_allcarriers/logs/%x_%j.out
# Corrected sleep-cohort CNB runs (all carriers with CNB scores): edge stability, 1,000 family bootstraps, both structures, then the summary.
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
W=/expanse/projects/sebat1/jsebat/comet_asd_arpah/integrated_sleep_model_2026-11-30_cnb_allcarriers; PY=/home/jsebat/micromamba/envs/actig/bin/python
cd $W
$PY -I $W/code/cascade_v2_allg2mh/05_edge_stability.py $W t2 CNB 32 1000 hc || echo "FAILED hc"
$PY -I $W/code/cascade_v2_allg2mh/05_edge_stability.py $W t2 CNB 32 1000 || echo "FAILED primary"
$PY -I $W/code/cascade_v2_allg2mh/06_edge_summary.py $W || echo "FAILED summary"
ls -la $W/results/cascade_v2_allg2mh/ $W/results/cascade_v2_allg2mh/edge_stability | tail -20
