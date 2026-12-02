#!/usr/bin/env bash
#SBATCH --partition=compute
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:30:00
#SBATCH --job-name=docai-fetch
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
# Download MMLongBench-Doc PDFs + question metadata (HF dataset yubo2333/MMLongBench-Doc, no license declared on HF).
set -euo pipefail
D=/workspace/students/qma/docai-group/data
mkdir -p "$D/documents"
cd "$D"
curl -sL -o samples_github.json https://raw.githubusercontent.com/mayubo2333/MMLongBench-Doc/main/data/samples.json
curl -s https://huggingface.co/api/datasets/yubo2333/MMLongBench-Doc/tree/main/documents \
  | python3 -c "import json,sys; [print(x['path']) for x in json.load(sys.stdin)]" > doc_list.txt
while read -r p; do
  f="documents/$(basename "$p")"
  [ -s "$f" ] || curl -sfL -o "$f" "https://huggingface.co/datasets/yubo2333/MMLongBench-Doc/resolve/main/$p"
done < doc_list.txt
echo "pdfs: $(ls documents | wc -l)  size: $(du -sh documents | cut -f1)"
