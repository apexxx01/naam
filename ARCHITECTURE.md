# Architecture

Five stages, one direction. Nothing downstream feeds back into the sealed holdout,
which is why the numbers can be trusted.

```
  Wikidata Query Service            AI4Bharat Aksharantar (4 languages)
  labels + aliases, 16,246 items    pairs with a per-pair source label
            |                                   |
            |                         licence audit: keep 7.0 %
            |                         (IndicCorp, Dakshina, CC BY-SA out)
            v                                   v
  +---------------------+            +-----------------------+
  | entities.jsonl      |            | clean_pairs.jsonl     |
  | qid, label, aliases |            | native, roman, source |
  +----------+----------+            +-----------+-----------+
             |                                   |
             +---------------+-------------------+
                             |  join on the NATIVE script side only
                             v  (Latin-only native forms skipped)
                 +--------------------------+
                 | 1,665 queries / 834 ent. |   ambiguous roman form -> dropped (72)
                 +------------+-------------+
                              |  entity-disjoint split, 80/20
              +---------------+----------------+
              |                                |
              v                                v
   +----------------------+        +--------------------------+
   | TRAIN: 667 entities  |        | SEALED: 167 entities     |
   | 1,329 queries        |        | 336 queries              |
   | 8 shortlists each    |        | 1 shortlist each         |
   | -> 10,632 rows       |        | SHA-256 sealed first     |
   +----------+-----------+        +------------+-------------+
              |                                 |
              | upload, raw ingest              | never trained on
              v                                 |
   +----------------------+                     |
   | Adaption             |                     |
   |  Adaptive Data       |                     |
   |  AutoScientist       |  LoRA r=32, 4 ep    |
   |  -> run 3a3bb1f4     |                     |
   +----------+-----------+                     |
              | PEFT adapter                     |
              v                                  |
   +----------------------+                      |
   | fuse into fp16 base  |  W' = W + (a/r) B@A  |
   | naam-rerank-fused    |                      |
   +----+-----------+-----+                      |
        |           |                            |
        |           +-- scored (arm 4, arm 5) --+
        v
   HF model / Kaggle model / demo notebook

  Arms, all scored on the same 336 sealed rows:
    1 base zero-shot         5 fused (retriever score + model log-probs)
    2 deterministic retriever (the gate)
    3 transliterate-then-match
    4 tuned checkpoint
```

## Where each number is produced

| Stage | Command | Output |
|---|---|---|
| Entity table | `make data-wikidata` | `data/processed/entities.jsonl` |
| Licence audit | `make data-langs` | clean pairs, blocked counts |
| Join | `make join` | `data/processed/queries.jsonl`, `join_stats.json` |
| Split + export | `make train-export` | `train_sft.jsonl`, `holdout_rerank.jsonl`, seal |
| Arm 2 + threshold | `make tune` | `results/tuning.json` |
| Arms 1, 3, 4 | `make score-base`, `make arm3`, `make score-fused` | one JSON each |
| Arm 5 | `python -m naam.fusion --select` then `--score` | `results/fusion-lambda.json`, `results/arm5-fusion.json` |

## Why the sealed file cannot move

- Its SHA-256 is written to `holdout_seal.json` before any training run.
- Every scorer calls `verify_seal` before it reads the file, so a changed holdout
  fails loudly instead of quietly changing the number.
- The arm-5 scorer refuses to score until the λ choice is on disk, so the order
  (select on train, score once) is enforced by the code, not by habit.
