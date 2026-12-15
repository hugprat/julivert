#!/usr/bin/env python3
"""
Constructor SFT v2 de Julivert (format ChatML/OpenAI `messages`).

Fase 1.5 — correccions del diagnòstic ck100→ck300 (ESTAT.md §9):
  1. Replay general ric 20–30%: aina-mentor-ca, aina-oasst1-ca, bsc-alia-2606-sft (lang=ca).
  2. Balance de longituds: fonts telegràfiques (catcola, traduccions, sinonims) limitades i
     compensades amb fonts explicatives (optimot, mentor, alia-sft, oasst1).
  3. Català estàndard (IEC) per defecte; dialectes (valencià) NOMÉS amb prompt explícit
     («Respon en valencià: ...»).
  4. Descontaminació doble passada (camps crus + contingut final) contra data/eval_splits_index.

Fonts excloses (verificat sobre l'esquema real):
  - arete-data-pairs: 100% anglès (lang=en) — no apte per a SFT català sense traduir.
  - bsc-alia-2606-sft-fc: sense files lang=ca (només en/mix/es).

Fonts extractives (no inventen fets): gplsi-alia-gva-grammar, curated/* (resum = primeres
frases del text), accents (restauració d'accents = text original), sinonims, es-vaca.

ús:
  python3 data/build_sft_v2.py --raw-dir ./data/raw \
      --eval-dir data/eval_splits_index --out out/sft_v2.jsonl --report out/sft_v2_report.json \
      [--curated-dir out/curated] [--limit 200] [--seed 42]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path
from typing import Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from data.decontaminate import DecontaminationIndex  # noqa: E402

SYSTEM_CA = (
    "Ets un assistent expert en llengua catalana. Respon sempre en un català "
    "natural, precís i normatiu (IEC/AVL), de manera clara i completa. Si "
    "l'usuari demana una resposta breu o en un dialecte concret, obeeix la "
    "petició."
)
SYSTEM_VA = (
    "Ets un assistent expert en llengua catalana. L'usuari t'ha demanat que "
    "respons en valencià; fes-hi servir el normatiu valencià (AVL) de manera "
    "natural i completa."
)

def _build_accent_map() -> dict:
    m = {}
    for ch in "àèéíïòóúüçÀÈÉÍÏÒÓÚÜÇ·":
        nfd = unicodedata.normalize("NFD", ch)
        base = "".join(c for c in nfd if not unicodedata.combining(c))
        m[ch] = "-" if ch == "·" else base
    return m


ACCENT_MAP = {ord(k): v for k, v in _build_accent_map().items()}


def make_chat(user: str, assistant: str, source: str, system: str = SYSTEM_CA) -> dict | None:
    user = (user or "").strip()
    assistant = (assistant or "").strip()
    if not user or not assistant:
        return None
    return {
        "source": source,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
    }


def iter_jsonl(path: Path) -> Iterable[dict]:
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def percentile(sorted_vals: list, q: float) -> float:
    if not sorted_vals:
        return 0.0
    i = min(len(sorted_vals) - 1, int(q * (len(sorted_vals) - 1)))
    return float(sorted_vals[i])


def len_stats(items: list[dict]) -> dict:
    toks = sorted(
        len(m["content"]) // 4
        for it in items
        for m in it["messages"]
        if m["role"] == "assistant"
    )
    return {
        "p10_tok": percentile(toks, 0.10),
        "p50_tok": percentile(toks, 0.50),
        "p90_tok": percentile(toks, 0.90),
    }


def first_sentences(text: str, n: int = 3) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(p.strip() for p in parts[:n] if p.strip()).strip()


# ---------------------------------------------------------------- converters

def conv_generic(rec: dict, source: str) -> dict | None:
    """instruction/context/output | question/answer | messages."""
    if isinstance(rec.get("messages"), list) and len(rec["messages"]) >= 2:
        msgs = [m for m in rec["messages"] if isinstance(m, dict) and m.get("content")]
        if len(msgs) < 2 or msgs[-1].get("role") != "assistant":
            return None
        return {"source": source, "messages": msgs}
    user = rec.get("instruction") or rec.get("prompt") or rec.get("question")
    ans = rec.get("output") or rec.get("response") or rec.get("answer")
    ctx = rec.get("context")
    if not (isinstance(user, str) and isinstance(ans, str) and user.strip() and ans.strip()):
        return None
    if isinstance(ctx, str) and ctx.strip() and ctx.strip() != user.strip():
        user = f"{user.strip()}\n\n{ctx.strip()}"
    return make_chat(user, ans, source)


def _is_true(v) -> bool:
    """Gestiona bools i cordes ('TRUE'/'true'/'1') dels fitxers OASST."""
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        return v.strip().lower() in ("true", "1", "yes")
    return bool(v)


def conv_oasst_tree(path: Path, source: str, dialect_prefix: str | None = None,
                    system: str = SYSTEM_CA) -> Iterable[dict]:
    """Parells prompter→assistant des de l'arbre OASST (message_id/parent_id)."""
    nodes: dict[str, dict] = {}
    order: list[str] = []
    for rec in iter_jsonl(path):
        mid = rec.get("message_id")
        if not mid:
            continue
        nodes[mid] = rec
        order.append(mid)
    children: dict[str, list[str]] = {}
    for mid in order:
        pid = nodes[mid].get("parent_id")
        if pid:
            children.setdefault(pid, []).append(mid)
    for mid in order:
        node = nodes[mid]
        if node.get("role") != "assistant" or _is_true(node.get("deleted")):
            continue
        parent = nodes.get(node.get("parent_id") or "")
        if not parent or parent.get("role") != "prompter" or _is_true(parent.get("deleted")):
            continue
        q = parent.get("text")
        a = node.get("text")
        if not isinstance(q, str) or not isinstance(a, str):
            continue
        q = q.strip()
        a = a.strip()
        if len(a) < 20 or len(q) < 5:
            continue
        if dialect_prefix:
            q = f"{dialect_prefix} {q}"
        item = make_chat(q, a, source, system=system)
        if item:
            yield item


