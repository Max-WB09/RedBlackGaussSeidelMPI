#!/usr/bin/env bash
#SBATCH --job-name=rbgs
#SBATCH --exclusive
#SBATCH --no-requeue
#SBATCH --time=01:30:00
#SBATCH --output=results/slurm/%x_%j.out
#SBATCH --error=results/slurm/%x_%j.err
# Runs scripts/bench.sbatch for each grid size in SIZES inside one allocation.
set -euo pipefail
echo "job=$SLURM_JOB_ID nodes=$SLURM_JOB_NODELIST group=$GROUP start=$(date -Is)"
for size in ${SIZES:-512 2048}; do
    SIZE=$size OUTPUT_DIR=results/slurm/n$size/g$GROUP bash scripts/bench.sbatch
    echo "size=$size done $(date -Is)"
done
