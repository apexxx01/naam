# Submission — Adaptive Intelligence Challenge

Draft v4, 14 Dec 2026. For the form itself, use `FORM_FILL.md`: it gives one
paste-ready value per field, in the order the saved form shows. This file is the
long version, for the record. Copy the sections below into the HackCulture form.
All six release links were checked on 12 Dec 2026 and return 200. The form asks
for a brief description, the Kaggle link, the Hugging Face link, and optionally
the GitHub repository and a social post link.

---

## Project name

`naam` — Romanized Indic entity resolution, with a measured honest baseline.

## Abstract, if the form has one short box (118 words)

Indic names drift in Latin script: "Sachin", "Sachan" and "Sacheen" are one cricketer. `naam` takes a romanized name, picks the Wikidata entity from a six-option shortlist, or abstains. I built the ground truth first: 16,246 entities joined to licence-audited Aksharantar pairs, after excluding 93 % of the source rows on licence grounds. Then I set the baseline before training: a deterministic retriever scores 0.753 on the sealed rows. A 2B model trained with Adaption's AutoScientist ties it at 0.798 — a wash. Adding the retriever's own score to each option gives 0.806, interval 0.0030…0.1071, p = 0.044, which clears a gate written before the score. The fragile parts are published with it.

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
5. **Report what was measured.** Five arms on the same 336 rows, paired tests, and a pre-registered gate.

## Results

Same 336 sealed rows, same candidate lists, for every arm.

| Arm | Method | top-1 | 95 % CI vs arm 2 |
|---|---|---|---|
| 1 | base model, zero-shot | 0.5982 | −0.2173…−0.0923 |
| 2 | **deterministic retriever (baseline)** | **0.7530** | — |
| 3 | transliterate-then-match, exact | 0.3482 | −0.4583…−0.3542 |
| 4 | tuned LoRA checkpoint | 0.7976 | −0.0060…0.0982 |
| 5 | **tuned checkpoint + retriever score (λ = 2)** | **0.8065** | **0.0030…0.1071** |

**Arm 5 clears the pre-registered gate.** +5.4 points over the baseline, paired bootstrap CI 0.0030…0.1071, exact McNemar on the 72 discordant rows (45 fusion wins, 27 retriever wins) **p = 0.0444**. The gate was "the CI excludes zero", written down before arm 5 was scored.

Three things are stated next to it, because they are part of the result:

- **The fusion is only 3 rows better than the plain checkpoint** (0.8065 vs 0.7976, +0.0089, p = 0.25). The gain comes from letting the retriever's score break near-ties, not from a better model.
- **Five arms are reported, so p = 0.0444 is not corrected for multiplicity.** A Bonferroni threshold of 0.01 would not clear it. The effect is small, positive, and at the edge of what 336 rows can resolve.
- **The fused weight could not be fitted.** On its own training rows the model is 0.9985 accurate, so the train curve cannot separate λ values; 2.0 was a tie-break among 2, 4 and 8, recorded in an amendment written before the holdout was read for this arm.

Arm 4 alone stays in the table as a wash (p = 0.1006), because it is the number that shows how little the 2B reranker adds by itself. At this effect size the holdout needs about 848 rows for 80 % power; it has 336, and the clean, licensed query set stops there.

Two smaller results are reported with it:
- **Abstention** chosen on train entities only (threshold 0.69): coverage 0.866, answered precision 0.814 on the sealed holdout. This is the number a product can act on, and it does not depend on which reranker wins.
- **Error analysis** of the 72 rows where the arms disagree: 44 model-only wins, 29 retriever-only wins, 39 rows where both are wrong and 224 where both are right. In all 29 retriever wins the model's wrong pick is the same entity type as the truth — the model is not confused about what kind of thing it is, only which one.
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

## Platform use (Adaptive Data, AutoScientist, Visualize, Expand)

These are the platform's own records, fetched read-only (`python3 scripts/platform_evidence.py`, saved as `results/adaption-platform.json`), not notes written by hand.

