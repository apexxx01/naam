# RESULTS

Every number in this entry, where it comes from, and the command that makes it.
If a figure appears in the submission, the model card or a pitch, it is in this
table.

All accuracy figures are top-1 on the **same 336 sealed rows**, unless the row
says otherwise. The seal (`5030a618…`) is verified by every scorer before it
reads the holdout.

## The five arms

| Arm | What it is | top-1 | File | Command |
|---|---|---|---|---|
| 1 | base model, zero-shot | 0.5982 | `results/arm1-base.json` | `make score-base` |
| 2 | deterministic retriever (the baseline) | **0.7530** | `results/tuning.json` | `make tune` |
| 3 | transliterate-then-match, exact | 0.3482 | `results/arm3-exact.json` | `make arm3` |
| 4 | tuned LoRA checkpoint | 0.7976 | `results/arm4-score.json` | `make score-arm4 ADAPTER=…` |
| 5 | checkpoint + retriever score, λ = 2 | **0.8065** | `results/arm5-fusion.json` | `python -m naam.fusion --select` then `--score` |

## Paired statistics, arm 5 against the baseline

| Quantity | Value | File |
|---|---|---|
| Delta vs arm 2 | +0.0536 | `results/arm5-fusion.json` |
| 95 % CI (paired bootstrap) | 0.0030 … 0.1071 | same |
| McNemar exact p | 0.0444 | same |
| Discordant rows | 45 fusion-only wins, 27 retriever-only wins | same |
| Gate verdict | `beats_arm2: true` (gate written in `PREREGISTRATION_ARM5.md`) | same |
| λ chosen on train entities | 2.0, in-sample accuracy 0.9985 | `results/fusion-lambda.json` |

## The other results

| Quantity | Value | File |
|---|---|---|
| Arm 4 vs arm 2 | +0.0446, CI −0.0060…0.0982, p = 0.1006 → a wash | `results/arm4-score.json` |
| Arm 5 vs arm 4 | +0.0089, CI 0.0000…0.0208, p = 0.25 → 3 rows | `results/arm5-fusion.json` |
| Power at n = 336 | ≈ 0.42; ≈ 848 rows for 80 % | `results/arm4-score.json` |
| Abstention, threshold 0.69 (train entities only) | coverage 0.866, answered precision 0.814 | `results/tuning.json` |
| Retriever over all 16,246 entities | retrieval@1 0.733, recall@10 0.902, MRR 0.802 | `results/real-baseline.json` |
| Error analysis, 72 discordant rows | 44 model-only, 29 retriever-only, 39 both wrong, 224 both right | `results/error-analysis.json` |

## Per language (arm 5)

| Language | rows | retriever | checkpoint | fused | fused 95 % CI |
|---|---|---|---|---|---|
| Hindi | 163 | 0.712 | 0.742 | 0.761 | 0.690…0.820 |
| Bengali | 68 | 0.676 | 0.779 | 0.779 | 0.667…0.862 |
| Marathi | 66 | 0.833 | 0.879 | 0.879 | 0.779…0.937 |
| Tamil | 39 | 0.923 | 0.923 | 0.923 | 0.797…0.973 |

File: `results/per-language.json`.

## Data counts

| Quantity | Value | File |
|---|---|---|
| Entities | 16,246 | `data/processed/entities.jsonl` |
| Clean transliteration pairs | 510,120 of 7,296,303 (7.0 %) | `data/processed/aksharantar_audit/` |
| Queries | 1,665 over 834 entities | `data/processed/join_stats.json` |
| Train rows | 10,632 = 1,329 queries × 8 shortlists | `data/processed/train_sft.jsonl` |
| Sealed holdout rows | 336 = 336 queries × 1 shortlist | `data/processed/holdout_rerank.jsonl` |

## Platform records, taken from Adaption

| Field | Value |
|---|---|
| Dataset | `abfac43a…`, 10,632 rows, passthrough ingest, status `succeeded` |
| AutoScientist run | `3a3bb1f4…`, `succeeded`, 3 of 3 iterations |
| Best win rate / target | 0.6537 against 0.70 |
| Hyperparameters the platform chose | LoRA r = 32, α = 64, dropout 0.05, lr 1e-4, cosine, warmup 0.1, 4 epochs, batch size `max` |
| Run window | created 2026-12-04T07:32Z, completed 2026-12-04T08:36Z |

File: `results/adaption-platform.json`, fetched read-only:

```bash
python3 scripts/platform_evidence.py
```

The same fetch returns an empty `dataset_evaluation` block: Adaptive Data's own
quality evaluation was never run on this dataset, and the entry does not claim
one. What it did do is the 10,632-row passthrough ingest that the training run
consumed.

## Visualize, five questions

Asked in Adaption's Visualize on the same dataset, 14 Dec 2026. Answers quoted in
`VISUALIZE_FINDINGS.md`; screenshots in `docs/visualize/`. The view loads 5,000 of
the 10,632 rows, so every answer is given twice: once as the product returned it,
once on the whole file.

| Question | Visualize (5,000 rows) | Whole file (10,632 rows) | Command |
|---|---|---|---|
| Language split | cannot verify: no language column | language tag lives in `queries.jsonl`, not in the uploaded rows | `python3 scripts/visualize_crosscheck.py` |
| Instruction style | one template, 10 lines, 318–528 characters | one template, 10 lines, 318–528 characters | same |
| Options per row | six in all 5,000 | six in all 10,632; 63,792 option lines | same |
| Entity types | films 35.57 %, cities 31.96 %, universities 1.72 % rarest | films 35.8 %, cities 31.6 %, companies 9.1 %, cricketers 9.0 %, politicians 8.1 %, districts 4.6 %, universities 1.7 % | same |
| Completion not a single digit | no rows match | completions 1–6 only, 1,725–1,865 rows each | same |

File: `results/visualize-crosscheck.json`.

```bash
python3 scripts/visualize_crosscheck.py
```
