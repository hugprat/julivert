#!/usr/bin/env python3
"""
Merge and Conquer (HiTZ/EHU, arXiv:2603.28263) por shard sobre checkpoints safetensors.

Combina linealmente los pesos del modelo adaptado (CPT catalán) con el modelo
Instruct base (ej. Arete-27B):
    W_merged = alpha * W_adapted + (1 - alpha) * W_base

Valores recomendados a barrer en validación: alpha in {0.6, 0.8, 1.0}.
Procesa shard a shard para mantener el uso de RAM bajo en 1 DGX Spark.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def linear_merge_weights(
    base_dir: Path,
    adapted_dir: Path,
    output_dir: Path,
    alpha: float = 0.7,
    dry_run: bool = False,
) -> dict:
    if not (0.0 <= alpha <= 1.0):
        raise ValueError(f"alpha debe estar en [0.0, 1.0], recibido {alpha}")

    base_shards = sorted(base_dir.glob("*.safetensors"))
    adapted_shards = sorted(adapted_dir.glob("*.safetensors"))
    if not base_shards or not adapted_shards:
        raise FileNotFoundError("Faltan archivos .safetensors en base_dir o adapted_dir")

    summary = {
        "base_dir": str(base_dir),
        "adapted_dir": str(adapted_dir),
        "output_dir": str(output_dir),
        "alpha": alpha,
        "base_shards": len(base_shards),
        "adapted_shards": len(adapted_shards),
        "dry_run": dry_run,
    }
    if dry_run:
        return summary

    import torch  # type: ignore
    from safetensors.torch import load_file, save_file  # type: ignore

    output_dir.mkdir(parents=True, exist_ok=True)
    # Copiar metadatos (config.json, tokenizer, index) desde adapted_dir
    for f in adapted_dir.iterdir():
        if f.is_file() and not f.name.endswith(".safetensors"):
            shutil.copy2(f, output_dir / f.name)

    base_map = {p.name: p for p in base_shards}
    merged_tensors = 0
    for shard_path in adapted_shards:
        if shard_path.name not in base_map:
            shutil.copy2(shard_path, output_dir / shard_path.name)
            continue
        t_adapt = load_file(str(shard_path))
        t_base = load_file(str(base_map[shard_path.name]))
        out = {}
        for k, v_adapt in t_adapt.items():
            if k in t_base and t_base[k].shape == v_adapt.shape and v_adapt.is_floating_point():
                out[k] = (alpha * v_adapt.float() + (1.0 - alpha) * t_base[k].float()).to(v_adapt.dtype)
                merged_tensors += 1
            else:
                out[k] = v_adapt
        save_file(out, str(output_dir / shard_path.name))
        del t_adapt, t_base, out
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    summary["merged_tensors"] = merged_tensors
    (output_dir / "merge_conquer_meta.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Merge and Conquer lineal por shard (Julivert)")
    ap.add_argument("--base-dir", type=Path, required=True)
    ap.add_argument("--adapted-dir", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--alpha", type=float, default=0.7, help="Peso del modelo adaptado [0.0..1.0]")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    res = linear_merge_weights(args.base_dir, args.adapted_dir, args.output_dir, args.alpha, args.dry_run)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
