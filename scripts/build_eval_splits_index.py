#!/usr/bin/env python3
"""Buida TOTS els splits d'avaluació de tercers a JSONL per a la descontaminació.

Cobreix: CLAM (sts-ca, CatCoLA, VilaQuAD, CaSum, FLORES, IFEval-ca),
CatalanBench (COPA-ca, xstorycloze, ARC-ca) i els fitxers locals
(mantinc, eval250, banc-oralitat, coca-is-not-cocaine).

Sortida: data/eval_splits_index/<nom>.jsonl (un registre per línia, sense modificar).
Executa amb el venv d'evals: evals/ai-eval-catalan/llm/.venv/bin/python
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import shutil
from pathlib import Path

from datasets import load_dataset

# (repo, config, split, nom_sortida)
HF_JOBS = [
    ("projecte-aina/sts-ca", None, "test", "sts-ca_test"),
    # flores: facebook/flores i flores_plus son gated; mirall lliure amb les mateixes
    # frases dev/devtest de flores200. trust_remote_code el posa dump_split.
    ("Muennighoff/flores200", "cat_Latn", "devtest", "flores_ca_devtest"),
    ("Muennighoff/flores200", "cat_Latn", "dev", "flores_ca_dev"),
    ("Muennighoff/flores200", "eng_Latn", "devtest", "flores_en_devtest"),
    ("Muennighoff/flores200", "spa_Latn", "devtest", "flores_es_devtest"),
    ("nbel/CatCoLA", None, "validation", "catcola_validation"),
    ("nbel/CatCoLA", None, "test", "catcola_test"),
    ("projecte-aina/vilaquad", None, "validation", "vilaquad_validation"),
    ("projecte-aina/casum", None, "test", "casum_test"),
    ("projecte-aina/IFEval_ca", None, "test", "ifeval_ca_test"),
    ("projecte-aina/COPA-ca", None, "test", "copa_ca_test"),
    ("projecte-aina/COPA-ca", None, "validation", "copa_ca_validation"),
    ("projecte-aina/xstorycloze_ca", "ca", "eval", "xstorycloze_ca_eval"),
    ("projecte-aina/arc_ca", "ARC-Easy", "test", "arc_ca_easy_test"),
    ("projecte-aina/arc_ca", "ARC-Easy", "validation", "arc_ca_easy_validation"),
    ("projecte-aina/arc_ca", "ARC-Challenge", "test", "arc_ca_challenge_test"),
]


def dump_split(repo: str, config: str | None, split: str, out: Path) -> int:
    kwargs: dict = {"trust_remote_code": True}
    if config:
        kwargs["name"] = config
    ds = load_dataset(repo, split=split, **kwargs)
    n = 0
    with out.open("w", encoding="utf-8") as f:
        for rec in ds:
            f.write(json.dumps(dict(rec), ensure_ascii=False, default=str) + "\n")
            n += 1
    return n


def copy_jsonl(src: Path, out: Path) -> int:
    if not src.exists():
        raise FileNotFoundError(f"No trobat: {src}")
    n = 0
    with src.open("r", encoding="utf-8") as fin, out.open("w", encoding="utf-8") as fout:
        for line in fin:
            s = line.strip()
            if not s:
                continue
            fout.write(s + "\n")
            n += 1
    return n


def dump_mantinc(out: Path) -> int:
    from mantinc import dataset_path as mantinc_dataset_path

    return copy_jsonl(mantinc_dataset_path(), out)


def dump_banc_oralitat(repo_root: Path, out: Path) -> int:
    script = repo_root / "evals/avaluacio-catala-local/banc-oralitat/banc_catala_run.py"
    spec = importlib.util.spec_from_file_location("banc_catala_run", script)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = []
    for k, q in getattr(mod, "QUESTIONS", {}).items():
        rows.append({"id": f"banc_{k}", "text": q})
    for k, v in getattr(mod, "VARIANTS", {}).items():
        rows.append({"id": f"banc_variant_{k}", "text": v})
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(rows)


def dump_coca(repo_root: Path, out: Path) -> int:
    data_dir = repo_root / "evals/coca-is-not-cocaine/data"
    n = 0
    with out.open("w", encoding="utf-8") as fout:
        for csv_path in sorted(data_dir.glob("*.csv")):
            with csv_path.open("r", encoding="utf-8") as fin:
                for row in csv.DictReader(fin):
                    row["_file"] = csv_path.name
                    fout.write(json.dumps(row, ensure_ascii=False) + "\n")
                    n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-dir", type=Path, default=Path("data/eval_splits_index"))
    ap.add_argument("--eval250", type=Path, default=Path("./data/eval250.jsonl"))
    ap.add_argument("--only-missing", action="store_true", help="No re-descarrega fitxers HF ja existents")
    args = ap.parse_args()
    out_dir = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    repo_root = Path(__file__).resolve().parent.parent

    total = {}
    for repo, config, split, name in HF_JOBS:
        out = out_dir / f"{name}.jsonl"
        if args.only_missing and out.exists() and out.stat().st_size > 0:
            n = sum(1 for l in out.open(encoding="utf-8") if l.strip())
            print(f"SKIP {name}: {n} registres (ja existent)")
            total[name] = n
            continue
        try:
            n = dump_split(repo, config, split, out)
            print(f"OK  {name}: {n} registres ({repo} [{split}])")
            total[name] = n
        except Exception as e:  # noqa: BLE001
            print(f"ERR {name}: {e!r}")
            total[name] = -1

    local_jobs = [
        ("mantinc", lambda o: dump_mantinc(o)),
        ("xaviviro-eval250", lambda o: copy_jsonl(args.eval250, o)),
        ("banc-oralitat", lambda o: dump_banc_oralitat(repo_root, o)),
        ("coca-is-not-cocaine", lambda o: dump_coca(repo_root, o)),
        ("eval_propio_seed", lambda o: copy_jsonl(repo_root / "evals/eval_propio_seed.jsonl", o)),
        ("eval_propio_batch2", lambda o: copy_jsonl(repo_root / "evals/eval_propio_batch2-DRAFT.jsonl", o)),
        ("eval_propio_cultura_dialectes", lambda o: copy_jsonl(repo_root / "evals/eval_propio_cultura_dialectes.jsonl", o)),
    ]
    for name, fn in local_jobs:
        out = out_dir / f"{name}.jsonl"
        try:
            n = fn(out)
            print(f"OK  {name}: {n} registres (local)")
            total[name] = n
        except Exception as e:  # noqa: BLE001
            print(f"ERR {name}: {e!r}")
            total[name] = -1

    (out_dir / "_index_manifest.json").write_text(
        json.dumps(total, indent=2) + "\n", encoding="utf-8"
    )
    print(f"TOTAL SPLITS INDEXATS: {sum(1 for v in total.values() if v > 0)}/{len(total)}")


if __name__ == "__main__":
    main()
