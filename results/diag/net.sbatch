#!/usr/bin/env bash
#SBATCH --job-name=rbgs-net
#SBATCH --exclusive
#SBATCH --nodes=2 --ntasks=16 --ntasks-per-node=8 --ntasks-per-core=1
#SBATCH --time=00:20:00
#SBATCH --output=diag/%x_%j.out
set -eu
for net in default eno1; do
  if [ $net = eno1 ]; then export OMPI_MCA_btl_tcp_if_include=eno1; fi
  for r in 1 2; do
    echo "net=$net"; srun -n16 --cpu-bind=cores diag/parallel_ftz --size 2048 --tol 1e-4 | tail -1
    echo "net=$net"; srun -n16 --cpu-bind=cores build/parallel --size 512 --tol 1e-4 | tail -1
  done
done
