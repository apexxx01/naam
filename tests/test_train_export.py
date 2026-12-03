"""Tests for the AutoScientist reranking export."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from naam.evaluate import load_queries
from naam.index import load_entities
from naam.split import sha256_of
from naam.train_export import (
    build_rows,
    export,
    holdout_rows,
    render_prompt,
)

ROOT = Path(__file__).resolve().parents[1]
ENTITIES = ROOT / "data" / "fixtures" / "entities.jsonl"
QUERIES = ROOT / "data" / "fixtures" / "queries.jsonl"

OPTION = re.compile(r"^(\d+)\. .+ \[(Q\d+)\]")


def option_qids(prompt: str) -> dict[int, str]:
    found = {}
    for line in prompt.splitlines():
        match = OPTION.match(line.strip())
        if match:
            found[int(match.group(1))] = match.group(2)
    return found


class RenderTests(unittest.TestCase):
    def test_prompt_lists_query_and_options(self):
        entities = load_entities(ENTITIES)
        prompt = render_prompt("varanasi", entities[:3])
        self.assertIn("varanasi", prompt)
        for entity in entities[:3]:
            self.assertIn(entity.qid, prompt)
        self.assertIn("option number", prompt)

    def test_needs_two_candidates(self):
        with self.assertRaises(ValueError):
            render_prompt("varanasi", load_entities(ENTITIES)[:1])


class BuildRowsTests(unittest.TestCase):
    def setUp(self):
        self.entities = load_entities(ENTITIES)
        self.queries = load_queries(QUERIES)
        self.rows = build_rows(
            self.queries,
            _index(self.entities),
            k=4,
            negatives_per_query=2,
        )

    def test_rows_are_unique_prompts(self):
        keys = [(row["prompt"], row["completion"]) for row in self.rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_completion_points_at_gold(self):
        self.assertTrue(self.rows, "export produced no rows")
        for row in self.rows:
            options = option_qids(row["prompt"])
            self.assertEqual(len(options), 4)
            self.assertEqual(options[int(row["completion"])], row["gold_qid"])

    def test_gold_never_repeats_in_options(self):
        for row in self.rows:
            self.assertEqual(
                list(option_qids(row["prompt"]).values()).count(row["gold_qid"]), 1
            )


class HoldoutTests(unittest.TestCase):
    def test_holdout_records_gold_and_never_completion(self):
        rows = holdout_rows(load_queries(QUERIES), _index(load_entities(ENTITIES)), k=4)
        self.assertTrue(rows)
        for row in rows:
            self.assertNotIn("completion", row)
            self.assertIn(row["gold_qid"], row["option_qids"])


class ExportTests(unittest.TestCase):
    def test_export_writes_sealed_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            stats = export(ENTITIES, QUERIES, out, holdout_fraction=0.2, k=4,
                           negatives_per_query=2)
            self.assertTrue((out / "train_sft.jsonl").exists())
            self.assertTrue((out / "holdout_rerank.jsonl").exists())
            seal = json.loads((out / "holdout_seal.json").read_text())
            self.assertEqual(seal["sha256"], sha256_of(out / "holdout_rerank.jsonl"))
            self.assertEqual(seal["sha256"], stats["holdout_seal"])
            self.assertEqual(stats["train_rows"] + 0, _count(out / "train_sft.jsonl"))
            self.assertFalse(stats["meets_sft_minimum"])

    def test_train_and_holdout_share_no_entity(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            export(ENTITIES, QUERIES, out, holdout_fraction=0.25, k=4,
                   negatives_per_query=2)
            # The training file holds only prompt/completion, so the gold entity
            # is read back from the option the completion points at.
            train_gold = set()
            for row in _read(out / "train_sft.jsonl"):
                options = option_qids(row["prompt"])
                train_gold.add(options[int(row["completion"])])
            hold_gold = {
                row["gold_qid"] for row in _read(out / "holdout_rerank.jsonl")
            }
            self.assertFalse(train_gold & hold_gold)

    def test_training_file_has_only_prompt_and_completion(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            export(ENTITIES, QUERIES, out, holdout_fraction=0.2, k=4,
                   negatives_per_query=2)
            for row in _read(out / "train_sft.jsonl"):
                self.assertEqual(set(row), {"prompt", "completion"})


def _index(entities):
    from naam.index import build_index

    return build_index(entities)


def _read(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _count(path: Path) -> int:
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


if __name__ == "__main__":
    unittest.main()
