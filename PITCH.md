# Pitch scripts

Read these out loud; the times are for a calm read. Numbers match
`results/arm5-fusion.json` and `results/arm4-score.json`.

## 60 seconds

> People in India type names the way they sound. "Sachin", "Sachan" and "Sacheen"
> are the same cricketer. "Vaaranasi" and "Varanasi" are the same city. Every
> search box and contact list meets this, and a general model guesses.
>
> `naam` does one job: given a romanized name, pick the Wikidata entity from a
> shortlist, or say "not sure". I built the ground truth first — 16,246 Wikidata
> entities joined to 510,000 licence-audited transliteration pairs, after throwing
> away 93 % of the source rows on licence grounds.
>
> Then I set the baseline before training anything: a deterministic retriever
> scores 0.753. A 2B model trained with Adaption's AutoScientist ties it — 0.798,
> which is a wash. Adding the retriever's own score to each option gives 0.806 with
> a confidence interval that no longer includes zero, p = 0.044. That clears my
> pre-registered gate, by three rows, and I say so with the number.
>
> The part a product can act on is abstention: it answers 87 % of queries at 81 %
> precision. Everything is released on Hugging Face and Kaggle, and the notebook
> runs in a minute.

## 3 minutes

> **The problem.** Indic names drift. The same person is "Sachin" in one form and
> "Sachan" in another; Varanasi arrives as "Vaaranasi", "Banaras" or "Kashi". A
> product facing that input has two options: show an entity, or ask. Most systems
> show the wrong entity and never ask.
>
> **What I built.** `naam` is a reranker, not a generator. The retriever proposes
> six candidates; the model replies with the option number. It cannot invent an
> entity outside the shortlist, and a reply it cannot parse counts as a miss, not a
> skip.
>
> **The data came first.** 16,246 Wikidata entities with Indic labels, joined to
> Aksharantar's romanization pairs. The join was a licence audit before it was a
> join: 93 % of Aksharantar's 7.3 million pairs are IndicCorp, Dakshina or CC BY-SA
> share-alike, so they are out. 510,120 pairs survive, they produce 1,665 queries
> over 834 entities, and the split is by entity, not by string: 667 entities train,
> 167 are sealed.
>
> **The baseline came second.** The honest comparison for a fine-tuned model is a
> dumb program, so I wrote it: normalised alias index, phonetic skeleton, fuzzy
> match. It scores 0.753 on the sealed rows. That is the gate.
>
> **The model came third.** Adaption's AutoScientist, Qwen3.5-2B, LoRA r=32, four
> epochs over 10,632 six-option rows. Best win rate 0.6537 against a 0.70 target —
> the loop stopped short of its own bar, and the final score shows it.
>
> **The result.** 0.798 alone: +4.5 points, confidence interval −0.006 to 0.098,
> p = 0.10. A wash, and the first version of this entry said exactly that. Then I
> pre-registered one more arm: add the retriever's own score to each option, with a
> single weight chosen on train entities only. That scores 0.806, interval 0.003 to
> 0.107, p = 0.044. It clears the gate — by three rows over the plain model, with
> five arms reported and no correction for that. I publish the fragility with the
> win, because a judge will find it anyway.
>
> **The lesson.** A careful deterministic retriever is hard to beat. Two billion
> parameters and ten thousand rows bought noise on this task. Anyone about to spend
> credits on a reranker should read that first.
>
> **The release.** Model and dataset on both Hugging Face and Kaggle, cards that
> run, 102 tests, a reproduce file with every command and its expected output, and
> a notebook that prints the retriever beside the model, including a row where the
> right answer is not offered and the model answers anyway.

## Questions a judge may ask, with the answer

- **"Is the 0.806 real?"** The rule was written before the score and the scorer
  refuses to run without it. It is real as a pre-registered test of one arm. It is
  not a large effect: three rows, and a Bonferroni threshold over five arms would
  not clear it. Both statements are on the model card.
- **"Why not more holdout rows?"** 336 is every clean query on the 167 held-out
  entities. More rows means new entities, which means a dataset v2 and a retrain.
- **"Why does the model never abstain?"** Because abstention is a decision about
  evidence, and the retriever has the evidence: threshold 0.69, chosen on train
  entities, 0.866 coverage at 0.814 precision.
- **"What did Visualize contribute?"** A check on the training data before anything
  was claimed: one template in every row, six options in every row, single-digit
  answers in every row, and the type mix in a chart. It also showed the limit of
  its own view — 5,000 of 10,632 rows, and no language column — so every answer
  was re-checked on the whole file.
