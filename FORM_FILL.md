# Form fill — paste-ready

Built from the screenshot of the form, 14 Dec 2026. Copy each block into the
field of the same name. Character limits are not shown on the form, so a short
fallback is given where the text is long. Every number below is in `RESULTS.md`
with the file and command that produced it.

---

## Theme

Pick the only option shown: **"Build, Customize & Release Your M…"** (truncated
in the screenshot; the entry is a built, customised and released model).

## Problem Statement

Same dropdown, same single option: **"Build, Customize & Release Your M…"**.

---

## Project Title

Main (83 characters):

```
naam — six suspects, one digit: romanized Indic names → Wikidata entity, or abstain
```

Alternatives, same length class:

```
naam — one name, six suspects, one digit: romanized Indic resolution, or nothing
```

```
naam — 93% of the corpus was unlicensed; the rest had to beat a 2B model
```

```
naam — which Sachin? Six candidates, one digit, p = 0.0444
```

---

## Briefly describe your idea

Main version (1,355 characters, 4 paragraphs):

```
Every Indian name has cousins. Sachin, Sachan, Sacheen — one cricketer, three keyboards. naam takes the name a person typed, looks at six candidates, and answers with one digit, or with nothing at all.

Getting there meant refusing to fake the data. 7,296,303 Aksharantar pairs scanned, 6,786,183 thrown out on licence grounds — 93% — leaving 510,120 clean pairs joined to 16,246 Wikidata entities. 1,665 queries, split 667/167 by entity, so no spelling of a holdout name ever reaches training. The holdout file was hashed and sealed before the first run.

Then the model had to beat arithmetic. A phonetic retriever with a normalised alias index scores 0.7530 on 336 sealed rows. Qwen3.5-2B, LoRA r=32, 10,632 six-option rows through Adaption's AutoScientist: 0.7976. A wash. Feeding the retriever's own score back in as a λ=2 logit bonus: 0.8065, bootstrap interval 0.0030…0.1071, exact McNemar on 72 discordant rows p = 0.0444 — against a gate written before that score existed.

The best finding is a trap. Thinking on: 0.1935, which is exactly the rate of getting option 1 by luck, because the reply budget ate the first bullet of a numbered plan. Thinking off, same weights: 0.7976.

Abstention, chosen on train entities only: 86.6% coverage at 81.4% precision. Published beside the win: five arms, uncorrected p, 336 rows, 848 needed for 80% power.
```

Short version (403 characters), if the main one does not fit:

```
7.3M Aksharantar pairs in, 93% out on licence grounds, 510,120 clean pairs joined to 16,246 Wikidata entities, holdout sealed by hash before training. A phonetic retriever scores 0.7530. A Qwen3.5-2B LoRA through Adaption AutoScientist ties it at 0.7976. Handing the model the retriever's own score as a logit bonus gives 0.8065, interval 0.0030…0.1071, McNemar p = 0.0444, against a gate written first.
```

Micro version (215 characters):

```
One name, six suspects, one digit. A phonetic retriever sets 0.7530 on a sealed Indic-name holdout; a 2B LoRA ties it, then a logit fusion beats it at 0.8065, p = 0.0444. Abstains at 86.6% coverage, 81.4% precision.
```

---

## Project GitHub repository

```
https://github.com/apexxx01/naam
```

---

## Social Media post link (LinkedIn) — REQUIRED

```
<after you post>
```

This field has a red asterisk: the form will not save without it. Post once on
LinkedIn, then paste the link here. The form accepts a post URL, not a profile.

Suggested post text, if you want one:

```
I spent two weeks on one problem: "Sachin", "Sachan" and "Sacheen" are the same cricketer, and a general model just guesses.

So I built naam. 93% of my source data was excluded on licence grounds before any training. A phonetic retriever set the bar at 0.753 on a sealed holdout. A 2B model trained with Adaption's AutoScientist tied it. Adding the retriever's own score as a logit bonus cleared a gate I wrote down beforehand: 0.8065, p = 0.0444.

My favourite bug: with thinking on it scored 0.19 — the reply budget ate the first bullet of its numbered plan.

Model, data, demo and every caveat: https://github.com/apexxx01/naam
```

---

## Social Media post link (X) — optional

```
<same post on X, or leave empty>
```

---

## Kaggle Link — REQUIRED

```
https://www.kaggle.com/models/apex001/naam-rerank
```

The released model (version 2, Apache-2.0). If you would rather a judge lands on
the data card first, this is the alternative:

```
https://www.kaggle.com/datasets/apex001/naam-indic-entity-resolution
```

---

## Hugging Face Link — REQUIRED

```
https://huggingface.co/theundisputedgoat/naam-rerank
```

---

## Additional URL (any additional work or research done) — optional

```
https://www.kaggle.com/code/apex001/naam-rerank-demo
```

The runnable demo: four rows, the retriever beside the model, one row where no
option is correct, one row in Devanagari. This is the fastest link for a judge
to see output without reading code.

---

## Which links the form does not reach

The dataset card on Hugging Face
(`theundisputedgoat/naam-indic-entity-resolution`) and the licence audit live
inside the GitHub repository, which the form does link. Nothing is orphaned.

## Before you press Save

1. Every field with a red asterisk is filled, and the LinkedIn field is a real
   post URL.
2. Press **Save**. The screenshot shows a Save button, not a Submit button. If a
   Submit step comes after it, read the confirmation text before you press it:
   after submit the entry cannot be changed.
3. Deadline is Thu 17 Dec 2026, 23:59 IST.
