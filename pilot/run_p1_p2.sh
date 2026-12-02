#!/usr/bin/env bash
#SBATCH --partition=compute
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:45:00
#SBATCH --job-name=docai-p1p2
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
cd "$HOME/docai-group/pilot"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache
srun uv run --no-project --with pymupdf==1.26.4 python p1_textlayer.py "$W/data/samples_github.json" "$W/data/documents" "$W/runs/pilot"
srun uv run --no-project --with pymupdf==1.26.4 python p2_chunking.py "$W/data/samples_github.json" "$W/data/documents" "$W/runs/pilot"
