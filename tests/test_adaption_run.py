"""Offline tests for the Adaption runner: no network, no credits."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from naam import adaption_run


class PlanTests(unittest.TestCase):
    def test_plan_reports_rows_without_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "train.jsonl"
            path.write_text(
                "".join(
                    json.dumps({"prompt": f"p{i}", "completion": "1"}) + "\n"
                    for i in range(1200)
                ),
                encoding="utf-8",
            )
            with mock.patch.object(adaption_run, "_call") as call:
                record = adaption_run.plan(path, adaption_run.DEFAULT_MODEL)
            call.assert_not_called()
            self.assertEqual(record["rows"], 1200)
            self.assertTrue(record["meets_sft_minimum"])

    def test_plan_counts_blank_lines_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "train.jsonl"
            path.write_text('{"prompt": "p", "completion": "1"}\n\n\n',
                            encoding="utf-8")
            self.assertEqual(adaption_run.count_rows(path), 1)

    def test_missing_key_exits_with_instruction(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = str(Path(tmp) / "nokey")
            with mock.patch.dict(os.environ, {}, clear=True), \
                    mock.patch.object(adaption_run, "KEY_FILE", missing):
                with self.assertRaises(SystemExit):
                    adaption_run._token()

    def test_key_is_read_from_environment(self):
        with mock.patch.dict(os.environ, {adaption_run.KEY_ENV: "pt_live_test"}):
            self.assertEqual(adaption_run._token(), "pt_live_test")

    def test_key_is_read_from_gitignored_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env.adaption"
            path.write_text("# local only\npt_from_file\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {}, clear=True), \
                    mock.patch.object(adaption_run, "KEY_FILE", str(path)):
                self.assertEqual(adaption_run._token(), "pt_from_file")

    def test_key_file_accepts_assignment_form(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env.adaption"
            path.write_text(f"{adaption_run.KEY_ENV}=pt_assigned\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {}, clear=True), \
                    mock.patch.object(adaption_run, "KEY_FILE", str(path)):
                self.assertEqual(adaption_run._token(), "pt_assigned")

if __name__ == "__main__":
    unittest.main()
