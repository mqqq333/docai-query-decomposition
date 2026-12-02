#!/usr/bin/env bash
#SBATCH --partition=compute
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --qos=batch
#SBATCH --job-name=docai-confitems
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
cd "$HOME/docai-group/pilot"; mkdir -p "$W/runs/conf"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache HF_HOME=/workspace/students/qma/.hf-cache
srun uv run --no-project --python 3.12 \
  --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match \
  --with "torch==2.7.1+cu126" --with transformers==4.48.3 \
  --with pymupdf==1.26.4 --with sentence-transformers==3.4.1 --with "numpy<2.3" \
  python conf_items.py "$W/data/samples_github.json" "$W/data/documents" "$W/data/longdocurl/LongDocURL_public.jsonl" "$W/data/longdocurl/pdfs" "$W/runs/pilot" "$W/runs/conf/conf_items.json"
