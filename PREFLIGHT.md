# Pre-flight checklist

Checked 12 Dec 2026, before the form is filled. Every PASS has the check that
produced it; nothing here is assumed.

## Releases

| Item | Status | Evidence |
|---|---|---|
| HF model public | PASS | `https://huggingface.co/theundisputedgoat/naam-rerank` returns 200; weights `model.safetensors` 4,548,221,942 bytes, LFS oid matches the local sha256 |
| HF model loads and answers | PASS | `examples/rerank_one.py` printed `2`; the Kaggle kernel loaded the same weights through `transformers` and printed `2` |
| HF dataset public | PASS | 200; 7 files: entities, queries, train_sft, holdout + seal, join_stats, card |
| Kaggle dataset public | PASS | 200, licence "Other" |
| Kaggle model public | PASS | 200, variation `default`, version 2, Apache-2.0 |
| Kaggle model weights are the real ones | PASS | the demo kernel mounts `/kaggle/input/models/apex001/naam-rerank/other/default/2`, loads it and generates text |
| Demo runs green | PASS | kernel v3 `COMPLETE`; table printed for four rows, the native-script row included |
| GitHub repo public | PASS | 200 |
| Platform records captured from Adaption | PASS | `results/adaption-platform.json`: dataset `abfac43a…` 10,632/10,632 rows `succeeded`, run `3a3bb1f4…` `succeeded` 3/3, best win rate 0.6537 |
| One-command release check | PASS | `make verify` → seal PASS, 9 result files, six links 200, `RELEASE OK` |

## Cards

| Item | Status | Evidence |
|---|---|---|
| Model card metadata | PASS | Hub `cardData`: `license apache-2.0`, `base_model Qwen/Qwen3.5-2B`, `language [hi, ta, bn, mr]`, dataset link |
| Model card code runs | PASS | both snippets run; outputs recorded in the card |
| Dataset card metadata | PASS | Hub `cardData`: `license other`, mixed-licence name, 4 languages |
| Row arithmetic stated | PASS | `1,329 × 8 = 10,632`, `336 × 1 = 336` |
| Licence audit stated | PASS | 6,786,183 of 7,296,303 excluded, 93 % |

## Numbers

| Item | Status | Evidence |
|---|---|---|
| Every figure traces to a file | PASS | `results/arm1-base.json`, `arm3-exact.json`, `arm4-score.json`, `arm5-fusion.json`, `tuning.json`, `per-language.json`, `error-analysis.json` |
| Holdout seal unchanged | PASS | `5030a618…` in every report; verified before each read |
| Arm 5 scored once, after pre-registration | PASS | `PREREGISTRATION_ARM5.md` committed before `results/arm5-fusion.json` existed |
| Caveats published with the win | PASS | three of them, in the card, the README and the submission draft |
| Power statement | PASS | 0.42 at n = 336; 848 rows for 80 % |

## Reproducibility

| Item | Status | Evidence |
|---|---|---|
| Tests | PASS | `make test` → **102 tests, OK** |
| Clean clone | PASS | tested on a fresh clone earlier; no dependency beyond stdlib for the harness |
| Every command documented | PASS | `REPRODUCE.md` §0–§9, each with expected output |
| Licence consistent | PASS | model Apache-2.0, data "Other" with the audit, code MIT |

## Submission

| Item | Status | Evidence |
|---|---|---|
| Description text ready | PASS | `SUBMISSION.md` |
| Numbers index for the judges | PASS | `RESULTS.md` — every figure with its file and command |
| Kaggle link for the form | PASS | model page, verified 200 |
| HF link for the form | PASS | model page, verified 200 |
| GitHub link | PASS | repo, verified 200 |
| Additional URL (demo) | PASS | Kaggle notebook, verified 200 |
| Pitch scripts | PASS | `PITCH.md`, 60 s and 3 min |
| Visualize use | PASS | five questions answered on the training dataset; answers in `VISUALIZE_FINDINGS.md`, screenshots in `docs/visualize/` |
| Visualize answers re-checked on the whole file | PASS | `python3 scripts/visualize_crosscheck.py` → 10,632 rows, 318–528 characters, 10 lines, six options, one template, 63,792 option lines = 10,632 × 6 |
| Visualize limits stated | PASS | view loads 5,000 of 10,632 rows; no language column; both stated in `SUBMISSION.md` |
| Social post link | FAIL | none published; the form marks the LinkedIn field **required**, so the form cannot save without it |

## Apex must do

1. Post once on LinkedIn (the field is required) and on X if you want, then
   paste the links into `FORM_FILL.md` and the form.
2. Fill the form from `FORM_FILL.md` — ten fields, values ready — and press Save.
   After submit, nothing can be changed. Character limits are not shown on the
   form; use the short fallback text if the long one is rejected.
