#!/bin/bash
conda activate py36
# ====== User settings ======
START=0
END=201198
STEP=5000
# ===========================

for (( i=$START; i<$END; i+=$STEP ))
do
    j=$((i + STEP))
    FILE="${i}_${j}.csv"
    wc -l $FILE
done
