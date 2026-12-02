#!/usr/bin/env bash
#SBATCH --partition=compute
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=01:00:00
#SBATCH --job-name=docai-p6b
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache OMP_NUM_THREADS=2
cd ~/docai-group/pilot
srun uv run --no-project --python 3.12 --with numpy python p6b_power.py "$W/runs/pilot" 500 400
