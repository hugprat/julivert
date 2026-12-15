#!/usr/bin/env python3
"""Tests unitarios para build_sft.py, build_cpt.py y merge_conquer.py."""

import json
import tempfile
import unittest
from pathlib import Path

from data.build_cpt import build_cpt_corpus
from data.build_sft import build_sft_dataset
from train.merge_conquer import linear_merge_weights


class TestBuilders(unittest.TestCase):
    def test_build_sft_dedup_and_decontaminate(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            eval_f = t / "eval_catcola_test.jsonl"
            catcola_train = t / "catcola_train.jsonl"
            par_f = t / "parallel.jsonl"
            out_f = t / "sft.jsonl"
            rep_f = t / "sft_report.json"

            eval_f.write_text(
                json.dumps({"sentence": "Aquesta frase exacta pertany al split de test de CatCoLA."}) + "\n",
                encoding="utf-8",
            )
            catcola_train.write_text(
                "\n".join(
                    [
                        json.dumps({"sentence": "Aquesta frase exacta pertany al split de test de CatCoLA.", "label": 1}),
                        json.dumps({"sentence": "El govern va aprovar el decret ahir al matí.", "label": 1}),
                        json.dumps({"sentence": "El govern va aprovar el decret ahir al matí.", "label": 1}),
                        json.dumps({"sentence": "Els nens corre ràpid pel pati.", "label": 0}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            par_f.write_text(
                json.dumps({"es": "La reunión empieza a las diez.", "ca": "La reunió comença a les deu."}) + "\n",
                encoding="utf-8",
            )

            rep = build_sft_dataset(
                inputs=[
                    ("catcola", catcola_train, "catcola_train"),
                    ("parallel", par_f, "par_es_ca"),
                ],
                output_path=out_f,
                report_path=rep_f,
                eval_dir=eval_f,
            )
            # 1 contaminada descartada + 1 duplicada descartada -> quedan 2 catcola + 1 paralela = 3
            self.assertEqual(rep["sources"]["catcola_train"]["contam_dropped"], 1)
            self.assertEqual(rep["sources"]["catcola_train"]["dedup_dropped"], 1)
            self.assertEqual(rep["total_kept"], 3)
            lines = out_f.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 3)

    def test_build_cpt_filters_short_and_contam(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            eval_f = t / "eval.jsonl"
            ca_f = t / "ca.jsonl"
            out_f = t / "cpt.jsonl"
            rep_f = t / "cpt_report.json"

            eval_f.write_text(
                json.dumps({"text": "Un text de test molt concret que no ha de sortir mai al pretraining català de Julivert."}) + "\n",
                encoding="utf-8",
            )
            ca_f.write_text(
                "\n".join(
                    [
                        json.dumps({"text": "Massa curt."}),
                        json.dumps({"text": "Un text de test molt concret que no ha de sortir mai al pretraining català de Julivert."}),
                        json.dumps({"text": "La Generalitat de Catalunya publica cada dia el DOGC amb totes les resolucions i decrets oficials vigents."}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            rep = build_cpt_corpus(
                ca_paths=[ca_f],
                parallel_paths=[],
                replay_en_paths=[],
                output_path=out_f,
                report_path=rep_f,
                eval_dir=eval_f,
                min_chars=40,
            )
            self.assertEqual(rep["counts"]["dropped_short"], 1)
            self.assertEqual(rep["counts"]["dropped_contam"], 1)
            self.assertEqual(rep["counts"]["ca_mono"], 1)
            self.assertEqual(rep["total_docs"], 1)

    def test_merge_conquer_dry_run_validates_alpha(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            b = t / "base"
            a = t / "adapt"
            b.mkdir()
            a.mkdir()
            (b / "model-00001.safetensors").write_bytes(b"")
            (a / "model-00001.safetensors").write_bytes(b"")
            res = linear_merge_weights(b, a, t / "out", alpha=0.7, dry_run=True)
            self.assertEqual(res["base_shards"], 1)
            self.assertTrue(res["dry_run"])
            with self.assertRaises(ValueError):
                linear_merge_weights(b, a, t / "out", alpha=1.5, dry_run=True)


if __name__ == "__main__":
    unittest.main()
