#!/usr/bin/env python3
"""Tests unitarios para el descontaminador anti-leakage de Julivert."""

import json
import tempfile
import unittest
from pathlib import Path

from data.decontaminate import DecontaminationIndex, decontaminate_file, normalize_ca


class TestDecontaminate(unittest.TestCase):
    def test_normalize_preserves_catalan_chars(self):
        s = "L’intel·ligent col·legi d’Alacant, sí!"
        self.assertEqual(normalize_ca(s), "l'intel·ligent col·legi d'alacant sí")

    def test_exact_and_ngram_detection(self):
        idx = DecontaminationIndex(ngram_size=6, min_exact_words=5)
        idx.add_text("A la Núria li agraden molt les maduixes del Maresme cada primavera.")
        idx.add_text("El gat dorm sobre la cadira.")

        # Exact match con distinta puntuación/apóstrofe
        hit, reason = idx.is_contaminated("El gat dorm sobre la cadira!")
        self.assertTrue(hit)
        self.assertEqual(reason, "exact_match")

        # N-gram overlap dentro de un texto más largo
        hit, reason = idx.is_contaminated(
            "En un context més ampli, a la Núria li agraden molt les maduixes del Maresme i també els préssecs."
        )
        self.assertTrue(hit)
        self.assertEqual(reason, "ngram_6")

        # Limpio
        hit, reason = idx.is_contaminated("Avui fa un dia esplèndid a Barcelona i anirem a caminar.")
        self.assertFalse(hit)

    def test_end_to_end_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            eval_f = t / "eval.jsonl"
            train_f = t / "train.jsonl"
            out_f = t / "clean.jsonl"

            eval_f.write_text(
                json.dumps({"sentence": "Aquesta frase de CatCoLA test no ha d'entrar mai al train."}) + "\n",
                encoding="utf-8",
            )
            train_f.write_text(
                "\n".join(
                    [
                        json.dumps({"text": "Aquesta frase de CatCoLA test no ha d'entrar mai al train."}),
                        json.dumps({"text": "Una oració completament neta i original per entrenar el model."}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            idx = DecontaminationIndex(ngram_size=8)
            idx.load_eval_dir(eval_f)
            rep = decontaminate_file(idx, train_f, out_f)
            self.assertEqual(rep["total_records"], 2)
            self.assertEqual(rep["kept_records"], 1)
            self.assertEqual(rep["dropped_records"], 1)
            self.assertEqual(len(out_f.read_text(encoding="utf-8").splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
