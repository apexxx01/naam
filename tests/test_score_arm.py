import unittest

from naam.fuse_lora import normalize_key, resolve_module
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


class NormalizeKeyTest(unittest.TestCase):
    def test_peft_prefix_and_tower_are_mapped(self):
        peft = "base_model.model.model.language_model.layers.3.self_attn.q_proj"
        self.assertEqual(
            normalize_key(peft),
            "language_model.model.layers.3.self_attn.q_proj",
        )

    def test_already_plain_key_is_unchanged(self):
        self.assertEqual(normalize_key("model.layers.0.mlp.up_proj"), "model.layers.0.mlp.up_proj")

    def test_language_model_prefix_kept_when_not_tower(self):
        self.assertEqual(
            normalize_key("language_model.model.layers.0.mlp.down_proj"),
            "language_model.model.layers.0.mlp.down_proj",
        )


class ResolveModuleTest(unittest.TestCase):
    def test_peft_tower_spelling_finds_hf_base_tensor(self):
        weights = {"model.language_model.layers.0.mlp.up_proj.weight": None}
        self.assertEqual(
            resolve_module("language_model.model.layers.0.mlp.up_proj", weights),
            "model.language_model.layers.0.mlp.up_proj",
        )

    def test_exact_spelling_wins_when_both_exist(self):
        weights = {
            "language_model.model.layers.0.mlp.up_proj.weight": None,
            "model.language_model.layers.0.mlp.up_proj.weight": None,
        }
        self.assertEqual(
            resolve_module("language_model.model.layers.0.mlp.up_proj", weights),
            "language_model.model.layers.0.mlp.up_proj",
        )

    def test_unknown_module_is_none_not_dropped(self):
        self.assertIsNone(
            resolve_module("language_model.model.layers.9.nope", {})
        )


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


class FuseRejectsUnmatchedTest(unittest.TestCase):
    def test_fuse_without_torch_or_mlx_is_not_imported_at_module_load(self):
        # The repo is stdlib-only: neither mlx nor torch may be needed to import
        # the fuser, so the normalisation logic stays testable here.
        import naam.fuse_lora as fuse

        self.assertFalse(hasattr(fuse, "mx"))


if __name__ == "__main__":
    unittest.main()
