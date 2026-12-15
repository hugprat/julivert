#!/usr/bin/env python3
"""
Constructor del corpus CPT (Continued Pretraining) de Julivert.

Mezcla:
  - Bloques paralelos ES<->CA (formato alineado bilingüe para subir FLORES)
  - Catalán fresco (DOGC, gencat, Viquipèdia, Aina)
  - Proporción configurable de inglés/código anti-forgetting (~12%, lección HiTZ/EHU)

Filtra por longitud mínima, deduplica por hash y descontamina contra splits de test.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

from data.decontaminate import DecontaminationIndex


def format_parallel_cpt(src: str, ca: str, flip: bool = False, src_label: str = "Castellà") -> str:
    if not flip:
        return f"{src_label}: {src.strip()}\nCatalà: {ca.strip()}"
    return f"Català: {ca.strip()}\n{src_label}: {src.strip()}"


def build_cpt_corpus(
    ca_paths: list[Path],
    parallel_paths: list[Path],
    replay_en_paths: list[Path],
    output_path: Path,
    report_path: Path,
    eval_dir: Path | None = None,
    min_chars: int = 80,
    seed: int = 42,
) -> dict:
    rng = random.Random(seed)
    idx: DecontaminationIndex | None = None
    if eval_dir and eval_dir.exists():
        idx = DecontaminationIndex(ngram_size=13)
        idx.load_eval_dir(eval_dir)

    seen: set[str] = set()
    docs: list[dict] = []
    counts = {"ca_mono": 0, "parallel_es_ca": 0, "replay_en": 0, "dropped_short": 0, "dropped_dup": 0, "dropped_contam": 0}

    def accept(text: str, bucket: str) -> None:
        text = text.strip()
        if len(text) < min_chars:
            counts["dropped_short"] += 1
            return
        h = hashlib.sha1(text.encode("utf-8")).hexdigest()
        if h in seen:
            counts["dropped_dup"] += 1
            return
        if idx is not None:
            hit, _ = idx.is_contaminated(text)
            if hit:
                counts["dropped_contam"] += 1
                return
        seen.add(h)
        docs.append({"bucket": bucket, "text": text})
        counts[bucket] += 1

    for p in ca_paths:
        if not p.exists():
            continue
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                txt = rec.get("text") or rec.get("content") or ""
                if isinstance(txt, str):
                    accept(txt, "ca_mono")

    for p in parallel_paths:
        if not p.exists():
            continue
        with p.open("r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                if not line.strip():
                    continue
                rec = json.loads(line)
                # Accepta parells ES<->CA (clau es) i EN<->CA (clau en)
                src, src_label = None, "Castellà"
                if isinstance(rec.get("es"), str):
                    src = rec["es"]
                elif isinstance(rec.get("en"), str):
                    src, src_label = rec["en"], "Anglès"
                ca = rec.get("ca")
                if isinstance(src, str) and isinstance(ca, str):
                    accept(format_parallel_cpt(src, ca, flip=(i % 2 == 1), src_label=src_label), "parallel_es_ca")

    for p in replay_en_paths:
        if not p.exists():
            continue
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                txt = rec.get("text") or rec.get("content") or ""
                if isinstance(txt, str):
                    accept(txt, "replay_en")

    rng.shuffle(docs)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fout:
        for d in docs:
            fout.write(json.dumps(d, ensure_ascii=False) + "\n")

    report = {
        "output": str(output_path),
        "total_docs": len(docs),
        "decontaminated": idx is not None,
        "counts": counts,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Constructor corpus CPT Julivert")
    ap.add_argument("--ca", action="append", type=Path, default=[])
    ap.add_argument("--parallel", action="append", type=Path, default=[])
    ap.add_argument("--replay-en", action="append", type=Path, default=[])
    ap.add_argument("--eval-dir", type=Path, default=None)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--min-chars", type=int, default=80)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rep = build_cpt_corpus(
        ca_paths=args.ca,
        parallel_paths=args.parallel,
        replay_en_paths=args.replay_en,
        output_path=args.output,
        report_path=args.report,
        eval_dir=args.eval_dir,
        min_chars=args.min_chars,
        seed=args.seed,
    )
    print(json.dumps(rep, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
