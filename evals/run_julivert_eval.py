#!/usr/bin/env python3
"""
Orquestador de evaluación Julivert contra un endpoint OpenAI-compatible (vLLM / llama-server).

Envuelve el harness oficial de Softcatalà (evals/ai-eval-catalan) sin alterar
ninguna métrica ni fórmula, y genera una tabla comparativa frente a las anclas
verificadas de noviembre 2026 (Qwen3.8-27B, Inkling-2-Mini, Qwen3.6-35B-A3B, ALIA-40b).

Uso:
  python3 evals/run_julivert_eval.py \
    --model-name arete-27b-base \
    --base-url http://127.0.0.1:8888/v1 \
    --out-dir evals/results/arete-27b-base
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ANCHORS = [
    ("Qwen3.8-27B (UD3.1, lesantipodes)", 63.2, 0.77, 0.42, 0.76, 0.46, 0.43, 0.76, 0.84),
    ("Inkling 2 Mini* (lesantipodes)", 62.9, 0.73, 0.25, 0.81, 0.41, 0.48, 0.81, 0.91),
    ("Qwen3.6-35B-A3B (lesantipodes)", 61.2, 0.73, 0.33, 0.73, 0.43, 0.43, 0.80, 0.84),
    ("ALIA-40b-2605 Q8 (lesantipodes)", 57.0, 0.47, 0.47, 0.74, 0.49, 0.43, 0.62, 0.77),
    ("ALIA-40b-2606 Q8 (lesantipodes)", 54.0, 0.54, 0.48, 0.61, 0.38, 0.44, 0.72, 0.62),
]


def check_endpoint(base_url: str) -> list[str]:
    import urllib.request

    url = base_url.rstrip("/") + "/models"
    with urllib.request.urlopen(url, timeout=10) as r:
        data = json.loads(r.read().decode("utf-8"))
    return [m.get("id", "") for m in data.get("data", [])]


def print_anchor_table() -> str:
    lines = [
        "| Model | CLAM | STS | CatCoLA | CLUB | CaSum | Trad. | IFEval | Mantinc |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in ANCHORS:
        lines.append(
            f"| {row[0]} | **{row[1]:.1f}** | {row[2]:.2f} | {row[3]:.2f} | "
            f"{row[4]:.2f} | {row[5]:.2f} | {row[6]:.2f} | {row[7]:.2f} | {row[8]:.2f} |"
        )
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Orquestador CLAM Julivert")
    ap.add_argument("--model-name", required=True, help="Identificador del modelo servido en /v1/models")
    ap.add_argument("--base-url", required=True, help="URL OpenAI-compatible (ej. http://127.0.0.1:8888/v1)")
    ap.add_argument("--out-dir", type=Path, required=True, help="Directorio donde guardar JSONs crudos")
    ap.add_argument("--dry-run", action="store_true", help="Verifica endpoint y muestra comando sin ejecutar")
    args = ap.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    softcatala_llm = repo_root / "evals" / "ai-eval-catalan" / "llm"
    if not softcatala_llm.exists():
        print(f"ERROR: No existe {softcatala_llm}. Clona Softcatala/ai-eval-catalan en evals/.", file=sys.stderr)
        sys.exit(1)

    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.dry_run:
        print("=== DRY RUN Julivert Eval ===")
        print(f"Harness: {softcatala_llm}")
        print(f"Model:   {args.model_name}")
        print(f"URL:     {args.base_url}")
        print(f"Out:     {args.out_dir}\n")
        print(print_anchor_table())
        return

    models = check_endpoint(args.base_url)
    print(f"Endpoint OK. Modelos servidos: {models}")
    if args.model_name not in models:
        print(f"AVISO: '{args.model_name}' no aparece en {models}", file=sys.stderr)

    cmd = [
        "uv",
        "run",
        "python",
        "run_evals.py",
        "--benchmarks",
        "all",
        "--server-url",
        args.base_url,
        "--server-model",
        args.model_name,
    ]
    print("Ejecutando:", " ".join(cmd))
    subprocess.run(cmd, cwd=softcatala_llm, check=True)


if __name__ == "__main__":
    main()
