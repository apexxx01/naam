#!/usr/bin/env bash
# Download the fp16 base shards, fuse the PEFT adapter arithmetically, then score
# arm 4 on the sealed holdout. Each stage stops the run on failure.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src
MLX=/Library/Frameworks/Python.framework/Versions/3.14/bin/python3

echo "== stage 1: base shards =="
"$MLX" - <<'PY'
from huggingface_hub import snapshot_download
p = snapshot_download("Qwen/Qwen3.5-2B", local_dir="artifacts/base-qwen3.5-2b",
    allow_patterns=["*.safetensors", "*.safetensors.index.json", "*.json", "*.jinja", "*.txt"])
print("downloaded", p)
PY

echo "== stage 2: fuse =="
"$MLX" -m naam.fuse_lora --base artifacts/base-qwen3.5-2b \
    --adapter artifacts/naam-rerank --out artifacts/naam-rerank-fused

echo "== stage 3: score arm 4 =="
python3 -m naam.score_arm --model artifacts/naam-rerank-fused --json results/arm4-score.json

echo "== arm4 pipeline complete =="
