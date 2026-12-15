#!/usr/bin/env python3
"""
Descontaminador anti-leakage para Julivert.

Construye un índice de 13-gramas normalizados + frases exactas a partir de
todos los splits de evaluación (CLAM, CatalanBench, CatCoLA-test, FLORES,
banc-oralitat, eval250) y filtra cualquier ejemplo de entrenamiento que tenga
solapamiento, emitiendo un informe auditable en JSON.

Uso:
  python3 data/decontaminate.py \
    --eval-dir data/eval_splits/ \
    --input data/raw/train.jsonl \
    --output data/clean/train.jsonl \
    --report data/clean/decontam_report.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Iterable

WORD_RE = re.compile(r"[a-zàèéíïòóúüç0-9·']+", re.IGNORECASE)
APOSTROPHE_RE = re.compile(r"[’‘`´]")


def normalize_ca(text: str) -> str:
    """Normalización Unicode NFC preservando ela geminada y apóstrofe catalán."""
    text = unicodedata.normalize("NFC", text).lower()
    text = APOSTROPHE_RE.sub("'", text)
    tokens = WORD_RE.findall(text)
    return " ".join(tokens)


def extract_ngrams(norm_text: str, n: int = 13) -> set[str]:
    tokens = norm_text.split()
    if len(tokens) < n:
        return set()
    return {" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def _iter_strings(obj, depth: int = 0) -> Iterable[str]:
    """Recorre recursivamente TODOS los valores string del registro.

    Necesario porque cada split de eval usa claves distintas
    (sentence_1, Sentence, premise, question, data, label...).
    """
    if depth > 6:
        return
    if isinstance(obj, str):
        if obj.strip():
            yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _iter_strings(v, depth + 1)
    elif isinstance(obj, list):
        for v in obj:
            yield from _iter_strings(v, depth + 1)


def iter_texts_from_record(rec: dict) -> Iterable[str]:
    """Extrae texto de formatos habituales y, como red de seguridad, de
    cualquier campo string del registro (claves arbitrarias de cada dataset)."""
    for key in ("text", "sentence", "input", "output", "instruction", "prompt", "response", "ca", "es", "en"):
        val = rec.get(key)
        if isinstance(val, str) and val.strip():
            yield val
    msgs = rec.get("messages") or rec.get("conversations")
    if isinstance(msgs, list):
        for m in msgs:
            if isinstance(m, dict):
                c = m.get("content") or m.get("value")
                if isinstance(c, str) and c.strip():
                    yield c
    # Red de seguridad: cualquier otra clave string (premise, question, sentence_1, ...)
    known = {"text", "sentence", "input", "output", "instruction", "prompt", "response",
             "ca", "es", "en", "messages", "conversations"}
    for k, v in rec.items():
        if k in known:
            continue
        yield from _iter_strings(v)


def iter_jsonl_files(path: Path) -> Iterable[Path]:
    if path.is_file():
        yield path
        return
    for p in sorted(path.rglob("*.jsonl")):
        yield p


class DecontaminationIndex:
    def __init__(self, ngram_size: int = 13, min_exact_words: int = 5):
        self.ngram_size = ngram_size
        self.min_exact_words = min_exact_words
        self.ngrams: set[str] = set()
        self.exact_hashes: set[str] = set()
        self.eval_docs: int = 0

    def add_text(self, text: str) -> None:
        norm = normalize_ca(text)
        if not norm:
            return
        self.eval_docs += 1
        words = norm.split()
        if len(words) >= self.min_exact_words:
            self.exact_hashes.add(hashlib.sha1(norm.encode("utf-8")).hexdigest())
        self.ngrams.update(extract_ngrams(norm, self.ngram_size))

    def load_eval_dir(self, eval_path: Path) -> None:
        for fpath in iter_jsonl_files(eval_path):
            with fpath.open("r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    rec = json.loads(line)
                    for txt in iter_texts_from_record(rec):
                        self.add_text(txt)

    def is_contaminated(self, text: str) -> tuple[bool, str]:
        norm = normalize_ca(text)
        if not norm:
            return False, ""
        words = norm.split()
        if len(words) >= self.min_exact_words:
            h = hashlib.sha1(norm.encode("utf-8")).hexdigest()
            if h in self.exact_hashes:
                return True, "exact_match"
        for ng in extract_ngrams(norm, self.ngram_size):
            if ng in self.ngrams:
                return True, f"ngram_{self.ngram_size}"
        return False, ""


def decontaminate_file(
    index: DecontaminationIndex,
    input_path: Path,
    output_path: Path,
) -> dict:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    kept = 0
    dropped = 0
    reasons: dict[str, int] = {}

    with input_path.open("r", encoding="utf-8") as fin, output_path.open("w", encoding="utf-8") as fout:
        for line in fin:
            raw = line.strip()
            if not raw:
                continue
            total += 1
            rec = json.loads(raw)
            hit = False
            hit_reason = ""
            for txt in iter_texts_from_record(rec):
                hit, hit_reason = index.is_contaminated(txt)
                if hit:
                    break
            if hit:
                dropped += 1
                reasons[hit_reason] = reasons.get(hit_reason, 0) + 1
            else:
                kept += 1
                fout.write(raw + "\n")

    return {
        "input": str(input_path),
        "output": str(output_path),
        "ngram_size": index.ngram_size,
        "eval_docs_indexed": index.eval_docs,
        "eval_ngrams_indexed": len(index.ngrams),
        "total_records": total,
        "kept_records": kept,
        "dropped_records": dropped,
        "drop_rate_pct": round((dropped / total * 100.0), 4) if total else 0.0,
        "reasons": reasons,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Descontaminador anti-leakage Julivert")
    ap.add_argument("--eval-dir", type=Path, required=True, help="Archivo o directorio con splits de test (.jsonl)")
    ap.add_argument("--input", type=Path, required=True, help="JSONL de entrenamiento en bruto")
    ap.add_argument("--output", type=Path, required=True, help="JSONL limpio de salida")
    ap.add_argument("--report", type=Path, required=True, help="Informe JSON auditable")
    ap.add_argument("--ngram", type=int, default=13, help="Tamaño de n-grama (default: 13)")
    args = ap.parse_args()

    idx = DecontaminationIndex(ngram_size=args.ngram)
    idx.load_eval_dir(args.eval_dir)
    report = decontaminate_file(idx, args.input, args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
