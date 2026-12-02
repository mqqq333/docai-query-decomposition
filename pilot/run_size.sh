#!/usr/bin/env bash
#SBATCH --partition=compute
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=02:00:00
#SBATCH --job-name=docai-size
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache OMP_NUM_THREADS=2
cd ~/docai-group/scripts
for R in P2 P2m; do srun uv run --no-project --python 3.12 --with numpy python size_check.py "$W/runs/p6g_in" "$W/data/longdocurl/LongDocURL_public.jsonl" 2000 999 cr1 $R; done
