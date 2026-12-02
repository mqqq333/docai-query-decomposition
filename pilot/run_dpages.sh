#!/usr/bin/env bash
#SBATCH --partition=students
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=06:00:00
#SBATCH --qos=batch
#SBATCH --job-name=docai-dpages
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
cd "$HOME/docai-group/pilot"; mkdir -p "$W/runs/d"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache HF_HOME=/workspace/students/qma/.hf-cache
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false UV_HTTP_TIMEOUT=600 UV_HTTP_RETRIES=5 UV_CONCURRENT_DOWNLOADS=4
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
srun uv run --no-project --python 3.12 \
  --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match \
  --with "torch==2.7.1+cu126" --with transformers==4.48.3 \
  --with pymupdf==1.26.4 --with sentence-transformers==3.4.1 --with "numpy<2.3" \
  python d_pages.py "$W/runs/conf/conf_items.json" "$W/runs/conf/conf_queries.json" "$W/runs/d/d_na_items.json" "$W/runs/d/d_na_queries.json" "$W/runs/d/d_pages.json"
