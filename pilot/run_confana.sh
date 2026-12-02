#!/usr/bin/env bash
#SBATCH --partition=compute
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=01:00:00
#SBATCH --qos=batch
#SBATCH --job-name=docai-confana
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group
cd "$HOME/docai-group/pilot"; mkdir -p "$W/runs/conf"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache HF_HOME=/workspace/students/qma/.hf-cache
export TOKENIZERS_PARALLELISM=false UV_HTTP_TIMEOUT=600 UV_HTTP_RETRIES=5 UV_CONCURRENT_DOWNLOADS=4
UV="uv run --no-project --python 3.12 --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match --with torch==2.7.1+cu126 --with transformers==4.48.3 --with pymupdf==1.26.4 --with sentence-transformers==3.4.1 --with numpy<2.3"
C=$W/runs/conf                                   # items, X (shared)
F=${FUSION:?set FUSION=rrf or FUSION=max}          # D11: sbatch --export=ALL,FUSION=max run_confana.sh
case $F in rrf) H=$C ;; max) H=$W/runs/conf_max ;; *) echo "bad FUSION $F"; exit 2 ;; esac
cd "$HOME/docai-group/pilot"
cd ../scripts
srun $UV python conf_analysis.py "$C/conf_items.json" "$H/conf_hits.json" "$H/conf_h3_rel.json" "$H/conf_h3_rel_undefined.json" "$H/conf_h3_raw.json" "$C/conf_x_notable.json" "$H/conf_analysis.md" "$F"
