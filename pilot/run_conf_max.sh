#!/usr/bin/env bash
#SBATCH --partition=students
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --qos=batch
#SBATCH --job-name=docai-confmax
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
cd "$HOME/docai-group/pilot"; mkdir -p "$W/runs/conf"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache HF_HOME=/workspace/students/qma/.hf-cache
export TOKENIZERS_PARALLELISM=false UV_HTTP_TIMEOUT=600 UV_HTTP_RETRIES=5 UV_CONCURRENT_DOWNLOADS=4
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
UV="uv run --no-project --python 3.12 --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match --with torch==2.7.1+cu126 --with transformers==4.48.3 --with pymupdf==1.26.4 --with sentence-transformers==3.4.1 --with numpy<2.3"
C=$W/runs/conf
export HF_HUB_OFFLINE=1   # use the cached, pinned model snapshots only
M=$W/runs/conf_max; mkdir -p "$M"   # D11: max fusion for P2m / P3 (conf_x already verified in job 488859)
srun $UV python conf_retrieval.py "$C/conf_items.json" "$C/conf_queries.json" "$M" max
srun $UV python conf_h3.py "$C/conf_items.json" "$C/conf_queries.json" "$M/conf_hits.json" "$M"
