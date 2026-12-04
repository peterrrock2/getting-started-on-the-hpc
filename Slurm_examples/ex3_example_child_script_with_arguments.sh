#!/bin/bash
#SBATCH --partition=DDRI
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:05:00
#SBATCH --job-name=child_process_with_arguments
#SBATCH --output=slurm_outputs/ex3_arguments_slurm_output_%j.out
#SBATCH --error=slurm_logs/ex3_arguments_slurm_error_%j.log

echo "Job Name: $SLURM_JOB_NAME"
echo "Job ID: $SLURM_JOB_ID"
echo "Argument 1: $1"
echo "Argument 2: $2"
