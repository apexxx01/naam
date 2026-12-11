"""Rerank one romanized name against a shortlist, on a Mac with mlx_lm.

    python examples/rerank_one.py \
        --model theundisputedgoat/naam-rerank \
        --query vaaranasi \
        --candidate "Sarnath [Q324394] (cities)" \
        --candidate "Varanasi [Q79980] (cities)" \
        --candidate "Varanasi district [Q1321140] (districts)" \
        --candidate "Ramnagar [Q1749044] (cities)" \
        --candidate "Banaras [Q108402937] (films)"

Prints one integer in 1..N: the option the checkpoint picks. Anything outside
1..N means the model abstained and the caller should fall back to the retriever.

The prompt is the one used in training (``naam.train_export.TEMPLATE``), and
thinking stays off: left on, this checkpoint writes a numbered plan and the
answer budget captures the plan's first bullet instead of the answer. See the
"scoring trap" section of the model card.
"""

from __future__ import annotations

import argparse
import re
import sys

TEMPLATE = (
    "Task: a user typed a Romanized Indian name. "
    "Choose the Wikidata entity it refers to.\n"
    "Query: {text}\n"
    "Candidates:\n"
    "{options}\n"
    "Reply with the option number only."
)


def render(query: str, candidates: list[str]) -> str:
    options = "\n".join(f"{i}. {c}" for i, c in enumerate(candidates, 1))
    return TEMPLATE.format(text=query, options=options)


def parse_choice(reply: str, options: int) -> int | None:
    for token in reply.replace("\n", " ").split():
        cleaned = token.strip(".,:;[](){}*`\"'")
        if cleaned.isdigit() and 1 <= int(cleaned) <= options:
            return int(cleaned)
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", default="theundisputedgoat/naam-rerank")
    ap.add_argument("--query", required=True, help="the name as typed, e.g. sachan")
    ap.add_argument(
        "--candidate",
        action="append",
        required=True,
        help="'Label [QID] (type)' — give 2 to 6",
    )
    ap.add_argument("--max-tokens", type=int, default=8)
    ap.add_argument("--show-prompt", action="store_true")
    args = ap.parse_args(argv)

    if not 2 <= len(args.candidate) <= 6:
        ap.error("give between 2 and 6 candidates")

    text = render(args.query, args.candidate)
    if args.show_prompt:
        print(text, file=sys.stderr)

    from mlx_lm import generate, load  # imported late: only a Mac needs this

    model, tokenizer = load(args.model)
    prompt = tokenizer.apply_chat_template(
        [{"role": "user", "content": text}],
        add_generation_prompt=True,
        tokenize=False,
        enable_thinking=False,
    )
    reply = generate(
        model, tokenizer, prompt=prompt, max_tokens=args.max_tokens, verbose=False
    )
    choice = parse_choice(reply, len(args.candidate))
    print(f"reply={reply!r}", file=sys.stderr)
    if choice is None:
        print("abstain")
        return 1
    print(choice)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
