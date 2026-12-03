import json
import tempfile
import unittest
from pathlib import Path

from naam.baseline import Candidate
from naam.evaluate import (
    Query,
    bootstrap_ci,
    coverage,
    load_queries,
    main,
    mrr,
    recall_at_k,
    retrieval_at_1,
    run,
    slice_result,
    summarise,
)

ENTITIES = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "entities.jsonl"
QUERIES = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "queries.jsonl"


class MetricTests(unittest.TestCase):
    def setUp(self):
        self.queries = [
            Query("a", "Q1", attested=True),
            Query("b", "Q2", attested=False),
        ]

    def test_perfect_predictions(self):
        result = run(
            self.queries,
            lambda text: [Candidate("Q1" if text == "a" else "Q2", 1.0)],
            threshold=0.5,
        )
        self.assertEqual(retrieval_at_1(result), 1.0)
        self.assertEqual(coverage(result), 1.0)
        self.assertEqual(mrr(result), 1.0)

    def test_abstention_lowers_coverage_not_precision(self):
        def retriever(text):
            return [Candidate("Q1", 1.0)] if text == "a" else [Candidate("Q2", 1.0)]

        result = run(self.queries, retriever, threshold=1.0)
        # both at 1.0 -> answered; now raise threshold above the score
        result = run(self.queries, retriever, threshold=1.5)
        self.assertEqual(coverage(result), 0.0)
        self.assertEqual(retrieval_at_1(result), 0.0)

    def test_wrong_answer_counts_against_recall_but_not_coverage(self):
        result = run(self.queries, lambda text: [Candidate("Q9", 1.0)], threshold=0.5)
        self.assertEqual(retrieval_at_1(result), 0.0)
        self.assertEqual(coverage(result), 1.0)

    def test_recall_at_k_ignores_abstention(self):
        result = run(
            self.queries,
            lambda text: [Candidate("Q9", 0.9), Candidate("Q1", 0.5)],
            threshold=0.95,
        )
        self.assertEqual(recall_at_k(result, k=2), 0.5)
        self.assertEqual(coverage(result), 0.0)

    def test_attested_slice(self):
        result = run(
            self.queries,
            lambda text: [Candidate("Q1" if text == "a" else "Q2", 1.0)],
            threshold=0.5,
        )
        attested = slice_result(result, True)
        in_attested = slice_result(result, False)
        self.assertEqual(len(attested), 1)
        self.assertEqual(len(in_attested), 1)
        self.assertEqual(attested.queries[0].gold_qid, "Q1")

    def test_bootstrap_ci_bounds_point_estimate(self):
        lo, hi = bootstrap_ci([1.0, 0.0, 1.0, 1.0, 0.0], iterations=500, seed=1)
        self.assertLessEqual(lo, 0.6)
        self.assertGreaterEqual(hi, 0.6)

    def test_summarise_shape(self):
        result = run(self.queries, lambda text: [Candidate("Q1", 1.0)], threshold=0.5)
        payload = summarise(result)
        for key in ("n", "retrieval@1", "retrieval@1_ci", "mrr", "coverage"):
            self.assertIn(key, payload)


class FixtureTests(unittest.TestCase):
    def test_fixtures_load(self):
        queries = load_queries(QUERIES)
        self.assertGreater(len(queries), 10)
        self.assertTrue(any(not q.attested for q in queries))

    def test_cli_writes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            code = main(
                [
                    "--entities",
                    str(ENTITIES),
                    "--queries",
                    str(QUERIES),
                    "--threshold",
                    "0.60",
                    "--json",
                    str(out),
                ]
            )
            self.assertEqual(code, 0)
            payload = json.loads(out.read_text())
            self.assertIn("deterministic_baseline", payload)
            self.assertGreater(payload["entities"], 5)


if __name__ == "__main__":
    unittest.main()
