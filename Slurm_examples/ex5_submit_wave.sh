#!/bin/bash
#SBATCH --partition=DDRI
#SBATCH --cpus-per-task=1
#SBATCH --mem=256M
#SBATCH --time=00:05:00
#SBATCH --job-name=ex5_wave_controller
#SBATCH --output=slurm_outputs/ex5_controller_%j.out
#SBATCH --error=slurm_logs/ex5_controller_%j.err

# --- Adapt these settings for a real sweep ---
# Demo defaults: 12 individual jobs, submitted 4 per wave, at most 2 running at once.
# Example for 5,000 individual jobs on --partition=general (max 200 queued, 24 running):
#   TOTAL_JOBS=5000
#   WAVE_SIZE=150
#   MAX_CONCURRENT=24
#   ROWS_PER_TASK=1
TOTAL_JOBS=12
WAVE_SIZE=4
MAX_CONCURRENT=2
ROWS_PER_TASK=1

CONTROLLER_SCRIPT="ex5_submit_wave.sh"
WORKER_SCRIPT="ex5_worker.sh"

START_INDEX="${1:-0}"

cd "${SLURM_SUBMIT_DIR:-$PWD}" || exit 1
mkdir -p slurm_outputs slurm_logs

if [ "$START_INDEX" -ge "$TOTAL_JOBS" ]; then
    echo "All $TOTAL_JOBS jobs have been submitted."
    exit 0
fi

END_INDEX=$((START_INDEX + WAVE_SIZE - 1))
if [ "$END_INDEX" -ge "$TOTAL_JOBS" ]; then
    END_INDEX=$((TOTAL_JOBS - 1))
fi

NEXT_START=$((END_INDEX + 1))

# Submit one bounded wave so total queued jobs stay at most WAVE_SIZE + 1
WAVE_JOB_ID=$(sbatch --parsable \
    --array="${START_INDEX}-${END_INDEX}%${MAX_CONCURRENT}" \
    "$WORKER_SCRIPT" "$ROWS_PER_TASK") || exit 1
WAVE_JOB_ID="${WAVE_JOB_ID%%;*}"

echo "Submitted wave ${START_INDEX}-${END_INDEX}%${MAX_CONCURRENT} as array job ${WAVE_JOB_ID}"

# Queue this controller to submit the next wave once the current wave leaves the queue
if [ "$NEXT_START" -lt "$TOTAL_JOBS" ]; then
    CTRL_JOB_ID=$(sbatch --parsable \
        --dependency="afterany:${WAVE_JOB_ID}" \
        "$CONTROLLER_SCRIPT" "$NEXT_START") || exit 1
    CTRL_JOB_ID="${CTRL_JOB_ID%%;*}"

    echo "Queued next wave (starting at ${NEXT_START}) via controller job ${CTRL_JOB_ID}"
fi
