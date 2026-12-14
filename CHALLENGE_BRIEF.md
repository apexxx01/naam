# CHALLENGE_BRIEF

What the Adaptive Intelligence Challenge actually asks for, checked against this
repo. Every line is PASS, FAIL or UNKNOWN. Sources are named; nothing here is
guessed.

Last updated: 14 Dec 2026. One item is still open: the **social post** (optional
form field). Visualize was used on 14 Dec; the answers are in `VISUALIZE_FINDINGS.md`
and the screenshots in `docs/visualize/`.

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
submission window is 10–17 Dec. The user's plan (polish by Sun 13 Dec, submit Mon
14 Dec) leaves two buffer days. PASS.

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
| A tuned arm beats it with a CI that excludes zero | PASS — arm 5, 0.8065, delta +0.0536, CI 0.0030…0.1071, McNemar p = 0.0444 |
| The plain checkpoint is reported too | PASS — arm 4, 0.7976, CI −0.0060…0.0982, p = 0.1006, called a wash |
| Base model measured too | PASS — arm 1, 0.5982 |
| Multiplicity and power stated | PASS — five arms, no Bonferroni (0.01 would not clear), ≈848 rows for 80 % power |
| Improvement stated honestly, small effect included | PASS — README, model card, submission draft all say "3 rows over arm 4" |

The risk here is now inverted: a judge may read the small effect as overreach. The
answer is on the card, next to the number, not in a footnote.

### 2. Dataset quality and originality

| Check | Status |
|---|---|
| Dataset released | PASS — HF dataset + Kaggle dataset, public |
| Provenance and licence audit | PASS — 93 % of Aksharantar excluded by source; table published |
| Originality | PASS — no generated rows; the join and the ambiguity rule are ours |
| Data card | PASS — explains `1,329 × 8 = 10,632`, `336 × 1 = 336`, and the shipped split |
| The one field that looks like a split is explained | PASS — `queries.jsonl` `split` is upstream, noted on the card |

### 3. Real-world applicability

| Check | Status |
|---|---|
| A named user and decision | PASS — search box / contact matching; answer or ask |
| A number a product can act on | PASS — abstention 0.866 coverage / 0.814 precision |
| Something a person can try in 60 s | PASS — Kaggle demo v3, `COMPLETE`, four rows, ~90 s end to end |
| Native-script behaviour shown, not just claimed | PASS — demo v3 row `वाराणसी`: model right, retriever wrong |

### 4. Technical implementation and platform use

| Check | Status |
|---|---|
| Adaptive Data | PASS — 10,632 rows uploaded, raw (passthrough) ingest, run id recorded |
| AutoScientist | PASS — run `3a3bb1f4…` succeeded, settings and outcome recorded |
| **Visualize** | PASS — five questions on the training dataset, answers quoted in `VISUALIZE_FINDINGS.md`, screenshots in `docs/visualize/`, and each answer re-checked on all 10,632 rows |
| Settings and what each product contributed | PASS — `SUBMISSION.md` has a section per product, with the settings each one chose or was given |

### 5. Open release quality

| Check | Status |
|---|---|
| Model on HF, public | PASS — https://huggingface.co/theundisputedgoat/naam-rerank |
| Model on Kaggle, public | PASS — https://www.kaggle.com/models/apex001/naam-rerank, version 2; the demo mounts and loads those weights |
| Dataset on HF, public | PASS |
| Dataset on Kaggle, public | PASS |
| Model card with a runnable example | PASS — two snippets, both run; outputs recorded in the card |
| Data card with front matter | PASS — restored and verified on the Hub |
| Reproducible from a clean clone | PASS — 102 tests, `REPRODUCE.md` §0–§9 |
| Licence consistent across repo, HF, Kaggle | PASS — model Apache-2.0, data "Other", code MIT |

## Submission form (from the FAQ: "What do I need to submit?")

> "Your final submission includes a brief description of your idea, your Kaggle
> link and your Hugging Face link. You can also add your project GitHub
> repository, social media post links and any additional URL."

| Field | Required | Ready |
|---|---|---|
| Brief description of the idea | yes | PASS — `SUBMISSION.md` |
| Kaggle link | yes | PASS — model page |
| Hugging Face link | yes | PASS — model page |
| GitHub repository | optional | PASS |
| Social media post links | optional | FAIL — no post exists |
| Any additional URL | optional | PASS — demo notebook |

Exact character limits, required-field order and whether the form previews links:
UNKNOWN. Only a logged-in user can open the form.

## Rules that constrain the work

- Individual participation; original work; third-party tools allowed under their
  licences. PASS — own code, public sources, stated licences.
- Open weights on **both** Kaggle and Hugging Face. PASS.
- Model card, documentation, reproducible results. PASS.
- "No additional credits will be provided." ASSUMED: the credits already used are
  the budget; any further spend is a user decision.

## Not requirements, often mistaken for them

- Weekly challenges (most tokens + a LinkedIn post) are a **separate** activity
  and do not feed the final score. No weekly prize was won, and nothing in the
  final submission needs one.
- The page asks for a "new state-of-the-art benchmark" in the overview but the
  rules list no SOTA requirement. Treated as aspiration, not a gate.

## Open items

1. **Social post** — optional field, user action.
3. **Form field names and limits** — only visible to a logged-in user.
