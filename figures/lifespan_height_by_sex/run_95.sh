#!/bin/bash
# Set up a new run folder for 95_control_height_bmi_by_sex.R and submit it (small job).
set -euo pipefail
BASE=/expanse/projects/sebat1/jsebat/growth_tables_20260920/main_with_ukbb
D=$BASE/comet_fig1_lifespan_by_sex_2026-11-25_v3_k5_age3
mkdir -p "$D"; cp -p ~/comet_fig1/95_control_height_bmi_by_sex.R "$D/"
cat > "$D/run.sbatch" <<EOF
#!/bin/bash
#SBATCH -J comet_fig1_sex
#SBATCH -A ddp195
#SBATCH -p ind-shared
#SBATCH --qos=ind-shared-normal
#SBATCH -N 1 -n 1 --cpus-per-task=4 --mem=32G -t 01:00:00
#SBATCH -o $D/run.%j.log
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 R_LIBS_USER=\$HOME/R/dnmt3a-r
export MAIN_DIR=$BASE/v13_stable_visit_2026-11-22/main UKBB_SUBSAMPLE_SEED=20261122 K_CURVE=5 AGE_MIN_CURVE=3
cd $D
/home/jsebat/micromamba/envs/dnmt3a-r/bin/Rscript 95_control_height_bmi_by_sex.R
EOF
chmod -R g-w,o-rwx "$D"
J=$(/cm/shared/apps/slurm/current/bin/sbatch --parsable "$D/run.sbatch")
echo "job=$J dir=$D"
