import unittest

from naam.paired import (
    discordant_counts,
    mcnemar_exact_p,
    power_at,
    rows_for_power,
)


class DiscordantCountsTest(unittest.TestCase):
    def test_counts_the_two_directions_only(self):
        model = [True, True, False, False, True]
        base = [True, False, False, True, True]
        model_only, arm2_only = discordant_counts(model, base)
        self.assertEqual(model_only, 1)
        self.assertEqual(arm2_only, 1)

    def test_identical_arms_have_no_discordance(self):
        hits = [True, False, True]
        self.assertEqual(discordant_counts(hits, hits), (0, 0))

    def test_mismatched_lengths_raise(self):
        with self.assertRaises(ValueError):
            discordant_counts([True], [True, False])


class McnemarExactTest(unittest.TestCase):
    def test_published_arm4_numbers(self):
        # Arm 4: 44 rows only it gets right, arm 2: 29 rows only it gets right.
        value = mcnemar_exact_p(44, 29)
        self.assertAlmostEqual(value, 0.1006, places=3)

    def test_symmetric_in_its_two_arguments(self):
        self.assertEqual(mcnemar_exact_p(44, 29), mcnemar_exact_p(29, 44))

    def test_no_discordance_is_never_significant(self):
        self.assertEqual(mcnemar_exact_p(0, 0), 1.0)

    def test_large_imbalance_is_significant(self):
        self.assertLess(mcnemar_exact_p(80, 20), 0.001)

    def test_negative_counts_raise(self):
        with self.assertRaises(ValueError):
            mcnemar_exact_p(-1, 5)


class PowerTest(unittest.TestCase):
    def test_power_at_the_sealed_n_is_about_half(self):
        self.assertAlmostEqual(power_at(44, 29, 336), 0.42, places=2)

    def test_required_rows_for_eighty_percent(self):
        required = rows_for_power(44, 29, 336)
        self.assertIsNotNone(required)
        self.assertTrue(830 <= required <= 870, required)

    def test_bigger_effect_needs_fewer_rows(self):
        self.assertLess(rows_for_power(60, 29, 336), rows_for_power(44, 29, 336))

    def test_no_positive_effect_has_no_target_n(self):
        self.assertIsNone(rows_for_power(29, 44, 336))

    def test_no_discordance_is_already_maximal(self):
        self.assertEqual(power_at(0, 0, 336), 0.05)

    def test_bad_target_power_raises(self):
        with self.assertRaises(ValueError):
            rows_for_power(44, 29, 336, target_power=1.0)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
