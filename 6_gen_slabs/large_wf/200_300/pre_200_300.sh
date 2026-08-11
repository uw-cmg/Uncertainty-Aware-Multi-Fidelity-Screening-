#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=64
#SBATCH -t 1-00:00:00
#SBATCH --partition=pre
#SBATCH --mem-per-cpu=4000 
#SBATCH -J 200_300
#SBATCH --error=job.%J.err
#SBATCH --output=job.%J.out

date
conda activate py36
python featurize_with_slab.py 200 300
date
