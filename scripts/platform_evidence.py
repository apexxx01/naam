"""Collect Adaption's own read-only records of this entry, for the submission.

Four GETs, no writes, no credits: the uploaded dataset record, its processing
status, the platform's evaluation of that dataset, and the AutoScientist run.
The output is the proof a judge can check that the platform work was real, taken
from the platform rather than from our notes.

The API key is read by ``naam.adaption_run._token()`` and is never printed,
written or echoed here. Only the responses are saved.

    python3 scripts/platform_evidence.py
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from naam import adaption_run  # noqa: E402

DATASET_ID = "abfac43a-f0d5-4fa9-bb3b-29e80fde1895"
RUN_ID = "3a3bb1f4-9d29-4dfe-926f-3dce5a5f7f46"
OUT = ROOT / "results" / "adaption-platform.json"

CALLS = {
    "dataset": f"/datasets/{DATASET_ID}",
    "dataset_status": f"/datasets/{DATASET_ID}/status",
    "dataset_evaluation": f"/datasets/{DATASET_ID}/evaluation",
    "autoscientist_run": f"/autoscientist/{RUN_ID}",
}


def main() -> int:
    token = adaption_run._token()
    record: dict = {
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dataset_id": DATASET_ID,
        "run_id": RUN_ID,
        "method": "GET only; no credits, nothing written to the account",
        "responses": {},
    }
    for name, path in CALLS.items():
        try:
            record["responses"][name] = adaption_run._call("GET", path, token)
            print(f"{name}: ok")
        except adaption_run.ApiError as exc:
            record["responses"][name] = {"error": str(exc)[:400]}
            print(f"{name}: {str(exc)[:200]}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("wrote", OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
