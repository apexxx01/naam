"""Arm 3: transliterate-then-match, reported as an exact match on the pair table.

Arm 3 in the card is "transliterate, then match": the typed query is compared
to each entity's known romanized forms as *strings*, with no fuzzy score and no
phonetic skeleton. That is the arm a reviewer can check by hand, and it is the
cheap way to see how much of the task is spelling drift rather than identity.

Two honest details:

* An ambiguous row (two options both match exactly) is a **miss**, not a coin
  flip: the arm cannot decide, and pretending it did would inflate it.
* The seal is verified before the holdout is read, and arm 2 is scored on the
  same rows, so the delta is paired rather than two slices compared.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .index import Index, build_index, load_entities
from .normalize import normalize
from .score_arm import paired_delta
from .tune import holdout_list_rows, verify_seal


def choose(index: Index, text: str, options: Sequence[str]) -> tuple[str | None, str]:
    """The single option whose surface equals the query exactly, or why not."""
    wanted = normalize(text)
    if not wanted:
        return None, "empty"
    hits = [qid for qid in options if wanted in index.surfaces.get(qid, [])]
    if len(hits) == 1:
        return hits[0], "exact"
    if len(hits) > 1:
        return None, "ambiguous"
    return None, "none"


def report(
    holdout: Path,
    seal: Path,
    entities: Path,
) -> dict:
    digest = verify_seal(holdout, seal)
    index = build_index(load_entities(entities))
    with holdout.open(encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]

    hits: list[bool] = []
    outcomes = {"exact": 0, "ambiguous": 0, "none": 0, "empty": 0}
    for row in rows:
        text = next(
            line[len("Query: "):].strip()
            for line in row["prompt"].splitlines()
            if line.startswith("Query: ")
        )
        choice, why = choose(index, text, list(row["option_qids"]))
        outcomes[why] += 1
        hits.append(choice == row["gold_qid"])

    baseline = [row["correct"] for row in holdout_list_rows(index, rows)]
    stats = paired_delta(hits, baseline)
    return {
        "holdout_seal": digest,
        "rows_scored": len(rows),
        "arm3_top1_accuracy": stats["arm4_top1"],
        "arm2_top1_accuracy": stats["arm2_top1"],
        "delta_vs_arm2": stats["delta"],
        "delta_ci95": stats["delta_ci95"],
        "beats_arm2": stats["beats_arm2"],
        "outcomes": outcomes,
        "exact_decision_rate": round(outcomes["exact"] / max(1, len(rows)), 4),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--holdout", type=Path, default=Path("data/processed/holdout_rerank.jsonl")
    )
    parser.add_argument(
        "--seal", type=Path, default=Path("data/processed/holdout_seal.json")
    )
    parser.add_argument(
        "--entities", type=Path, default=Path("data/processed/entities.jsonl")
    )
    parser.add_argument("--json", type=Path, help="write the report here")
    args = parser.parse_args(argv)

    payload = report(args.holdout, args.seal, args.entities)
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
