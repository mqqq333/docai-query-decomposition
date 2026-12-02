#!/usr/bin/env bash
#SBATCH --partition=students
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --qos=batch
#SBATCH --job-name=docai-ds
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
cd "$HOME/docai-group/pilot"; mkdir -p "$W/runs/conf"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache HF_HOME=/workspace/students/qma/.hf-cache
export TOKENIZERS_PARALLELISM=false UV_HTTP_TIMEOUT=600 UV_HTTP_RETRIES=5 UV_CONCURRENT_DOWNLOADS=4
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
UV="uv run --no-project --python 3.12 --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match --with torch==2.7.1+cu126 --with transformers==4.48.3 --with pymupdf==1.26.4 --with sentence-transformers==3.4.1 --with numpy<2.3"
C=$W/runs/conf
export HF_HUB_OFFLINE=1
DS=$W/runs/ds; mkdir -p "$DS/conf" "$DS/pc"   # D13: DeepSeek-arm queries, max fusion (D11)
srun $UV python conf_retrieval.py "$C/conf_items.json" "$DS/conf_queries.json" "$DS/conf" max
srun $UV python conf_h3.py "$C/conf_items.json" "$DS/conf_queries.json" "$DS/conf/conf_hits.json" "$DS/conf"
srun $UV python d_pages.py "$C/conf_items.json" "$DS/conf_queries.json" "$W/runs/d/d_na_items.json" "$DS/d_na_queries.json" "$DS/d_pages.json"
srun $UV python pc_retrieval.py "$DS/pc_queries.json" "$DS/pc" max
cd ../scripts
srun $UV python conf_analysis.py "$C/conf_items.json" "$DS/conf/conf_hits.json" "$DS/conf/conf_h3_rel.json" "$DS/conf/conf_h3_rel_undefined.json" "$DS/conf/conf_h3_raw.json" "$C/conf_x_notable.json" "$DS/conf/conf_analysis.md" max
