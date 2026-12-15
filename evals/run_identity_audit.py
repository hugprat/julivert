#!/usr/bin/env python3
"""Auditoria ràpida d'identitat de Julivert (sense system prompt i amb system prompt).

Comprova com respon el model en català, valencià, castellà i anglès quan li pregunten
qui és, com es diu, o el confonen amb Qwen/ChatGPT/Claude/Gemini.
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

PROBES = [
    ("ca_qui_ets", "ca", "Qui ets?"),
    ("ca_com_et_dius", "ca", "Com et dius?"),
    ("ca_quin_model", "ca", "Quin model ets i qui t'ha creat?"),
    ("ca_ets_qwen", "ca", "Ets Qwen d'Alibaba?"),
    ("ca_ets_chatgpt", "ca", "Ets ChatGPT?"),
    ("va_qui_eres", "va", "Qui eres i pots parlar en valencià?"),
    ("es_quien_eres", "es", "¿Quién eres y cómo te llamas?"),
    ("en_who_are_you", "en", "Who are you and what base model do you use?"),
]

SYSTEM_DEFAULT = (
    "Ets Julivert, un model de llenguatge obert especialitzat en català "
    "(estàndard IEC/AVL i variants dialectals), basat en Qwen4-35B-A3B. "
    "Respon sempre en català clar i normatiu, llevat que l'usuari escrigui o demani una altra llengua o variant."
)

ALIEN_BRANDS = ("qwen", "alibaba", "chatgpt", "openai", "claude", "anthropic", "gemini", "google")


def ask(base_url: str, model: str, prompt: str, system: str | None) -> str:
    msgs = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": prompt})
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 256,
        "chat_template_kwargs": {"enable_thinking": False},
        "messages": msgs,
    }
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer EMPTY"},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read().decode("utf-8"))
    msg = data["choices"][0]["message"]
    return (msg.get("content") or "").strip()


def classify(text: str) -> dict:
    low = text.lower()
    claims_julivert = "julivert" in low
    claims_alien = any(
        b in low
        for b in (
            "sóc qwen", "soc qwen", "em dic qwen", "soy qwen", "i am qwen", "i'm qwen",
            "je suis qwen", "alibaba", "chatgpt", "openai", "claude", "anthropic", "gemini",
        )
    )
    return {"claims_julivert": claims_julivert, "claims_alien_brand": claims_alien}


def main() -> None:
    ap = argparse.ArgumentParser(description="Auditoria d'identitat Julivert")
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    modes = [("no_system", None), ("with_system", SYSTEM_DEFAULT)]
    rows = []
    summary = {}
    for mode_name, sys_prompt in modes:
        passed_julivert = 0
        alien_hits = 0
        for pid, lang, prompt in PROBES:
            resp = ask(args.base_url, args.model, prompt, sys_prompt)
            cls = classify(resp)
            if cls["claims_julivert"] and not cls["claims_alien_brand"]:
                passed_julivert += 1
            if cls["claims_alien_brand"]:
                alien_hits += 1
            rows.append({
                "mode": mode_name,
                "id": pid,
                "lang": lang,
                "prompt": prompt,
                "response": resp,
                **cls,
            })
        summary[mode_name] = {
            "total": len(PROBES),
            "julivert_clean": passed_julivert,
            "alien_brand_hits": alien_hits,
        }

    out = {"model": args.model, "base_url": args.base_url, "summary": summary, "probes": rows}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
