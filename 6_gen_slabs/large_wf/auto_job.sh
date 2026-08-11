#!/bin/bash
conda activate py36
# ====== User settings ======
QUEUE_NAME="pre"   # <-- change this to your cluster's queue name
QUEUE_NODE=64
START=0
END=500
STEP=100
# ===========================

if [ -z "$QUEUE_NAME" ]; then
    echo "ERROR: No queue name specified. Please set QUEUE_NAME variable at the top of this script."
    exit 1
fi

for (( i=$START; i<$END; i+=$STEP ))
do
    j=$((i + STEP))
    JOB_FILE="${QUEUE_NAME}_${i}_${j}.sh"
    mkdir "${i}_${j}"
    cd "${i}_${j}"
    cp ../featurize_with_slab.py .
    pwd

    cat > $JOB_FILE <<EOF
#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=$QUEUE_NODE
#SBATCH -t 1-00:00:00
#SBATCH --partition=$QUEUE_NAME
#SBATCH --mem-per-cpu=4000 
#SBATCH -J ${i}_${j}
#SBATCH --error=job.%J.err
#SBATCH --output=job.%J.out

date
conda activate base
python featurize_with_slab.py $i $j
date
EOF

    sbatch $JOB_FILE
    echo "Submitted job: $JOB_FILE for range $i to $j"
    cd ..
done
