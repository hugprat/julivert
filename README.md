# Julivert

**Models de llenguatge oberts especialitzats en català (estàndard IEC/AVL i variants dialectals).**

> **English documentation included below** — see the [English Overview](#english-overview) section.

---

## Resum del projecte (Julivert v1 · Text)

**Julivert** construeix i publica un model obert d'alta qualitat en **català** sobre [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) (~3,8B paràmetres actius per token / 35B MoE + 20,5B PLE, llicència **Apache 2.0**), mitjançant:

1. **Descontaminació estricta i auditable:** índex de **23 splits d'avaluació** (`32.728` registres → `152.007` segments → **`3.519.740` 13-grames únics** i `60.481` hashes exactes) per eliminar qualsevol solapament abans d'entrenar.
2. **Conjunt quirúrgic `sft_v3`:** **`35.676` exemples** nets (`p10/p50/p90 = 29/122/542` tokens; `10.544` seqüències empaquetades / `11,19M` tokens `assistant-only`), amb `53,84%` (`19.207`) de *replay* general ric per evitar l'oblit lèxic, i **`1.512` exemples contaminats eliminats**.
3. **Avaluació completa amb JSONs crus:** CLAM oficial (`Softcatalà`), CatalanBench (`lm-eval`), `eval250` (`@xaviviro`), `banc-oralitat` (`les antípodes`), `coca-is-not-cocaine`, suite pròpia de 155 casos i auditoria d'identitat.

---

## Resultats verificats (`julivert-35b-a3b` · `v3-ck659` FP8)

| Benchmark | Mètrica | Base (`Qwen4-35B-A3B`) | `julivert-35b-a3b` (`v3-ck659`) | Fitxer cru |
|---|---|---:|---:|---|
| **CLAM oficial** (7 blocs) | Mitjana CLAM | 60,58 | **64,71** (+4,13) | [`clam-official.json`](evals/results/julivert-v3-ck659-final/clam-official.json) |
| ↳ `CatCoLA` (CLAM instruct) | MCC / Acc | 37,5 / 70,0% | **52,5 / 85,0%** | [`clam-official.json`](evals/results/julivert-v3-ck659-final/clam-official.json) |
| ↳ `STS-ca` / `CLUB QA` / `CaSum` | Pearson / F1 / ROUGE-L | 76,9 / 75,0 / 43,0 | **78,3 / 77,6 / 45,5** | [`clam-official.json`](evals/results/julivert-v3-ck659-final/clam-official.json) |
| ↳ `IFEval-ca` / `Mantinc` | Strict / Drift pass | 68,3 / 83,7 | **72,0 / 87,0** | [`clam-official.json`](evals/results/julivert-v3-ck659-final/clam-official.json) |
| **CatalanBench** (0-shot `lm-eval`) | `copa_ca` / `arc_ca_easy` / `xstorycloze_ca` | — | **77,40% / 74,96% / 71,08%** | [`catalanbench/summary.json`](evals/results/julivert-v3-ck659-final/catalanbench/summary.json) |
| **`eval250`** (sintaxi, n=250) | Exacte / F1 funcions / JSON vàlid | — | **90,0% / 94,5% / 100,0%** | [`eval250.json`](evals/results/julivert-v3-ck659-final/eval250.json) |
| **`banc-oralitat`** (n=102) | Dins banda `100–180` paraules | — | **75/102 (73,53%)** | [`banc_oralitat_metrics.json`](evals/results/julivert-v3-ck659-final/banc_oralitat_metrics.json) |
| **`coca-is-not-cocaine`** (BF16+LoRA) | *coca* KNN en `catalan_frame` (capa 36) | — | **9/10 català** (0 `cocaine`) | [`coca/summary.json`](evals/results/julivert-v3-ck659-final/coca/summary.json) |
| **Suite pròpia** (155 casos) | `seed` / `batch2` / `cultura_dialectes` | — | **85,71% / 79,57% / 76,36%** | [`evals/results/julivert-v3-ck659-final/`](evals/results/julivert-v3-ck659-final/) |

### Transparència: identitat i formats v1

- **Identitat i *system prompt*:** sense *system prompt*, `v3-ck659` conserva el *prior* del model base (`0/8` Julivert en [`identity_audit.json`](evals/results/julivert-v3-ck659-final/identity_audit.json)). Amb el *system prompt* de Julivert, respon com a Julivert en **8/8** sondes. El reforç directe d'identitat sense *system prompt* i la branca d'àudio (`julivert-veu`) queden per a la **Fase 2**.
- **Quantització i distribució v1:** es publica **BF16 fusionat + adaptador LoRA (`r=32`, `alpha=64`) + recepta FP8 on-the-fly per a `vLLM`**. La conversió GGUF (`llama.cpp`) i la quantització estàtica `MXFP8` (`model_free_ptq` sobre `MegaMoE`) no s'inclouen a la v1 per manca de suport complet d'arquitectura Engram/PLE/MTP a `llama.cpp` i de validació completa en maquinari natiu.

---

## Desplegament ràpid (`vLLM` FP8 on-the-fly)

```bash
# 1. Posar Qwen4-35B-A3B i l'adaptador v3-checkpoint-659 dins ./models/
bash scripts/serve_julivert_fp8.sh v3-checkpoint-659

# 2. Executar les proves unitàries del repositori
python3 -m unittest discover -s tests -v
```

Consulteu la documentació tècnica a:
- [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) — estructura de mòduls i dades.
- [`docs/DESCONTAMINACIO.md`](docs/DESCONTAMINACIO.md) — índex anti-leakage sobre 23 splits.
- [`docs/AVALUACIO.md`](docs/AVALUACIO.md) — com reproduir cada benchmark.
- [`CREDITS.md`](CREDITS.md) — atribucions completes de datasets, benchmarks, metodologies i comunitat.

---

## English Overview

**Julivert** is an open-source project building transparent, reproducible, decontaminated **Catalan Large Language Models** (IEC/AVL normative standard by default, plus Valencian, Balearic, North-Western, Northern, Algherese, and medieval Catalan reading comprehension on request).

### Julivert v1 (Text) Highlights — `julivert-35b-a3b` (`v3-ck659`)
- **Base model:** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) (Apache 2.0, ~3.8B active / 35B MoE + 20.5B PLE).
- **Decontaminated SFT (`sft_v3`):** **35,676** curated examples (53.84% general replay, median 122 tokens, `assistant-only` loss), filtered from 2,471,594 raw records with **1,512 contaminated examples removed** against a 23-split / 3.52M 13-gram index.
- **CLAM (`Softcatala/ai-eval-catalan`):** **64.71** (+4.13 vs base `60.58`, ahead of `gpt-5.4-mini` 63.4 and `qwen3.8-27b` 62.9), with **CatCoLA MCC 52.5 (85.0% acc)** and **Mantinc monolingual 100.0%**.
- **CatalanBench (0-shot `lm-eval`):** `copa_ca` **77.40%**, `arc_ca_easy` **74.96%**, `xstorycloze_ca` **71.08%**, `catcola` **67.68% acc / 0.0808 MCC**.
- **`eval250` syntax (`n=250`):** **100.0% valid JSON**, **90.0% exact match**, **94.5% functions F1** (`CPRED` remains the main bottleneck at 13.3%).
- **`banc-oralitat` (`n=102`):** **73.53%** (75/102) within the 100–180-word oral target band; 9.8% format warnings (asterisks only; 0 lists, headings, or emojis).
- **`coca-is-not-cocaine` (BF16+LoRA, layer 36):** *coca* retrieves **9/10 Catalan anchors** in `catalan_frame` and **8/10** in `neutral_ca` (0 `cocaine`), while structural collision remains without context (`bare`: 0 Catalan / 7 Anglo / 3 noise).
- **Dataset licensing policy:** Hugging Face dataset cards exclude all non-redistributable proprietary synthetic outputs and publish only 100% extractive **CC BY-SA 4.0** corpora (`Cyberdinu/julivert-curated-ca`, 37,631 rows) and the **CC BY 4.0** evaluation suite (`Cyberdinu/julivert-eval-ca`, 155 cases).
- **Known limitation & Phase 2 scope:** Without a system prompt, `v3-ck659` still falls back to base-model identity (`0/8`); with the recommended Julivert system prompt it achieves `8/8`. GGUF (`llama.cpp` lacks upstream Qwen4 Engram/PLE/MTP support), `MXFP8` PTQ, audio (`julivert-veu`), and prompt-free identity hardening are scheduled for Phase 2.

### Quick Verification
```bash
python3 -m unittest discover -s tests -v
cd web && npm ci --no-audit --no-fund && npm run build
```

## Llicència / License

- Codi, receptes i pesos de `julivert-35b-a3b`: **Apache 2.0** ([`LICENSE`](LICENSE)).
- Suite pròpia d'avaluació (`evals/eval_propio_*.jsonl`): **CC BY 4.0**.
- Corpus extractius curats (`Cyberdinu/julivert-curated-ca`): **CC BY-SA 4.0**.
