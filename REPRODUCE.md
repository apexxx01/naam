# Reproducing the numbers

Everything here runs from a fresh clone. The harness is stdlib-only: no
`pip install` is needed to reproduce a reported number. Only the inference step
needs a Python with `mlx_lm` (this machine: `/Library/Frameworks/Python.framework/`
`Versions/3.14/bin/python3`, `mlx_lm` 0.31.3).

Each number in `README.md` and `MODEL_CARD.md` is produced by one command below,
and the expected output is stated next to it. Times are for an M-series laptop.

## 0. Clone and test (no data, no credits)

```bash
git clone https://github.com/apexxx01/naam.git && cd naam
make test        # 102 tests OK, includes a fixture smoke eval
make eval        # fixtures only: retrieval@1 0.9583
```

`make test` and `make eval` run on the committed fixtures, so the harness is
green before any download.

## 1. Rebuild the dataset (~30 min, ~200 MB of downloads)

```bash
make data-wikidata   # Wikidata entity table, cached per query block
make data-langs      # Aksharantar download + licence audit + clean export
make pairs-all       # union the four clean language slices
make join            # join on native script -> data/processed/queries.jsonl
```

Expected `data/processed/join_stats.json`:

```json
{"pairs_seen": 510120, "matched": 2586, "queries_written": 1665,
 "distinct_entities_in_queries": 834, "ambiguous_roman_forms": 72}
```

