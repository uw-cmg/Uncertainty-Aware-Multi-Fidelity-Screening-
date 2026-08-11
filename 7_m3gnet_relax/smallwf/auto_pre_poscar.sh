#!/bin/bash
conda activate py36
# ====== User settings ======
QUEUE_NAME="pre"   # <-- change this to your cluster's queue name
QUEUE_NODE=64
START=1000
END=1500
STEP=500
# ===========================

if [ -z "$QUEUE_NAME" ]; then
    echo "ERROR: No queue name specified. Please set QUEUE_NAME variable at the top of this script."
    exit 1
fi

for (( i=$START; i<$END; i+=$STEP ))
do
    j=$((i + STEP))
    cd "${i}_${j}"
    cp ../cif2vasp_ase.py .
    cp ../pre_poscar.sh .    
    JOB_FILE="${QUEUE_NAME}_${i}_${j}.sh"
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
./pre_poscar.sh
date
EOF

    sbatch $JOB_FILE
    echo "Submitted job: $JOB_FILE for range $i to $j"
    cd ..
done

