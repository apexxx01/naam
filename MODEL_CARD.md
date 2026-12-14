---
license: apache-2.0
base_model: Qwen/Qwen3.5-2B
library_name: mlx
language:
  - hi
  - ta
  - bn
  - mr
pipeline_tag: text-generation
datasets:
  - theundisputedgoat/naam-indic-entity-resolution
tags:
  - entity-linking
  - entity-resolution
  - transliteration
  - reranking
  - lora
  - indic
---

# naam-rerank

A 2B candidate reranker for **Romanized Indic entity resolution**: given a name
as people actually type it (`sachan`, `vaaranasi`, `zomato`), pick the Wikidata
entity it refers to out of a shortlist, or abstain.

This is the tuned arm of the `naam` entry to the Adaptive Intelligence Challenge.
The trained adapter is a LoRA checkpoint (PEFT format); the released weights here
are that adapter **fused arithmetically into the fp16 base**, so the model loads
as a plain `Qwen3_5ForConditionalGeneration` with no adapter plumbing.

- Code, run history and every command: [github.com/apexxx01/naam](https://github.com/apexxx01/naam)
- Dataset and data card: [theundisputedgoat/naam-indic-entity-resolution](https://huggingface.co/datasets/theundisputedgoat/naam-indic-entity-resolution)
- Same weights on Kaggle: [apex001/naam-rerank](https://www.kaggle.com/models/apex001/naam-rerank)

## What it is for, and what it is not

The task is **reranking, not recall**. The model is shown six candidates — the
retriever's confident distractors plus the correct entity — and replies with the
option number. It cannot invent a QID, so it cannot hallucinate an entity outside
the shortlist; an unparsable reply is scored as a miss, never skipped.

Do not use it as a standalone entity linker over 16k entities: recall stays the
deterministic retriever's job (recall@10 = 0.902).

## Quickstart (Mac, `mlx_lm`)

Runs in about 5 s on an M-series laptop after the weights are cached. The script
is [`examples/rerank_one.py`](https://github.com/apexxx01/naam/blob/main/examples/rerank_one.py)
in the repo; the short version:

```python
from mlx_lm import generate, load

model, tokenizer = load("theundisputedgoat/naam-rerank")

prompt_text = """Task: a user typed a Romanized Indian name. Choose the Wikidata entity it refers to.
Query: vaaranasi
Candidates:
1. Sarnath [Q324394] (cities)
2. Varanasi [Q79980] (cities)
3. Varanasi district [Q1321140] (districts)
4. Ramnagar [Q1749044] (cities)
5. Banaras [Q108402937] (films)
Reply with the option number only."""

prompt = tokenizer.apply_chat_template(
    [{"role": "user", "content": prompt_text}],
    add_generation_prompt=True,
    tokenize=False,
    enable_thinking=False,      # required, see "the scoring trap" below
)
reply = generate(model, tokenizer, prompt=prompt, max_tokens=8, verbose=False)
print(reply)                    # '2' -> Varanasi
```

Actual output of that script on this machine (11 Dec 2026):

```
reply='2'
2
```

Two more, same weights, same script (query and the shortlist are written by hand,
so neither is a row from the sealed holdout):

| Query | Shortlist | Reply | Reading |
|---|---|---|---|
| `swigy` | Zomato, Flipkart, Swiggy, Paytm | `3` | picks Swiggy — a typo it was not trained on |
| `sarnath` | Varanasi, Kashipur, Ramnagar, Varanasi district, Banaras | `1` | **wrong, and it never abstains**: Sarnath is not in the list, so there is no correct answer, yet the model still answers |

That second row is the honest failure. The reranker always returns an option, so
abstention is the retriever's job, not the model's. Treat any reply outside
`1..N` as an abstain and fall back to the retriever's top-1.

Any reply that is not one integer in `1..N` is unusable. Score it as a miss.

## Quickstart (Linux, CUDA or CPU, `transformers`)

Same prompt, same flags, no MLX. The weights are standard fp16 safetensors, so no
adapter is needed here either.

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

repo = "theundisputedgoat/naam-rerank"
tokenizer = AutoTokenizer.from_pretrained(repo)
model = AutoModelForCausalLM.from_pretrained(
    repo, dtype=torch.float16, device_map="auto"
).eval()

prompt_text = """Task: a user typed a Romanized Indian name. Choose the Wikidata entity it refers to.
Query: vaaranasi
Candidates:
1. Sarnath [Q324394] (cities)
2. Varanasi [Q79980] (cities)
3. Varanasi district [Q1321140] (districts)
4. Ramnagar [Q1749044] (cities)
5. Banaras [Q108402937] (films)
Reply with the option number only."""

messages = [{"role": "user", "content": prompt_text}]
inputs = tokenizer.apply_chat_template(
    messages,
    add_generation_prompt=True,
    enable_thinking=False,      # required, see "the scoring trap" below
    return_tensors="pt",
    return_dict=True,
).to(model.device)

with torch.no_grad():
    out = model.generate(**inputs, max_new_tokens=8, do_sample=False)
answer = tokenizer.decode(
    out[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True
)
print(answer)
```

Expect `2`. Both paths were run end to end on 11–12 Dec 2026:

- `mlx_lm`, M-series laptop, fp16: `vaaranasi` → `2`, `swigy` → `3`,
  `sarnath` → `1`.
- `transformers`, Kaggle T4 GPU, fp16: `vaaranasi` → `2`, `swigy` → `3`,
  `sarnath` → `4`. The full log is the notebook
  [apex001/naam-rerank-demo](https://www.kaggle.com/code/apex001/naam-rerank-demo),
  which also prints the retriever's pick next to the model's on every row.

One row differs between the two rigs (`sarnath`: option 1 against option 4). That
row has no correct answer in its shortlist, so both replies are wrong; the
numeric difference is normal fp16 nondeterminism across backends. Rows with a
correct option agreed on both.

## The scoring trap: thinking must stay off

Both snippets set `enable_thinking=False`. Keep it that way. Left at its default,
this checkpoint writes a numbered `Thinking Process:` and an 8-token budget reads
the plan's first bullet as the answer — which scores 0.1935, exactly the rate at
which option 1 is gold. With thinking off the same weights score 0.7976. Every
scorer in the repo pins the flag.

## Result on the sealed holdout

Same 336 sealed rows, same six-option lists, for every arm. The seal
(`5030a618…`) is verified before the file is read in every scoring run.

| Arm | What it is | top-1 | Paired delta vs arm 2 | 95 % CI |
|---|---|---|---|---|
| 1 | base model, zero-shot | 0.5982 | −0.1548 | −0.2173…−0.0923 |
| 2 | **deterministic retriever** (the baseline) | **0.7530** | — | — |
| 3 | transliterate-then-match, exact | 0.3482 | −0.4048 | −0.4583…−0.3542 |
| 4 | this checkpoint alone | 0.7976 | +0.0446 | −0.0060…0.0982 |
| 5 | **this checkpoint + retriever score (λ = 2)** | **0.8065** | **+0.0536** | **0.0030…0.1071** |

**Arm 5 clears the pre-registered gate; arm 4 alone did not.** Read it with all
four statements below together, because they are all true:

1. Arm 5 is the only arm whose paired CI excludes zero: **0.0030…0.1071**, 45
   rows where only the fusion is right against 27 where only the retriever is,
   **McNemar exact p = 0.0444**. The gate was "the CI excludes zero", fixed before
   any of these rows were scored (`PREREGISTRATION_ARM5.md`).
2. **The fusion is 3 rows better than the plain checkpoint** (0.8065 against
   0.7976, +0.0089, CI 0.0000…0.0208, p = 0.25). The gate-clearing comes from
   keeping the model's answers and letting the retriever's score break near-ties:
   3 rows fixed, 1 broken, out of 336.
3. **Five arms are reported, so p = 0.0444 is not adjusted for multiple
   comparisons.** A Bonferroni threshold at α = 0.05 over five arms is 0.01, and
   0.0444 does not clear it. The honest reading: the effect is small, positive and
   at the edge of what 336 rows can resolve.
4. The λ in arm 5 was **not** well fitted: on its own training rows the model is
   0.9985 accurate, so the train curve cannot separate λ values and 2.0 was a
   tie-break among 2, 4 and 8. That ceiling is recorded in the pre-registration's
   amendment, written before the holdout was scored for this arm.

Per language, arm 5, on the same rows (the language comes from the source pair that
supplied the query):

| Language | rows | retriever | checkpoint | fused | fused 95 % CI |
|---|---|---|---|---|---|
| Hindi | 163 | 0.712 | 0.742 | 0.761 | 0.690…0.820 |
| Bengali | 68 | 0.676 | 0.779 | 0.779 | 0.667…0.862 |
| Marathi | 66 | 0.833 | 0.879 | 0.879 | 0.779…0.937 |
| Tamil | 39 | 0.923 | 0.923 | 0.923 | 0.797…0.973 |

What this says: the gain is carried by Hindi and Bengali, Tamil sits at a ceiling on
39 rows, and **no language goes backwards**. What it does not say: that any single
language has a resolved effect. The intervals overlap everywhere, and 39 Tamil rows
cannot support a claim either way.

Power, for the same reason it was reported before: at arm 4's effect size **≈848
sealed rows** would be needed for 80 % power, and at 336 the power is ≈0.42. The
clean, licensed query set caps at 336 entity-disjoint rows, so enlarging it means
a dataset v2, not a longer afternoon.

Abstention is measured on the deterministic retriever, threshold 0.69 chosen on
**train entities only**: coverage 0.866, answered precision 0.814 on the sealed
holdout (threshold 0.60 gives 0.963 / 0.756). This is the number a product can act
on, and it does not depend on which reranker wins.

## Training

| | |
|---|---|
| Base | `Qwen/Qwen3.5-2B` (fp16), the model the Adaption run was trained against |
| Adapter | LoRA r = 32, α = 64, dropout 0.05, text tower only (vision blocks excluded) |
| Task | candidate reranking, 6 options, reply = option number |
| Rows | 10,632 prompt/completion rows: 1,329 train-entity queries × 8 shortlists |
| Modules | `q, k, v, o, gate, up, down` projections |
| Schedule | 4 epochs, 84 steps, target win rate 0.70, best reached 0.6537 |
| Ingest | raw (passthrough) — an `adapt` reshape would rewrite the candidate lists |
| Final train loss | 0.0082 (no NaN batches) |
| Run | Adaption AutoScientist run `3a3bb1f4-9d29-4dfe-926f-3dce5a5f7f46` |
| Release | adapter fused into the base (`W' = W + (α/r)·B@A`), fp16 safetensors |

Arm 1 is the same `Qwen/Qwen3.5-2B` weights as a 4-bit MLX conversion, with no
adapter, so the two rows differ only by the adapter and the eval rig.

Rows are derived from real joined queries only: Wikidata labels/aliases joined to
licence-audited Aksharantar pairs. No generated or augmented rows.

## Evaluation protocol

- Entity-disjoint: an entity in the holdout never appears in training, whatever its
  spelling, so the claim under test is generalisation to unseen entities.
- The holdout was sealed by SHA-256 before any training run and has never been
  trained on; every scorer verifies the seal before reading it.
- Scoring runs with the chat template and **thinking disabled** (see the trap above).
- The gate and arms 1–3 were fixed in the repo before arm 4 was scored; arm 5 was
  pre-registered in `PREREGISTRATION_ARM5.md` before it was scored.

## Limitations

- **Romanization only.** Queries are Latin-script renderings; native-script input is
  handled by the transliterate-then-match arm, not this one.
- **It never abstains.** A reply is always an option number; abstention lives in the
  retriever's threshold.
- **Entity coverage is a sampled slice.** The entity table is 16,246 entities across
  films, politicians, cricketers, companies, universities, districts and cities,
  capped by page count rather than exhausted.
- **The dataset is 93 % smaller than it looks.** Most Aksharantar pairs are excluded
  by source licence (see the dataset card), and the query set is 1,665 queries over
  834 entities.
- **This checkpoint alone is a wash; only the fused arm clears the gate.** Arm 4
  is +4.5 points with p = 0.10. Arm 5 is +5.4 points with p = 0.044, 3 rows better
  than arm 4, uncorrected for five arms. If you load these weights and nothing
  else, you are using arm 4.
- **Not a link-prediction or disambiguation-over-all-entities model.** It reranks a
  shortlist it is given.

## Files

| File | What |
|---|---|
| `model.safetensors`, `config.json`, `tokenizer*`, `chat_template.jinja` | fused fp16 weights, loadable with `mlx_lm` or `transformers` |
| `examples/rerank_one.py` (in the repo) | the single-example script quoted above |
| `REPRODUCE.md` (in the repo) | every command, expected output and runtime |

## Licence

The weights derive from `Qwen/Qwen3.5-2B`, Apache-2.0, and inherit its terms. The
`naam` harness code is MIT. Training data comes from Wikidata (CC0) and the clean,
licence-audited slice of Aksharantar only.
