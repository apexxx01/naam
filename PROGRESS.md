# PROGRESS

One screen, checked on a phone. Updated as work lands.

Last update: 11 Dec 2026, evening IST.

## Where it stands

| | |
|---|---|
| Judge average, round 1 | **61.7 / 100** (64 / 64 / 57) — self-run personas, see `JUDGE_ROUND_1.md` |
| Headline result | arm 4 **0.7976** vs baseline **0.7530**, CI −0.006…0.098, p = 0.1006 — **a wash** |
| New arm | arm 5, retriever + reranker fusion, pre-registered; selection running now |
| Releases | HF model, HF dataset, Kaggle dataset, Kaggle model v2 — all public, links verified |
| Tests | **102** (was 90; +3 example, +9 fusion) |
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

## Running now

- Arm 5 λ selection on 1,329 train rows (model log-probs, MLX, ~1 h).

## Next

1. Score arm 5 on the sealed holdout **once**; report whatever it says.
2. Watch the Kaggle demo run; fix and re-push if it fails.
3. Abstention-first framing in README and card; one-screen "what we learned".
4. Error analysis of the 44 vs 29 discordant rows.
5. Visualize — needs Apex to log in (see Apex must do).

## Apex must do

1. Log in to HackCulture, open the submission form, and paste the field names and
   character limits here (no one else can see the form).
2. Decide on the Visualize session: it needs your Adaption login. Cost: no
   credits for read-only analysis, ASSUMED.
3. Optional, free reach: one LinkedIn or X post about the build.
4. Submit the form between 10 and 17 Dec. Nothing can be edited after submit.
