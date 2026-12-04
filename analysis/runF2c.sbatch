#!/bin/bash
#SBATCH -J comet_fig2c
#SBATCH -A ddp195
#SBATCH -p ind-shared
#SBATCH --qos=ind-shared-normal
#SBATCH --nice=100
#SBATCH -N 1 -n 1 --cpus-per-task=4 --mem=32G -t 00:30:00
#SBATCH -o fig2c.%j.log
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 R_LIBS_USER=$HOME/R/dnmt3a-r
D=/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_compact_2026-11-20
export ANALYSIS_TABLE=$D/analysis_table_g2mh22q_2026-11-19.rds VISIT_RULE=fill_gaps
cd $D && cp F2c_prepare.R F2c_prepare.snapshot.$SLURM_JOB_ID.R && /home/jsebat/micromamba/envs/dnmt3a-r/bin/Rscript F2c_prepare.snapshot.$SLURM_JOB_ID.R; chmod -R g+rX .
