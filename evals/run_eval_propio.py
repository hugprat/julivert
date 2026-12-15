#!/usr/bin/env python3
"""
Runner del eval propio blindado de Julivert (`evals/eval_propio_seed.jsonl`).

Evalúa un endpoint OpenAI-compatible (vLLM Spark, llama-server o LiteLLM) sobre
casos de normativa IEC/AVL, pronoms febles, barbarismos, fraseología ES->CA,
anti-drift lingüístico, dialectos y concisión QA.

Uso:
  python3 evals/run_eval_propio.py \
    --model julivert \
    --base-url http://127.0.0.1:8888/v1 \
    --out evals/results/eval_propio_julivert.json
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

from data.decontaminate import normalize_ca


def score_response(case: dict, response: str) -> dict:
    norm_resp = normalize_ca(response)
    words = norm_resp.split()
    checks: dict[str, bool] = {}

    if "expected_contains" in case:
        # Basta con cumplir al menos una variante válida si es normativa alternativa (ej. porta'ls-hi / porta-els-hi)
        # o todas si son términos distintos requeridos; usamos lógica explícita:
        # si 'match_mode' == 'any' (default para pronoms/variantes cuando todos comparten raíz) o 'all'
        targets = [normalize_ca(t) for t in case["expected_contains"]]
        mode = case.get("match_mode", "any" if case.get("category") == "pronoms_febles" else "all")
        if mode == "any":
            checks["contains"] = any(t in norm_resp for t in targets)
        else:
            checks["contains"] = all(t in norm_resp for t in targets)

    if "expected_not_contains" in case:
        forbidden = [normalize_ca(t) for t in case["expected_not_contains"]]
        checks["not_contains"] = all(t not in norm_resp for t in forbidden)

    if "max_words" in case:
        checks["max_words"] = len(words) <= int(case["max_words"])

    passed = all(checks.values()) if checks else bool(norm_resp)
    return {
        "id": case["id"],
        "category": case["category"],
        "passed": passed,
        "checks": checks,
        "word_count": len(words),
        "response": response.strip(),
    }


def query_openai(base_url: str, model: str, prompt: str, api_key: str = "EMPTY", timeout: int = 120) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 256,
        "chat_template_kwargs": {"enable_thinking": False},
        "messages": [
            {"role": "system", "content": "Respon sempre en català clar, precís i normatiu."},
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode("utf-8"))
    msg = data["choices"][0]["message"]
    return msg.get("content") or msg.get("reasoning_content") or ""


def summarize_results(results: list[dict]) -> dict:
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    by_cat: dict[str, dict[str, int]] = {}
    for r in results:
        c = by_cat.setdefault(r["category"], {"passed": 0, "total": 0})
        c["total"] += 1
        if r["passed"]:
            c["passed"] += 1
    return {
        "total": total,
        "passed": passed,
        "score_pct": round((passed / total * 100.0), 2) if total else 0.0,
        "by_category": by_cat,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Runner eval propio Julivert")
    ap.add_argument("--dataset", type=Path, default=Path("evals/eval_propio_seed.jsonl"))
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--api-key", default="EMPTY")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cases = [json.loads(l) for l in args.dataset.read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.dry_run:
        print(json.dumps({"dry_run": True, "cases": len(cases), "model": args.model, "base_url": args.base_url}, indent=2))
        return

    results = []
    for c in cases:
        resp = query_openai(args.base_url, args.model, c["prompt"], api_key=args.api_key)
        results.append(score_response(c, resp))

    summary = summarize_results(results)
    payload = {"model": args.model, "base_url": args.base_url, "summary": summary, "results": results}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
