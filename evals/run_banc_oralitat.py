#!/usr/bin/env python3
"""Wrapper: ejecuta banc-oralitat contra un endpoint OpenAI externo.

No modifica el repo de terceros (avaluacio-catala-local). Sobrescribe OUTDIR y
MODELS antes de main() y usa --mock para que no lance llama-server.

Muestreo igual al ancla qwen3.8-27b (Arete-27B deriva de Qwen3.8-27B), para que
la comparativa con las anclas de run_julivert_eval.py sea justa.
"""
import importlib.util
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BANC = HERE / "avaluacio-catala-local" / "banc-oralitat" / "banc_catala_run.py"

ENDPOINT = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8888"
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else str(
    HERE / "results" / "arete-27b-nvfp4-base" / "banc-oralitat")
MODEL_NAME = sys.argv[3] if len(sys.argv) > 3 else "julivert"

os.makedirs(OUTDIR, exist_ok=True)

spec = importlib.util.spec_from_file_location("banc_catala_run", BANC)
assert spec is not None and spec.loader is not None, f"no se puede cargar {BANC}"
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

m.OUTDIR = OUTDIR  # type: ignore[attr-defined]
m.MODELS = [{  # type: ignore[attr-defined]
    "name": MODEL_NAME,
    "pattern": "unused (endpoint externo)",
    "jinja": True,
    "samp": {"temperature": 0.7, "top_p": 0.80, "top_k": 20},
}]

sys.argv = ["banc_catala_run.py", "--mock", ENDPOINT, "--models", MODEL_NAME]
m.main()
