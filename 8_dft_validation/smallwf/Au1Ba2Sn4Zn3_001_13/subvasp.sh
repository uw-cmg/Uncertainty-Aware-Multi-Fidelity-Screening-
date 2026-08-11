#!/bin/bash

#SBATCH --nodes=1
#SBATCH --ntasks-per-node=64
#SBATCH -t 1-00:00:00
#SBATCH --partition=pre
#SBATCH --mem-per-cpu=4000 
#SBATCH --error=job.%J.err
##SBATCH --output=job.%J.out
export SLURM_NNODES; export SLURM_NTASKS=`echo "$SLURM_NNODES*20" | bc`

module load CMG_VASP
date

mpirun -np $SLURM_NTASKS vasp_std > out

  
date
