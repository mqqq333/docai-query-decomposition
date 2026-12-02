#!/usr/bin/env bash
#SBATCH --partition=compute
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=02:00:00
#SBATCH --job-name=docai-ldu
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
# LongDocURL feasibility: fetch PDFs (2.6 GB, HF dengchao/LongDocURL) + text-layer / page-index check.
set -euo pipefail
W=/workspace/students/qma/docai-group
L=$W/data/longdocurl
mkdir -p "$L" "$W/runs/pilot"
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache
cd "$L"
if [ ! -d pdfs ]; then
  curl -sSL --retry 5 -o pdf_files.tar.gz \
    https://huggingface.co/datasets/dengchao/LongDocURL/resolve/main/pdf_files.tar.gz
  mkdir -p pdfs && tar -xzf pdf_files.tar.gz -C pdfs && rm pdf_files.tar.gz
fi
curl -sSL --retry 5 -o LongDocURL_public.jsonl \
  https://huggingface.co/datasets/dengchao/LongDocURL/resolve/main/LongDocURL_public.jsonl
echo "pdfs: $(find pdfs -name '*.pdf' | wc -l)"
cd "$HOME/docai-group/pilot"
srun uv run --no-project --python 3.12 --with pymupdf==1.26.4 \
  python ldu_check.py "$L/LongDocURL_public.jsonl" "$L/pdfs" "$W/runs/pilot/ldu_check.md"
