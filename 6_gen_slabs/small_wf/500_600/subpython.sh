#!/bin/bash

#SBATCH --nodes=1
#SBATCH --ntasks-per-node=64
#SBATCH -t 1-00:00:00
#SBATCH --partition=pre
#SBATCH --mem-per-cpu=4000 
#SBATCH --error=job.%J.err
##SBATCH --output=job.%J.out
export SLURM_NNODES; export SLURM_NTASKS=`echo "$SLURM_NNODES*40" | bc`

conda activate base
python featurize_with_slab.py 500 600
