#!/usr/bin/env python3
"""
Experimento Local RSI sobre tensores de control para `Inkling-2-Mini`
(inspirado en el trabajo de Eric `@Ex0byt`, nov. 2026).

Idea clave:
  En un MoE looped transformer como `Inkling-2-Mini` (ya #1 en CLUB 0,81,
  Traducción 0,48, IFEval 0,81 y Mantinc 0,91, pero con CatCoLA 0,25),
  congelamos todos los expertos MoE y ajustamos ÚNICAMENTE los tensores de
  control (gates, routers, norms, loop/step controllers) durante N generaciones
  autoverificadas con un verificador determinista de normativa catalana +
  detección de repeticiones (0% repeats).

Créditos: Eric (@Ex0byt / Ex0bit) + Xavier Vinaixa (@xaviviro) por refuerzo dirigido.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

CONTROL_TENSOR_PATTERNS = (
    "router",
    "gate",
    "norm",
    "loop",
    "step",
    "halt",
    "exit",
    "scale",
)

EXPERT_BLOCKLIST = (
    "experts.",
    "block_sparse_moe.experts",
    "mlp.experts",
    "embed_tokens",
    "lm_head",
)


def is_control_tensor(param_name: str) -> bool:
    """Devuelve True si el tensor pertenece a la capa de control y NO a los expertos."""
    low = param_name.lower()
    if any(b in low for b in EXPERT_BLOCKLIST):
        return False
    return any(p in low for p in CONTROL_TENSOR_PATTERNS)


def select_control_tensors(param_names: list[str]) -> tuple[list[str], list[str]]:
    trainable = [n for n in param_names if is_control_tensor(n)]
    frozen = [n for n in param_names if not is_control_tensor(n)]
    return trainable, frozen


def has_degeneration_repeat(text: str, min_chunk: int = 24) -> bool:
    """Detecta bucles de repetición degenerativa (control 0% repeats de @Ex0byt)."""
    clean = re.sub(r"\s+", " ", text.strip().lower())
    if len(clean) < min_chunk * 2:
        return False
    seen: set[str] = set()
    for i in range(0, len(clean) - min_chunk + 1, 8):
        chunk = clean[i : i + min_chunk]
        if chunk in seen:
            return True
        seen.add(chunk)
    return False


def build_rsi_plan(args: argparse.Namespace) -> dict:
    return {
        "model_path": str(args.model_path),
        "verifier_jsonl": str(args.verifier_jsonl),
        "output_dir": str(args.output_dir),
        "generations": args.generations,
        "candidates_per_prompt": args.candidates,
        "lr": args.lr,
        "control_patterns": list(CONTROL_TENSOR_PATTERNS),
        "expert_blocklist": list(EXPERT_BLOCKLIST),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Local RSI sobre tensores de control (Inkling-2-Mini)")
    ap.add_argument("--model-path", type=Path, default=Path("/models/inkling-2-mini/official"))
    ap.add_argument("--verifier-jsonl", type=Path, default=Path("evals/eval_propio_seed.jsonl"))
    ap.add_argument("--output-dir", type=Path, default=Path("outputs/inkling2mini-rsi-ca"))
    ap.add_argument("--generations", type=int, default=4)
    ap.add_argument("--candidates", type=int, default=4)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    plan = build_rsi_plan(args)
    if args.dry_run:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return

    raise SystemExit(
        "Modo ejecución real reservado para DGX Spark con PyTorch/Blackwell cargado. "
        "Usa --dry-run para inspeccionar el plan o lánzalo en Spark cuando decidas entrenar."
    )


if __name__ == "__main__":
    main()
