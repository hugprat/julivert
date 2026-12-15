#!/usr/bin/env bash
# Levanta Qwen4-35B-A3B con cuantización FP8 on-the-fly (~55 GB) + adaptador LoRA de Julivert en vLLM.
#
# Uso:
#   bash scripts/serve_julivert_fp8.sh                         # Solo base Qwen4-35B-A3B FP8
#   bash scripts/serve_julivert_fp8.sh v3-checkpoint-659       # Base FP8 + LoRA julivert=v3-checkpoint-659
set -euo pipefail

CKPT="${1:-}"
IMAGE="${VLLM_IMAGE:-vllm/vllm-openai:qwen4}"
HOST_MODELS_DIR="${HOST_MODELS_DIR:-$PWD/models}"
MODEL_DIR="${MODEL_DIR:-/models/Qwen4-35B-A3B}"
LORA_ROOT="${LORA_ROOT:-/models/julivert-lora}"
PORT="${PORT:-8888}"
GPU_MEM="${GPU_MEM:-0.70}"
MAX_MODEL_LEN="${MAX_MODEL_LEN:-131072}"
ENABLE_MTP="${ENABLE_MTP:-1}"
ENGRAM_DISK_OFFLOAD="${ENGRAM_DISK_OFFLOAD:-1}"

EXTRA_ARGS=()
if [[ "$ENGRAM_DISK_OFFLOAD" == "1" ]]; then
  EXTRA_ARGS+=(--engram-config '{"disk_offload": true}')
fi
if [[ "$ENABLE_MTP" == "1" ]]; then
  EXTRA_ARGS+=(--speculative-config '{"method":"mtp","num_speculative_tokens":3,"index_share_for_mtp_iteration":true}')
fi
if [[ -n "$CKPT" ]]; then
  if [[ ! -d "${HOST_MODELS_DIR}/julivert-lora/${CKPT}" ]]; then
    echo "ERROR: No existe ${HOST_MODELS_DIR}/julivert-lora/${CKPT}" >&2
    exit 1
  fi
  EXTRA_ARGS+=(--enable-lora --max-lora-rank 64 --lora-modules "julivert=${LORA_ROOT}/${CKPT}")
fi

docker rm -f julivert-fp8 >/dev/null 2>&1 || true

exec docker run -d --name julivert-fp8 --gpus all --network host --ipc=host \
  --memory=100g --memory-swap=108g --oom-score-adj=500 \
  -v "${HOST_MODELS_DIR}:/models" \
  -e VLLM_USE_RUST_FRONTEND=1 \
  "$IMAGE" \
  "$MODEL_DIR" \
  --served-model-name qwen4-35b-a3b-fp8 \
  --trust-remote-code \
  --quantization fp8 \
  --dtype bfloat16 \
  --max-model-len "$MAX_MODEL_LEN" \
  --gpu-memory-utilization "$GPU_MEM" \
  --disable-flashinfer-autotune \
  --enable-auto-tool-choice \
  --tool-call-parser qwen4 \
  --reasoning-parser qwen4 \
  --default-chat-template-kwargs '{"enable_thinking": false}' \
  --host 0.0.0.0 \
  --port "$PORT" \
  "${EXTRA_ARGS[@]}"
