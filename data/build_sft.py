#!/usr/bin/env python3
"""
Constructor del dataset SFT unificado de Julivert (formato ChatML `messages`).

Combina fuentes catalanas verificadas con separación estricta de splits de test:
  1. nbel/CatCoLA (SOLO split train — aceptabilidad gramatical normativa)
  2. xaviviro/sintaxi-catala-destillada-20k-reforc2 (análisis sintáctico JSON)
  3. projecte-aina/InstruCAT + BSC-LT/InstrucatQA (instrucciones y QA conciso)
  4. BSC-LT/Spanish-Valencian_Catalan_Parallel_Corpus (submuestra traducción ES<->CA)
  5. Refuerzo manual/sintético propio (si se pasa --extra-jsonl)

Pasa automáticamente por `data/decontaminate.py` si se indica `--eval-dir`,
emitiendo un informe auditable de descontaminación y estadísticas por fuente.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Iterable

from data.decontaminate import DecontaminationIndex

SYSTEM_CA = (
    "Ets un assistent expert en llengua catalana. Respon sempre en un català "
    "natural, precís i normatiu (IEC/AVL), de manera clara i concisa."
)


def make_chat(user: str, assistant: str, source: str, system: str = SYSTEM_CA) -> dict:
    return {
        "source": source,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user.strip()},
            {"role": "assistant", "content": assistant.strip()},
        ],
    }


def iter_jsonl(path: Path) -> Iterable[dict]:
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def convert_catcola_record(rec: dict) -> dict | None:
    """Convierte una fila de CatCoLA (SOLO train) en tarea de juicio normativo."""
    sent = rec.get("sentence") or rec.get("text")
    label = rec.get("label")
    if not isinstance(sent, str) or label is None:
        return None
    acceptable = str(label).strip() in ("1", "True", "true", "acceptable")
    prompt = (
        "Indica si l'oració següent és gramaticalment acceptable en català normatiu. "
        "Respon únicament «Acceptable» o «Inacceptable».\n\n"
        f"Oració: {sent.strip()}"
    )
    answer = "Acceptable" if acceptable else "Inacceptable"
    return make_chat(prompt, answer, source="catcola_train")


def convert_generic_sft(rec: dict, source: str) -> dict | None:
    """Normaliza formatos (messages / instruction+output / prompt+response)."""
    if isinstance(rec.get("messages"), list) and len(rec["messages"]) >= 2:
        return {"source": source, "messages": rec["messages"]}
    user = rec.get("instruction") or rec.get("prompt") or rec.get("question") or rec.get("input")
    inp = rec.get("context") or rec.get("input")
    ans = rec.get("output") or rec.get("response") or rec.get("answer")
    if not (isinstance(user, str) and isinstance(ans, str) and user.strip() and ans.strip()):
        return None
    if isinstance(inp, str) and inp.strip() and inp != user:
        user = f"{user.strip()}\n\n{inp.strip()}"
    return make_chat(user, ans, source=source)


def convert_parallel_pair(rec: dict, direction: str, source: str = "parallel_es_ca") -> dict | None:
    ca = rec.get("ca") or rec.get("catalan") or rec.get("tgt")
    es = rec.get("es") or rec.get("spanish") or rec.get("src")
    if not (isinstance(ca, str) and isinstance(es, str) and ca.strip() and es.strip()):
        return None
    if direction == "es2ca":
        return make_chat(f"Tradueix al català el text següent:\n\n{es.strip()}", ca, source=f"{source}_es2ca")
    return make_chat(f"Traduce al castellano el siguiente texto:\n\n{ca.strip()}", es, source=f"{source}_ca2es")


def build_sft_dataset(
    inputs: list[tuple[str, Path, str]],
    output_path: Path,
    report_path: Path,
    eval_dir: Path | None = None,
    seed: int = 42,
    max_per_source: int | None = None,
) -> dict:
    """
    inputs: lista de (kind, path, source_name)
      kind in {'catcola', 'generic', 'parallel'}
    """
    rng = random.Random(seed)
    idx: DecontaminationIndex | None = None
    if eval_dir and eval_dir.exists():
        idx = DecontaminationIndex(ngram_size=13)
        idx.load_eval_dir(eval_dir)

    seen_hashes: set[str] = set()
    all_records: list[dict] = []
    stats: dict[str, dict[str, int]] = {}

    for kind, path, source in inputs:
        if not path.exists():
            stats[source] = {"missing": 1}
            continue
        source_recs: list[dict] = []
        raw_count = 0
        dedup_dropped = 0
        contam_dropped = 0

        for i, rec in enumerate(iter_jsonl(path)):
            raw_count += 1
            # Descontaminación sobre el registro crudo ANTES de envolver en prompt
            # (crucial para frases cortas de CatCoLA < 13 palabras)
            if idx is not None:
                raw_hit = False
                for v in rec.values():
                    if isinstance(v, str) and v.strip():
                        h_raw, _ = idx.is_contaminated(v)
                        if h_raw:
                            raw_hit = True
                            break
                if raw_hit:
                    contam_dropped += 1
                    continue

            if kind == "catcola":
                item = convert_catcola_record(rec)
            elif kind == "parallel":
                item = convert_parallel_pair(rec, "es2ca" if i % 2 == 0 else "ca2es", source=source)
            else:
                item = convert_generic_sft(rec, source=source)

            if item is None:
                continue

            # Deduplicación exacta sobre contenido user+assistant
            sig_text = "\n".join(m["content"] for m in item["messages"] if m["role"] != "system")
            h = hashlib.sha1(sig_text.encode("utf-8")).hexdigest()
            if h in seen_hashes:
                dedup_dropped += 1
                continue

            # Segunda pasada de descontaminación sobre el contenido final
            if idx is not None:
                hit, _ = idx.is_contaminated(sig_text)
                if hit:
                    contam_dropped += 1
                    continue

            seen_hashes.add(h)
            source_recs.append(item)

        if max_per_source and len(source_recs) > max_per_source:
            rng.shuffle(source_recs)
            source_recs = source_recs[:max_per_source]

        all_records.extend(source_recs)
        stats[source] = {
            "raw": raw_count,
            "kept": len(source_recs),
            "dedup_dropped": dedup_dropped,
            "contam_dropped": contam_dropped,
        }

    rng.shuffle(all_records)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fout:
        for rec in all_records:
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")

    report = {
        "output": str(output_path),
        "total_kept": len(all_records),
        "seed": seed,
        "decontaminated": idx is not None,
        "sources": stats,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def parse_source_arg(spec: str) -> tuple[str, Path, str]:
    """Formato: kind:source_name:path (ej. catcola:catcola_train:/ruta/train.jsonl)."""
    parts = spec.split(":", 2)
    if len(parts) != 3:
        raise argparse.ArgumentTypeError(f"Formato inválido '{spec}', usa kind:name:path")
    return parts[0], Path(parts[2]), parts[1]


def main() -> None:
    ap = argparse.ArgumentParser(description="Constructor SFT unificado Julivert")
    ap.add_argument("--source", action="append", required=True, type=parse_source_arg, help="kind:name:path (repetible)")
    ap.add_argument("--eval-dir", type=Path, default=None, help="Splits de test para descontaminación")
    ap.add_argument("--output", type=Path, required=True, help="JSONL SFT unificado de salida")
    ap.add_argument("--report", type=Path, required=True, help="Informe JSON de construcción")
    ap.add_argument("--max-per-source", type=int, default=None)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rep = build_sft_dataset(
        inputs=args.source,
        output_path=args.output,
        report_path=args.report,
        eval_dir=args.eval_dir,
        seed=args.seed,
        max_per_source=args.max_per_source,
    )
    print(json.dumps(rep, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
