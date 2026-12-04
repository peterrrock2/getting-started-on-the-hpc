#!/bin/bash
#SBATCH --partition=DDRI
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:05:00
#SBATCH --job-name=python_cli_child_process_with_arguments
#SBATCH --output=slurm_outputs/ex4_python_arguments_slurm_output_%j.out
#SBATCH --error=slurm_logs/ex4_python_arguments_slurm_error_%j.log

echo "Job Name: $SLURM_JOB_NAME"
echo "Job ID: $SLURM_JOB_ID"
uv run python ex4_cli_example.py --arg1="$1" --arg2="$2"
