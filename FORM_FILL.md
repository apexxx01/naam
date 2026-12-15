# Form fill — paste-ready

Built from the screenshot of the form, 14 Dec 2026. Copy each block into the
field of the same name. The screenshot shows the 83-character title fits its box
and the long description is accepted (the box scrolls). Every number below is in
`RESULTS.md` with the file and command that produced it.

---

## Theme

Pick the only option shown: **"Build, Customize & Release Your M…"** (truncated
in the screenshot; the entry is a built, customised and released model).

## Problem Statement

Same dropdown, same single option: **"Build, Customize & Release Your M…"**.

---

## Project Title

Main (83 characters, confirmed to fit in the screenshot):

```
naam — six suspects, one digit: romanized Indic names → Wikidata entity, or abstain
```

Alternatives:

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

Main version (1,263 characters, 5 short paragraphs):

```
Say it out loud: Sachin. Now type it. You might write Sachan. Or Sacheen. Same cricketer, three keyboards. Indian names drift in Latin letters, and a general model just guesses. naam does not guess: six suspects, one digit, or nothing at all.

The hard part was never the model. It was the ground truth. Of 7.3 million transliteration pairs, 93% were unlicensed, so they went out before a line of training code. What stayed: 510,120 clean pairs, 16,246 Wikidata entities, and a holdout sealed by hash before the first run — split by entity, so no spelling of a test name ever reached the model.

Then the model had to beat arithmetic. A phonetic retriever sets the bar at 0.753 on the sealed rows. A Qwen3.5-2B LoRA on 10,632 shortlists: 0.798. A wash. Give the model the retriever's own confidence as one extra logit and it clears a gate written before that score existed: 0.8065, p = 0.044.

My favourite bug is a lesson. With thinking on, the model scored 0.1935 — exactly option-one-by-luck — because the token budget ate the first bullet of its own plan. Thinking off, same weights: 0.798.

And it knows when to stop talking: 86.6% coverage at 81.4% precision, threshold chosen on training rows only. Small model. Clean data. Caveats printed next to the win.
```

Short version (366 characters), if a shorter box appears:

```
Say it out loud: Sachin. Now type it: Sachan? Sacheen? Same cricketer, three keyboards. naam takes six suspects and answers with one digit, or with nothing. 93% of 7.3 million source pairs went out on licence grounds. A phonetic retriever set 0.753; a 2B LoRA tied it at 0.798; one extra logit from the retriever cleared the pre-registered gate at 0.8065, p = 0.044.
```

Micro version (190 characters):

```
Six suspects, one digit. A phonetic retriever sets 0.753 on sealed Indic names; a 2B LoRA ties it; one extra logit beats it at 0.8065, p = 0.044. Abstains at 86.6% coverage, 81.4% precision.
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

Suggested post text:

```
I spent two weeks on one problem: "Sachin", "Sachan" and "Sacheen" are the same cricketer, and a general model just guesses.

So I built naam. 93% of my source data was excluded on licence grounds before any training. A phonetic retriever set the bar at 0.753 on a sealed holdout. A 2B model trained with Adaption's AutoScientist tied it. Adding the retriever's own score as one extra logit cleared a gate I wrote down beforehand: 0.8065, p = 0.044.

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
2. Press **Save**. Read the text after Save before you confirm; after submit the
   entry cannot be changed.
3. Deadline is Thu 17 Dec 2026, 23:59 IST.
