#!/usr/bin/env bash
# Submits the 1/2/4-node series respecting the 2-queued-jobs limit of Atlantica.
set -euo pipefail
mkdir -p results/slurm
for nodes in 1 2 4; do
    tasks_per_node=8; tasks_per_core=1
    if ((nodes == 4)); then tasks_per_node=16; tasks_per_core=2; fi
    while (( $(squeue -u "$USER" -h | wc -l) >= 2 )); do sleep 30; done
    sbatch --nodes="$nodes" --ntasks="$((nodes * tasks_per_node))" \
        --ntasks-per-node="$tasks_per_node" --ntasks-per-core="$tasks_per_core" \
        --export="ALL,GROUP=$nodes,SIZES=${SIZES:-512 2048},TOLERANCE=${TOLERANCE:-1e-4},REPEATS=${REPEATS:-3}" \
        scripts/series.sbatch
done
