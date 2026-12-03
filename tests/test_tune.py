"""Offline tests for threshold selection and the sealed-holdout measurement."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from naam import tune
from naam.index import Entity, build_index


def _row(text: str, gold: str, option_qids: list[str]) -> dict:
    prompt = f"Task: pick.\nQuery: {text}\nCandidates:\n1. x\nReply with the option number only."
    return {
        "prompt": prompt,
        "gold_qid": gold,
        "option_qids": option_qids,
        "retrieval_top1_in_options": True,
    }


class SealTests(unittest.TestCase):
    def test_matching_seal_is_returned(self):
        with tempfile.TemporaryDirectory() as tmp:
            holdout = Path(tmp) / "holdout.jsonl"
            holdout.write_text('{"a": 1}\n', encoding="utf-8")
            seal = Path(tmp) / "seal.json"
            digest = hashlib.sha256(holdout.read_bytes()).hexdigest()
            seal.write_text(json.dumps({"sha256": digest}), encoding="utf-8")
            self.assertEqual(tune.verify_seal(holdout, seal), digest)

    def test_changed_holdout_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            holdout = Path(tmp) / "holdout.jsonl"
            holdout.write_text('{"a": 1}\n', encoding="utf-8")
            seal = Path(tmp) / "seal.json"
            seal.write_text(json.dumps({"sha256": "0" * 64}), encoding="utf-8")
            with self.assertRaises(SystemExit):
                tune.verify_seal(holdout, seal)

    def test_missing_digest_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            holdout = Path(tmp) / "holdout.jsonl"
            holdout.write_text("", encoding="utf-8")
            seal = Path(tmp) / "seal.json"
            seal.write_text("{}", encoding="utf-8")
            with self.assertRaises(SystemExit):
                tune.verify_seal(holdout, seal)


class SelectThresholdTests(unittest.TestCase):
    def test_precision_leaning_choice_skips_the_wrong_answer(self):
        scored = [
            {"top_score": 0.95, "correct": True},
            {"top_score": 0.93, "correct": True},
            {"top_score": 0.62, "correct": False},
            {"top_score": 0.40, "correct": True},
        ]
        chosen = tune.select_threshold(scored)["chosen"]
        self.assertGreater(chosen, 0.62)
        self.assertLessEqual(chosen, 0.93)
        self.assertEqual(tune.at(scored, chosen)["answered_precision"], 1.0)

    def test_picks_only_from_the_rows_it_is_given(self):
        scored = [{"top_score": 0.7, "correct": True}] * 3
        self.assertEqual(tune.select_threshold(scored)["chosen"], 0.5)

    def test_objective_is_zero_without_coverage(self):
        self.assertEqual(tune.objective({"answered_precision": 1.0, "coverage": 0.0}), 0.0)

    def test_curve_is_monotone_in_coverage(self):
        scored = [
            {"top_score": 0.9, "correct": True},
            {"top_score": 0.5, "correct": False},
        ]
        curve = tune.select_threshold(scored)["curve"]
        coverages = [row["coverage"] for row in curve]
        self.assertEqual(coverages, sorted(coverages, reverse=True))


class PromptAndScoreTests(unittest.TestCase):
    def test_prompt_round_trip(self):
        row = _row("sachan", "Q1", ["Q1", "Q2"])
        self.assertEqual(tune.query_text_from_prompt(row["prompt"]), "sachan")

    def test_prompt_without_query_line_is_refused(self):
        with self.assertRaises(ValueError):
            tune.query_text_from_prompt("no query here")

    def test_entity_score_matches_the_index_surfaces(self):
        index = build_index([Entity(qid="Q1", label="Sachan", aliases=("Sachchan",))])
        self.assertEqual(tune.entity_score(index, "sachan", "Q1"), 1.0)
        self.assertGreater(tune.entity_score(index, "sachchan", "Q1"), 0.9)
        self.assertEqual(tune.entity_score(index, "sachan", "Q404"), 0.0)


class HoldoutRowTests(unittest.TestCase):
    def test_list_accuracy_picks_the_best_option(self):
        index = build_index(
            [
                Entity(qid="Q1", label="Sachan"),
                Entity(qid="Q2", label="Zomato"),
                Entity(qid="Q3", label="Varansi"),
            ]
        )
        rows = [_row("sachan", "Q1", ["Q2", "Q1", "Q3"])]
        measured = tune.holdout_list_rows(index, rows)
        self.assertEqual(measured[0]["top_qid"], "Q1")
        self.assertTrue(measured[0]["correct"])
        self.assertEqual(tune.holdout_report(measured)["arm2_top1_accuracy"], 1.0)

    def test_wrong_answer_is_counted_wrong(self):
        index = build_index(
            [
                Entity(qid="Q1", label="Sachan"),
                Entity(qid="Q2", label="Zomato"),
            ]
        )
        rows = [_row("sachan", "Q2", ["Q1", "Q2"])]
        measured = tune.holdout_list_rows(index, rows)
        self.assertFalse(measured[0]["correct"])
        self.assertEqual(tune.holdout_report(measured)["arm2_top1_accuracy"], 0.0)


if __name__ == "__main__":
    unittest.main()
