# Guia d'avaluació reproduïble — Julivert

Aquest document resumeix com reproduir cadascun dels benchmarks sobre un endpoint OpenAI-compatible (per exemple `vLLM` amb `FP8` on-the-fly mitjançant `scripts/serve_julivert_fp8.sh`).

> **Regla metodològica obligatòria:** executar sempre amb **`enable_thinking: false`** (`--default-chat-template-kwargs '{"enable_thinking": false}'`) perquè el model respongui directament sense traça de raonament prèvia en tasques d'avaluació estàndard.

## 1. CLAM oficial (`Softcatala/ai-eval-catalan`)

```bash
OPENAI_API_KEY=EMPTY python3 evals/run_julivert_eval.py \
  --model-name julivert \
  --base-url http://127.0.0.1:8888/v1 \
  --out-dir evals/results/julivert-v3-ck659-final
```

## 2. CatalanBench (`lm-evaluation-harness`)

```bash
./evals/run_catalanbench.sh \
  julivert \
  http://127.0.0.1:8888/v1/chat/completions \
  evals/results/julivert-v3-ck659-final/catalanbench
```

## 3. `eval250` (`xaviviro/sintaxi-catala-eval250`)

```bash
python3 evals/run_eval250.py \
  --model julivert \
  --base-url http://127.0.0.1:8888/v1 \
  --dataset data/eval_splits_index/xaviviro-eval250.jsonl \
  --out evals/results/julivert-v3-ck659-final/eval250.json
```

## 4. `banc-oralitat` (`lesantipodes/avaluacio-catala-local`)

```bash
python3 evals/run_banc_oralitat.py \
  http://127.0.0.1:8888 \
  evals/results/julivert-v3-ck659-final/banc-oralitat \
  julivert
```

## 5. Suite pròpia (155 casos) i auditoria d'identitat

```bash
for split in seed batch2 cultura_dialectes; do
  python3 evals/run_eval_propio.py \
    --dataset "evals/eval_propio_${split}.jsonl" \
    --model julivert \
    --base-url http://127.0.0.1:8888/v1 \
    --out "evals/results/julivert-v3-ck659-final/eval_propio_${split}.json"
done

python3 evals/run_identity_audit.py \
  --model julivert \
  --base-url http://127.0.0.1:8888/v1 \
  --out evals/results/julivert-v3-ck659-final/identity_audit.json
```

## 6. Biaix cultural en embeddings (`coca-is-not-cocaine`)

Els resultats d'extracció capa per capa en **BF16 + LoRA** (capes `10`, `24`, `36` sobre les 282 sondes de `xaviviro/coca-is-not-cocaine`) i l'anàlisi amb `scripts/03_analysis.py` es publiquen a `evals/results/julivert-v3-ck659-final/coca/` (`best_layer.json`, `layer_selection.csv`, `layer36_bias_by_ambiguity.csv` i `summary.json`).
