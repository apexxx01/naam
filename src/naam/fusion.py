"""Arm 5: fuse the reranker's number-token probabilities with the retriever score.

The model (``PREREGISTRATION_ARM5.md``) in one line:

    score(option) = log p_model(option) + lambda * s_ret(option)

``lambda`` is the only fitted number, it is fitted on train entities only, and it
is chosen before the sealed holdout is read for this arm. The scorer refuses to
run until the selection file exists, so the order cannot be quietly reversed.

Two subcommands:

    python -m naam.fusion --select   # train rows only -> results/fusion-lambda.json
    python -m naam.fusion --score    # sealed holdout, once -> results/arm5-fusion.json

The parent process is stdlib only. Only ``--worker`` imports ``mlx``, and it runs
under a Python that has it (``--mlx-python`` or ``$MLX_PY``).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Sequence

from .baseline import _pair_score
from .index import build_index, load_entities
from .normalize import normalize
from .paired import discordant_counts, mcnemar_exact_p
from .score_arm import DEFAULT_MLX_PYTHON, paired_delta
from .tune import verify_seal

LAMBDA_GRID = (0.0, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0)
OPTIONS = 6
FOLDS = 5
QUERY_LINE = re.compile(r"^Query: (.*)$", re.MULTILINE)


def parse_query(prompt: str) -> str:
    """The query text a prompt was built from."""
    match = QUERY_LINE.search(prompt)
    if not match:
        raise ValueError("prompt has no 'Query:' line")
    return match.group(1).strip()


def softmax(values: Sequence[float]) -> list[float]:
    if not values:
        return []
    top = max(values)
    exps = [math.exp(v - top) for v in values]
    total = sum(exps)
    return [value / total for value in exps]


def fuse_index(logp: Sequence[float], ret: Sequence[float], lam: float) -> int:
    """Argmax of ``log p + lam * s_ret``; ties go to the better model rank."""
    if len(logp) != len(ret):
        raise ValueError("logp and retreval scores must have the same length")
    best = 0
    best_score = -math.inf
    for position, (lp, rs) in enumerate(zip(logp, ret)):
        score = lp + lam * rs
        if score > best_score + 1e-12:
            best, best_score = position, score
    return best


def accuracy(records: Sequence[dict], lam: float) -> float:
    if not records:
        return 0.0
    hits = sum(
        1.0 for row in records if fuse_index(row["logp"], row["ret"], lam) == row["gold"]
    )
    return hits / len(records)


def select_lambda(records: Sequence[dict], grid: Sequence[float] = LAMBDA_GRID) -> dict:
    """Best lambda by top-1, smaller lambda on a tie, plus the CV estimate."""
    curve = {f"{lam:g}": round(accuracy(records, lam), 4) for lam in grid}
    best = max(grid, key=lambda lam: (accuracy(records, lam), -lam))

    by_entity: dict[str, list[dict]] = {}
    for row in records:
        by_entity.setdefault(row["entity"], []).append(row)
    groups = sorted(by_entity)
    folds = [groups[i::FOLDS] for i in range(FOLDS)]

    cv = {}
    for lam in grid:
        hits = 0
        total = 0
        for fold in folds:
            held = [row for entity in fold for row in by_entity[entity]]
            for row in held:
                total += 1
                hits += fuse_index(row["logp"], row["ret"], lam) == row["gold"]
        cv[f"{lam:g}"] = round(hits / total, 4) if total else 0.0

    cv_best = max(grid, key=lambda lam: (cv[f"{lam:g}"], -lam))
    return {
        "chosen_lambda": best,
        "in_sample_accuracy": curve,
        "cv_accuracy_by_entity": cv,
        "cv_chosen_lambda": cv_best,
        "cv_folds": FOLDS,
        "rows": len(records),
        "entities": len(groups),
        "flat": len(set(curve.values())) == 1,
    }


def retriever_scores(index, query: str, option_qids: Sequence[str]) -> list[float]:
    """The retriever's own score for each option, on the same scale arm 2 uses."""
    forms = normalize(query)
    out = []
    for qid in option_qids:
        surfaces = index.surfaces.get(qid, [])
        out.append(round(max((_pair_score(forms, form) for form in surfaces), default=0.0), 6))
    return out


