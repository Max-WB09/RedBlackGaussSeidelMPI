#!/usr/bin/env bash
#SBATCH --job-name=rbgs-ftz
#SBATCH --exclusive
#SBATCH --nodes=1 --ntasks=8 --ntasks-per-node=8 --ntasks-per-core=1
#SBATCH --time=00:30:00
#SBATCH --output=diag/%x_%j.out
set -eu
for b in build/sequential diag/sequential_ftz; do srun -n1 --cpu-bind=cores $b --size 2048 --tol 1e-4 | tail -1; done
for b in build/parallel diag/parallel_ftz; do srun -n8 --cpu-bind=cores $b --size 2048 --tol 1e-4 | tail -1; done
for b in build/sequential diag/sequential_ftz; do srun -n1 --cpu-bind=cores $b --size 512 --tol 1e-4 | tail -1; done
