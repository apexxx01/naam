"""Arm 5 is four lines of arithmetic, so the arithmetic gets tests.

The published rule is ``score = log p_model + lambda * s_ret`` with one fitted
lambda. A sign error or an off-by-one in the argmax would change the reported
number, so each piece is pinned here against a hand-checkable case.
"""

from __future__ import annotations

import math
import unittest

from naam.fusion import (
    fuse_index,
    parse_query,
    retriever_scores,
    select_lambda,
    softmax,
)
from naam.index import Entity, build_index


def _tiny_index() -> object:
    return build_index(
        [
            Entity(qid="Q79980", label="Varanasi", aliases=("banaras",), type="cities"),
            Entity(qid="Q324394", label="Sarnath", type="cities"),
            Entity(qid="Q1", label="Zzzzother", type="films"),
        ]
    )


class FusionArithmeticTest(unittest.TestCase):
    def test_softmax_is_a_distribution(self):
        probs = softmax([3.0, 1.0, -2.0])
        self.assertAlmostEqual(sum(probs), 1.0)
        self.assertGreater(probs[0], probs[1])
        self.assertGreater(probs[1], probs[2])

    def test_zero_lambda_is_pure_model(self):
        logp = [math.log(0.1), math.log(0.6), math.log(0.3)]
        ret = [1.0, 0.0, 0.0]
        self.assertEqual(fuse_index(logp, ret, 0.0), 1)

    def test_large_lambda_follows_the_retriever(self):
        logp = [math.log(0.1), math.log(0.6), math.log(0.3)]
        ret = [1.0, 0.0, 0.0]
        self.assertEqual(fuse_index(logp, ret, 100.0), 0)

    def test_mismatched_lengths_raise(self):
        with self.assertRaises(ValueError):
            fuse_index([0.0, 0.0], [0.0], 1.0)

    def test_parse_query_reads_the_prompt_line(self):
        prompt = (
            "Task: a user typed a Romanized Indian name. Choose the Wikidata "
            "entity it refers to.\nQuery: vaaranasi\nCandidates:\n1. X [Q1] (films)\n"
        )
        self.assertEqual(parse_query(prompt), "vaaranasi")
        with self.assertRaises(ValueError):
            parse_query("no query line here")


class SelectionTest(unittest.TestCase):
    def _record(self, entity, gold, logp, ret):
        return {"entity": entity, "gold": gold, "logp": logp, "ret": ret}

    def test_tie_goes_to_the_smaller_lambda(self):
        # lambda 0 and lambda 2 both answer option 0 correctly.
        rows = [
            self._record("Q1", 0, [0.0, -5.0], [1.0, 0.0]),
            self._record("Q2", 1, [0.0, -5.0], [0.0, 1.0]),
        ]
        selection = select_lambda(rows, grid=(0.0, 2.0))
        self.assertEqual(selection["chosen_lambda"], 0.0)

    def test_retriever_wins_when_model_is_confused(self):
        # The model is near-tied; the retriever separates the two options.
        rows = [
            self._record("Q1", 0, [0.0, -0.01], [1.0, 0.0]),
            self._record("Q2", 1, [0.0, -0.01], [0.0, 1.0]),
        ]
        selection = select_lambda(rows, grid=(0.0, 4.0))
        self.assertEqual(selection["chosen_lambda"], 4.0)
        self.assertEqual(selection["in_sample_accuracy"]["4"], 1.0)
        # lambda 0 follows the model, which is wrong on the second row.
        self.assertEqual(selection["in_sample_accuracy"]["0"], 0.5)

    def test_flat_curve_is_reported_as_flat(self):
        rows = [self._record("Q1", 0, [0.0, -5.0], [1.0, 0.0])]
        selection = select_lambda(rows, grid=(0.0, 1.0))
        self.assertTrue(selection["flat"])


class RetrieverScoreTest(unittest.TestCase):
    def test_scores_come_from_the_retriever_scale(self):
        index = _tiny_index()
        scores = retriever_scores(index, "varanasi", ["Q79980", "Q324394", "Q1"])
        self.assertEqual(scores[0], 1.0)   # exact label
        self.assertLess(scores[1], 1.0)
        self.assertLess(scores[2], 0.5)    # no plausible surface at all
        self.assertEqual(len(scores), 3)


if __name__ == "__main__":
    unittest.main()