def conv_catcola_tsv(path: Path, source: str) -> Iterable[dict]:
    with path.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if (row.get("Split") or "").strip().lower() != "train":
                continue
            sent = (row.get("Sentence") or "").strip()
            label = (row.get("Label") or "").strip()
            if not sent or label not in ("0", "1"):
                continue
            ans = "Acceptable" if label == "1" else "Inacceptable"
            item = make_chat(
                "Indica si l'oració següent és gramaticalment acceptable en català "
                "normatiu. Respon únicament «Acceptable» o «Inacceptable».\n\n"
                f"Oració: {sent}",
                ans, source)
            if item:
                yield item


def conv_sintaxi(path: Path, source: str) -> Iterable[dict]:
    for rec in iter_jsonl(path):
        frase = rec.get("frase")
        analisi = rec.get("analisi")
        if not isinstance(frase, str) or not isinstance(analisi, dict):
            continue
        item = make_chat(
            "Fes l'anàlisi sintàctica de l'oració següent i respon només amb un objecte "
            f"JSON vàlid.\n\nOració: {frase.strip()}",
            json.dumps(analisi, ensure_ascii=False), source)
        if item:
            yield item


def conv_optimot(path: Path, source: str) -> Iterable[dict]:
    for rec in iter_jsonl(path):
        q = rec.get("Títol")
        a = rec.get("Resposta")
        if not (isinstance(q, str) and isinstance(a, str)):
            continue
        item = make_chat(q, a, source)
        if item:
            yield item


def conv_parallel(path: Path, source: str) -> Iterable[dict]:
    import pyarrow.parquet as pq
    table = pq.read_table(path, columns=["ca_va", "es"]).to_pylist()
    for i, rec in enumerate(table):
        ca = (rec.get("ca_va") or "").strip()
        es = (rec.get("es") or "").strip()
        if not ca or not es or ca == "ca" or es == "es":  # fila capçalera
            continue
        if len(ca) < 15 or len(es) < 15:
            continue
        if i % 2 == 0:
            item = make_chat(f"Tradueix al català el text següent:\n\n{es}", ca, f"{source}_es2ca")
        else:
            item = make_chat(f"Traduce al castellano el siguiente texto:\n\n{ca}", es, f"{source}_ca2es")
        if item:
            yield item


def conv_es_vaca(path: Path, source: str) -> Iterable[dict]:
    """CSV ES;VA;VA-CA;CA (|| = variants). Plantilles lèxiques extractives."""
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f, delimiter=";"):
            if len(row) < 4 or row[0].strip().upper().startswith("ES"):
                continue
            es, va, va_ca, ca = (c.strip() for c in row[:4])
            es = es.split("||")[0]
            ca = ca.split("||")[0]
            va = va.split("||")[0]
            va_ca = va_ca.split("||")[0]
            std = ca or va_ca
            if std and va and va.lower() != std.lower():
                yield from filter(None, [make_chat(
                    f"Quina és la forma normativament recomanable en català estàndard "
                    f"(IEC) per al mot «{va}» (ús valencià)? Respon només amb la forma "
                    f"recomanada.",
                    f"La forma recomanable és «{std}».",
                    f"{source}_norm")])
            if std and es:
                yield from filter(None, [make_chat(
                    f"Tradueix al català estàndard el mot o sintagma castellà «{es}».",
                    std, f"{source}_es2ca")])
            if va and es:
                yield from filter(None, [make_chat(
                    f"Respon en valencià: com es diu «{es}» en valencià? Respon només amb "
                    f"la forma valenciana.",
                    va, f"{source}_va", system=SYSTEM_VA)])


