#!/usr/bin/env bash
shopt -s nullglob
PY_SCRIPT="cif2vasp_ase.py"

# Loop over all .cif files in the current directory
for cif in *.cif; do
  name="${cif%.cif}"
  mkdir -p "$name"
  mv -- "$cif" "$name/"
  cd "$name/"
  cp ../"$PY_SCRIPT" .
  python3 "$PY_SCRIPT" "$cif" "./POSCAR"
  rm "$PY_SCRIPT"
  cd ..
done
