"""The length-bound pruning must not change the ranking."""

from __future__ import annotations

import unittest
from pathlib import Path

from naam.baseline import retrieve
from naam.evaluate import load_queries
from naam.index import build_index, load_entities

ROOT = Path(__file__).resolve().parents[1]
ENTITIES = ROOT / "data" / "fixtures" / "entities.jsonl"
QUERIES = ROOT / "data" / "fixtures" / "queries.jsonl"


class PruneEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = build_index(load_entities(ENTITIES))
        cls.queries = load_queries(QUERIES)

    def test_pruned_equals_unpruned_for_every_fixture_query(self):
        for query in self.queries:
            pruned = retrieve(self.index, query.text, k=8)
            full = retrieve(self.index, query.text, k=8, prune=False)
            self.assertEqual(pruned, full, f"ranking changed for {query.text!r}")

    def test_pruned_equals_unpruned_for_short_k(self):
        for query in self.queries[:6]:
            pruned = retrieve(self.index, query.text, k=1)
            full = retrieve(self.index, query.text, k=1, prune=False)
            self.assertEqual(pruned, full, f"ranking changed for {query.text!r}")

    def test_pruned_equals_unpruned_on_partial_spellings(self):
        for text in ("varanas", "vaaranasi", "sachan", "zomot", "bomby"):
            pruned = retrieve(self.index, text, k=3)
            full = retrieve(self.index, text, k=3, prune=False)
            self.assertEqual(pruned, full, f"ranking changed for {text!r}")


if __name__ == "__main__":
    unittest.main()
