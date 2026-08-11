#!/bin/sh
#SBATCH --partition=pre
#SBATCH --time=1-00:00:00
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=64
#SBATCH --mem-per-cpu=4000
#SBATCH --error=err.%J
#SBATCH --output=out.%J 

conda activate base
python runM3Gnet.py 
