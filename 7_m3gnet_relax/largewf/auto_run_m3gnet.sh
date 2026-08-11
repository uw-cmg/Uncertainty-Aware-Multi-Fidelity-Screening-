#!/bin/bash
# ====== User settings ======
START=0
END=4500
STEP=500
# ===========================

for (( i=$START; i<$END; i+=$STEP ))
do
    j=$((i + STEP))
    cp m3gnet_setup.sh runM3Gnet.py subjob.sh "${i}_${j}"
    cd "${i}_${j}"
    ./m3gnet_setup.sh
    cd ..
done
