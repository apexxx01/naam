# naam

Romanized Indic entity resolution: given a name as people actually type it (`sachan`, `vaaranasi`, `zomato`), resolve it to a Wikidata entity — or abstain.

Adaptive Intelligence Challenge entry. The release docs are
[MODEL_CARD.md](MODEL_CARD.md) (the HF model card, with a runnable example),
[DATA_CARD.md](DATA_CARD.md) (what the dataset holds and what it leaves out) and
[REPRODUCE.md](REPRODUCE.md) (every command, expected output and runtime).

Rerank one name against a shortlist you give it:

```bash
python examples/rerank_one.py --model theundisputedgoat/naam-rerank \
    --query vaaranasi \
    --candidate "Sarnath [Q324394] (cities)" --candidate "Varanasi [Q79980] (cities)" \
    --candidate "Varanasi district [Q1321140] (districts)" \
    --candidate "Ramnagar [Q1749044] (cities)" --candidate "Banaras [Q108402937] (films)"
# -> 2
```

## In one screen

| | |
|---|---|
| **The decision** | show this entity, or ask the user |
| **Answer-or-ask rate** | answers 86.6 % of queries at **81.4 %** answered precision (threshold 0.69, chosen on train entities only) |
| **Reranker vs plain retriever** | checkpoint alone 0.7976 (CI crosses zero, p = 0.1006 — a wash); **checkpoint + retriever score 0.8065 (CI 0.0030…0.1071, p = 0.0444 — gate cleared)** |
| **How big the gain is** | +5.4 points over the retriever, of which **3 rows of 336** come from fusing; not adjusted for the five arms reported |
| **What we learned** | a careful deterministic retriever is hard to beat; a 2B reranker ties it, and only a tiny retriever prior on top of the reranker pushes the paired CI off zero |
| **Try it** | [Kaggle demo](https://www.kaggle.com/code/apex001/naam-rerank-demo) — Run All, GPU, prints the retriever beside the model, failure included |
| **Releases** | [HF model](https://huggingface.co/theundisputedgoat/naam-rerank) · [HF dataset](https://huggingface.co/datasets/theundisputedgoat/naam-indic-entity-resolution) · [Kaggle model](https://www.kaggle.com/models/apex001/naam-rerank) · [Kaggle dataset](https://www.kaggle.com/datasets/apex001/naam-indic-entity-resolution) |
| **Docs** | [all results](RESULTS.md) · [model card](MODEL_CARD.md) · [data card](DATA_CARD.md) · [reproduce](REPRODUCE.md) · [error analysis](results/error-analysis.json) |
| **Check it yourself** | `make verify` — seal, result files, and all six public links in one command |

The result is a wash and the entry says so everywhere. The parts that are not a
wash: the licence audit that removed 93 % of the source rows before any join, the
pre-registered paired design, and an abstention rule a product can act on.

## Status

Dataset v1 is built and five arms are measured on the same 336 sealed rows. The
AutoScientist checkpoint alone scores **0.7976** top-1 against the deterministic
baseline's **0.753** — a +4.5 point point estimate whose paired 95 % CI
(−0.006…0.098) still includes zero, so that arm is a wash. **Arm 5, the same
checkpoint with the retriever's own score added to each option, scores 0.8065 with
CI 0.0030…0.1071 and McNemar p = 0.0444, and that arm clears the pre-registered
gate.** Three cautions sit next to it: the fusion is only 3 rows above the plain
checkpoint (+0.0089, CI 0.0000…0.0208, p = 0.25); five arms are reported, so
p = 0.0444 does not survive a Bonferroni threshold of 0.01; and the fused weight
could not be fitted (the model is 0.9985 accurate on its own train rows), so it was
a tie-break, recorded before the holdout was scored for this arm.

Power, unchanged: at arm 4's effect size **≈848 sealed rows** would be needed for
80 % power, and at 336 the power is ≈0.42.

| | |
|---|---|
| Entity table | 16,246 entities, 12,437 with an Indic-script label or alias |
| Clean transliteration pairs | 510,120 of 7,296,303 scanned (7.0%) |
| Queries (romanized → QID) | 1,665 over 834 entities |
| Deterministic baseline | retrieval@1 **0.733** (95% CI 0.712–0.755), recall@10 0.902, MRR 0.802 |
| Abstention | threshold **0.69** (chosen on train entities): coverage 0.866, answered precision **0.814** on the sealed holdout |
| Training export | 10,632 reranking rows, 336 sealed holdout rows |
| Training run | `3a3bb1f4…` **succeeded** on dataset `abfac43a…` (10,632 rows, raw ingest): best win rate 0.6537 against a 0.70 target, 4 epochs, LoRA r=32 α=64 |
| Visualize check | five questions on the training dataset: one template, six options and single-digit answers in every row; films 35.6 % and cities 32.0 % of all candidates. Answers in `VISUALIZE_FINDINGS.md`, screenshots in `docs/visualize/` |
| Base model (arm 1) | top-1 **0.5982** on the sealed holdout, 0 unparsable; paired delta vs arm 2 **−0.1548** (CI −0.2173…−0.0923) |
| Transliterate-then-match (arm 3) | top-1 **0.3482** — an exact match decides only 118 of 336 rows (16 ambiguous, 202 no match) |
| Tuned model (arm 4) | top-1 **0.7976** on the same 336 sealed rows, 0 unparsable; paired delta vs arm 2 **+0.0446** (CI −0.0060…0.0982), McNemar exact **p = 0.1006** — **does not clear the gate** |
| Fused arm (arm 5) | top-1 **0.8065**, paired delta vs arm 2 **+0.0536** (CI **0.0030…0.1071**), McNemar exact **p = 0.0444** — **clears the gate**; +3 rows over arm 4, not Bonferroni-adjusted, pre-registered in `PREREGISTRATION_ARM5.md` |

The earlier 0.866 came from 82 queries on 1,480 entities. At 20× the queries the
same retriever scores 0.733 — that drop is the honest number, and it is why the
join was scaled before anything was trained.

Licence terms matter as much as the score: **93% of Aksharantar is excluded by
source before any join**. See `DATA_CARD.md`.

## Why the baseline exists first

The entry's credibility rests on beating the dumb solution, not the zero-shot model. Five arms are reported, all on the same 336 sealed rows:

1. base model, zero-shot
2. **deterministic retriever** (this repo) — normalised alias index + phonetic skeleton + fuzzy match
3. transliterate-then-match
4. our tuned model
5. our tuned model + the retriever's own score (the fused arm)

If arm 4 does not beat arm 2 with a CI that excludes zero, the honest result is "no gain" and the card says so.

Arm 1 is measured on the sealed holdout: **0.5982** top-1 with no unparsable
replies, against arm 2's 0.753 — a paired delta of −0.1548 (CI −0.2173…−0.0923)
over the same 336 rows. Arm 2's number was reproduced exactly by the scorer, so
the gate and the scoring path agree before arm 4 is judged against them.

Arm 4 reaches **0.7976**, a paired delta of **+0.0446** (CI −0.0060…0.0982). The
point estimate is above the baseline; the interval crosses zero, so the honest
reading on 336 rows is *no established gain*, and 336 rows is the binding limit,
not the model. 848 sealed rows would be needed for 80% power, and the clean query
set stops at 336: all 1,665 queries on the 167 held-out entities are already
used, so growing it would mean training entities (memorisation) or a v2 dataset.

### The scoring trap this run hit

Scored with thinking left at its default, the tuned model answered 0.1935 —
exactly the rate at which option 1 happens to be gold. It was not broken: it wrote
a numbered `Thinking Process:` trace, and with an 8-token reply budget the only
text captured was `1. **Analyze the Request:**` — so the parser read the plan's
first bullet as the answer. With `--thinking off` the same weights answer the
question directly and score 0.7976. Both numbers are in the log; the reported one
is the one that reads the answer, and `make score-arm4` now pins `--thinking off`
so the trap cannot be re-entered silently.

## Run

```bash
make test     # unit tests + fixture smoke eval
make eval     # baseline metrics on the fixtures
make verify   # seal intact, result files present, all six links 200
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
