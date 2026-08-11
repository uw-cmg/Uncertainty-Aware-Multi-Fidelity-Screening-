#!/bin/bash
START=0
END=6500
STEP=500
# ===========================

for (( i=$START; i<$END; i+=$STEP ))
do
    j=$((i + STEP))
    ls ${i}_${j} | wc -l
     
    #sed -n '2p;$p' $JOB_FILE
done
