# PROGRESS

One screen, checked on a phone. Updated as work lands.

Last update: 12 Dec 2026, evening IST.

## Where it stands

| | |
|---|---|
| Judge average | round 1 **61.7** → round 2 **73.0** → round 3 **76.7** (82 / 73 / 75), self-run personas, not independent |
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

## Next

1. Visualize — blocked on Apex's Adaption login. Nothing else can substitute.
2. Social post (optional field, free reach).
3. Judge round 3 after the above, or Sunday evening.
4. Submit the form.

## Apex must do

1. Log in to HackCulture, open the submission form, and paste the field names and
   character limits here (no one else can see the form).
2. Decide on the Visualize session: it needs your Adaption login. Cost: no
   credits for read-only analysis, ASSUMED.
3. Optional, free reach: one LinkedIn or X post about the build.
4. Submit the form between 10 and 17 Dec. Nothing can be edited after submit.
