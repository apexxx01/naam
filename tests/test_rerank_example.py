"""The single-example script must ask the question the checkpoint was trained on.

``examples/rerank_one.py`` runs standalone (no package import), so it carries its
own copy of the prompt. A copy that drifts would make the published example ask a
different question than the model learned, and the answer would look wrong for no
visible reason. This test keeps the two in step.
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

from naam.index import Entity
from naam.train_export import TEMPLATE, render_prompt

SCRIPT = Path(__file__).resolve().parents[1] / "examples" / "rerank_one.py"


def _load_example():
    spec = importlib.util.spec_from_file_location("rerank_one", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RerankExampleTest(unittest.TestCase):
    def test_template_matches_training_export(self):
        self.assertEqual(_load_example().TEMPLATE, TEMPLATE)

    def test_render_matches_training_rows(self):
        example = _load_example()
        options = [
            Entity(qid="Q324394", label="Sarnath", type="cities"),
            Entity(qid="Q79980", label="Varanasi", type="cities"),
        ]
        candidates = [
            "Sarnath [Q324394] (cities)",
            "Varanasi [Q79980] (cities)",
        ]
        self.assertEqual(
            example.render("vaaranasi", candidates), render_prompt("vaaranasi", options)
        )

    def test_parse_choice_reads_an_option_number(self):
        example = _load_example()
        self.assertEqual(example.parse_choice("2", 5), 2)
        self.assertEqual(example.parse_choice(" 4.\n", 5), 4)
        self.assertIsNone(example.parse_choice("abstain", 5))
        self.assertIsNone(example.parse_choice("7", 5))


if __name__ == "__main__":
    unittest.main()
