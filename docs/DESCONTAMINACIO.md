# Descontaminació anti-leakage — Julivert

Per garantir que les mètriques d'avaluació reflecteixen generalització real i zero memorització, el conjunt d'entrenament **`sft_v3`** es filtra abans d'entrenar amb `data/decontaminate.py`.

## Índex d'avaluació (23 splits)

Generat amb `scripts/build_eval_splits_index.py` sobre tots els conjunts de test i validació de referència (`data/eval_splits_index/_index_manifest.json`):

- **CLAM (Softcatalà):** `sts-ca_test` (500), `catcola_validation` (1.018), `catcola_test` (9.169), `vilaquad_validation` (400), `casum_test` (10.000), `ifeval_ca_test` (541), `flores_ca_devtest` (1.012), `flores_ca_dev` (997), `flores_en_devtest` (1.012), `flores_es_devtest` (1.012), `mantinc` (300).
- **CatalanBench (BSC-LT / AINA):** `copa_ca_test` (500), `copa_ca_validation` (100), `xstorycloze_ca_eval` (1.511), `arc_ca_easy_test` (2.376), `arc_ca_easy_validation` (570), `arc_ca_challenge_test` (1.172).
- **Benchmarks comunitaris i suite pròpia:** `xaviviro-eval250` (250), `banc-oralitat` (19), `coca-is-not-cocaine` (114), `eval_propio_seed` (7), `eval_propio_batch2` (93), `eval_propio_cultura_dialectes` (55).

Total indexat: **32.728 registres** → **152.007 segments de text**, **3.519.740 13-grames únics** i **60.481 hashes exactes**.

## Algorisme i resultats sobre `sft_v3`

1. Normalització Unicode NFC en minúscules preservant `l·l` i apòstrof català (`normalize_ca`).
2. Rebuig per **coincidència exacta** (`sha1`, ≥5 paraules) o solapament de **qualsevol 13-grama**.
3. Exemples contaminats eliminats en construir `sft_v3`: **1.512** (`885` d'`alia_sft`, `391` de `parallel_es_ca`, `235` d'`instrucat`, `1` de `mentor_ca`).
