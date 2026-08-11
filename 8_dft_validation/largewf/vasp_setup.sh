#!/usr/bin/env bash
shopt -s nullglob      # so that */ expands to nothing if no dirs
for dir in */ ; do
  # strip trailing slash and print
  #echo "${dir%/}"
  cd "${dir%/}"
  pwd
  mv POSCAR POSCAR_ini
  cp CONTCAR_m3gnet POSCAR
  cp ../kmesh.py ../pre_potcar.py .
  python kmesh.py
  python pre_potcar.py
  rm kmesh.py pre_potcar.py

  #rm slurm* job* 

  cp ../INCAR ../subvasp.sh .
  sbatch -J "${dir%/}" subvasp.sh
  #tail -n 1 OUTCAR
  #cp ../read_LOCPOT.py ./
  #python read_LOCPOT.py
  #cp ../read_workfunction_pymatgen.py .
  #python read_workfunction_pymatgen.py
  #grep upper OUTCAR 
  cd ..
done

