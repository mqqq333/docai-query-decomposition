#!/usr/bin/env bash
#SBATCH --partition=students
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=01:00:00
#SBATCH --qos=batch
#SBATCH --job-name=docai-h3rel
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
cd "$HOME/docai-group/pilot"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache HF_HOME=/workspace/students/qma/.hf-cache
export TOKENIZERS_PARALLELISM=false UV_HTTP_TIMEOUT=600 UV_HTTP_RETRIES=5 UV_CONCURRENT_DOWNLOADS=4
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
# GTX 1080 Ti (sm_61): CUDA 13 wheels dropped Pascal, so pin the cu126 build of torch
srun uv run --no-project --python 3.12 \
  --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match \
  --with "torch==2.7.1+cu126" --with transformers==4.48.3 \
  --with pymupdf==1.26.4 --with sentence-transformers==3.4.1 --with "numpy<2.3" \
  python h3_pilot_rel.py "$W/data/queries_practice.json" "$W/runs/pilot_pagerrf2/p35_practice_hits.json" "$W/data/documents" "$W/runs/pilot/queries_ldu_practice.json" "$W/runs/pilot_ldu/ldu_practice_hits.json" "$W/runs/pilot/ldu_split.json" "$W/data/longdocurl/pdfs" "$W/runs/pilot/h3_pilot_rel.json"
cp "$W/runs/pilot/h3_pilot_rel.json" "$W/runs/p6g_in/"
