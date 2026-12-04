# naam

Romanized Indic entity resolution: given a name as people actually type it (`sachan`, `vaaranasi`, `zomato`), resolve it to a Wikidata entity — or abstain.

Adaptive Intelligence Challenge entry.

## Status

Dataset v1 is built and the **deterministic baseline** is measured on it. An
AutoScientist run is live on the 10,632 exported rows (raw passthrough ingest of
`Qwen/Qwen3.5-2B`). Its checkpoint is scored against the sealed **0.753** gate;
until that number exists this card claims nothing about arm 4.

| | |
|---|---|
| Entity table | 16,246 entities, 12,437 with an Indic-script label or alias |
| Clean transliteration pairs | 510,120 of 7,296,303 scanned (7.0%) |
| Queries (romanized → QID) | 1,665 over 834 entities |
| Deterministic baseline | retrieval@1 **0.733** (95% CI 0.712–0.755), recall@10 0.902, MRR 0.802 |
| Abstention | threshold **0.69** (chosen on train entities): coverage 0.866, answered precision **0.814** on the sealed holdout |
| Training export | 10,632 reranking rows, 336 sealed holdout rows |
| Training run | `3a3bb1f4…` live on dataset `abfac43a…` (10,632 rows, raw ingest), 3 iterations, target win rate 0.70 |
| Base model (arm 1) | top-1 **0.5982** on the sealed holdout, 0 unparsable; paired delta vs arm 2 **−0.1548** (CI −0.2173…−0.0923) |
| Transliterate-then-match (arm 3) | top-1 **0.3482** — an exact match decides only 118 of 336 rows (16 ambiguous, 202 no match) |
| Tuned model (arm 4) | **not measured yet** — `make score-arm4` on the same 336 sealed rows, paired CI |

The earlier 0.866 came from 82 queries on 1,480 entities. At 20× the queries the
same retriever scores 0.733 — that drop is the honest number, and it is why the
join was scaled before anything was trained.

Licence terms matter as much as the score: **93% of Aksharantar is excluded by
source before any join**. See `DATA_CARD.md`.

## Why the baseline exists first

The entry's credibility rests on beating the dumb solution, not the zero-shot model. Four arms are reported for every metric:

1. base model, zero-shot
2. **deterministic retriever** (this repo) — normalised alias index + phonetic skeleton + fuzzy match
3. transliterate-then-match
4. our tuned model

If arm 4 does not beat arm 2 with a CI that excludes zero, the honest result is "no gain" and the card says so.

Arm 1 is measured on the sealed holdout: **0.5982** top-1 with no unparsable
replies, against arm 2's 0.753 — a paired delta of −0.1548 (CI −0.2173…−0.0923)
over the same 336 rows. Arm 2's number was reproduced exactly by the scorer, so
the gate and the scoring path agree before arm 4 is judged against them.

## Run

```bash
make test     # unit tests + fixture smoke eval
make eval     # baseline metrics on the fixtures
```

On the built dataset:

```bash
make data-wikidata && make data-langs   # cached downloads + licence audits
make join                               # entity-disjoint queries
python3 -m naam.evaluate --entities data/processed/entities.jsonl \
    --queries data/processed/queries.jsonl --threshold 0.60 \
    --json results/real-baseline.json
```

## Train (AutoScientist — spends credits)

The training arm is scripted against Adaption's REST API, stdlib only. The task is
candidate reranking, not QID generation: a small model cannot memorise 16k QIDs, but
it can pick from a shortlist.

```bash
make adaption-plan     # offline: rows + exact run plan, no network
make adaption-models   # read-only: list base models (needs the key)
make adaption-upload   # upload the 10,632 rows, do not train
make adaption-launch DATASET_ID=<id>   # SPENDS CREDITS: start the run
```

The key is read from `ADAPTION_API_KEY`, or failing that from `.env.adaption`,
which is gitignored — so it is never exported, pasted, or committed. That file
holds one line: the raw key, or `ADAPTION_API_KEY=<key>`.

## Abstention

The published threshold is chosen on **train entities only** and reported on the
sealed holdout, so the holdout precision is not fitted to itself:

```bash
make tune    # verifies the holdout seal, then results/tuning.json
```

It also reports arm 2's accuracy *inside the candidate lists arm 4 is shown*.
That is the number the tuned model has to beat; the 0.733 overall retrieval@1
over 16k entities is not comparable to it.

Measured: threshold **0.69** chosen on 1,329 train-entity queries (coverage
0.859, precision 0.820); the same threshold on the 336-row sealed holdout gives
coverage 0.866 and precision 0.814, against 0.963 / 0.756 at the old 0.60.
Arm 2 on those sealed candidate lists is **0.753** top-1.

```bash
make train-export        # 10,632 prompt/completion rows + a sealed holdout
make adaption-plan       # offline: row count, model, exact run plan

# needs a key from Adaption -> Settings -> API keys; never commit it
export ADAPTION_API_KEY=...
python3 -m naam.adaption_run models
python3 -m naam.adaption_run upload --train data/processed/train_sft.jsonl
python3 -m naam.adaption_run launch --dataset-id <id> --wait
python3 -m naam.adaption_run download --run-id <id>
```

`plan` makes no network calls at all; `launch` is the only command that can spend.

## Measure the checkpoint

`make score-arm4` runs the downloaded adapter on the **same 336 sealed rows** arm 2
is scored on and reports the paired delta with a bootstrap CI. That is the whole
point: a win has to be a measured win on the rows the gate was set on, and a wash
is reported as a wash. An unparsable reply counts as a miss, and the seal is
verified before the holdout is read.

```bash
python3 -m naam.adaption_run download --run-id <id> --out artifacts/checkpoint.tgz
make score-base                             # arm 1: base model, no adapter
make score-arm4 ADAPTER=artifacts/checkpoint # arm 4: delta vs 0.753
```

The scorer shells out to a Python with `mlx_lm` installed (`--mlx-python`, or
`$MLX_PY`); the harness itself stays stdlib-only. Weights go in `artifacts/`,
which is gitignored.
The holdout (`data/processed/holdout_rerank.jsonl`) is sealed in
`holdout_seal.json` before any run and is never trained on.

Stdlib only for the harness — no dependency install required to reproduce a number.
