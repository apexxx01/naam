import unittest

from naam.score_arm import paired_delta, parse_choice


class ParseChoiceTest(unittest.TestCase):
    def test_plain_number(self):
        self.assertEqual(parse_choice("3", 6), 3)

    def test_padded_and_punctuated(self):
        self.assertEqual(parse_choice("  The answer is 4.\n", 6), 4)
        self.assertEqual(parse_choice("(2)", 6), 2)

    def test_skips_numbers_outside_the_options(self):
        self.assertEqual(parse_choice("77 then 5", 6), 5)
        self.assertEqual(parse_choice("0 7", 6), None)

    def test_reply_without_a_number_is_unparsable(self):
        self.assertIsNone(parse_choice("I cannot choose", 6))
        self.assertIsNone(parse_choice("", 6))

    def test_first_usable_number_wins(self):
        self.assertEqual(parse_choice("Option 1 and option 6", 6), 1)


class PairedDeltaTest(unittest.TestCase):
    def test_identical_arms_have_zero_delta(self):
        hits = [True, False, True, False]
        stats = paired_delta(hits, hits, draws=200)
        self.assertEqual(stats["delta"], 0.0)
        self.assertFalse(stats["beats_arm2"])

    def test_model_wins_on_every_row(self):
        stats = paired_delta([True] * 20, [False] * 20, draws=200)
        self.assertEqual(stats["arm4_top1"], 1.0)
        self.assertEqual(stats["arm2_top1"], 0.0)
        self.assertEqual(stats["delta"], 1.0)
        self.assertTrue(stats["beats_arm2"])

    def test_uncertain_rows_stay_uncertain(self):
        # One flip in twenty is not enough evidence to claim a win.
        model = [True] * 19 + [True]
        baseline = [True] * 19 + [False]
        stats = paired_delta(model, baseline, draws=200)
        self.assertGreater(stats["delta"], 0.0)
        self.assertLessEqual(stats["delta_ci95"][0], stats["delta"])

    def test_length_mismatch_is_rejected(self):
        with self.assertRaises(ValueError):
            paired_delta([True], [True, False], draws=10)

    def test_empty_rows_are_rejected(self):
        with self.assertRaises(ValueError):
            paired_delta([], [], draws=10)


if __name__ == "__main__":
    unittest.main()
