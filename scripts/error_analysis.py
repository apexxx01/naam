"""Where the tuned reranker and the retriever disagree, on the sealed holdout.

Reads the published arm-4 report and the sealed holdout (via the seal-checked
helper), never writes to them, and prints the categories behind the 44 vs 29
discordant rows. Every bucket is a rule a reader can re-run.

    python3 scripts/error_analysis.py --json results/error-analysis.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from naam.index import build_index, load_entities  # noqa: E402
from naam.tune import holdout_list_rows, verify_seal  # noqa: E402

QUERY = re.compile(r"^Query: (.*)$", re.MULTILINE)


def label_of(row: dict) -> str:
    return re.sub(r"^\d+\.\s*(.*?)\s*\[Q\d+\].*$", r"\1", row)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--holdout", type=Path, default=Path("data/processed/holdout_rerank.jsonl"))
    ap.add_argument("--seal", type=Path, default=Path("data/processed/holdout_seal.json"))
    ap.add_argument("--entities", type=Path, default=Path("data/processed/entities.jsonl"))
    ap.add_argument("--arm4", type=Path, default=Path("results/arm4-score.json"))
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()

    digest = verify_seal(args.holdout, args.seal)
    sealed = [json.loads(x) for x in args.holdout.read_text(encoding="utf-8").splitlines() if x.strip()]
    arm4 = json.loads(args.arm4.read_text(encoding="utf-8"))
    index = build_index(load_entities(args.entities))
    base = holdout_list_rows(index, sealed)

    def options_of(row: dict) -> list[str]:
        return re.findall(r"^\d+\.\s*(.*?)\s*\[(Q\d+)\]\s*(?:\((.*?)\))?$", row["prompt"], re.MULTILINE)

    def kinds(row: dict) -> dict[str, str]:
        return {qid: f"{label} ({kind})" for label, qid, kind in options_of(row)}

    def dup_labels(row: dict) -> bool:
        labels = [label for label, _, _ in options_of(row)]
        return len(labels) != len(set(labels))

    analysis = {
        "holdout_seal": digest,
        "model_only_wins": [],
        "retriever_only_wins": [],
        "both_wrong": 0,
        "categories": {},
    }

    for row, model_row, base_row in zip(sealed, arm4["rows"], base):
        query = QUERY.search(row["prompt"]).group(1).strip()
        names = kinds(row)
        gold = row["gold_qid"]
        base_qid = base_row["top_qid"]
        base_hit = base_row["correct"]
        model_hit = model_row["correct"]

        entry = {
            "query": query,
            "gold": names.get(gold, gold),
            "retriever": names.get(base_qid, base_qid),
            "model": names.get(model_row["chosen_qid"], model_row["chosen_qid"]),
            "same_type_wrong": None,
            "duplicate_labels": dup_labels(row),
        }
        if entry["retriever"] and entry["gold"]:
            entry["same_type_wrong"] = entry["retriever"].split("(")[-1] == entry["gold"].split("(")[-1]

        if model_hit and not base_hit:
            analysis["model_only_wins"].append(entry)
        elif base_hit and not model_hit:
            analysis["retriever_only_wins"].append(entry)
        elif not model_hit and not base_hit:
            analysis["both_wrong"] += 1

    cats: dict[str, int] = {}

    def bump(name: str) -> None:
        cats[name] = cats.get(name, 0) + 1

    for entry in analysis["retriever_only_wins"]:
        if entry["same_type_wrong"]:
            bump("retriever wins: the wrong pick is the same entity type as the truth")
        else:
            bump("retriever wins: the wrong pick is a different entity type")
        if entry["duplicate_labels"]:
            bump("retriever wins: the shortlist holds two identical labels")

    for entry in analysis["model_only_wins"]:
        if entry["same_type_wrong"]:
            bump("model wins: the retriever's pick is the same type as the truth")
        else:
            bump("model wins: the retriever's pick is a different type")
        if entry["duplicate_labels"]:
            bump("model wins: the shortlist holds two identical labels")

    analysis["categories"] = cats
    analysis["counts"] = {
        "rows": len(sealed),
        "model_only_wins": len(analysis["model_only_wins"]),
        "retriever_only_wins": len(analysis["retriever_only_wins"]),
        "both_wrong": analysis["both_wrong"],
        "both_right": len(sealed) - len(analysis["model_only_wins"]) - len(analysis["retriever_only_wins"]) - analysis["both_wrong"],
    }
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(analysis, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(analysis["counts"], indent=2))
    print(json.dumps(cats, indent=2))
    print("first 5 retriever wins:", json.dumps(analysis["retriever_only_wins"][:5], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
