"""Cross-check the Visualize answers against the whole training file.

Visualize loads 5,000 of the 10,632 rows. This script reads all 10,632 and prints
the same facts, so a number quoted from the Visualize view can be checked against
the full file. Read-only; writes `results/visualize-crosscheck.json`.

    python3 scripts/visualize_crosscheck.py
"""

from __future__ import annotations

import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "processed" / "train_sft.jsonl"
OUT = ROOT / "results" / "visualize-crosscheck.json"


def main() -> int:
    lengths: list[int] = []
    lines: collections.Counter[int] = collections.Counter()
    options: collections.Counter[int] = collections.Counter()
    completions: collections.Counter[str] = collections.Counter()
    templates: set[str] = set()
    types: collections.Counter[str] = collections.Counter()

    for row in SRC.open(encoding="utf-8"):
        r = json.loads(row)
        p, c = r["prompt"], r["completion"]
        lengths.append(len(p))
        lines[p.count("\n") + 1] += 1
        options[len(re.findall(r"^\d+\. ", p, re.M))] += 1
        completions[c] += 1
        templates.add(re.sub(r"Query:.*|^\d+\. .*$", "X", p, flags=re.M))
        for m in re.finditer(r"\(([a-z]+)\)\s*$", p, re.M):
            types[m.group(1)] += 1

    record = {
        "source": str(SRC.relative_to(ROOT)),
        "rows": len(lengths),
        "prompt_length_min": min(lengths),
        "prompt_length_max": max(lengths),
        "lines_per_prompt": {str(k): v for k, v in lines.items()},
        "options_per_row": {str(k): v for k, v in options.items()},
        "distinct_templates": len(templates),
        "completion_values": dict(sorted(completions.items())),
        "entity_types": dict(types.most_common()),
        "total_options": sum(types.values()),
        "check_6_options_x_rows": sum(types.values()) == 6 * len(lengths),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2, sort_keys=True))
    print("wrote", OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
