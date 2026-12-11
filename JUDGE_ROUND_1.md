# Judge round 1 — before the fixes

**How this round was produced, stated honestly.** The plan called for three
independent judge subagents. This session has no agent that can read the repo —
only a web researcher — so the three passes below were run by the same process,
one persona at a time, reading only what a judge sees (`README.md`,
`MODEL_CARD.md`, `DATA_CARD.md`, `SUBMISSION.md`, `REPRODUCE.md`, the public HF
and Kaggle pages) and scoring against the published criteria. The personas were
kept apart in the scoring, but they are **not** independent observers. Treat the
absolute numbers as a self-assessment and the gap list as the useful part.

Criteria and weights: the event page lists five criteria and **no weights**, so
each is scored out of 20.

State judged: commit `f6a0eac` (cards fixed, Kaggle model link live, no demo, no
Visualize use, result still a wash).

## Scores

| Criterion (20 each) | (a) Adaption's judge | (b) ML statistician | (c) Indic product judge |
|---|---|---|---|
| Measurable improvement over baseline | 8 | 12 | 8 |
| Dataset quality and originality | 16 | 14 | 15 |
| Real-world applicability and impact | 13 | 11 | 12 |
| Adaptive Data / AutoScientist / Visualize | 12 | 13 | 10 |
| Open release quality, HF + Kaggle | 15 | 14 | 12 |
| **Total /100** | **64** | **64** | **57** |

Average: **61.7 / 100**.

## What each judge would say first

**(a) Adaption's judge.** "You built the platform story properly — run id,
settings, why Expand was refused — and then told me your model does not beat the
baseline. Criterion one is the headline criterion and you lose it on purpose. The
honesty earns respect; it does not earn the points. Also: Visualize is named in
the rules and in the theme, and your submission never mentions it."

**(b) The statistician.** "Best part of this entry is the pre-registered paired
design, and the fact that a wash is printed as a wash. Worst part is that the
holdout is 336 rows and the entry keeps explaining that instead of fixing it. The
training run also missed its own target win rate (0.6537 against 0.70) and nobody
claims that as a cause. `p = 0.1006` is not a near miss; it is a null."

**(c) The Indic product judge.** "I understand the problem in one line, which is
rare. Then I cannot try it. There is no Space, no notebook, no button. The
abstention number — the only number a product can act on — is buried in section
four. And 'Romanization only' limits the audience to people who already type names
in Latin letters."

## Top 10 weaknesses, ranked by points lost

| # | Weakness | Judge | Points lost (est.) |
|---|---|---|---|
| 1 | Headline result is a wash: no criterion-1 pass | a, b, c | 12 |
| 2 | Visualize never used, though named in the rules | a, c | 6 |
| 3 | No runnable demo — a judge cannot try anything | c, a | 6 |
| 4 | Abstention (the usable number) is buried, not led with | c | 3 |
| 5 | Holdout is 336 rows; power argument repeated instead of addressed | b | 4 |
| 6 | Training run missed its target (0.6537 vs 0.70) with no analysis | b | 3 |
| 7 | Kaggle model release is new, unverified from a judge's side | a | 2 |
| 8 | No social post; organisers track them | a | 2 |
| 9 | Latin-script only; no native-script path in the demo or the pitch | c | 3 |
| 10 | Dense documents: no one-screen summary of what was learned | c | 2 |

## The single most embarrassing thing

The entry's strongest asset is a number it does not let a judge act on: a reranker
that answers 79.8 % of shortlists, and an abstention rule that covers 86.6 % of
queries at 81.4 % precision — with **no way to run either one** from the
submission page. The second most embarrassing is that "Visualize" appears in the
rules and zero times in the repo.

## Merged gap list, ranked by expected points per hour

| Rank | Fix | Points | Hours | Points/hour |
|---|---|---|---|---|
| 1 | A real, pre-registered improvement attempt (arm 5 fusion) | 8–12 | 3 | ~3.3 |
| 2 | Runnable demo on Kaggle, plus a link a judge can click | 6 | 1 | 6.0 |
| 3 | Lead with abstention: top-of-card "answer or ask" framing | 3 | 0.5 | 6.0 |
| 4 | Visualize: one honest analysis session, cited in the docs | 6 | 1.5 + awaiting user login | 4.0 |
| 5 | Error analysis of the 44 vs 29 discordant rows, with examples | 3 | 1 | 3.0 |
| 6 | Per-language results, wins and losses, in the card | 2 | 1 | 2.0 |
| 7 | One-screen "what we learned" summary at the top of the README | 2 | 0.5 | 4.0 |
| 8 | Social post (LinkedIn/X) — optional field, free reach | 2 | 0.2 (user) | — |
| 9 | Native-script path: one demo row, honest about arm 3's 0.348 | 1 | 0.5 | 2.0 |

Ordering below follows this table, not the order in the request.
