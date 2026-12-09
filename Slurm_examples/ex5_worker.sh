#!/bin/bash
#SBATCH --partition=DDRI
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:05:00
#SBATCH --job-name=ex5_wave_worker
#SBATCH --output=slurm_outputs/ex5_worker_%A_%a.out
#SBATCH --error=slurm_logs/ex5_worker_%A_%a.err

# Submitted as bounded array waves by ex5_submit_wave.sh.
# Pass ROWS_PER_TASK=1 for one Slurm job per CSV row, or increase it to pack multiple rows per job.
ROWS_PER_TASK="${1:-1}"

echo "Array Job ID: $SLURM_ARRAY_JOB_ID"
echo "Task index: $SLURM_ARRAY_TASK_ID on $(hostname)"

uv run python ex5_wave_worker.py \
    --params ex5_params.csv \
    --output-dir ex5_outputs \
    --task-index "$SLURM_ARRAY_TASK_ID" \
    --rows-per-task "$ROWS_PER_TASK"
