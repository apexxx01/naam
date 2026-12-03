import unittest

from naam.baseline import Candidate, decide, retrieve
from naam.index import Entity, build_index
from naam.normalize import normalize, phonetic_key
from naam.split import assert_disjoint, entity_disjoint_split


def small_index():
    return build_index(
        [
            Entity("Q1", "Varanasi", ("Banaras", "Kashi", "vaaranasi")),
            Entity("Q2", "Sachin Tendulkar", ("Sachin",)),
            Entity("Q3", "Zomato", ("zomato",)),
        ]
    )


class NormalizeTests(unittest.TestCase):
    def test_case_and_punctuation(self):
        self.assertEqual(normalize("  Vaaranasi!! "), "vaaranasi")

    def test_diacritics_stripped(self):
        self.assertEqual(normalize("Varanāsi"), "varanasi")

    def test_phonetic_key_folds_long_vowels(self):
        self.assertEqual(phonetic_key("vaaranasi"), phonetic_key("varanasi"))

    def test_phonetic_key_is_stable_on_empty(self):
        self.assertEqual(phonetic_key("   "), "")

    def test_non_str_raises(self):
        with self.assertRaises(TypeError):
            normalize(None)


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.index = small_index()

    def test_exact_alias_wins(self):
        ranked = retrieve(self.index, "Varanasi")
        self.assertEqual(ranked[0].qid, "Q1")
        self.assertEqual(ranked[0].score, 1.0)

    def test_long_vowel_variant_matches_phonetically(self):
        ranked = retrieve(self.index, "vaaranasi")
        self.assertEqual(ranked[0].qid, "Q1")

    def test_spelling_drift_still_resolves(self):
        ranked = retrieve(self.index, "banares")
        self.assertEqual(ranked[0].qid, "Q1")

    def test_gibberish_abstains(self):
        ranked = retrieve(self.index, "zzzqqq")
        self.assertIsNone(decide(ranked, threshold=0.60))

    def test_empty_query_returns_nothing(self):
        self.assertEqual(retrieve(self.index, "   "), [])

    def test_decide_returns_none_when_below_threshold(self):
        self.assertIsNone(decide([Candidate("Q1", 0.1)], threshold=0.6))

    def test_k_truncates(self):
        self.assertLessEqual(len(retrieve(self.index, "a", k=1)), 1)


class SplitTests(unittest.TestCase):
    def test_split_is_deterministic_and_disjoint(self):
        qids = [f"Q{i}" for i in range(50)]
        train_a, eval_a = entity_disjoint_split(qids, 0.2, seed=7)
        train_b, eval_b = entity_disjoint_split(qids, 0.2, seed=7)
        self.assertEqual(train_a, train_b)
        self.assertEqual(eval_a, eval_b)
        assert_disjoint(train_a, eval_a)
        self.assertTrue(eval_a)

    def test_overlap_detected(self):
        with self.assertRaises(ValueError):
            assert_disjoint({"Q1", "Q2"}, {"Q2", "Q3"})

    def test_bad_fraction_rejected(self):
        with self.assertRaises(ValueError):
            entity_disjoint_split(["Q1", "Q2"], 1.0)


if __name__ == "__main__":
    unittest.main()
