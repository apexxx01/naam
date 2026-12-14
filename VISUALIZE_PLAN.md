# Visualize: the ten-minute session, prepared

**DONE — 14 Dec 2026.** Apex ran the session. The answers are in
`VISUALIZE_FINDINGS.md`, the screenshots in `docs/visualize/`, and the cross-check
in `scripts/visualize_crosscheck.py`. This file is kept as the record of what was
planned, so the difference between plan and result can be read.

Visualize is the one criterion this entry cannot meet from a script. Adaption's
published API reference (https://docs.adaptionlabs.ai/api) has no Visualize
endpoint, and the product is a UI: plain-language questions about a dataset,
answered as interactive charts linked to the rows behind them. It needs a logged-in
session, so it is on the user's list, not in the repo.

This file exists so the session costs ten minutes and not an hour.

## What to open

1. Log in to Adaption.
2. Open **Visualize**.
3. Point it at the dataset already there: `naam-rerank-train-raw2`,
   id `abfac43a-f0d5-4fa9-bb3b-29e80fde1895` (10,632 rows, `succeeded`).
   If it asks for an upload instead, use `data/processed/train_sft.jsonl`.

## The five questions to ask, in this order

Each one answers something the entry claims in prose and has never shown as a
chart. Copy the answer and the chart title into the reply.

1. "How are the rows split across the four languages?" — the entry claims a
   multi-language dataset; this is the coverage picture.
2. "Do the prompts have a consistent instruction style?" — the entry claims every
   row is the same six-option task.
3. "What is the distribution of the number of candidate options per row?" — the
   entry claims six options in every row, and this catches the exceptions.
4. "Which entity types appear most often in the candidate lists?" — the entry
   claims seven types; this shows the mix.
5. "Show rows where the completion is not a single digit." — the cleanest check
   that the training answers are well formed. An empty result is a good answer,
   and "no rows found" is worth quoting.

## What to paste back

For each question: the chart title, the headline number, and one sentence of what
it shows. Raw JSON is fine. Nothing needs a screenshot.

## Where it lands

- `PROGRESS.md` — status flips to done.
- `PREFLIGHT.md` — the Visualize row flips from FAIL to PASS, with the chart names
  as evidence.
- `SUBMISSION.md` — a **Visualize** bullet under platform use, written from what the
  charts actually show, including anything the data gets wrong.
- `MODEL_CARD.md` — only if a chart contradicts something on the card.

## Cost

Read-only analysis of a dataset already on the account. Credits: not expected
(ASSUMED, never measured). If the UI shows a credit cost, stop and say so.
