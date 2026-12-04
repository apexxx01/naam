import unittest

from naam.exact_match import choose
from naam.index import Entity, build_index


def make_index():
    return build_index(
        [
            Entity(qid="Q1", label="Varanasi", aliases=("Banares",)),
            Entity(qid="Q2", label="Varanasi Express"),
            Entity(qid="Q3", label="Zomato"),
        ]
    )


class ExactMatchTest(unittest.TestCase):
    def test_exact_surface_matches(self):
        index = make_index()
        choice, why = choose(index, "varanasi", ["Q1", "Q2"])
        self.assertEqual((choice, why), ("Q1", "exact"))

    def test_alias_matches_exactly(self):
        index = make_index()
        self.assertEqual(choose(index, "Banares", ["Q1", "Q3"])[0], "Q1")

    def test_spelling_drift_misses_on_purpose(self):
        # No fuzzy score by design: this is what arm 2 exists to fix.
        index = make_index()
        choice, why = choose(index, "vaaranasi", ["Q1", "Q3"])
        self.assertEqual((choice, why), (None, "none"))

    def test_two_exact_options_are_ambiguous_not_a_coin_flip(self):
        index = make_index()
        choice, why = choose(index, "varanasi", ["Q1", "Q1"])
        self.assertEqual((choice, why), (None, "ambiguous"))

    def test_empty_query_is_reported(self):
        index = make_index()
        self.assertEqual(choose(index, "  ", ["Q1"])[1], "empty")


if __name__ == "__main__":
    unittest.main()