- **Adaptive Data:** dataset `abfac43a…` (`naam-rerank-train-raw2`), **10,632 of 10,632 rows processed, status `succeeded`**, passthrough ingest. The reshape step was deliberately refused because it rewrites the candidate lists. Adaptive Data's own quality evaluation was never run on this dataset, and this entry claims no such number.
- **AutoScientist:** run `3a3bb1f4…` on `Qwen/Qwen3.5-2B` — the smallest instruct model in the 17-model catalogue, chosen because the task is a 6-way choice, not generation. Status **`succeeded`, 3 of 3 iterations**, run 07:32–08:36 UTC on 4 Dec. The platform chose LoRA r=32, α=64, dropout 0.05, lr 1e-4 with a cosine schedule, warmup 0.1, 4 epochs. Best win rate **0.6537 against a 0.70 target**: the loop stopped short of its own bar, and the final score shows it.
- **Fusing:** Adaption returns a PEFT adapter. It is fused arithmetically into the fp16 base (`W' = W + (α/r)·B@A`) so the release loads with no adapter plumbing.
- **Expand:** evaluated and not used. Adding reformulated rows would change the candidate lists and make the eval incomparable.
- **Visualize:** used, on the same dataset, as a check on the training data before anything was claimed about it. Five plain-language questions, five answers, quoted word for word in `VISUALIZE_FINDINGS.md` with the screenshots in `docs/visualize/`. What it found:
  - **One template, no exceptions.** All rows use the same task sentence, a `Query:` line, a `Candidates:` heading, exactly six numbered options and the same closing instruction. Masks leave one unique template; prompt length runs 318–528 characters. No row has a different instruction style.
  - **Six options, always.** The answer was "completely uniform: all 5,000 rows (100 %) contain exactly 6 candidate options, numbered 1 through 6", with no missing, extra or misnumbered options — so no row can teach the model a wrong answer slot.
  - **The answer is always one digit.** Asked for rows whose completion is not a single digit, it returned none: every value is 1 to 6, with no missing or malformed value.
  - **What the shortlists are made of**, as a chart (`Entity types in candidate lists`): films 35.6 %, cities 32.0 %, then cricketers, companies, politicians, districts, universities. Films and cities are two-thirds of every shortlist, which is why a reranker tuned on this data should not be trusted on, say, universities.
  - **One limit, and the reason it exists.** Visualize cannot show the language split, because the file it reads has only `original_prompt` and `original_completion`; the language tag lives in our generator, not in the uploaded rows. Its view also loads 5,000 of the 10,632 rows, and the product reports that as the whole view. Every answer above was therefore re-checked against all 10,632 rows with `scripts/visualize_crosscheck.py`, and every one held: 318–528 characters, 10 lines, six options, one template, 63,792 option lines = 10,632 × 6, single-digit completions, and the same type mix.
  - Not claimed: that Adaptive Data's quality evaluation ran. It did not, and Visualize is not a substitute for it.

## Links

- Repository (code, full run history, `REPRODUCE.md`): https://github.com/apexxx01/naam
- Model on Hugging Face: https://huggingface.co/theundisputedgoat/naam-rerank
- Dataset and data card on Hugging Face: https://huggingface.co/datasets/theundisputedgoat/naam-indic-entity-resolution
- Kaggle dataset: https://www.kaggle.com/datasets/apex001/naam-indic-entity-resolution
- Kaggle model: https://www.kaggle.com/models/apex001/naam-rerank
- Runnable demo (Kaggle notebook, GPU, Run All): https://www.kaggle.com/code/apex001/naam-rerank-demo — four rows, the retriever beside the model, one row where no option is correct, and one row in native script (Devanagari).
- LinkedIn post: https://www.linkedin.com/feed/update/urn:li:activity:7538971014672617472/

## Reproducibility

`make verify` checks the seal, the result files and all six public links in one command, so a judge does not have to trust a claim to test it. `RESULTS.md` gives every number with the file it comes from and the command that makes it. `REPRODUCE.md` gives every command, the expected output and the runtime. A fresh clone passes 102 tests and reproduces the baseline with no dependencies beyond the standard library; only the model scoring step needs `mlx_lm`. The holdout seal is verified automatically, so a re-run cannot quietly score a different file, and the arm-5 scorer refuses to run until the λ choice is on disk.

## Limits, stated plainly

- The gate-clearing result is +5.4 points with p = 0.0444 on 336 rows, uncorrected for five arms. More rows are needed for a durable claim, and they cannot be added honestly without a dataset v2 and a retrain.
- The entity table is a sampled slice of 16,246 entities, capped by page count.
- The model reranks a shortlist. Recall stays with the deterministic retriever (recall@10 = 0.902).
- Queries are Latin-script only. Native script is the transliterate-then-match arm's job, and that arm scores 0.348 on exact match.