def conv_sinonims(path: Path, source: str) -> Iterable[dict]:
    pat = re.compile(r"^-(\w+)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$")
    for line in path.read_text(encoding="utf-8").splitlines():
        m = pat.match(line.strip())
        if not m:
            continue
        pos, gloss, syns = m.group(1), (m.group(2) or "").strip(), m.group(3).strip()
        if "NOFEM" in syns or "antònim" in syns or "(italià)" in syns:
            continue
        syn_list = [s.strip() for s in syns.split(",") if s.strip()]
        if len(syn_list) < 2:
            continue
        desc = f"el {pos} que significa «{gloss}»" if gloss else f"un {pos}"
        item = make_chat(
            f"Dona sinònims en català normatiu de {desc}. Respon només amb la llista "
            f"separada per comes.",
            ", ".join(syn_list), source)
        if item:
            yield item


def conv_accents(path: Path, source: str) -> Iterable[dict]:
    with path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            sent = unicodedata.normalize("NFC", (row.get("sentence") or "")).strip()
            if not (25 <= len(sent) <= 220):
                continue
            bare = sent.translate(ACCENT_MAP)
            if bare == sent or " " not in sent:
                continue
            item = make_chat(
                "Restaura els accents diacrítics i la ce trencada del text següent, que "
                "s'ha perdut la puntuació diacrítica. Respon només amb el text restaurat.\n\n"
                f"Text: {bare}",
                sent, source)
            if item:
                yield item


def conv_gva_grammar(path: Path, source: str) -> Iterable[dict]:
    """GramaTIC (Generalitat Valenciana): QA extractiva amb prompt valencià explícit."""
    for rec in iter_jsonl(path):
        text = (rec.get("text") or "").strip()
        if len(text) < 200 or len(text) > 4000:
            continue
        ans = first_sentences(text, 3)
        if not (100 <= len(ans) <= 900):
            continue
        item = make_chat(
            "Respon en valencià, citant fidelment el text següent: resumeix en tres frases "
            f"el contingut de l'apartat.\n\nText: {text}",
            ans, source, system=SYSTEM_VA)
        if item:
            yield item


def conv_curated(path: Path, source: str) -> Iterable[dict]:
    """curated/* {id,text,title,source,tema} → QA extractiva (no inventa fets)."""
    for rec in iter_jsonl(path):
        text = (rec.get("text") or "").strip()
        title = (rec.get("title") or "").strip()
        tema = (rec.get("tema") or "").strip()
        if len(text) < 150:
            continue
        topic = title or tema or "el text següent"
        ans = first_sentences(text, 3)
        if not (80 <= len(ans) <= 900):
            continue
        item = make_chat(
            f"Resumix en tres frases, amb català normatiu, què explica el text següent "
            f"sobre {topic}. Utilitza únicament informació del text.\n\nText: {text[:3000]}",
            ans, source)
        if item:
            yield item
        # 2a plantilla extractiva: frase literal d'arrencada
        first = first_sentences(text, 1)
        if 40 <= len(first) <= 400:
            item = make_chat(
                f"Cita la frase inicial exacta del text següent sobre {topic}.\n\n"
                f"Text: {text[:3000]}",
                first, f"{source}_cita")
            if item:
                yield item


# ------------------------------------------------------------------ registry

