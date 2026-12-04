#!/bin/bash
#SBATCH -J comet_fig2g
#SBATCH -A ddp195
#SBATCH -p ind-shared
#SBATCH --qos=ind-shared-normal
#SBATCH --nice=100
#SBATCH -N 1 -n 1 --cpus-per-task=4 --mem=32G -t 01:00:00
#SBATCH -o fig2g.%j.log
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 R_LIBS_USER=$HOME/R/dnmt3a-r
D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_threeway_2026-11-21
export ANALYSIS_TABLE=$D/analysis_table_g2mh22q_unaffctl_2026-11-20.rds VISIT_RULE=fill_gaps DROP_COHORT=
cd $D && cp F2g_threeway.R F2g_threeway.snapshot.$SLURM_JOB_ID.R && /home/jsebat/micromamba/envs/dnmt3a-r/bin/Rscript F2g_threeway.snapshot.$SLURM_JOB_ID.R; chmod -R g+rX .
