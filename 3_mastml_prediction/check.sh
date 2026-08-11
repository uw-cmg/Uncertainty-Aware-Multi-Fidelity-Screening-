#!/bin/bash
# ====== User settings ======
START=0
END=145000
STEP=5000
# ===========================

for (( i=$START; i<$END; i+=$STEP ))
do
    j=$((i + STEP))
    wc -l ${i}_${j}/pred*
done
