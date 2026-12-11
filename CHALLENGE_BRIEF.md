# CHALLENGE_BRIEF

What the Adaptive Intelligence Challenge actually asks for, checked against this
repo. Every line is PASS, FAIL or UNKNOWN. Sources are named; nothing here is
guessed.

Last updated: 11 Dec 2026.

## Source

- Event page: https://hackculture.io/hackathons/adaptive-intelligence-challenge
  (read 11 Dec 2026, full text: overview, themes, prizes, schedule, rules, FAQ).
- Blog: https://hackculture.io/blog/build-your-own-ai-model-adaptive-intelligence-challenge
  (read 11 Dec 2026).
- Nothing else is treated as authoritative: the Hackyard "Adaption Dataset
  Challenge" pages are a **different** event and are not used here.

## Dates

| Item | Value | Status |
|---|---|---|
| Registration | 19 Nov 2026 18:00 – 17 Dec 2026 23:59 IST | PASS (user is registered) |
| Submission window | **10 Dec 2026 18:00 → 17 Dec 2026 23:59 IST** | PASS (open now) |
| Edits after submit | "Once submitted, Solutions cannot be modified. No changes will be accepted after the deadline." | ASSUMED: treat the first submit as final |
| Judging | 18–19 Dec 2026 | — |
| Top 10 announced | 19 Dec 2026 | — |
| Winners | 21 Dec 2026, ₹1,50,000 / ₹1,00,000 / ₹50,000 cash + same in credits | — |

Event page header says "Nov 19 – Dec 21", and the schedule block confirms the
submission window is 10–17 Dec. The user's internal plan (polish by Sun 13 Dec,
submit Mon 14 Dec) leaves two buffer days. PASS.

## Evaluation criteria (verbatim, weights NOT published)

1. **Measurable performance improvement** over baseline.
2. **Quality and originality** of the adapted training dataset.
3. **Real-world applicability** and impact.
4. **Technical implementation** and use of **Adaptive Data, AutoScientist and
   Visualize**.
5. **Open release quality** (model card, documentation, reproducibility) and
   submission on **Kaggle and Hugging Face**.

Weights: UNKNOWN. The page publishes no rubric, percentage split or score sheet.
Any priority order in this repo is therefore an inference, not a rule.

### 1. Measurable improvement over baseline

| Check | Status |
|---|---|
| A baseline exists and is reported | PASS — deterministic retriever, 0.7530 on the sealed rows |
| The tuned model beats it with a CI that excludes zero | **FAIL** — +0.0446, CI −0.0060…0.0982, McNemar p = 0.1006 |
| Base model measured too | PASS — arm 1, 0.5982 |
| Improvement stated honestly as a wash | PASS — README, model card, submission draft all say it |

This is the largest scoring risk: criterion 1 is the one the judges will read
first, and the entry currently answers "no established gain". A judge reading
only the headline sees a lost criterion.

### 2. Dataset quality and originality

| Check | Status |
|---|---|
| Dataset released | PASS — HF dataset + Kaggle dataset, public |
| Provenance and licence audit | PASS — 93 % of Aksharantar excluded by source; table published |
| Originality | PASS — no generated rows; the join and the ambiguity rule are ours |
| Data card | PASS — HF dataset card renders; splits wording to be fixed |
| Row-count arithmetic explained | **FAIL** — 1,665 queries → 10,632 rows is not explained on the card |

### 3. Real-world applicability

| Check | Status |
|---|---|
| A named user and decision | PASS — search box / contact matching; answer or ask |
| A number a product can act on | PASS — abstention 0.866 coverage / 0.814 precision |
| Something a person can try in 60 s | **FAIL** — no demo, no Space, no notebook |

### 4. Technical implementation and platform use

| Check | Status |
|---|---|
| Adaptive Data | PASS — 10,632 rows uploaded, raw (passthrough) ingest, run id recorded |
| AutoScientist | PASS — run `3a3bb1f4…` succeeded, settings and outcome recorded |
| **Visualize** | **FAIL** — never used. The challenge names it in both the theme and the criteria |
| Settings and what each product contributed | PARTIAL — SUBMISSION.md has it; no Visualize section exists |

### 5. Open release quality

| Check | Status |
|---|---|
| Model on HF, public | PASS — https://huggingface.co/theundisputedgoat/naam-rerank |
| Model on Kaggle, public | PARTIAL — model shell public; weights upload in progress |
| Dataset on HF, public | PASS |
| Dataset on Kaggle, public | PASS |
| Model card with a runnable example | **FAIL** — card has a placeholder snippet, no runnable code |
| Reproducible from a clean clone | PASS — 90 tests, `REPRODUCE.md` |
| Licence consistent across repo, HF, Kaggle | PASS — model Apache-2.0, data "Other", code MIT |

## Submission form (from the FAQ: "What do I need to submit?")

> "Your final submission includes a brief description of your idea, your Kaggle
> link and your Hugging Face link. You can also add your project GitHub
> repository, social media post links and any additional URL."

| Field | Required | Ready |
|---|---|---|
| Brief description of the idea | yes | PASS — `SUBMISSION.md` |
| Kaggle link | yes | PARTIAL — dataset yes, model URL TBD |
| Hugging Face link | yes | PASS |
| GitHub repository | optional | PASS |
| Social media post links | optional | FAIL — no LinkedIn/X post exists |
| Any additional URL | optional | not planned |

Exact character limits, required-field order and whether the form previews links:
UNKNOWN ("Apex must paste" — only a logged-in user can open the form).

## Rules that constrain the work

- Individual participation; original work; third-party tools allowed under their
  licences. PASS — own code, public sources, stated licences.
- Open weights on **both** Kaggle and Hugging Face. PARTIAL, see above.
- Model card, documentation, reproducible results. PASS after the card fix.
- "No additional credits will be provided." ASSUMED: the credits already used are
  the budget; any further spend is a user decision.

## Not requirements, often mistaken for them

- Weekly challenges (most tokens + a LinkedIn post) are a **separate** activity
  and do not feed the final score. No weekly prize was won, and nothing in the
  final submission needs one.
- The page asks for a "new state-of-the-art benchmark" in the overview but the
  rules list no SOTA requirement. Treated as aspiration, not a gate.

## Gap list, in the order this repo will fix them

1. Criterion 1 is unmet on its face. Either find a real, pre-registered gain, or
   make the honest negative result the strongest possible story.
2. Visualize is named in the criteria and never used. Cheapest honest path: a
   read-only analysis session whose findings are cited in the docs.
3. No runnable demo. A Space with curated examples, including one failure.
4. Model card has no working code and a generic snippet.
5. Dataset card does not explain the row arithmetic, and the split wording does
   not match the upload.
6. No social post (optional field, but it is free reach and the organisers track
   it).
7. Kaggle model weights not yet verified.

## Apex must paste (pages only a logged-in user can open)

- The submission form itself: field names, character limits, required fields.
- Whether the form accepts multiple links in one field.
