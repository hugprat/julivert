#!/bin/bash
# Wrapper reproducible de CatalanBench (EleutherAI/lm-evaluation-harness)
#
# Uso:
#   ./evals/run_catalanbench.sh <modelo_id> <base_url_openai> <output_dir>
# Ejemplo:
#   ./evals/run_catalanbench.sh julivert http://127.0.0.1:8888/v1/chat/completions evals/results/julivert-v3-ck659-final/catalanbench
set -euo pipefail

MODEL="${1:?Uso: $0 <model_id> <endpoint_url> <output_dir>}"
ENDPOINT="${2:?Falta endpoint_url (ej. http://127.0.0.1:8888/v1/chat/completions)}"
OUT_DIR="${3:?Falta output_dir}"

TASKS="${TASKS:-copa_ca,xstorycloze_ca,arc_ca_easy,catcola}"
TOKENIZER="${TOKENIZER:-Qwen/Qwen4-35B-A3B}"
LM_EVAL="${LM_EVAL:-evals/ai-eval-catalan/llm/.venv/bin/lm_eval}"

mkdir -p "$OUT_DIR"
exec "$LM_EVAL" \
  --model local-completions \
  --model_args "model=${MODEL},tokenizer=${TOKENIZER},base_url=${ENDPOINT%/chat/completions}/completions,num_concurrent=4,max_retries=3" \
  --trust_remote_code \
  --tasks "$TASKS" \
  --output_path "$OUT_DIR" \
  --log_samples