def build_inputs(raw: Path, curated_dir: Path | None, synth_dir: Path | None = None) -> list[dict]:
    """Cada entrada: name, kind, paths, cap, replay, conv args."""
    alia = sorted((raw / "bsc-alia-2606-sft" / "data").glob("*.parquet"))
    inputs = [
        # --- replay general ric (objectiu 20–30%) ---
        {"name": "alia_sft", "kind": "alia_sft", "paths": alia, "cap": 25000, "replay": True},
        {"name": "mentor_ca", "kind": "jsonl", "paths": [raw / "aina-mentor-ca/train.jsonl"],
         "cap": None, "replay": True},
        {"name": "oasst1_ca", "kind": "oasst", "paths": [raw / "aina-oasst1-ca/data/oasst1_ca_train.jsonl"],
         "cap": 8000, "replay": True},
        {"name": "arete_alignment", "kind": "jsonl",
         "paths": sorted((raw / "arete-data-pairs" / "sft_accepted").glob("*.jsonl")),
         "cap": 3000, "replay": True},
        # --- normativa i llengua ---
        {"name": "instrucat", "kind": "jsonl", "paths": [raw / "instrucat/train.jsonl"],
         "cap": 20000, "replay": False},
        {"name": "instrucat_qa", "kind": "jsonl", "paths": [raw / "instrucat-qa/train.jsonl"],
         "cap": 10000, "replay": False},
        {"name": "catcola_train", "kind": "catcola",
         "paths": [raw / "catcola/CatCoLA_InDomain_train-UTF8 .tsv"], "cap": 4000, "replay": False},
        {"name": "xavi_sintaxi", "kind": "sintaxi",
         "paths": [raw / "xaviviro-sintaxi-20k-reforc2/train.jsonl",
                   raw / "xaviviro-sintaxi-20k-reforc2/reforc2.jsonl"], "cap": 8600, "replay": False},
        {"name": "optimot", "kind": "optimot", "paths": [raw / "softcatala-optimot/optimot.jsonl"],
         "cap": None, "replay": False},
        # --- traducció i lèxic ---
        {"name": "parallel_es_ca", "kind": "parallel",
         "paths": [raw / "parallel-es-ca-valencian/ca_va-es.parquet"], "cap": 15000, "replay": False},
        {"name": "es_vaca", "kind": "esvaca", "paths": [raw / "gplsi-es-vaca/data.csv"],
         "cap": 1500, "replay": False},
        {"name": "sinonims", "kind": "sinonims",
         "paths": [raw / "softcatala-sinonims-cat/sinonims-cat-master/dict/sinonims.txt"],
         "cap": 3000, "replay": False},
        {"name": "accents", "kind": "accents",
         "paths": [raw / "aina-catalan-accents-tsv/corpus/files/train_head.tsv"],
         "cap": 5000, "replay": False},
        # --- dialectes amb prompt explícit ---
        {"name": "oasst2_va", "kind": "oasst_va",
         "paths": sorted((raw / "gplsi-oasst2-va/train").glob("*.jsonl")), "cap": 3000,
         "replay": False},
        {"name": "gva_grammar", "kind": "gva",
         "paths": sorted((raw / "gplsi-alia-gva-grammar/data/train").glob("*.jsonl")),
         "cap": 2000, "replay": False},
    ]
    if curated_dir and curated_dir.exists():
        for p in sorted(curated_dir.glob("*.jsonl")):
            inputs.append({"name": f"curated_{p.stem}", "kind": "curated", "paths": [p],
                           "cap": 5000, "replay": False})
    if synth_dir and synth_dir.exists():
        for p in sorted(synth_dir.glob("*.jsonl")):
            inputs.append({"name": p.stem, "kind": "jsonl", "paths": [p],
                           "cap": None, "replay": False})
    return inputs


def iter_source_items(cfg: dict, limit: int | None) -> Iterable[dict]:
    kind = cfg["kind"]
    name = cfg["name"]
    for path in cfg["paths"]:
        if not path or not path.exists():
            continue
        n = 0
        if kind == "alia_sft":
            import pyarrow.parquet as pq
            for rec in pq.ParquetFile(path).iter_batches(batch_size=512):
                for row in rec.to_pylist():
                    if row.get("lang") != "ca":
                        continue
                    msgs = [m for m in (row.get("messages") or [])
                            if isinstance(m, dict) and m.get("content")]
                    if len(msgs) < 2 or msgs[-1].get("role") != "assistant":
                        continue
                    item = {"source": name, "messages": msgs}
                    yield item
                    n += 1
                    if limit and n >= limit:
                        break
                if limit and n >= limit:
                    break
            continue
        if kind == "jsonl":
            gen = (conv_generic(r, name) for r in iter_jsonl(path))
        elif kind == "oasst":
            gen = conv_oasst_tree(path, name)
        elif kind == "oasst_va":
            gen = conv_oasst_tree(path, name, dialect_prefix="Respon en valencià:", system=SYSTEM_VA)
        elif kind == "catcola":
            gen = conv_catcola_tsv(path, name)
        elif kind == "sintaxi":
            gen = conv_sintaxi(path, name)
        elif kind == "optimot":
            gen = conv_optimot(path, name)
        elif kind == "parallel":
            gen = conv_parallel(path, name)
        elif kind == "esvaca":
            gen = conv_es_vaca(path, name)
        elif kind == "sinonims":
            gen = conv_sinonims(path, name)
        elif kind == "accents":
            gen = conv_accents(path, name)
        elif kind == "gva":
            gen = conv_gva_grammar(path, name)
        elif kind == "curated":
            gen = conv_curated(path, name)
        else:
            raise ValueError(f"kind desconegut: {kind}")
        for item in gen:
            if item is None:
                continue
            yield item
            n += 1
            if limit and n >= limit:
                break


