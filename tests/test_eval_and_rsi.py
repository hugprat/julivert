#!/usr/bin/env python3
"""Tests unitarios para run_eval_propio.py y rsi_control_tensors.py."""

import unittest

from evals.run_eval_propio import score_response, summarize_results
from train.rsi_control_tensors import has_degeneration_repeat, select_control_tensors


class TestEvalAndRsi(unittest.TestCase):
    def test_score_response_pronoms_and_barbarismes(self):
        case_pron = {
            "id": "norm_01",
            "category": "pronoms_febles",
            "expected_contains": ["porta-els-hi", "porta'ls-hi"],
        }
        self.assertTrue(score_response(case_pron, "Porta'ls-hi demà.")["passed"])
        self.assertFalse(score_response(case_pron, "Porta-lis demà.")["passed"])

        case_barb = {
            "id": "norm_02",
            "category": "barbarismes",
            "expected_not_contains": ["al menos", "tens que"],
            "expected_contains": ["almenys", "has de"],
            "max_words": 12,
        }
        ok = score_response(case_barb, "Almenys has de buscar un contacte per a la feina.")
        bad = score_response(case_barb, "Al menos tens que buscar un enchufe.")
        self.assertTrue(ok["passed"])
        self.assertFalse(bad["passed"])

        summary = summarize_results([ok, bad])
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["passed"], 1)
        self.assertEqual(summary["score_pct"], 50.0)

    def test_rsi_control_tensor_selection_and_repeat_detector(self):
        names = [
            "model.embed_tokens.weight",
            "model.layers.0.input_layernorm.weight",
            "model.layers.0.mlp.router.weight",
            "model.layers.0.mlp.experts.0.gate_proj.weight",
            "model.layers.0.mlp.experts.1.up_proj.weight",
            "model.layers.0.loop_halt_gate.weight",
            "lm_head.weight",
        ]
        trainable, frozen = select_control_tensors(names)
        self.assertEqual(
            trainable,
            [
                "model.layers.0.input_layernorm.weight",
                "model.layers.0.mlp.router.weight",
                "model.layers.0.loop_halt_gate.weight",
            ],
        )
        self.assertIn("model.layers.0.mlp.experts.0.gate_proj.weight", frozen)
        self.assertIn("lm_head.weight", frozen)

        self.assertTrue(
            has_degeneration_repeat(
                "Aquesta frase es repeteix exactament igual sense parar. Aquesta frase es repeteix exactament igual sense parar."
            )
        )
        self.assertFalse(has_degeneration_repeat("El català normatiu distingeix clarament entre són i son."))


if __name__ == "__main__":
    unittest.main()
