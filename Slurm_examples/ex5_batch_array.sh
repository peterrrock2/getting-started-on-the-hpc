#!/bin/bash
#SBATCH --partition=DDRI
#SBATCH --array=0-2%2
#SBATCH --cpus-per-task=2
#SBATCH --mem=1G
#SBATCH --time=00:05:00
#SBATCH --job-name=ex5_batch_array
#SBATCH --output=slurm_outputs/ex5_%A_%a.out
#SBATCH --error=slurm_logs/ex5_%A_%a.err

# Demo settings: 3 array tasks (at most 2 running at once), 2 CPUs per task -> 12 CSV rows.
# For 5,000 rows on --partition=general (max 200 submitted, 24 running):
#   #SBATCH --partition=general
#   #SBATCH --qos=general
#   #SBATCH --array=0-99%24
#   #SBATCH --cpus-per-task=4

TASK_INDEX="${SLURM_ARRAY_TASK_ID:-0}"
TASK_COUNT="${SLURM_ARRAY_TASK_COUNT:-1}"
WORKER_COUNT="${SLURM_CPUS_PER_TASK:-1}"

echo "Array Job ID: ${SLURM_ARRAY_JOB_ID:-local}"
echo "Task ${TASK_INDEX}/${TASK_COUNT} on $(hostname) using ${WORKER_COUNT} CPU(s)"

uv run python ex5_batch_worker.py \
    --params ex5_params.csv \
    --output-dir ex5_outputs \
    --task-index "$TASK_INDEX" \
    --task-count "$TASK_COUNT" \
    --workers "$WORKER_COUNT"