The licence audit is the part that matters most: 6,786,183 of 7,296,303 pairs
are blocked by source (IndicCorp, Dakshina, Wikidata's CC BY-SA share-alike), so
the clean pool is 7.0 %. Tamil keeps 1.3 % of its rows. See `DATA_CARD.md`.

## 2. Rebuild the split and the holdout seal (~2 min)

```bash
make train-export
```

Expected `data/processed/train_export_stats.json`:

```json
{"train_rows": 10632, "holdout_rows": 336, "train_entities": 667,
 "holdout_entities": 167, "holdout_seal":
 "5030a618bc214540f909e64becd6933eb98b523f1b75b78af614fb8c0f9c3092"}
```

The seal hash is deterministic: same queries, same export, same 336 bytes. If it
differs, the holdout changed and every score below is invalid — that is why each
scorer verifies it before reading the rows.

## 3. Arm 2 (the gate) and the abstention threshold (~5 min)

```bash
make tune    # chooses the threshold on train entities only
```

Expected `results/tuning.json`:

```json
{"selection": {"chosen_threshold": 0.69, "coverage": 0.8585,
               "answered_precision": 0.8195},
 "holdout": {"arm2_top1_accuracy": 0.753, "n": 336,
             "coverage": 0.8661, "answered_precision": 0.8144}}
```

**0.753 is the number arm 4 is judged against** — the retriever's top-1 on the
six-option lists, not its 0.733 overall retrieval@1 over 16k entities.

## 4. Arm 1 (base model, zero-shot) (~6 min)

```bash
make score-base   # Qwen/Qwen3.5-2B, 4-bit MLX conversion, no adapter
```

Expected `results/arm1-base.json`: `arm4_top1_accuracy` 0.5982, delta −0.1548,
CI −0.2173…−0.0923, 0 unparsable.

## 5. Arm 3 (transliterate-then-match) (< 1 min)

```bash
make arm3
```

Expected `results/arm3-exact.json`: 0.3482, with 118 exact, 16 ambiguous and 202
no-match rows out of 336.

## 6. Arm 4 (the tuned checkpoint) (~4 min)

The exporter and the fuser are separate steps so a failure is attributable:

```bash
# 6a. fp16 base shards (needs huggingface_hub; ~6.2 GB into artifacts/)
python3 -m naam.adaption_run download --run-id <id> --out artifacts/checkpoint.tgz
python3 - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download("Qwen/Qwen3.5-2B", local_dir="artifacts/base-qwen3.5-2b",
                  allow_patterns=["*.safetensors", "*.safetensors.index.json",
                                  "*.json", "*.jinja", "*.txt"])
PY

# 6b. fuse the PEFT LoRA into the fp16 weights (W' = W + (α/r)·B@A)
make fuse-lora BASE=artifacts/base-qwen3.5-2b \
    ADAPTER=artifacts/naam-rerank OUT=artifacts/naam-rerank-fused

# 6c. score on the sealed holdout — thinking MUST be off
make score-fused
```

Expected `results/arm4-score.json`:

```json
{"arm2_top1_accuracy": 0.753, "arm4_top1_accuracy": 0.7976,
 "delta_vs_arm2": 0.0446, "delta_ci95": [-0.006, 0.0982], "beats_arm2": false,
 "discordant": {"model_only": 44, "arm2_only": 29, "net": 15},
 "mcnemar_exact_p": 0.1006, "power_at_this_n": 0.4222,
 "rows_for_80pct_power": 848, "unparsable_replies": 0}
```

If the download only writes `model.safetensors.index.json`, the fuse step stops
with a clear error (`resolve_module` finds no tensors) instead of silently
scoring the base model under the tuned label. Re-run the download.

**Thinking must be `off`.** With thinking left on, the checkpoint writes a
numbered trace and an 8-token budget captures `1. **Analyze the Request:**`, so
every row parses as option 1 and the score collapses to 0.1935, which is exactly
the rate at which option 1 is gold. `make score-arm4` pins `--thinking off`.

## 7. Re-derive the paired test from the saved rows

`results/arm4-score.json` stores one row per holdout item, so the gate statistics
can be recomputed without re-running inference:

```bash
PYTHONPATH=src python3 - <<'PY'
import json
from pathlib import Path
from naam.index import build_index, load_entities
from naam.paired import (
    discordant_counts, mcnemar_exact_p, power_at, rows_for_power,
)
from naam.tune import holdout_list_rows

sealed = [json.loads(line) for line in
          open("data/processed/holdout_rerank.jsonl") if line.strip()]
index = build_index(load_entities(Path("data/processed/entities.jsonl")))
arm2 = [row["correct"] for row in holdout_list_rows(index, sealed)]
arm4 = [row["correct"] for row in json.load(open("results/arm4-score.json"))["rows"]]
counts = discordant_counts(arm4, arm2)
print(counts, mcnemar_exact_p(*counts), power_at(*counts, len(sealed)),
      rows_for_power(*counts, len(sealed)))
PY
```

Expected: `(44, 29) 0.1006 0.4222 848`.

The three functions have unit tests (`naam/tests/test_paired.py`) that pin the
published numbers: 44/29 discordant, p = 0.1006, power ≈ 0.42 at n = 336 and
≈848 rows for 80 % power.

## 8. Arm 5 (retriever + reranker fusion) (~10 min)

Two steps, in this order, because the second refuses to run without the first
(`PREREGISTRATION_ARM5.md`).

```bash
# 8a. fit lambda on train entities only: 3 min of forward passes
PYTHONPATH=src python3 -m naam.fusion --select

# 8b. score the sealed holdout once
PYTHONPATH=src python3 -m naam.fusion --score --json results/arm5-fusion.json
```

Expected `results/fusion-lambda.json`: `chosen_lambda` 2.0, in-sample accuracy
0.9985 at λ = 0, 0.9992 at λ = 2 (a ceiling, not a fit).

Expected `results/arm5-fusion.json`:

```json
{"arm5_top1_accuracy": 0.8065, "arm2_top1_accuracy": 0.753,
 "delta_vs_arm2": 0.0536, "delta_ci95": [0.003, 0.1071], "beats_arm2": true,
 "discordant": {"fused_only": 45, "arm2_only": 27, "net": 18},
 "mcnemar_exact_p": 0.0444,
 "versus_arm4": {"delta_vs_arm4": 0.0089, "beats_arm4": false}}
```

## 9. The single example and the demo

```bash
python examples/rerank_one.py --model theundisputedgoat/naam-rerank \
    --query vaaranasi \
    --candidate "Sarnath [Q324394] (cities)" --candidate "Varanasi [Q79980] (cities)" \
    --candidate "Varanasi district [Q1321140] (districts)" \
    --candidate "Ramnagar [Q1749044] (cities)" --candidate "Banaras [Q108402937] (films)"
# -> 2    (about 5 s on an M-series laptop)
```

`tests/test_rerank_example.py` asserts that the script's prompt is byte-identical
to `train_export.TEMPLATE`, so the published example asks the trained question.

The demo is a Kaggle script kernel pushed from this repo:

```bash
kaggle kernels push -p demo/kaggle     # apex001/naam-rerank-demo, GPU, ~1 min
```

It prints the model's pick and the retriever's pick on the same shortlists, with
one row where no option is correct. Verified output (12 Dec 2026): `vaaranasi` →
option 2 on both, `swigy` → option 3 on both, `sarnath` → no correct answer, model
answers 4 anyway.

## Why the holdout is 336 rows and not 1,000

The target was ~1,000 sealed rows. It cannot be reached honestly:

- The query set is 1,665 queries over 834 entities, and the split is
  entity-disjoint at 20 %, so all queries on the 167 held-out entities are
  already used: **336 is every holdout query that exists**.
- Growing it means moving training entities into the holdout. The checkpoint was
  trained on those entities, so the new rows would measure memorisation, not
  generalisation.
- Growing it from **new** pairs means re-downloading, re-joining and re-auditing
  licences, then retraining (credits) — a dataset v2, not a bigger v1.

The measured power is the honest consequence: at this effect size, 336 rows give
≈42 % power, and 848 rows would be needed. The entry reports the wash rather
than re-slicing the holdout until it turns positive.

## Licence notes for a re-run

- Wikidata: CC0 for the entity table; labels use CC BY-SA terms where they came
  from Wikipedia, which is why the join keeps only Wikidata IDs.
- Aksharantar: source-level exclusion is applied before the join. `Existing` is a
  source label with no upstream attribution and is treated as pending legal
  review, not clean by default.
- Weights: `Qwen/Qwen3.5-2B` is Apache-2.0; the fused weights inherit it.
