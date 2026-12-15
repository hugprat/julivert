#!/usr/bin/env python3
"""Runner reproducible d'eval250 (xaviviro/sintaxi-catala-eval250) contra un endpoint OpenAI.

Implementa exactament el prompt SISTEMA i les mètriques `valida()` / `avalua()` de
`xaviviro/destillacio-sintaxi-catala` (`common.py`), guardant les prediccions crues,
les mètriques globals i el desglossament pels 11 grups gramaticals.

Ús:
  python3 evals/run_eval250.py \
    --model julivert \
    --base-url http://127.0.0.1:8888/v1 \
    --dataset data/eval_splits_index/xaviviro-eval250.jsonl \
    --out evals/results/julivert-v3-ck659-final/eval250.json
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import time
import unicodedata
import urllib.request
from pathlib import Path

FUNCIONS = [
    "CD", "CI", "ATRIBUT", "CPRED", "CRV", "CAG",
    "CC_TEMPS", "CC_LLOC", "CC_MANERA", "CC_QUANTITAT",
    "CC_COMPANYIA", "CC_INSTRUMENT", "CC_CAUSA", "CC_FINALITAT",
]

SISTEMA = """Ets un analitzador sintàctic del català. Analitza l'oració simple que et donin segons la gramàtica escolar catalana i respon NOMÉS amb un objecte JSON (sense cap text abans ni després) amb aquest format:
{"subjecte": {"text": <text literal del subjecte, o null si no n'hi ha>, "nucli": <nucli del subjecte, o null>, "eliptic": <true si el subjecte està omès>},
 "predicat": {"tipus": "verbal" o "nominal", "nucli": <forma verbal completa, amb auxiliars i perífrasis>,
              "complements": [{"funcio": <FUNCIÓ>, "text": <text literal>}]},
 "veu": "activa" o "passiva",
 "impersonal": <true o false>}

FUNCIÓ ha de ser una d'aquestes: CD, CI, ATRIBUT, CPRED, CRV, CAG, CC_TEMPS, CC_LLOC, CC_MANERA, CC_QUANTITAT, CC_COMPANYIA, CC_INSTRUMENT, CC_CAUSA, CC_FINALITAT.

Regles:
- Tots els textos han de ser fragments literals de l'oració, sense la puntuació final.
- Els pronoms febles (em, et, el, la, li, els, ens, us, hi, en...) són complements i s'etiqueten amb la seva funció.
- En «haver-hi», el «hi» forma part del nucli verbal («hi ha»).
- Predicat nominal: verb copulatiu (ser, estar, semblar) + ATRIBUT.
- Oració impersonal: subjecte amb text null, nucli null i eliptic false.
- Subjecte el·líptic: text null, nucli null i eliptic true.

Exemple — Oració: Ahir la Marta va comprar pa al forn.
{"subjecte": {"text": "la Marta", "nucli": "Marta", "eliptic": false}, "predicat": {"tipus": "verbal", "nucli": "va comprar", "complements": [{"funcio": "CC_TEMPS", "text": "Ahir"}, {"funcio": "CD", "text": "pa"}, {"funcio": "CC_LLOC", "text": "al forn"}]}, "veu": "activa", "impersonal": false}"""


def extreu_json(text: str | None) -> dict | None:
    if text is None:
        return None
    if "</think>" in text:
        text = text.rsplit("</think>", 1)[1]
    s, e = text.find("{"), text.rfind("}")
    if s < 0 or e <= s:
        return None
    try:
        obj = json.loads(text[s : e + 1])
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def _base(t: str) -> str:
    return unicodedata.normalize("NFC", t).replace("’", "'").replace("`", "'").lower()


def norm(t: str | None) -> str | None:
    if t is None:
        return None
    t = re.sub(r"\s+", " ", _base(str(t))).strip()
    return t.strip(" .,;:!?¡¿\"«»")


def _ocurrencies(frase_n: str, frag: str) -> list[tuple[int, int]]:
    pre = "" if frag.startswith("'") else r"(?<!\w)"
    post = "" if frag.endswith("'") else r"(?!\w)"
    return [(m.start(), m.end()) for m in re.finditer(pre + re.escape(frag) + post, frase_n)]


def assigna_spans(frase: str, fragments: list[str]) -> list[tuple[int, int]] | None:
    fn = re.sub(r"\s", " ", _base(frase))
    occ = [_ocurrencies(fn, norm(f) or "") if norm(f) else [] for f in fragments]
    if any(len(o) == 0 for o in occ):
        return None
    ordre = sorted(range(len(fragments)), key=lambda i: len(occ[i]))
    res: list[tuple[int, int] | None] = [None] * len(fragments)

    def bt(k: int, usats: list[tuple[int, int]]) -> bool:
        if k == len(ordre):
            return True
        i = ordre[k]
        for s, e in occ[i]:
            if all(e <= a or s >= b for a, b in usats):
                res[i] = (s, e)
                if bt(k + 1, usats + [(s, e)]):
                    return True
        return False

    return res if bt(0, []) else None  # type: ignore[return-value]


def valida(frase: str, a: dict) -> tuple[bool, str]:
    try:
        if not isinstance(a, dict):
            return False, "no és un objecte"
        s, p = a["subjecte"], a["predicat"]
        if a["veu"] not in ("activa", "passiva"):
            return False, "veu"
        if not isinstance(a["impersonal"], bool) or not isinstance(s["eliptic"], bool):
            return False, "booleans"
        if p["tipus"] not in ("verbal", "nominal"):
            return False, "tipus predicat"
        if not p.get("nucli"):
            return False, "sense nucli verbal"
        comps = p["complements"]
        if not isinstance(comps, list):
            return False, "complements"
        frags = [p["nucli"]]
        for c in comps:
            if c.get("funcio") not in FUNCIONS:
                return False, f"funció desconeguda {c.get('funcio')}"
            if not c.get("text"):
                return False, "complement buit"
            frags.append(c["text"])
        if s["text"] is None:
            if s["nucli"] is not None:
                return False, "nucli sense subjecte"
            if a["impersonal"] == s["eliptic"]:
                return False, "sense subjecte: ha de ser impersonal XOR el·líptic"
        else:
            if a["impersonal"] or s["eliptic"]:
                return False, "subjecte explícit però marcat impersonal/el·líptic"
            if not s["nucli"] or norm(s["nucli"]) not in (norm(s["text"]) or ""):
                return False, "nucli del subjecte fora del subjecte"
            frags.append(s["text"])
        fs = [c["funcio"] for c in comps]
        if (p["tipus"] == "nominal") != ("ATRIBUT" in fs):
            return False, "nominal <=> ATRIBUT"
        if "CAG" in fs and a["veu"] != "passiva":
            return False, "CAG sense passiva"
        if assigna_spans(frase, frags) is None:
            return False, "fragments no literals o solapats"
        return True, "ok"
    except Exception as e:
        return False, f"estructura ({type(e).__name__})"


def _parells(a: dict) -> set[tuple[str, str | None]]:
    return {(c["funcio"], norm(c["text"])) for c in a["predicat"]["complements"]}


def avalua(prediccions: list[dict | None], referencies: list[dict], frases: list[str]) -> dict:
    n = len(referencies)
    m = dict(json_valid=0, analisi_valida=0, subjecte=0, nucli_verbal=0, tipus_i_veu=0, exacte=0)
    tp = fp = fn = 0
    ltp = lfp = lfn = 0
    for pred, ref, fr in zip(prediccions, referencies, frases):
        rp = _parells(ref)
        rl = [f for f, _ in rp]
        if not isinstance(pred, dict):
            fn += len(rp)
            lfn += len(rl)
            continue
        m["json_valid"] += 1
        ok, _ = valida(fr, pred)
        m["analisi_valida"] += int(ok)
        try:
            sp, sr = pred["subjecte"], ref["subjecte"]
            subj = norm(sp.get("text")) == norm(sr["text"]) and bool(sp.get("eliptic")) == sr["eliptic"]
            nuc = norm(pred["predicat"].get("nucli")) == norm(ref["predicat"]["nucli"])
            tv = pred["predicat"].get("tipus") == ref["predicat"]["tipus"] and pred.get("veu") == ref["veu"]
            pp = _parells(pred)
        except Exception:
            subj = nuc = tv = False
            pp = set()
        m["subjecte"] += int(subj)
        m["nucli_verbal"] += int(nuc)
        m["tipus_i_veu"] += int(tv)
        m["exacte"] += int(subj and nuc and tv and pp == rp)
        tp += len(pp & rp)
        fp += len(pp - rp)
        fn += len(rp - pp)
        pl = sorted(f for f, _ in pp)
        rl2 = sorted(rl)
        comu = sum(min(pl.count(x), rl2.count(x)) for x in set(pl) | set(rl2))
        ltp += comu
        lfp += len(pl) - comu
        lfn += len(rl2) - comu
    res: dict[str, float | int] = {k: round(100 * v / n, 1) for k, v in m.items()}
    res["F1_complements"] = round(100 * 2 * tp / max(1, 2 * tp + fp + fn), 1)
    res["F1_funcions"] = round(100 * 2 * ltp / max(1, 2 * ltp + lfp + lfn), 1)
    res["n"] = n
    return res


def query_case(base_url: str, model: str, api_key: str, frase: str, timeout: int = 120) -> tuple[str, float]:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 512,
        "chat_template_kwargs": {"enable_thinking": False},
        "messages": [
            {"role": "system", "content": SISTEMA},
            {"role": "user", "content": f"Oració: {frase}"},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode("utf-8"))
    elapsed_ms = (time.time() - t0) * 1000.0
    msg = data["choices"][0]["message"]
    return (msg.get("content") or ""), elapsed_ms


def main() -> None:
    ap = argparse.ArgumentParser(description="Evaluador eval250 (xaviviro)")
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--api-key", default="EMPTY")
    ap.add_argument("--dataset", type=Path, default=Path("data/eval_splits_index/xaviviro-eval250.jsonl"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    rows = [json.loads(l) for l in args.dataset.read_text(encoding="utf-8").splitlines() if l.strip()]
    results: list[dict | None] = [None] * len(rows)

    def _run(idx_row: tuple[int, dict]) -> tuple[int, dict]:
        idx, row = idx_row
        raw, ms = query_case(args.base_url, args.model, args.api_key, row["frase"])
        pred = extreu_json(raw)
        ok, reason = valida(row["frase"], pred) if pred is not None else (False, "json_invalid")
        return idx, {
            "idx": idx,
            "grup": row.get("grup", "unknown"),
            "frase": row["frase"],
            "ref": row["ref"],
            "pred": pred,
            "valida_ok": ok,
            "valida_reason": reason,
            "raw_response": raw,
            "elapsed_ms": round(ms, 1),
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for idx, rec in ex.map(_run, enumerate(rows)):
            results[idx] = rec

    final_rows = [r for r in results if r is not None]
    global_metrics = avalua(
        [r["pred"] for r in final_rows],
        [r["ref"] for r in final_rows],
        [r["frase"] for r in final_rows],
    )
    global_metrics["avg_ms"] = round(sum(r["elapsed_ms"] for r in final_rows) / len(final_rows), 1)

    grups: dict[str, dict] = {}
    seen_groups = []
    for r in final_rows:
        if r["grup"] not in seen_groups:
            seen_groups.append(r["grup"])
    for g in seen_groups:
        sub = [r for r in final_rows if r["grup"] == g]
        grups[g] = avalua([r["pred"] for r in sub], [r["ref"] for r in sub], [r["frase"] for r in sub])

    out_payload = {
        "model": args.model,
        "base_url": args.base_url,
        "dataset": str(args.dataset),
        "global": global_metrics,
        "grups": grups,
        "results": final_rows,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"global": global_metrics, "grups": grups}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
