#!/usr/bin/env bash
#SBATCH --partition=students
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=06:00:00
#SBATCH --qos=batch
#SBATCH --job-name=docai-sens
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
# Reviewer sensitivity dump (analysis/review-astra-carbon-2026-12-02.md). Optional $1 = max docs (smoke test).
set -euo pipefail
W=/workspace/students/qma/docai-group
cd "$HOME/docai-group/pilot"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache HF_HOME=/workspace/students/qma/.hf-cache
export TOKENIZERS_PARALLELISM=false UV_HTTP_TIMEOUT=600 UV_HTTP_RETRIES=5 UV_CONCURRENT_DOWNLOADS=4 HF_HUB_OFFLINE=1
UV="uv run --no-project --python 3.12 --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match --with torch==2.7.1+cu126 --with transformers==4.48.3 --with pymupdf==1.26.4 --with sentence-transformers==3.4.1 --with numpy<2.3"
C=$W/runs/conf; DS=$W/runs/ds; mkdir -p "$W/runs/sens"
OUT=$W/runs/sens/sens_dump${1:+_smoke}.json
srun $UV python sens_dump.py "$C/conf_items.json" "$C/conf_queries.json" "$DS/conf_queries.json" "$OUT" ${1:-}
