#!/usr/bin/env python3
"""Constructor SFT v3 quirúrgico (alta calidad, ~25k-30k exemples) per a Julivert.

Diferències clau respecte a build_sft_v2.py:
  1. Elimina el farciment curt/mecànic que degradava CatCoLA i lèxic (es_vaca, sinonims,
     accents, instrucat_qa, catcola_train de 2 tokens, curated_* repetitius, synth_argot_macarra).
  2. Filtra per longitud mínima de resposta (assistant >= 80-180 chars segons font)
     excepte en synth_ifeval_ca i synth_julivert_identity (on les restriccions poden demanar frases curtes).
  3. Elimina respostes que declarin una identitat aliena (Qwen/Alibaba/ChatGPT/Claude/OpenAI/Anthropic).
  4. Reutilitza DecontaminationIndex i iteradors de data/build_sft_v2.py.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
from pathlib import Path

from build_sft_v2 import iter_source_items, len_stats
from decontaminate import DecontaminationIndex

ALIEN_IDENTITY_RE = re.compile(
    r"\b(s[oó]c\s+(qwen|chatgpt|claude|gemini)|"
    r"soy\s+(qwen|chatgpt|claude|gemini)|"
    r"i\s+am\s+(qwen|chatgpt|claude|gemini)|"
    r"desenvolupat\s+per\s+(alibaba|openai|anthropic)|"
    r"desarrollado\s+por\s+(alibaba|openai|anthropic)|"
    r"developed\s+by\s+(alibaba|openai|anthropic)|"
    r"alibaba\s+cloud)\b",
    re.IGNORECASE,
)

EXCLUDED_SYNTH = {"synth_argot_macarra"}


def build_inputs_v3(raw: Path, synth_dir: Path | None) -> list[dict]:
    alia = sorted((raw / "bsc-alia-2606-sft" / "data").glob("*.parquet"))
    inputs = [
        # --- nucli conversacional i raonament ric ---
        {"name": "alia_sft", "kind": "alia_sft", "paths": alia, "cap": 10000, "min_chars": 120, "replay": True},
        {"name": "mentor_ca", "kind": "jsonl", "paths": [raw / "aina-mentor-ca/train.jsonl"], "cap": None, "min_chars": 80, "replay": True},
        {"name": "oasst1_ca", "kind": "oasst", "paths": [raw / "aina-oasst1-ca/data/oasst1_ca_train.jsonl"], "cap": None, "min_chars": 80, "replay": True},
        {"name": "arete_alignment", "kind": "jsonl", "paths": sorted((raw / "arete-data-pairs" / "sft_accepted").glob("*.jsonl")), "cap": 3000, "min_chars": 150, "replay": True},
        # --- normativa i qualitat lingüística explicada ---
        {"name": "optimot", "kind": "optimot", "paths": [raw / "softcatala-optimot/optimot.jsonl"], "cap": None, "min_chars": 60, "replay": False},
        {"name": "gva_grammar", "kind": "gva", "paths": sorted((raw / "gplsi-alia-gva-grammar/data/train").glob("*.jsonl")), "cap": None, "min_chars": 60, "replay": False},
        {"name": "oasst2_va", "kind": "oasst_va", "paths": sorted((raw / "gplsi-oasst2-va/train").glob("*.jsonl")), "cap": None, "min_chars": 80, "replay": False},
        {"name": "xavi_sintaxi", "kind": "sintaxi", "paths": [raw / "xaviviro-sintaxi-20k-reforc2/train.jsonl", raw / "xaviviro-sintaxi-20k-reforc2/reforc2.jsonl"], "cap": 2500, "min_chars": 80, "replay": False},
        # --- mostra llarga de traducció i instruccions ---
        {"name": "parallel_es_ca", "kind": "parallel", "paths": [raw / "parallel-es-ca-valencian/ca_va-es.parquet"], "cap": 1500, "min_chars": 120, "replay": False},
        {"name": "instrucat", "kind": "jsonl", "paths": [raw / "instrucat/train.jsonl"], "cap": 1500, "min_chars": 180, "replay": False},
    ]
    if synth_dir and synth_dir.exists():
        for p in sorted(synth_dir.glob("*.jsonl")):
            if p.stem in EXCLUDED_SYNTH:
                continue
            min_c = 15 if p.stem in {"synth_ifeval_ca", "synth_julivert_identity"} else 60
            inputs.append({"name": p.stem, "kind": "jsonl", "paths": [p], "cap": None, "min_chars": min_c, "replay": False})
    return inputs


def build_balanced_catcola(tsv_path: Path, per_class: int = 600, seed: int = 42) -> list[dict]:
    """Genera exemple equilibrat (50% acceptable / 50% inacceptable) de CatCoLA train amb resposta natural."""
    if not tsv_path.exists():
        return []
    pos, neg = [], []
    prompts = [
        "Aquesta frase és gramaticalment acceptable en català?\n\nFrase: {s}",
        "Digues si la construcció següent és correcta o incorrecta segons la gramàtica catalana:\n\"{s}\"",
        "Avalua l'acceptabilitat gramatical d'aquesta oració en català:\n{s}",
    ]
    ans_pos = [
        "Sí, la frase és gramaticalment acceptable en català.",
        "Sí, aquesta construcció és correcta en català.",
    ]
    ans_neg = [
        "No, aquesta frase presenta una incorrecció gramatical en català.",
        "No, la construcció no és gramaticalment acceptable en català.",
    ]
    with tsv_path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            sent = (row.get("Sentence") or "").strip()
            lbl = str(row.get("Label", "")).strip()
            if not sent or lbl not in ("0", "1"):
                continue
            (pos if lbl == "1" else neg).append(sent)
    rng = random.Random(seed)
    rng.shuffle(pos)
    rng.shuffle(neg)
    out: list[dict] = []
    for i, s in enumerate(pos[:per_class]):
        out.append({
            "source": "catcola_balanced",
            "messages": [
                {"role": "user", "content": prompts[i % len(prompts)].format(s=s)},
                {"role": "assistant", "content": ans_pos[i % len(ans_pos)]},
            ],
        })
    for i, s in enumerate(neg[:per_class]):
        out.append({
            "source": "catcola_balanced",
            "messages": [
                {"role": "user", "content": prompts[(i + 1) % len(prompts)].format(s=s)},
                {"role": "assistant", "content": ans_neg[i % len(ans_neg)]},
            ],
        })
    rng.shuffle(out)
    return out


def passes_quality(item: dict, min_chars: int) -> str | None:
    msgs = item.get("messages") or []
    asst_texts = [m["content"].strip() for m in msgs if m.get("role") == "assistant" and m.get("content")]
    if not asst_texts:
        return "empty"
    if len(asst_texts[-1]) < min_chars:
        return "too_short"
    if item.get("source") != "synth_julivert_identity":
        full_asst = "\n".join(asst_texts)
        if ALIEN_IDENTITY_RE.search(full_asst):
            return "alien_identity"
    return None


def build(args: argparse.Namespace) -> dict:
    rng = random.Random(args.seed)
    idx = DecontaminationIndex(ngram_size=13)
    idx.load_eval_dir(args.eval_dir)

    seen: set[str] = set()
    all_records: list[dict] = []
    stats: dict[str, dict] = {}
    replay_names = set()

    for cfg in build_inputs_v3(Path(args.raw_dir), Path(args.synthesized_dir) if args.synthesized_dir else None):
        name = cfg["name"]
        if cfg["replay"]:
            replay_names.add(name)
        raw_count = dedup_d = contam_d = short_d = alien_d = 0
        source_recs: list[dict] = []
        for item in iter_source_items(cfg, args.limit):
            raw_count += 1
            reason = passes_quality(item, cfg["min_chars"])
            if reason == "too_short" or reason == "empty":
                short_d += 1
                continue
            if reason == "alien_identity":
                alien_d += 1
                continue
            if any(m["role"] != "system" and idx.is_contaminated(m["content"])[0] for m in item["messages"]):
                contam_d += 1
                continue
            sig = "\n".join(m["content"] for m in item["messages"] if m["role"] != "system")
            h = hashlib.sha1(sig.encode("utf-8")).hexdigest()
            if h in seen:
                dedup_d += 1
                continue
            if idx.is_contaminated(sig)[0]:
                contam_d += 1
                continue
            seen.add(h)
            source_recs.append(item)

        if cfg["cap"] and len(source_recs) > cfg["cap"]:
            source_recs = rng.sample(source_recs, cfg["cap"])
        all_records.extend(source_recs)
        st = {
            "raw": raw_count,
            "kept": len(source_recs),
            "short_dropped": short_d,
            "alien_id_dropped": alien_d,
            "dedup_dropped": dedup_d,
            "contam_dropped": contam_d,
            "replay": cfg["replay"],
            "cap": cfg["cap"],
        }
        st.update(len_stats(source_recs))
        stats[name] = st

    # CatCoLA equilibrat (600 pos + 600 neg) amb resposta natural
    cat_items = build_balanced_catcola(Path(args.raw_dir) / "catcola" / "CatCoLA_InDomain_train-UTF8 .tsv", per_class=600, seed=args.seed)
    cat_kept: list[dict] = []
    cat_contam = 0
    for item in cat_items:
        sig = "\n".join(m["content"] for m in item["messages"])
        if idx.is_contaminated(sig)[0]:
            cat_contam += 1
            continue
        cat_kept.append(item)
    all_records.extend(cat_kept)
    cat_st = {"raw": len(cat_items), "kept": len(cat_kept), "short_dropped": 0, "alien_id_dropped": 0, "dedup_dropped": 0, "contam_dropped": cat_contam, "replay": False, "cap": 1200}
    cat_st.update(len_stats(cat_kept))
    stats["catcola_balanced"] = cat_st

    rng.shuffle(all_records)
    total = len(all_records)
    replay_prefixes = tuple(replay_names)
    replay_n = sum(1 for r in all_records if r["source"].startswith(replay_prefixes))

    report = {
        "output": str(args.out),
        "total_kept": total,
        "seed": args.seed,
        "decontaminated": True,
        "replay_sources": sorted(replay_names),
        "replay_count": replay_n,
        "replay_pct": round(replay_n / total * 100.0, 2) if total else 0.0,
        "length_dist_overall": len_stats(all_records),
        "excluded_sources": sorted(EXCLUDED_SYNTH) + ["es_vaca", "sinonims", "accents", "instrucat_qa", "catcola_train", "curated_*"],
        "sources": stats,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.out.with_suffix(args.out.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    tmp.replace(args.out)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Constructor SFT v3 quirúrgico Julivert")
    ap.add_argument("--raw-dir", type=Path, required=True)
    ap.add_argument("--eval-dir", type=Path, required=True)
    ap.add_argument("--synthesized-dir", type=Path, default=None)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    rep = build(args)
    print(json.dumps({k: v for k, v in rep.items() if k != "sources"}, indent=2, ensure_ascii=False))
    for name, st in rep["sources"].items():
        print(
            f"  {name:24s} raw={st['raw']:7d} kept={st['kept']:6d} short={st['short_dropped']:6d} "
            f"alien={st['alien_id_dropped']:3d} contam={st['contam_dropped']:4d} "
            f"tok p10/p50/p90={st['p10_tok']}/{st['p50_tok']}/{st['p90_tok']}"
        )


if __name__ == "__main__":
    main()
