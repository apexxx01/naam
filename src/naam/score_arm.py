"""Score arm 4 (the AutoScientist checkpoint) on the sealed reranking holdout.

What this measures, and why it is paired:

* Arm 4 is shown the **same six candidate lists** arm 2 is scored on, so the
  comparison is row-for-row on identical rows rather than two accuracies taken
  on different slices. The published target, 0.753, is arm 2's top-1 over these
  rows; ``--json`` records the delta with a paired bootstrap CI.
* The seal is verified before the holdout is read, exactly as ``tune`` does.
  A holdout that changed after it was sealed fails loudly instead of quietly
  moving the number the checkpoint is judged against.
* An unparsable reply counts as a miss and is reported separately, so a model
  that rambles scores worse, not better, and the number cannot be inflated by
  skipped rows.

The repo itself stays dependency-free: only ``--worker`` imports ``mlx_lm``, and
it runs under a Python that has it installed (``--mlx-python``, or ``$MLX_PY``).
The parent process is plain stdlib and does the seal check, the parsing and the
statistics.

``--format chat`` wraps each prompt in the tokenizer's chat template, matching
the ``data_format: chat`` default the rows were trained with; ``--format raw``
feeds the bare prompt, for checking which encoding the run actually learned.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Sequence

from .index import build_index, load_entities
from .paired import (
    discordant_counts,
    mcnemar_exact_p,
    power_at,
    rows_for_power,
)
from .tune import holdout_list_rows, verify_seal

DEFAULT_MLX_PYTHON = "/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"
REPLIES = 8


def parse_choice(text: str, options: int) -> int | None:
    """First standalone integer in 1..options, or None if the reply is unusable."""
    for token in text.replace("\n", " ").split():
        cleaned = token.strip(".,:;[](){}*`\"'")
        if cleaned.isdigit():
            value = int(cleaned)
            if 1 <= value <= options:
                return value
    return None


def paired_delta(
    model_hits: Sequence[bool],
    baseline_hits: Sequence[bool],
    draws: int = 2000,
    seed: int = 0,
) -> dict:
    """Paired accuracy delta with a percentile bootstrap CI on the same rows."""
    if len(model_hits) != len(baseline_hits):
        raise ValueError("paired delta needs two equal-length hit vectors")
    n = len(model_hits)
    if n == 0:
        raise ValueError("paired delta needs at least one row")
    model_acc = sum(model_hits) / n
    baseline_acc = sum(baseline_hits) / n
    rng = random.Random(seed)
    deltas = []
    for _ in range(draws):
        picks = [rng.randrange(n) for _ in range(n)]
        deltas.append(
            sum(1.0 if model_hits[i] else 0.0 for i in picks) / n
            - sum(1.0 if baseline_hits[i] else 0.0 for i in picks) / n
        )
    deltas.sort()
    low = deltas[int(0.025 * (len(deltas) - 1))]
    high = deltas[int(0.975 * (len(deltas) - 1))]
    return {
        "n": n,
        "arm4_top1": round(model_acc, 4),
        "arm2_top1": round(baseline_acc, 4),
        "delta": round(model_acc - baseline_acc, 4),
        "delta_ci95": [round(low, 4), round(high, 4)],
        "beats_arm2": low > 0.0,
        "draws": draws,
    }


def _worker(args) -> int:
    from mlx_lm import generate, load  # noqa: PLC0415 - only the worker needs this

    model, tokenizer = load(args.model, adapter_path=args.adapter)
    rows = [
        json.loads(line)
        for line in Path(args.rows_in).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    with Path(args.preds_out).open("w", encoding="utf-8") as handle:
        for index, row in enumerate(rows, 1):
            prompt = row["prompt"]
            if args.format == "chat":
                # ``default`` passes no thinking flag, which is what training
                # used. ``off`` closes the reasoning block, needed for the base
                # arm: left on, it writes a plan instead of a number and every
                # reply is unparsable.
                kwargs = {}
                if args.thinking == "off":
                    kwargs["enable_thinking"] = False
                prompt = tokenizer.apply_chat_template(
                    [{"role": "user", "content": prompt}],
                    add_generation_prompt=True,
                    tokenize=False,
                    **kwargs,
                )
            reply = generate(
                model,
                tokenizer,
                prompt=prompt,
                max_tokens=args.max_tokens,
                verbose=False,
            )
            handle.write(json.dumps({"replies": reply}) + "\n")
            handle.flush()
            print(f"{index}/{len(rows)}", file=sys.stderr, flush=True)
    return 0


def score(
    holdout: Path,
    seal: Path,
    entities: Path,
    model: str,
    adapter: Path | None,
    mlx_python: str,
    data_format: str = "chat",
    thinking: str = "default",
    max_tokens: int = REPLIES,
    limit: int | None = None,
) -> dict:
    digest = verify_seal(holdout, seal)

    with holdout.open(encoding="utf-8") as handle:
        sealed = [json.loads(line) for line in handle if line.strip()]
    if limit is not None:
        sealed = sealed[:limit]
    if not sealed:
        raise SystemExit(f"{holdout} has no rows to score")

    with tempfile.TemporaryDirectory(prefix="naam-arm4-") as tmp:
        rows_in = Path(tmp) / "rows.jsonl"
        preds_out = Path(tmp) / "preds.jsonl"
        with rows_in.open("w", encoding="utf-8") as handle:
            for row in sealed:
                handle.write(json.dumps({"prompt": row["prompt"]}) + "\n")

        src_root = Path(__file__).resolve().parents[2]
        env = dict(os.environ)
        env["PYTHONPATH"] = (
            f"{src_root}{os.pathsep}{env['PYTHONPATH']}"
            if env.get("PYTHONPATH")
            else str(src_root)
        )
        command = [
            mlx_python, "-m", "naam.score_arm", "--worker",
            "--model", model,
            "--rows-in", str(rows_in),
            "--preds-out", str(preds_out),
            "--format", data_format,
            "--thinking", thinking,
            "--max-tokens", str(max_tokens),
        ]
        if adapter is not None:
            command += ["--adapter", str(adapter)]
        subprocess.run(command, check=True, env=env)

        preds = [
            json.loads(line)
            for line in preds_out.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    if len(preds) != len(sealed):
        raise SystemExit(
            f"worker wrote {len(preds)} predictions for {len(sealed)} rows"
        )

    model_hits: list[bool] = []
    unparsable = 0
    per_row = []
    for row, pred in zip(sealed, preds):
        options = list(row["option_qids"])
        choice = parse_choice(pred.get("replies", ""), len(options))
        if choice is None:
            unparsable += 1
            hit = False
        else:
            hit = options[choice - 1] == row["gold_qid"]
        model_hits.append(hit)
        per_row.append(
            {
                "gold_qid": row["gold_qid"],
                "choice": choice,
                "chosen_qid": None if choice is None else options[choice - 1],
                "correct": hit,
            }
        )

    index = build_index(load_entities(entities))
    baseline_hits = [row["correct"] for row in holdout_list_rows(index, sealed)]
    stats = paired_delta(model_hits, baseline_hits)
    # Same rows, so the gate test is paired: McNemar on the discordant rows,
    # and the n that effect would need for 80 % power, not just the delta.
    model_only, arm2_only = discordant_counts(model_hits, baseline_hits)
    return {
        "checkpoint": (
            str(adapter)
            if adapter
            else (
                f"(fused weights: {model})"
                if "fused" in Path(model).name
                else "(no adapter: base model)"
            )
        ),
        "base_model": model,
        "data_format": data_format,
        "thinking": thinking,
        "holdout_seal": digest,
        "rows_scored": len(sealed),
        "unparsable_replies": unparsable,
        "arm2_top1_accuracy": stats["arm2_top1"],
        "arm4_top1_accuracy": stats["arm4_top1"],
        "delta_vs_arm2": stats["delta"],
        "delta_ci95": stats["delta_ci95"],
        "beats_arm2": stats["beats_arm2"],
        "bootstrap_draws": stats["draws"],
        "discordant": {
            "model_only": model_only,
            "arm2_only": arm2_only,
            "net": model_only - arm2_only,
        },
        "mcnemar_exact_p": round(mcnemar_exact_p(model_only, arm2_only), 4),
        "power_at_this_n": round(power_at(model_only, arm2_only, len(sealed)), 4),
        "rows_for_80pct_power": rows_for_power(
            model_only, arm2_only, len(sealed)
        ),
        "rows": per_row,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--model", default="Qwen/Qwen3.5-2B")
    parser.add_argument("--adapter", type=Path)
    parser.add_argument("--rows-in", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--preds-out", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--format", choices=("chat", "raw"), default="chat")
    parser.add_argument(
        "--thinking",
        choices=("default", "off"),
        default="default",
        help="'off' closes the reasoning block (the base arm needs this)",
    )
    parser.add_argument("--max-tokens", type=int, default=REPLIES)
    parser.add_argument(
        "--holdout", type=Path, default=Path("data/processed/holdout_rerank.jsonl")
    )
    parser.add_argument(
        "--seal", type=Path, default=Path("data/processed/holdout_seal.json")
    )
    parser.add_argument(
        "--entities", type=Path, default=Path("data/processed/entities.jsonl")
    )
    parser.add_argument("--mlx-python", default=os.environ.get("MLX_PY", DEFAULT_MLX_PYTHON))
    parser.add_argument("--limit", type=int, help="score only the first N rows")
    parser.add_argument("--json", type=Path, help="write the full report here")
    args = parser.parse_args(argv)

    if args.worker:
        if args.rows_in is None or args.preds_out is None:
            parser.error("--worker needs --rows-in and --preds-out")
        return _worker(args)

    report = score(
        holdout=args.holdout,
        seal=args.seal,
        entities=args.entities,
        model=args.model,
        adapter=args.adapter,
        mlx_python=args.mlx_python,
        data_format=args.format,
        thinking=args.thinking,
        max_tokens=args.max_tokens,
        limit=args.limit,
    )
    summary = {key: value for key, value in report.items() if key != "rows"}
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
