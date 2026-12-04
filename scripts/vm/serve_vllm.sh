#!/usr/bin/env bash
# Start a vLLM server on a rented GPU, on the container's port 8000, which vast.ai publishes on
# the host's public IP (machine config open_ports). Clients on the laptop reach it directly at
# http://<ip>:<external port>/v1, no ssh tunnel.
# Usage (on the instance; uploaded and started by `mas-serve up`, src/vast_hosting/serve/cli.py):
#   bash serve_vllm.sh [model] [revision] [reasoning parser|none] [max model length]
#                      [gpu memory utilization] [kv cache dtype]
#
# The endpoint is public, so it must require a key: VLLM_API_KEY must be set (mas-serve installs
# it over ssh into /etc/profile.d/, which this script's login shell reads). vLLM reads the key
# from that variable itself, so it never appears on a command line or in `ps` (docs/CODING.md,
# secrets rule). vLLM then rejects /v1 requests without `Authorization: Bearer <key>`; mas-serve
# checks that it does.
#
# The served model name is derived from what is served, e.g. Qwen/Qwen3-8B at main (commit
# b968826...) -> qwen3-8b.main.b968826, so every run log that names the model also names the
# exact weights. Intentionally not passed by hand: a hand-typed name can disagree with what is
# served.
set -euo pipefail

: "${VLLM_API_KEY:?VLLM_API_KEY is not set: the public endpoint would be open to anyone}"

# vLLM and its Python packages live in this venv in the vastai/vllm image.
source /venv/main/bin/activate

MODEL="${1:-Qwen/Qwen3-4B-Instruct-2507}"
REVISION="${2:-main}"
# A model with a thinking part needs its parser (qwen3 for Qwen3-8B, deepseek_r1 for the 2507
# Thinking models), so the reasoning comes back separately from the answer; "none" otherwise.
REASONING_PARSER="${3:-none}"
# Context length (prompt + reply); vLLM refuses a length above the model's own.
MAX_MODEL_LEN="${4:-32768}"
# Share of GPU memory vLLM may take, and the KV-cache dtype (auto = model dtype; fp8 doubles the
# cache). Serve config fields gpu_memory_utilization and kv_cache_dtype (serve/config.py).
GPU_MEMORY_UTILIZATION="${5:-0.90}"
KV_CACHE_DTYPE="${6:-auto}"

# Branch names move; the commit hash records which weights were served.
SHA=$(python3 -c "import sys; from huggingface_hub import HfApi; print(HfApi().model_info(sys.argv[1], revision=sys.argv[2]).sha)" "$MODEL" "$REVISION")
SERVED_NAME="$(basename "$MODEL" | tr '[:upper:]' '[:lower:]').${REVISION}.${SHA:0:7}"
echo "[serve_vllm] $(date -Is) model=$MODEL revision=$REVISION sha=$SHA served_name=$SERVED_NAME reasoning_parser=$REASONING_PARSER max_model_len=$MAX_MODEL_LEN gpu_memory_utilization=$GPU_MEMORY_UTILIZATION kv_cache_dtype=$KV_CACHE_DTYPE hf_token=$([[ -n "${HF_TOKEN:-}" ]] && echo yes || echo no) vllm=$(vllm --version)"
nvidia-smi --query-gpu=name,memory.total,power.limit --format=csv

PARSER_ARGS=()
if [[ "$REASONING_PARSER" != "none" ]]; then
  PARSER_ARGS=(--reasoning-parser "$REASONING_PARSER")
fi

exec vllm serve "$MODEL" \
  --revision "$SHA" \
  --served-model-name "$SERVED_NAME" \
  --host 0.0.0.0 --port 8000 \
  --dtype bfloat16 \
  --max-model-len "$MAX_MODEL_LEN" \
  --gpu-memory-utilization "$GPU_MEMORY_UTILIZATION" \
  --kv-cache-dtype "$KV_CACHE_DTYPE" \
  --seed 0 \
  "${PARSER_ARGS[@]}"
