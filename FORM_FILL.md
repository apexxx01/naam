# Form fill — paste-ready

Built from the screenshot of the form, 14 Dec 2026. Copy each block into the
field of the same name. Character limits are not shown on the form, so a short
fallback is given where the text is long.

---

## Theme

Pick the only option shown: **"Build, Customize & Release Your M…"** (truncated
in the screenshot; the entry is a built, customised and released model).

## Problem Statement

Same dropdown, same single option: **"Build, Customize & Release Your M…"**.

---

## Project Title

```
naam — Romanized Indic name → Wikidata entity, or abstain
```

---

## Briefly describe your idea

Main version (about 1,000 characters):

```
Indian names are written in many Latin spellings: "Sachin", "Sachan" and "Sacheen" can be one cricketer. naam takes a romanized name, picks the Wikidata entity from a six-option shortlist, or abstains.

I built the ground truth first: 16,246 entities joined to licence-audited Aksharantar transliteration data, after excluding 93% of the source rows on licence grounds. Then I set the baseline before training: a deterministic retriever scores 0.753 on 336 sealed rows. A Qwen3.5-2B LoRA trained with Adaption's AutoScientist scored 0.798 — a wash. Adding the retriever's own score to each option gave 0.8065, interval 0.0030…0.1071, McNemar p = 0.044, which clears a gate written before the score. The fragile parts are published beside the number. The model and data are on Hugging Face and Kaggle, and the demo runs in one click.
```

Short version (about 420 characters), if the main one does not fit:

```
Indian names take many Latin spellings. naam maps a romanized name to its Wikidata entity from six options, or abstains. Baseline was set before training: a deterministic retriever scores 0.753 on 336 sealed rows. A Qwen3.5-2B LoRA scored 0.798. Adding the retriever score gave 0.8065, p = 0.044, clearing a pre-registered gate. Model and data are on HF and Kaggle.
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
