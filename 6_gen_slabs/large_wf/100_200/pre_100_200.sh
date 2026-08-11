#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=64
#SBATCH -t 1-00:00:00
#SBATCH --partition=pre
#SBATCH --mem-per-cpu=4000 
#SBATCH -J 100_200
#SBATCH --error=job.%J.err
#SBATCH --output=job.%J.out

date
conda activate py36
python featurize_with_slab.py 100 200
date