def build(args: argparse.Namespace) -> dict:
    rng = random.Random(args.seed)
    idx = DecontaminationIndex(ngram_size=13)
    idx.load_eval_dir(args.eval_dir)

    seen: set[str] = set()
    all_records: list[dict] = []
    stats: dict[str, dict] = {}
    replay_names = set()

    for cfg in build_inputs(
        Path(args.raw_dir),
        Path(args.curated_dir) if args.curated_dir else None,
        Path(args.synthesized_dir) if args.synthesized_dir else None,
    ):
        name = cfg["name"]
        if cfg["replay"]:
            replay_names.add(name)
        raw_count = kept = dedup_d = contam_d = 0
        source_recs: list[dict] = []
        for item in iter_source_items(cfg, args.limit):
            raw_count += 1
            # passada 1: descontaminació sobre camps crus
            hit = False
            for m in item["messages"]:
                if m["role"] != "system" and idx.is_contaminated(m["content"])[0]:
                    hit = True
                    break
            if hit:
                contam_d += 1
                continue
            sig = "\n".join(m["content"] for m in item["messages"] if m["role"] != "system")
            h = hashlib.sha1(sig.encode("utf-8")).hexdigest()
            if h in seen:
                dedup_d += 1
                continue
            # passada 2: contingut final combinat
            if idx.is_contaminated(sig)[0]:
                contam_d += 1
                continue
            seen.add(h)
            source_recs.append(item)
        if cfg["cap"] and len(source_recs) > cfg["cap"]:
            source_recs = rng.sample(source_recs, cfg["cap"])
        kept = len(source_recs)
        all_records.extend(source_recs)
        st = {"raw": raw_count, "kept": kept, "dedup_dropped": dedup_d,
              "contam_dropped": contam_d, "replay": cfg["replay"], "cap": cfg["cap"]}
        st.update(len_stats(source_recs))
        stats[name] = st

    rng.shuffle(all_records)
    total = len(all_records)
    replay_prefixes = tuple(replay_names)
    replay_n = sum(1 for r in all_records if r["source"].startswith(replay_prefixes))

    report = {
        "output": str(args.out),
        "total_kept": total,
        "seed": args.seed,
        "decontaminated": True,
        "eval_dir": str(args.eval_dir),
        "eval_docs_indexed": idx.eval_docs,
        "eval_ngrams_indexed": len(idx.ngrams),
        "replay_sources": sorted(replay_names),
        "replay_count": replay_n,
        "replay_pct": round(replay_n / total * 100.0, 2) if total else 0.0,
        "length_dist_overall": len_stats(all_records),
        "excluded_sources": {
            "bsc-alia-2606-sft-fc": "sense files lang=ca (només en/mix/es)",
        },
        "sources": stats,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.out.with_suffix(args.out.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    tmp.replace(args.out)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Constructor SFT v2 Julivert")
    ap.add_argument("--raw-dir", type=Path, required=True, help="Directori local amb les entrades copiades del NAS")
    ap.add_argument("--eval-dir", type=Path, required=True, help="Directori amb splits de test (.jsonl)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--curated-dir", type=Path, default=None,
                    help="Directori local amb catala_antic/folclore_rondalles/cultura_qa_sources.jsonl")
    ap.add_argument("--synthesized-dir", type=Path, default=None,
                    help="Directori local amb JSONL sintetitzats i filtrats per LanguageTool")
    ap.add_argument("--limit", type=int, default=None, help="Smoke test: màxim d'ítems crus per font")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    rep = build(args)
    print(json.dumps({k: v for k, v in rep.items() if k != "sources"}, indent=2, ensure_ascii=False))
    for name, st in rep["sources"].items():
        print(f"  {name:24s} raw={st['raw']:7d} kept={st['kept']:6d} dedup={st['dedup_dropped']:5d} "
              f"contam={st['contam_dropped']:5d} tok p10/p50/p90={st['p10_tok']}/{st['p50_tok']}/{st['p90_tok']}")


if __name__ == "__main__":
    main()
