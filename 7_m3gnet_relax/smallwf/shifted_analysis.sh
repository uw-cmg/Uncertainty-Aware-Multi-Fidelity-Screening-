#!/bin/bash
conda activate py36
# ====== User settings ======
START=0
END=850
STEP=100
# ===========================


for (( i=$START; i<$END; i+=$STEP ))
do
    j=$((i + STEP))
    cd "${i}_${j}"
    cp ../label_shifted_slabs.py .
    python label_shifted_slabs.py
    cd ..
done

