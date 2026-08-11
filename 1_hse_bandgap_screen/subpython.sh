#!/bin/bash

#SBATCH --nodes=1
#SBATCH --ntasks-per-node=64
#SBATCH -t 1-00:00:00
#SBATCH --partition=pre
#SBATCH --mem-per-cpu=4000 
#SBATCH --error=job.%J.err
##SBATCH --output=job.%J.out
export SLURM_NNODES; export SLURM_NTASKS=`echo "$SLURM_NNODES*40" | bc`

date
conda activate mastml
python doa_predict_model_dill_0.py
date
