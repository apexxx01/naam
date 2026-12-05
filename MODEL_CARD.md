# naam-rerank

A 2B candidate reranker for **Romanized Indic entity resolution**: given a name
as people actually type it (`sachan`, `vaaranasi`, `zomato`), pick the Wikidata
entity it refers to out of a shortlist, or abstain.

This is the tuned arm of the `naam` entry to the Adaptive Intelligence Challenge.
The trained adapter is a LoRA checkpoint (PEFT format); the released weights here
are that adapter **fused arithmetically into the fp16 base**, so the model loads
as a plain `Qwen3_5ForConditionalGeneration` with no adapter plumbing.

## What it is for, and what it is not

The task is **reranking, not recall**. The model is shown six candidates — the
retriever's confident distractors plus the correct entity — and replies with the
option number. It cannot invent a QID, so it cannot hallucinate an entity outside
the shortlist; an unparsable reply is scored as a miss, never skipped.

Do not use it as a standalone entity linker over 16k entities: recall stays the
deterministic retriever's job (recall@10 = 0.902).

## Result on the sealed holdout

Same 336 sealed rows, same six-option lists, for every arm. The seal
(`5030a618…`) is verified before the file is read in every scoring run.

| Arm | What it is | top-1 | Paired delta vs arm 2 | 95 % CI |
|---|---|---|---|---|
| 1 | base model, zero-shot | 0.5982 | −0.1548 | −0.2173…−0.0923 |
| 2 | **deterministic retriever** (the baseline) | **0.7530** | — | — |
| 3 | transliterate-then-match, exact | 0.3482 | −0.4048 | −0.4583…−0.3542 |
| 4 | **this checkpoint** | **0.7976** | **+0.0446** | **−0.0060…0.0982** |

- **+4.5 points is a point estimate, not an established gain.** The bootstrap CI
  crosses zero, so `beats_arm2` is `false` and this card calls the result a wash.
- The rows are paired, so the test is too: **McNemar's exact test on the 73
  discordant rows** (44 the model wins, 29 the retriever wins) gives **p = 0.1006**,
  and at this effect size **≈848 sealed rows** would be needed for 80 % power. At
  n = 336 the power is ≈0.42. That is a statement about the holdout size, not
  about the model: the clean, licensed query set caps at 336 entity-disjoint rows.
- Abstention is measured on the deterministic retriever, threshold 0.69 chosen on
  **train entities only**: coverage 0.866, answered precision 0.814 on the sealed
  holdout (threshold 0.60 gives 0.963 / 0.756).

## Training

| | |
|---|---|
| Base | `Qwen/Qwen3.5-2B` (fp16 shards; adapter trained against `togethercomputer/Qwen3.5-2B`) |
| Task | candidate reranking, 6 options, reply = option number |
| Rows | 10,632 prompt/completion rows from 1,329 train-entity queries × 8 shortlists |
| LoRA | r = 32, α = 64, dropout 0.05, text tower only (vision blocks excluded) |
| Modules | `q, k, v, o, gate, up, down` projections |
| Schedule | 4 epochs, 84 steps, target win rate 0.70, best reached 0.6537 |
| Ingest | raw (passthrough) — an `adapt` reshape would rewrite the candidate lists |
| Final train loss | 0.0082 (no NaN batches) |

Rows are derived from real joined queries only: Wikidata labels/aliases joined to
licence-audited Aksharantar pairs. No generated or augmented rows.

## Evaluation protocol

- Entity-disjoint: an entity in the holdout never appears in training, whatever its
  spelling, so the claim under test is generalisation to unseen entities.
- The holdout was sealed by SHA-256 before any training run and has never been
  trained on; every scorer verifies the seal before reading it.
- Scoring runs with the chat template and **thinking disabled**. Left at its default,
  this checkpoint writes a numbered `Thinking Process:` and an 8-token budget reads
  the plan's first bullet as the answer — which scores 0.1935, exactly the rate at
  which option 1 is gold. That trap is documented in the repo.

## Usage

```bash
# from the naam repo: score on the sealed holdout
make score-fused     # python3 -m naam.score_arm --model <this dir> --thinking off

# a single prompt (chat template, thinking off)
#   Task: a user typed a Romanized Indian name. Choose the Wikidata entity it refers to.
#   Query: sachan
#   Candidates:
#   1. Sachan [Q…]
#   ...
#   Reply with the option number only.
```

Expect the reply to be one integer in 1…6. Treat anything else as abstention from
the reranker and fall back to the retriever's top-1.

## Limitations

- **Romanization only.** Queries are Latin-script renderings; native-script input is
  handled by the transliterate-then-match arm, not this one.
- **Entity coverage is a sampled slice.** The entity table is 16,246 entities across
  films, politicians, cricketers, companies, universities, districts and cities,
  capped by page count rather than exhausted.
- **The dataset is 93 % smaller than it looks.** Most Aksharantar pairs are excluded
  by source licence (see the dataset card), and the query set is 1,665 queries over
  834 entities.
- **The result is a wash, and the card says so.** Sign convention matters when
  reading the delta: this is +4.5 points with p = 0.10, not a cleared gate.
- **Not a link-prediction or disambiguation-over-all-entities model.** It reranks a
  shortlist it is given.

## Files

| File | What |
|---|---|
| `model.safetensors`, `config.json`, `tokenizer*`, `chat_template.jinja` | fused fp16 weights, loadable with `mlx_lm` |
| `REPRODUCE.md` (in the repo) | every command, expected output and runtime |
| dataset card | entity table, licence audit, query construction |

## Licence

The weights derive from `Qwen/Qwen3.5-2B`, Apache-2.0, and inherit its terms. The
`naam` harness code is MIT. Training data comes from Wikidata (CC0) and the clean,
licence-audited slice of Aksharantar only.
