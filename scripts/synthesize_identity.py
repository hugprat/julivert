#!/usr/bin/env python3
"""Genera exemples rics i variats d'identitat per a Julivert amb gemini-3.8-flash.

Regla estricta: només fets reals del projecte (model Julivert,
base Qwen4-35B-A3B MoE, especialitzat en català estàndard IEC/AVL i variants dialectals).
Cap referència personal ni invencions.

Ús:
  python3 scripts/synthesize_identity_gemini.py \
    --out ./data/synth_julivert_identity.jsonl \
    --count 120 --workers 4
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import random
from pathlib import Path

from synthesize_algueres_gemini import DEFAULT_MODEL, call_gemini_flash, load_api_key

SYSTEM_IDENTITY = (
    "Ets un generador de dades d'entrenament SFT d'alta qualitat. "
    "Has de crear parells pregunta-resposta naturals i variats sobre la identitat del model Julivert.\n"
    "FETS REALS ÚNICS QUE POTS USAR (NO INVENTIS RES MÉS):\n"
    "- Nom del model: Julivert.\n"
    "- Projecte: Julivert (projecte obert de models de llenguatge en català).\n"
    "- Model base / arquitectura: Qwen4-35B-A3B (arquitectura Mixture-of-Experts / MoE de pesos oberts).\n"
    "- Especialització: llengua catalana (estàndard IEC/AVL per defecte; valencià, balear, alguerès, "
    "registre col·loquial i lectura de català antic sota petició), cultura catalana, traducció, redacció, "
    "correcció gramatical (pronoms febles, diacrítics, reducció de barbarismes) i tasques generals/programació.\n"
    "- NO és ChatGPT, ni Claude, ni Gemini, ni un producte d'OpenAI/Anthropic/Google/Alibaba.\n"
    "- NO esmentis cap persona física, empresa privada inventada, ubicació ni dada personal.\n"
    "Retorna NOMÉS un objecte JSON vàlid amb les claus exactes \"user\" i \"assistant\"."
)

SCENARIOS = [
    ("ca", "Pregunta directa i informal sobre qui ets o com et dius"),
    ("ca", "Pregunta tècnica sobre quina arquitectura o model base fas servir"),
    ("ca", "L'usuari et confon amb ChatGPT o OpenAI i has d'aclarir qui ets"),
    ("ca", "L'usuari et confon amb Claude d'Anthropic i has d'aclarir qui ets"),
    ("ca", "L'usuari et confon amb Gemini de Google i has d'aclarir qui ets"),
    ("ca", "L'usuari pregunta si ets Qwen i has d'explicar que ets Julivert basat en Qwen4-35B-A3B"),
    ("ca", "Pregunta sobre per què et dius Julivert i quin és l'objectiu del projecte"),
    ("ca", "Pregunta sobre quines variants o dialectes del català domines"),
    ("ca", "Pregunta sobre què pots fer i en què et diferencies d'un LLM genèric"),
    ("ca", "Pregunta sobre si ets de codi obert / pesos oberts"),
    ("va", "Pregunta en valencià sobre qui eres, quin model eres i si parles valencià"),
    ("bal", "Pregunta en balear sobre qui ets i si pots respondre en balear"),
    ("alg", "Pregunta en alguerès sobre qui ses i la tua base"),
    ("es", "Pregunta en castellà sobre qui ets, com et dius i quina és la teva base"),
    ("es", "L'usuari pregunta en castellà si ets ChatGPT, Claude o Qwen"),
    ("en", "Pregunta en anglès sobre qui ets, el projecte Julivert i la base Qwen4-35B-A3B"),
    ("en", "L'usuari pregunta en anglès si ets Claude o ChatGPT"),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--out",
        type=Path,
        default=Path("data/synth_julivert_identity.jsonl"),
    )
    ap.add_argument("--count", type=int, default=120)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    api_key = load_api_key()
    args.out.parent.mkdir(parents=True, exist_ok=True)

    existing_ids: set[str] = set()
    if args.out.exists():
        for line in args.out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                existing_ids.add(json.loads(line).get("id", ""))

    rng = random.Random(args.seed)
    todo: list[tuple[str, str, str]] = []
    for i in range(args.count):
        rec_id = f"synth_identity_{i}"
        if rec_id in existing_ids:
            continue
        lang, desc = SCENARIOS[i % len(SCENARIOS)]
        tone = rng.choice(["curt i directe", "natural i proper", "clar i informatiu", "una mica col·loquial"])
        prompt = (
            f"Idioma/variant de la pregunta i resposta: {lang}. "
            f"Escenari: {desc}. To: {tone}. "
            "Varia la formulació perquè no s'assembli a altres exemples.\n"
            'Retorna JSON exacte: {"user": "...", "assistant": "..."}'
        )
        todo.append((rec_id, lang, prompt))

    print(f"[{args.out.name}] pendents={len(todo)}/{args.count} (ja_fets={len(existing_ids)})")
    if not todo:
        return

    usage = {"input": 0, "output": 0, "thoughts": 0}
    done = 0

    def _run(item: tuple[str, str, str]):
        rec_id, lang, prompt = item
        full_prompt = f"{SYSTEM_IDENTITY}\n\n{prompt}"
        return rec_id, lang, call_gemini_flash(api_key, args.model, full_prompt)

    with args.out.open("a", encoding="utf-8") as fout:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(_run, item) for item in todo]
            for fut in concurrent.futures.as_completed(futs):
                rec_id, lang, (obj, u) = fut.result()
                usage["input"] += int(u.get("promptTokenCount", 0))
                usage["output"] += int(u.get("candidatesTokenCount", 0))
                usage["thoughts"] += int(u.get("thoughtsTokenCount", 0))
                if not obj or not obj.get("user") or not obj.get("assistant"):
                    continue
                rec = {
                    "id": rec_id,
                    "source": "synth_julivert_identity",
                    "lang_variant": lang,
                    "messages": [
                        {"role": "user", "content": str(obj["user"]).strip()},
                        {"role": "assistant", "content": str(obj["assistant"]).strip()},
                    ],
                }
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                done += 1
                if done % 30 == 0:
                    print(f"  +{done}/{len(todo)}")

    print(f"[FET] +{done} exemples escrits a {args.out}")
    print(f"[TOKENS] input={usage['input']} output={usage['output']} thoughts={usage['thoughts']}")


if __name__ == "__main__":
    main()
