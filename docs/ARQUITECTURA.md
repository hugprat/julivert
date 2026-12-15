# Arquitectura del repositori — Julivert

Aquest repositori conté la recepta reproducible, els scripts de curació i descontaminació, la suite d'avaluació catalana, els resultats crus i el codi font del lloc web de **Julivert**.

## Mòduls

| Mòdul | Ruta | Propòsit |
|---|---|---|
| **1. Dades i descontaminació** | `data/decontaminate.py`, `data/build_sft_v3.py`, `data/build_sft_v2.py`, `scripts/build_eval_splits_index.py`, `scripts/verify_catalan_lt.py` | Índex de 13-grames + exact-match sobre 23 splits d'avaluació (`3,52M` 13-grames), constructor quirúrgic `sft_v3` (`35.676` exemples) i verificador LanguageTool 6.8. |
| **2. Entrenament** | `train/train_qwen4_fsdp.py`, `train/merge_conquer.py`, `scripts/build_identity_pairs.py`, `scripts/synthesize_identity.py` | Entrenament LoRA FSDP/PEFT sobre `Qwen/Qwen4-35B-A3B` amb pèrdua `assistant-only` i generació d'exemples d'identitat. |
| **3. Inferència** | `scripts/serve_julivert_fp8.sh` | Desplegament reproducible de `Qwen4-35B-A3B` + LoRA `v3-checkpoint-659` en `vLLM` amb FP8 on-the-fly, decodificació especulativa MTP i `Engram disk_offload`. |
| **4. Avaluació i resultats** | `evals/run_julivert_eval.py`, `evals/run_catalanbench.sh`, `evals/run_eval250.py`, `evals/run_banc_oralitat.py`, `evals/run_eval_propio.py`, `evals/run_identity_audit.py`, `evals/results/julivert-v3-ck659-final/` | Execució reproducible de CLAM, CatalanBench, `eval250`, `banc-oralitat`, suite pròpia (155 casos) i auditoria d'identitat, amb JSONs crus publicats. |
| **5. Web pública** | `web/` | Lloc estàtic en Astro + Caddy (`julivert.file.cat`) amb informació del model, datasets, benchmarks i atribucions. |
