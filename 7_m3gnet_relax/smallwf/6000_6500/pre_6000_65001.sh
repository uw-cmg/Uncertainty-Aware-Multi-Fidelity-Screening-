#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=64
#SBATCH -t 1-00:00:00
#SBATCH --partition=pre
#SBATCH --mem-per-cpu=4000 
#SBATCH -J 6000_6500
#SBATCH --error=job.%J.err
#SBATCH --output=job.%J.out

date
conda activate base
python assessWF_static_relaxed.py
date
