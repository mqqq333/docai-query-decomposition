#!/usr/bin/env bash
#SBATCH --partition=compute
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --qos=batch
#SBATCH --job-name=docai-dscore
#SBATCH --output=/workspace/students/qma/docai-group/logs/%x_%j.txt
set -euo pipefail
W=/workspace/students/qma/docai-group; R=$HOME/docai-group/ref_code
export UV_CACHE_DIR=/workspace/students/qma/.uv-cache
cd "$HOME/docai-group/pilot"
# official scorers use eval(): run here, never on the home PC
srun uv run --no-project --python 3.12 python d_score.py "$W/runs/d/d_answers_qwen.json" "$W/runs/conf/conf_items.json,$W/runs/d/d_na_items.json" "$R/mmlb/eval_score.py" "$R/ldu/utils_score_v3.py" "$W/runs/d/d_scored_qwen.json"
