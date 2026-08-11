#PBS -S /bin/bash
#PBS -m be
#PBS -q bardeen
#PBS -l select=1:ncpus=16:mpiprocs=16
#PBS -l walltime=72:00:00
#PBS -N 5500_6000

cd $PBS_O_WORKDIR

source ~/wfrf-venv/bin/activate
python featurize_with_slab.py 5500 6000

