"""Pick the abstention threshold on train entities only; report on the sealed holdout.

Two things are measured here, and neither one trains anything:

* **Which threshold to publish.** Chosen on the train-entity split, never on the
  holdout. Reporting a holdout precision at a threshold that was picked on the
  holdout is how a 0.75 becomes an unearned 0.90, so the choice is fenced off.
* **Arm 2 on the holdout lists.** The retriever's accuracy *inside the candidate
  lists* the tuned model is shown. That is the number arm 4 has to beat; the
  overall retrieval@1 of 0.733 is over all 16k entities and is not comparable.

The holdout seal is verified before the file is read: a changed holdout fails
loudly instead of quietly moving the target the tuned model is judged against.

The holdout cost is small on purpose. Scoring only the six options of each row
gives exactly the same per-entity score as a full retrieval (the retriever's
entity score is the best of that entity's surface forms), so the sealed set is
never re-ranked end to end just to read one number.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Iterable, Sequence

from .baseline import _pair_score, retrieve
from .evaluate import Query, load_queries
from .index import Index, build_index, load_entities
from .normalize import normalize
from .split import assert_disjoint, entity_disjoint_split

# Precision is weighted over coverage here: the challenge scores answered
# precision and allows abstaining, so a wrong answer costs more than a skip.
PRECISION_WEIGHT = 0.5
GRID = tuple(round(0.50 + 0.01 * step, 2) for step in range(51))


def verify_seal(holdout_path: Path, seal_path: Path) -> str:
    """Refuse a holdout whose bytes no longer match the recorded digest."""
    digest = hashlib.sha256(Path(holdout_path).read_bytes()).hexdigest()
    seal = json.loads(Path(seal_path).read_text(encoding="utf-8"))
    expected = seal.get("sha256")
    if not expected:
        raise SystemExit(f"{seal_path} has no sha256; refusing to read the holdout")
    if digest != expected:
        raise SystemExit(
            f"holdout seal mismatch: {holdout_path} hashes to {digest}, "
            f"seal says {expected}. The holdout was changed after it was sealed."
        )
    return digest


def entity_score(index: Index, text: str, qid: str) -> float:
    """The retriever's score for one entity, identical to a full retrieval."""
    query = normalize(text)
    forms = index.surfaces.get(qid, [])
    return max((_pair_score(query, form) for form in forms), default=0.0)


def query_text_from_prompt(prompt: str) -> str:
    """Recover the typed query from a reranking prompt."""
    for line in prompt.splitlines():
        if line.startswith("Query: "):
            return line[len("Query: "):].strip()
    raise ValueError("reranking prompt has no 'Query:' line")


def scored_queries(queries: Sequence[Query], index: Index, k: int = 20) -> list[dict]:
    """One pass of full retrieval per query: top score and whether it was right."""
    rows = []
    for query in queries:
        ranked = retrieve(index, query.text, k=k)
        top = ranked[0] if ranked else None
        rows.append(
            {
                "text": query.text,
                "gold_qid": query.gold_qid,
                "top_score": top.score if top else 0.0,
                "correct": bool(top and top.qid == query.gold_qid),
            }
        )
    return rows


def at(scored: Sequence[dict], threshold: float) -> dict:
    """Coverage and answered precision if everything below threshold abstains."""
    answered = [row for row in scored if row["top_score"] >= threshold]
    hits = sum(1 for row in answered if row["correct"])
    return {
        "threshold": threshold,
        "n": len(scored),
        "answered": len(answered),
        "coverage": round(len(answered) / len(scored), 4) if scored else 0.0,
        "answered_precision": round(hits / len(answered), 4) if answered else 0.0,
        "correct_answered": hits,
    }


def objective(score: dict, weight: float = PRECISION_WEIGHT) -> float:
    """Harmonic mean of answered precision and coverage, weighted to precision."""
    precision, coverage = score["answered_precision"], score["coverage"]
    if precision <= 0.0 or coverage <= 0.0:
        return 0.0
    return (1 + weight) * precision * coverage / (weight * precision + coverage)


def select_threshold(
    scored: Sequence[dict], grid: Iterable[float] = GRID, weight: float = PRECISION_WEIGHT
) -> dict:
    """Best threshold on the rows it is given — call it with train rows only."""
    curve = [at(scored, float(t)) for t in grid]
    best = max(curve, key=lambda row: (objective(row, weight), -row["threshold"]))
    return {"chosen": best["threshold"], "score": best, "curve": curve}


def holdout_list_rows(index: Index, rows: Sequence[dict]) -> list[dict]:
    """Score each sealed row's six options; record which one wins and if it is gold."""
    out = []
    for row in rows:
        text = query_text_from_prompt(row["prompt"])
        options = list(row["option_qids"])
        ranked = sorted(
            ((qid, entity_score(index, text, qid)) for qid in options),
            key=lambda pair: (-pair[1], pair[0]),
        )
        top_qid, top_score = ranked[0]
        out.append(
            {
                "gold_qid": row["gold_qid"],
                "top_qid": top_qid,
                "top_score": top_score,
                "correct": top_qid == row["gold_qid"],
            }
        )
    return out


def holdout_report(rows: Sequence[dict], grid: Iterable[float] = GRID) -> dict:
    """Arm 2 on the exact lists arm 4 sees, plus the abstention curve on them."""
    accuracy = sum(1 for row in rows if row["correct"]) / max(1, len(rows))
    return {
        "n": len(rows),
        "arm2_top1_accuracy": round(accuracy, 4),
        "arm2_abstention_curve": [at(rows, float(t)) for t in grid],
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entities", type=Path, default=Path("data/processed/entities.jsonl"))
    parser.add_argument("--queries", type=Path, default=Path("data/processed/queries.jsonl"))
    parser.add_argument(
        "--holdout", type=Path, default=Path("data/processed/holdout_rerank.jsonl")
    )
    parser.add_argument(
        "--seal", type=Path, default=Path("data/processed/holdout_seal.json")
    )
    parser.add_argument("--holdout-fraction", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--k", type=int, default=20)
    parser.add_argument("--json", type=Path, help="write the report here")
    args = parser.parse_args(argv)

    digest = verify_seal(args.holdout, args.seal)

    index = build_index(load_entities(args.entities))
    queries = load_queries(args.queries)
    train_qids, hold_qids = entity_disjoint_split(
        [q.gold_qid for q in queries], args.holdout_fraction, args.seed
    )
    assert_disjoint(train_qids, hold_qids)
    train_queries = [q for q in queries if q.gold_qid in train_qids]

    train_rows = scored_queries(train_queries, index, args.k)
    selection = select_threshold(train_rows)
    chosen = selection["chosen"]

    with args.holdout.open(encoding="utf-8") as handle:
        sealed = [json.loads(line) for line in handle if line.strip()]
    sealed_rows = holdout_list_rows(index, sealed)
    sealed_report = holdout_report(sealed_rows)

    payload = {
        "entities": len(index),
        "holdout_seal": digest,
        "selection": {
            "on": "train entities only",
            "train_entities": len(train_qids),
            "holdout_entities": len(hold_qids),
            "train_queries_measured": len(train_queries),
            "chosen_threshold": chosen,
            "at_chosen": selection["score"],
            "at_0.60": at(train_rows, 0.60),
        },
        "holdout": {
            "note": "arm 2 measured on the exact candidate lists arm 4 is shown; "
            "not comparable to the 0.733 overall retrieval@1 over 16k entities",
            "arm2_top1_accuracy": sealed_report["arm2_top1_accuracy"],
            "n": sealed_report["n"],
            "at_chosen": at(sealed_rows, chosen),
        },
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
