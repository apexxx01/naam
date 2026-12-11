# Submission — Adaptive Intelligence Challenge

Draft v2, 11 Dec 2026. Copy the sections below into the HackCulture form.
All four release links are live and verified. The form asks for a brief
description, the Kaggle link, the Hugging Face link, and optionally the GitHub
repository and a social post link.

---

## Project name

`naam` — Romanized Indic entity resolution, with a measured honest baseline.

## Tagline (one line, under 120 characters)

People type Indian names the way they sound. `naam` maps that spelling to the real entity, or says "not sure".

## Problem

Indic names are written in Latin letters in a hundred different ways. "Sachin", "Sachan" and "Sacheen" can be the same person. "Vaaranasi" and "Varanasi" are the same city. Search boxes, contact lists and voice entry all meet this drift, and a general model guesses.

The task: given a romanized name as a person types it, return the Wikidata entity it points to, or abstain when the name is genuinely ambiguous. One line of JSON, no prose.

## Approach

1. **Build the ground truth first.** 16,246 Wikidata entities joined to licence-audited Aksharantar transliteration pairs: 510,120 clean pairs out of 7,296,303 scanned. 93 % of the source rows are excluded by licence before any join. 1,665 queries over 834 entities.
2. **Split by entity, not by string.** 667 train entities, 167 holdout entities. An entity in the holdout never appears in training in any spelling. The holdout SHA-256 was sealed before the first training run and is checked before every read.
3. **Set the baseline before training anything.** A deterministic retriever (normalised alias index + phonetic skeleton + fuzzy match) scores 0.733 retrieval@1 over all entities and **0.753** on the sealed reranking rows. This is the number the model has to beat.
4. **Train the smallest model that can do the job.** LoRA reranking, not QID generation: the model sees six candidates and replies with the option number. It cannot invent an entity. Base `Qwen/Qwen3.5-2B`, r=32, α=64, 4 epochs, 10,632 rows.
5. **Report what was measured.** Four arms on the same 336 rows, paired tests, and a pre-registered gate.

## Results

Same 336 sealed rows, same candidate lists, for every arm.

| Arm | Method | top-1 |
|---|---|---|
| 1 | base model, zero-shot | 0.5982 |
| 2 | **deterministic retriever (baseline)** | **0.7530** |
| 3 | transliterate-then-match, exact | 0.3482 |
| 4 | **tuned LoRA checkpoint** | **0.7976** |

Arm 4 is **+4.5 points** over the baseline. The paired bootstrap interval is −0.0060…0.0982, and exact McNemar on the 73 rows where the two arms disagree (44 model wins, 29 retriever wins) gives **p = 0.1006**.

**This is a wash, and the entry reports it as one.** The pre-registered gate was "the CI excludes zero". It does not. At this effect size the holdout needs about 848 rows for 80 % power; it has 336, and the clean, licensed query set stops there. The limit is the data, not the model, and the model card says so in the first section.

Two smaller results are reported with it:
- **Abstention** chosen on train entities only (threshold 0.69): coverage 0.866, answered precision 0.814 on the sealed holdout.
- **A scoring trap, logged before it was fixed.** With thinking left on, the checkpoint scored 0.1935 — exactly the rate at which option 1 is correct — because it wrote a numbered plan and the reply budget captured the first bullet. With thinking off the same weights score 0.7976. The Makefile now pins the flag.

## Dataset

Deliberate, small, and audited rather than scraped.

- **Sources:** Wikidata labels and aliases (CC0), plus the clean slice of Aksharantar. Rows that trace to Dakshina (CC BY-SA), Samanantar or IndicCorp (CC BY-NC) are excluded, and the exclusion table is published.
- **No generated rows.** Every training row comes from a real joined query. No Expand output, no paraphrase pass — a rephrase would rewrite the candidate lists the task depends on.
- **Deduplication and decontamination:** holdout entities are removed from all training rows by entity ID, and the holdout file is sealed by hash.
- **10,632 prompt/completion rows** built as six-option shortlists: the correct entity plus five hard distractors from the retriever.

## Real-world impact

The specific user is a search box or contact-matching system for Indic users, where a Latin-script name is the normal input and the spelling is not stable. The decision it improves is "show this entity" or "ask the user", and the abstention number is the part a product can act on: covering 86.6 % of queries at 81.4 % precision means the system answers, and knows when not to.

The finding that matters beyond this entry is the negative one: a careful deterministic retriever is strong, and a 2B model trained on 10k rows lands within noise of it. Anyone planning to spend credits on a reranker for this task should know that first.

## Platform use (Adaptive Data, AutoScientist, Expand)

- **Adaptive Data:** 10,632 reranking rows uploaded with raw (passthrough) ingest. The reshape step was deliberately refused because it rewrites the candidate lists.
- **AutoScientist:** run `3a3bb1f4…` on `Qwen/Qwen3.5-2B` — the smallest instruct model in the 17-model catalogue, chosen because the task is a 6-way choice, not generation. Best win rate reached 0.6537 against a 0.70 target; the loop stopped short of its own bar, and that shows in the final score.
- **Fusing:** Adaption returns a PEFT adapter. It is fused arithmetically into the fp16 base (`W' = W + (α/r)·B@A`) so the release loads with no adapter plumbing.
- **Expand:** evaluated and not used. Adding reformulated rows would change the candidate lists and make the eval incomparable.

## Links

- Repository (code, full run history, `REPRODUCE.md`): https://github.com/apexxx01/naam
- Model on Hugging Face: https://huggingface.co/theundisputedgoat/naam-rerank
- Dataset and data card on Hugging Face: https://huggingface.co/datasets/theundisputedgoat/naam-indic-entity-resolution
- Kaggle dataset: https://www.kaggle.com/datasets/apex001/naam-indic-entity-resolution
- Kaggle model: https://www.kaggle.com/models/apex001/naam-rerank

## Reproducibility

`REPRODUCE.md` gives every command, the expected output and the runtime. A fresh clone passes 90 tests and reproduces the baseline with no dependencies beyond the standard library; only the model scoring step needs `mlx_lm`. The holdout seal is verified automatically, so a re-run cannot quietly score a different file.

## Limits, stated plainly

- The result is a wash at n = 336; more rows are needed, and they cannot be added honestly without a dataset v2 and a retrain.
- The entity table is a sampled slice of 16,246 entities, capped by page count.
- The model reranks a shortlist. Recall stays with the deterministic retriever (recall@10 = 0.902).
- Queries are Latin-script only. Native script is the transliterate-then-match arm's job, and that arm scores 0.348 on exact match.
