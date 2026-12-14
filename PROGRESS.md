# PROGRESS

One screen, checked on a phone. Updated as work lands.

Last update: 14 Dec 2026, afternoon IST.

## Where it stands

| | |
|---|---|
| Judge average | round 1 **61.7** → 2 **73.0** → 3 **76.7** → 4 **79.0** → round 5 **80.7** (84 / 78 / 80), self-run personas, not independent |
| Demo | `apex001/naam-rerank-demo` v3 **COMPLETE**, four rows, native script included |
| Headline result | arm 5 **0.8065** vs baseline **0.7530**, CI **0.0030…0.1071**, p = 0.0444 — **gate cleared**; arm 4 alone is a wash |
| Honest caveats with it | +3 rows over arm 4; five arms, no Bonferroni; fused weight was a tie-break |
| Releases | HF model, HF dataset, Kaggle dataset, Kaggle model v2, Kaggle demo — all public |
| Tests | **102** (was 90) |
| Deadline | 17 Dec 2026 23:59 IST; plan: polish Sun 13, submit Mon 14 |

## Done

- `f6a0eac` — model card rewritten: runnable `mlx_lm` example (real output `2`),
  `transformers` example, `enable_thinking=False` warning, base model reconciled
  to `Qwen/Qwen3.5-2B`, language tags, repo and dataset links. Dataset card now
  explains `1,329 × 8 = 10,632` and lists the shipped split. Both pushed to HF
  (`b436929`, `fb34e30`).
- `6d98c94` — arm 5 pre-registered before scoring (`PREREGISTRATION_ARM5.md`).
- `CHALLENGE_BRIEF.md` — PASS/FAIL/UNKNOWN against every published rule and
  criterion. Judging weights are **not published** (UNKNOWN).
- Kaggle demo kernel pushed (v1) — `apex001/naam-rerank-demo`, GPU, uses the
  attached Kaggle model, shows retriever beside the model, includes one failure.

## Done, second batch

- `9f6e739` — Kaggle demo kernel, error analysis, arm-5 selection. Demo v2 runs
  green: `vaaranasi` → 2 on both arms, `swigy` → 3 on both, `sarnath` → no correct
  option and the model answers 4 anyway. That run also verified the `transformers`
  snippet from the model card on a T4.
- `ab5653d` — arm 5 scored once: 0.8065, CI 0.0030…0.1071, p = 0.0444, **gate
  cleared**; +3 rows over arm 4; not Bonferroni-corrected; λ could not be fitted
  (0.9985 on its own train rows) and that ceiling was recorded before scoring.
- Per-language results, REPRODUCE §8–9, `results/per-language.json`.

## Done, third batch

- `cad5812` — demo v3 adds a native-script row (`वाराणसी`, same five options).
  Ran COMPLETE on Kaggle and read back from the log: model picks Varanasi, the
  Latin-only retriever index picks `Banaras (films)`. The limit is now shown, not
  just stated.

## Done, fourth batch — the round-3 sweep

- `JUDGE_ROUND_3.md` — 76.7 / 100, gain +3.7, below the 3-point stop rule's
  interest. No round 4; the rest needs Apex.
- Defects fixed from it: arm 5 printed twice in the model card table; "four arms"
  in the submission approach; a five-arm claim followed by a four-arm list in the
  README; "the four arms" in the evaluation protocol; `CHALLENGE_BRIEF.md` still
  showing four FAILs that had since been fixed; no stated position on Visualize.
- Model card re-uploaded to the Hub (rev `84769e5`), md5 identical to local, card
  metadata unchanged.

## Done, fifth batch — platform evidence and a traceable index

- `scripts/platform_evidence.py` → `results/adaption-platform.json`. Four read-only
  GETs, no credits, no key printed: dataset `abfac43a…` 10,632/10,632 rows
  `succeeded`; run `3a3bb1f4…` `succeeded`, 3/3 iterations, 07:32–08:36 UTC on
  4 Dec, best win rate 0.6537 against 0.70, and the hyperparameters the platform
  chose. CLARIFIED: the API has no Visualize endpoint (checked against the
  published reference), so Visualize cannot be driven from a script; it is a UI
  product.
- `RESULTS.md` — every number with its file and its command.
- `scripts/verify_release.py` + `make verify` — seal, 9 result files, six links.
  Runs green: `RELEASE OK`.
- `VISUALIZE_PLAN.md` — the five questions to ask, what to paste back, where each
  answer lands. The session is now ten minutes, not an hour.

## Done, sixth batch — Visualize, used

- Apex ran the session: five questions on `naam-rerank-train-raw2`.
  `VISUALIZE_FINDINGS.md` quotes every answer word for word, screenshots in
  `docs/visualize/`.
- The product confirmed one template in every row, six options in every row,
  single-digit completions only, and the type mix as a chart (films 35.6 %,
  cities 32.0 %).
- It also showed the limits of its own view: it loads 5,000 of the 10,632 rows,
  and it has no language column to split on. Both are in the submission.
- `scripts/visualize_crosscheck.py` re-checks every answer on all 10,632 rows.
  All hold; 63,792 option lines = 10,632 × 6.

## Next

1. Social post (optional field, free reach).
2. Submit the form. Judge round 5 (80.7) says stop: the rest is the form.

## Apex must do

1. Log in to HackCulture, open the submission form, and paste the field names and
   character limits here (no one else can see the form).
2. Optional, free reach: one LinkedIn or X post about the build.
3. Submit the form before 17 Dec 23:59 IST. Nothing can be edited after submit.
