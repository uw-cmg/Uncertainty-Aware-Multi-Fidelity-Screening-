#!/usr/bin/env bash
shopt -s nullglob      # so that */ expands to nothing if no dirs
for dir in */ ; do
  # strip trailing slash and print
  #echo "${dir%/}"
  cd "${dir%/}"
  pwd
  #cp POSCAR POSCAR_ini
  #mv CONTCAR_m3gnet POSCAR
  cp ../runM3Gnet.py .
  cp ../subjob.sh .
  sbatch -J "${dir%/}" subjob.sh
  cd ..
done

