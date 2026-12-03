"""Export AutoScientist training rows: a candidate-reranking task, not QID recall.

A small model cannot memorise 1,480 QIDs from a few hundred examples, so asking
it to *generate* a QID would produce a number that means nothing. The task here
is reranking instead: the prompt lists k candidates drawn from the deterministic
retriever, and the completion is the option number of the correct entity.

That is trainable at the 1,000-row SFT floor, and it is measurable: the tuned
model's choice can be compared against the retriever's top-1 on the *same*
candidate lists, over an entity-disjoint holdout that is sealed before training.

Every row is derived from a real joined query. Nothing here is invented text.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Sequence

from .baseline import retrieve
from .evaluate import Query, load_queries
from .index import Entity, build_index, load_entities
from .split import assert_disjoint, entity_disjoint_split, write_seal

TEMPLATE = """Task: a user typed a Romanized Indian name. Choose the Wikidata entity it refers to.
Query: {text}
Candidates:
{options}
Reply with the option number only."""


def _option_block(options: Sequence[Entity]) -> str:
    lines = []
    for position, entity in enumerate(options, 1):
        kind = f" ({entity.type})" if entity.type else ""
        lines.append(f"{position}. {entity.label} [{entity.qid}]{kind}")
    return "\n".join(lines)


def render_prompt(text: str, options: Sequence[Entity]) -> str:
    if len(options) < 2:
        raise ValueError("reranking needs at least two candidates")
    return TEMPLATE.format(text=text, options=_option_block(options))


def build_rows(
    queries: Sequence[Query],
    index,
    k: int = 6,
    negatives_per_query: int = 8,
    seed: int = 0,
) -> list[dict]:
    """One row per (query, distinct shortlist); the gold entity is always in it."""
    if k < 2:
        raise ValueError("k must be at least 2")
    rng = random.Random(seed)
    entities = index.entities
    pool = sorted(entities)
    rows: list[dict] = []

    for query in queries:
        gold = entities.get(query.gold_qid)
        if gold is None:
            continue
        ranked = [c.qid for c in retrieve(index, query.text, k=50)]
        hard = [qid for qid in ranked if qid != query.gold_qid]

        for _ in range(negatives_per_query):
            distractors = hard[:]
            rng.shuffle(distractors)
            distractors = distractors[: k - 1]
            guard = 0
            while len(distractors) < k - 1 and guard < 1000:
                guard += 1
                candidate = rng.choice(pool)
                if candidate != query.gold_qid and candidate not in distractors:
                    distractors.append(candidate)
            if len(distractors) < k - 1:
                continue
            options = [entities[qid] for qid in distractors] + [gold]
            rng.shuffle(options)
            gold_index = next(
                position
                for position, entity in enumerate(options, 1)
                if entity.qid == query.gold_qid
            )
            rows.append(
                {
                    "prompt": render_prompt(query.text, options),
                    "completion": str(gold_index),
                    "query": query.text,
                    "gold_qid": query.gold_qid,
                }
            )

    seen: set[tuple[str, str]] = set()
    unique: list[dict] = []
    for row in rows:
        key = (row["prompt"], row["completion"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(row)
    return unique


def holdout_rows(
    queries: Sequence[Query], index, k: int = 6, seed: int = 0
) -> list[dict]:
    """Evaluation rows: same prompt shape, gold recorded instead of the answer."""
    rng = random.Random(seed)
    entities = index.entities
    pool = sorted(entities)
    out = []
    for query in queries:
        gold = entities.get(query.gold_qid)
        if gold is None:
            continue
        ranked = [c.qid for c in retrieve(index, query.text, k=50)]
        distractors = [qid for qid in ranked if qid != query.gold_qid][: k - 1]
        guard = 0
        while len(distractors) < k - 1 and guard < 1000:
            guard += 1
            candidate = rng.choice(pool)
            if candidate != query.gold_qid and candidate not in distractors:
                distractors.append(candidate)
        if len(distractors) < k - 1:
            continue
        options = [entities[qid] for qid in distractors] + [gold]
        rng.shuffle(options)
        out.append(
            {
                "prompt": render_prompt(query.text, options),
                "gold_qid": query.gold_qid,
                "option_qids": [entity.qid for entity in options],
                "retrieval_top1_in_options": ranked[0] in {e.qid for e in options},
            }
        )
    return out


def export(
    entities_path: Path,
    queries_path: Path,
    out_dir: Path,
    holdout_fraction: float = 0.2,
    k: int = 6,
    negatives_per_query: int = 8,
    seed: int = 0,
) -> dict:
    index = build_index(load_entities(entities_path))
    queries = load_queries(queries_path)
    train_qids, hold_qids = entity_disjoint_split(
        [q.gold_qid for q in queries], holdout_fraction, seed
    )
    assert_disjoint(train_qids, hold_qids)

    train_queries = [q for q in queries if q.gold_qid in train_qids]
    hold_queries = [q for q in queries if q.gold_qid in hold_qids]
    if not train_queries or not hold_queries:
        raise ValueError("entity-disjoint split left one side empty; lower the fraction")

    rows = build_rows(train_queries, index, k, negatives_per_query, seed)
    hold = holdout_rows(hold_queries, index, k, seed)

    out_dir.mkdir(parents=True, exist_ok=True)
    train_path = out_dir / "train_sft.jsonl"
    with train_path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(
                json.dumps(
                    {"prompt": row["prompt"], "completion": row["completion"]},
                    ensure_ascii=False,
                )
                + "\n"
            )
    hold_path = out_dir / "holdout_rerank.jsonl"
    with hold_path.open("w", encoding="utf-8") as handle:
        for row in hold:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    seal = write_seal(
        hold_path,
        out_dir / "holdout_seal.json",
        note="sealed before any AutoScientist run; never trained on",
    )
    stats = {
        "entities": len(index),
        "queries": len(queries),
        "train_entities": len(train_qids),
        "holdout_entities": len(hold_qids),
        "train_queries": len(train_queries),
        "holdout_queries": len(hold_queries),
        "train_rows": len(rows),
        "holdout_rows": len(hold),
        "k": k,
        "negatives_per_query": negatives_per_query,
        "sft_minimum_rows": 1000,
        "meets_sft_minimum": len(rows) >= 1000,
        "holdout_seal": seal["sha256"],
        "holdout_top1_cover_rate": round(
            sum(1 for r in hold if r["retrieval_top1_in_options"]) / max(1, len(hold)), 4
        ),
    }
    (out_dir / "train_export_stats.json").write_text(
        json.dumps(stats, indent=2) + "\n", encoding="utf-8"
    )
    return stats


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entities", type=Path, default=Path("data/processed/entities.jsonl"))
    parser.add_argument("--queries", type=Path, default=Path("data/processed/queries.jsonl"))
    parser.add_argument("--out", type=Path, default=Path("data/processed"))
    parser.add_argument("--holdout-fraction", type=float, default=0.2)
    parser.add_argument("--k", type=int, default=6)
    parser.add_argument("--negatives", type=int, default=8)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)

    stats = export(
        args.entities,
        args.queries,
        args.out,
        args.holdout_fraction,
        args.k,
        args.negatives,
        args.seed,
    )
    print(json.dumps(stats, indent=2))
    if not stats["meets_sft_minimum"]:
        print(
            f"warning: {stats['train_rows']} rows is below the 1,000-row SFT floor",
        )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
