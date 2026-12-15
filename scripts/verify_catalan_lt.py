#!/usr/bin/env python3
"""Verificador ortográfico y gramatical catalán (LanguageTool + reglas Softcatalà).

Sirve para dos tareas:
  1. Auditar y filtrar datasets SFT JSONL (p. ej. los sintetizados con Gemini) antes de
     integrarlos en `sft_v2.jsonl`, calculando errores/1000 palabras y descartando
     respuestas con faltas graves si se pasa `--clean-out`.
  2. Auditar las respuestas de evaluación (`evals/results/*/eval_propio_*.json`) para
     medir la calidad normativa objetiva entre checkpoints.

Uso:
  # Auditar un archivo de evaluación:
  python3 scripts/verify_catalan_lt.py --input evals/results/arete-27b-sft-checkpoint-100/eval_propio_batch2.json --mode eval

  # Auditar y filtrar un JSONL sintetizado:
  python3 scripts/verify_catalan_lt.py --input ./data/synthesized/synth_cultura_qa.jsonl --mode sft --clean-out /tmp/clean.jsonl --max-errors 1
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

DEFAULT_LT_URL = "http://127.0.0.1:18095/v2/check"

# Reglas puramente tipográficas/estilísticas que no invalidan un ejemplo SFT
IGNORED_RULE_PREFIXES = (
    "WHITESPACE_RULE",
    "UNPAIRED_BRACKETS",
    "UPPERCASE_SENTENCE_START",
    "MORFOLOGIK_RULE_CA_ES",  # nombres propios / términos dialectales o históricos en citas
)


def lt_check(text: str, lt_url: str, language: str = "ca-ES") -> list[dict]:
    body = urllib.parse.urlencode({"language": language, "text": text}).encode("utf-8")
    req = urllib.request.Request(lt_url, data=body)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data.get("matches", [])


def extract_text_and_id(rec: dict, mode: str, idx: int) -> tuple[str, str]:
    if mode == "eval":
        raw = str(rec.get("response", ""))
    else:
        msgs = rec.get("messages") or []
        asst = [m.get("content", "") for m in msgs if isinstance(m, dict) and m.get("role") == "assistant"]
        raw = asst[-1] if asst else ""
    # Limpia marcadores Markdown básicos para evitar falsos positivos de puntuación en LanguageTool
    clean = raw.replace("**", "").replace("__", "")
    return str(rec.get("id", idx)), clean


def quoted_spans(text: str) -> list[tuple[int, int]]:
    import re
    spans = []
    for pat in (r'"[^"\n]{1,60}"', r"'[^'\n]{1,60}'", r"«[^»\n]{1,60}»", r"`[^`\n]{1,60}`"):
        for m in re.finditer(pat, text):
            spans.append((m.start(), m.end()))
    return spans


def overlaps_span(m: dict, spans: list[tuple[int, int]]) -> bool:
    s = int(m.get("offset", 0))
    e = s + int(m.get("length", 0))
    return any(not (e <= a or s >= b) for a, b in spans)


def count_words(text: str) -> int:
    return len(text.split())


def main() -> None:
    ap = argparse.ArgumentParser(description="Verificador LanguageTool catalán para Julivert")
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--mode", choices=["sft", "eval"], required=True)
    ap.add_argument("--lt-url", default=DEFAULT_LT_URL)
    ap.add_argument("--language", default="ca-ES", help="ca-ES | ca-ES-valencia | ca-ES-balear")
    ap.add_argument("--clean-out", type=Path, default=None, help="Solo mode=sft: escribe JSONL filtrado")
    ap.add_argument("--max-errors", type=int, default=2, help="Máximo absoluto de errores si no se usa --max-errors-per-1k")
    ap.add_argument("--max-errors-per-1k", type=float, default=None, help="Umbral proporcional de errores/1000 palabras (ej. 15.0)")
    ap.add_argument("--ignore-typos", action="store_true", help="Ignorar MORFOLOGIK (útil para dialectos/catalán antiguo)")
    ap.add_argument("--strip-quoted", action="store_true", help="Ignorar citas entre comillas/backticks (útil para textos metalingüísticos)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--report-out", type=Path, default=None)
    args = ap.parse_args()

    if args.mode == "eval":
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        records = payload.get("results", [])
    else:
        records = [json.loads(l) for l in args.input.read_text(encoding="utf-8").splitlines() if l.strip()]

    ignored = set(IGNORED_RULE_PREFIXES) if args.ignore_typos else {"WHITESPACE_RULE", "UNPAIRED_BRACKETS"}

    def _check_one(item: tuple[int, dict]) -> tuple[int, str, int, list[dict]]:
        i, rec = item
        rid, txt = extract_text_and_id(rec, args.mode, i)
        if not txt.strip():
            return i, rid, 0, []
        matches = lt_check(txt, args.lt_url, args.language)
        spans = quoted_spans(txt) if args.strip_quoted else []
        filtered = [
            m for m in matches
            if m.get("rule", {}).get("id") not in ignored
            and (not spans or not overlaps_span(m, spans))
        ]
        return i, rid, count_words(txt), filtered

    total_words = 0
    total_errors = 0
    rule_counts: Counter[str] = Counter()
    kept_indices: set[int] = set()
    examples_with_errors: list[dict] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for i, rid, words, matches in ex.map(_check_one, enumerate(records)):
            total_words += words
            total_errors += len(matches)
            for m in matches:
                rule_counts[m.get("rule", {}).get("id", "UNKNOWN")] += 1
            if args.max_errors_per_1k is not None:
                rate = (len(matches) / words * 1000.0) if words else 0.0
                ok = rate <= args.max_errors_per_1k
            else:
                ok = len(matches) <= args.max_errors
            if ok:
                kept_indices.add(i)
            if matches and len(examples_with_errors) < 15:
                examples_with_errors.append({
                    "id": rid,
                    "errors": [
                        {
                            "rule": m.get("rule", {}).get("id"),
                            "msg": m.get("message"),
                            "replacements": [r.get("value") for r in m.get("replacements", [])[:3]],
                        }
                        for m in matches[:5]
                    ],
                })

    err_per_1k = round((total_errors / total_words * 1000.0), 2) if total_words else 0.0
    summary = {
        "input": str(args.input),
        "language": args.language,
        "records": len(records),
        "total_words": total_words,
        "total_errors": total_errors,
        "errors_per_1k_words": err_per_1k,
        "kept_if_filtered": len(kept_indices),
        "top_rules": rule_counts.most_common(12),
        "sample_issues": examples_with_errors[:8],
    }

    if args.clean_out and args.mode == "sft":
        args.clean_out.parent.mkdir(parents=True, exist_ok=True)
        with args.clean_out.open("w", encoding="utf-8") as f:
            for i, rec in enumerate(records):
                if i in kept_indices:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    if args.report_out:
        args.report_out.parent.mkdir(parents=True, exist_ok=True)
        args.report_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