def _worker(args) -> int:
    import mlx.core as mx  # noqa: PLC0415 - only the worker needs a GPU stack
    from mlx_lm import load

    model, tokenizer = load(args.model)
    number_ids = {}
    for option in range(1, OPTIONS + 1):
        ids = tokenizer.encode(str(option))
        number_ids[option] = ids[0] if len(ids) == 1 else None
    multi_token = [k for k, v in number_ids.items() if v is None]
    if multi_token:
        print(f"multi-token numbers: {multi_token}", file=sys.stderr)

    rows = [
        json.loads(line)
        for line in Path(args.rows_in).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    with Path(args.scores_out).open("w", encoding="utf-8") as handle:
        for position, row in enumerate(rows, 1):
            prompt = tokenizer.apply_chat_template(
                [{"role": "user", "content": row["prompt"]}],
                add_generation_prompt=True,
                tokenize=False,
                enable_thinking=False,
            )
            ids = tokenizer.encode(prompt)
            logits = model(mx.array([ids]))
            # Take only the six number tokens. Converting the whole 150k-wide
            # row to Python floats costs seconds per row and changes nothing.
            last = logits[0, -1]
            picked = [
                float(last[number_ids[option]])
                if number_ids[option] is not None
                else -math.inf
                for option in range(1, OPTIONS + 1)
            ]
            handle.write(json.dumps({"logits": picked}) + "\n")
            handle.flush()
            print(f"{position}/{len(rows)}", file=sys.stderr, flush=True)
    return 0


def _run_worker(rows: Sequence[dict], args) -> list[list[float]]:
    with tempfile.TemporaryDirectory(prefix="naam-fusion-") as tmp:
        rows_in = Path(tmp) / "rows.jsonl"
        scores_out = Path(tmp) / "scores.jsonl"
        rows_in.write_text(
            "\n".join(json.dumps({"prompt": row["prompt"]}) for row in rows) + "\n",
            encoding="utf-8",
        )
        src_root = Path(__file__).resolve().parents[2]
        env = dict(os.environ)
        env["PYTHONPATH"] = (
            f"{src_root}{os.pathsep}{env['PYTHONPATH']}"
            if env.get("PYTHONPATH")
            else str(src_root)
        )
        subprocess.run(
            [
                args.mlx_python, "-m", "naam.fusion", "--worker",
                "--model", args.model,
                "--rows-in", str(rows_in),
                "--scores-out", str(scores_out),
            ],
            check=True,
            env=env,
        )
        out = [
            json.loads(line)["logits"]
            for line in scores_out.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    if len(out) != len(rows):
        raise SystemExit(f"worker wrote {len(out)} rows for {len(rows)} prompts")
    return out


def training_records(train_sft: Path, entities: Path, model: str, args) -> list[dict]:
    """One row per train query, with model log-probs and retriever scores."""
    seen: set[str] = set()
    rows = []
    for line in train_sft.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        query = parse_query(row["prompt"])
        if query in seen:
            continue  # one shortlist per query: the 8 draws add no information
        seen.add(query)
        rows.append(row)

    index = build_index(load_entities(entities))
    logits = _run_worker(rows, args)
    records = []
    for row, values in zip(rows, logits):
        probs = softmax(values)
        logp = [math.log(p) if p > 0 else -1e9 for p in probs]
        option_qids = _option_qids(row["prompt"])
        # The training file stores the answer as an option number, so the gold
        # entity is read back from the prompt rather than trusted twice.
        answer = int(row["completion"])
        if not 1 <= answer <= len(option_qids):
            continue
        gold = option_qids[answer - 1]
        records.append(
            {
                "entity": gold,
                "gold": answer - 1,
                "logp": logp,
                "ret": retriever_scores(index, parse_query(row["prompt"]), option_qids),
            }
        )
    return records


def _option_qids(prompt: str) -> list[str]:
    return re.findall(r"\[(Q\d+)\]", prompt)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--select", action="store_true")
    parser.add_argument("--score", action="store_true")
    parser.add_argument("--model", default="artifacts/naam-rerank-fused")
    parser.add_argument("--train", type=Path, default=Path("data/processed/train_sft.jsonl"))
    parser.add_argument("--holdout", type=Path, default=Path("data/processed/holdout_rerank.jsonl"))
    parser.add_argument("--seal", type=Path, default=Path("data/processed/holdout_seal.json"))
    parser.add_argument("--entities", type=Path, default=Path("data/processed/entities.jsonl"))
    parser.add_argument("--selection", type=Path, default=Path("results/fusion-lambda.json"))
    parser.add_argument("--json", type=Path, help="write the report here")
    parser.add_argument("--mlx-python", default=os.environ.get("MLX_PY", DEFAULT_MLX_PYTHON))
    parser.add_argument("--rows-in", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--scores-out", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    if args.worker:
        if args.rows_in is None or args.scores_out is None:
            parser.error("--worker needs --rows-in and --scores-out")
        return _worker(args)

    if args.select == args.score:
        parser.error("pass exactly one of --select or --score")

    if args.select:
        records = training_records(args.train, args.entities, args.model, args)
        selection = select_lambda(records)
        selection["model"] = args.model
        selection["trained_on"] = "train entities only, one shortlist per query"
        args.selection.parent.mkdir(parents=True, exist_ok=True)
        args.selection.write_text(json.dumps(selection, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(selection, indent=2))
        return 0

    if not args.selection.exists():
        raise SystemExit(
            f"{args.selection} is missing: select lambda on train rows first "
            "(the holdout is scored once, after the choice is fixed)"
        )
    selection = json.loads(args.selection.read_text(encoding="utf-8"))
    lam = float(selection["chosen_lambda"])

    digest = verify_seal(args.holdout, args.seal)
    sealed = [
        json.loads(line)
        for line in args.holdout.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    index = build_index(load_entities(args.entities))
    logits = _run_worker(sealed, args)

    fused_hits: list[bool] = []
    choice_rows = []
    for row, values in zip(sealed, logits):
        options = list(row["option_qids"])
        ret = retriever_scores(index, parse_query(row["prompt"]), options)
        probs = softmax(values[: len(options)])
        logp = [math.log(p) if p > 0 else -1e9 for p in probs]
        picked = fuse_index(logp, ret, lam)
        hit = options[picked] == row["gold_qid"]
        fused_hits.append(hit)
        choice_rows.append(
            {
                "gold_qid": row["gold_qid"],
                "chosen_qid": options[picked],
                "correct": hit,
                "ret_top1": options[max(range(len(ret)), key=lambda i: ret[i])] == row["gold_qid"],
            }
        )

    from .tune import holdout_list_rows  # noqa: PLC0415 - shared arm-2 scoring

    from .score_arm import parse_choice  # noqa: F401 - kept for parity of imports

    baseline_hits = [row["correct"] for row in holdout_list_rows(index, sealed)]
    stats = paired_delta(fused_hits, baseline_hits)
    model_only, ret_only = discordant_counts(fused_hits, baseline_hits)

    arm4_report = Path("results/arm4-score.json")
    versus_arm4 = None
    if arm4_report.exists():
        arm4_rows = json.loads(arm4_report.read_text(encoding="utf-8"))["rows"]
        arm4_hits = [row["correct"] for row in arm4_rows]
        stats4 = paired_delta(fused_hits, arm4_hits)
        only_fused, only_arm4 = discordant_counts(fused_hits, arm4_hits)
        versus_arm4 = {
            "arm4_top1": stats4["arm2_top1"],
            "delta_vs_arm4": stats4["delta"],
            "delta_ci95": stats4["delta_ci95"],
            "beats_arm4": stats4["beats_arm2"],
            "mcnemar_exact_p": round(mcnemar_exact_p(only_fused, only_arm4), 4),
        }

    report = {
        "arm": "arm5 retriever+reranker fusion",
        "preregistration": "PREREGISTRATION_ARM5.md",
        "lambda": lam,
        "lambda_selected_on": selection.get("trained_on"),
        "lambda_cv_chosen": selection.get("cv_chosen_lambda"),
        "model": args.model,
        "holdout_seal": digest,
        "rows_scored": len(sealed),
        "arm2_top1_accuracy": stats["arm2_top1"],
        "arm5_top1_accuracy": stats["arm4_top1"],
        "delta_vs_arm2": stats["delta"],
        "delta_ci95": stats["delta_ci95"],
        "beats_arm2": stats["beats_arm2"],
        "discordant": {
            "fused_only": model_only,
            "arm2_only": ret_only,
            "net": model_only - ret_only,
        },
        "mcnemar_exact_p": round(mcnemar_exact_p(model_only, ret_only), 4),
        "versus_arm4": versus_arm4,
        "rows": choice_rows,
    }
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, indent=2))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
