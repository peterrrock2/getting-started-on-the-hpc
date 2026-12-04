#!/bin/bash
#SBATCH --partition=DDRI
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:05:00
#SBATCH --job-name=child_process
#SBATCH --output=ex2-%j.out
#SBATCH --error=ex2-%j.err

echo "Hello from the child script!"
