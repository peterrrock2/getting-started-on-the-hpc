#!/bin/bash
#SBATCH --partition=DDRI
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:05:00
#SBATCH --job-name=example_job
#SBATCH --output=ex1-%j.out
#SBATCH --error=ex1-%j.err

# Normal output goes to the --output file (ex1-<JOBID>.out)
echo "Hello from the Slurm job script!"
echo "Running on compute node: $(hostname)"

# Redirecting with >&2 sends this line to the --error file (ex1-<JOBID>.err)
echo "This is a demonstration message on standard error." >&2
