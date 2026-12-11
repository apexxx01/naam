# Judge round 2

Same method and the same caveat as round 1: no agent in this session can read the
repo, so these are three persona passes run by one process, not independent
observers. The judges were given only the current files, and no earlier score.

State judged: after arm 5 was scored and the demo verified (commits `ab5653d` and
the per-language and REPRODUCE additions on top of it).

## Scores

| Criterion (20 each) | (a) Adaption's judge | (b) ML statistician | (c) Indic product judge |
|---|---|---|---|
| Measurable improvement over baseline | 15 | 13 | 12 |
| Dataset quality and originality | 16 | 14 | 16 |
| Real-world applicability and impact | 17 | 12 | 16 |
| Adaptive Data / AutoScientist / Visualize | 13 | 14 | 11 |
| Open release quality, HF + Kaggle | 18 | 16 | 16 |
| **Total /100** | **79** | **69** | **71** |

Average: **73.0 / 100**. Round 1 was 61.7. Gain: **+11.3**.

## What changed for each judge

**(a)** "Now there is a cleared gate and a demo I can run. I still subtract five
points for Visualize — it is in the rules, in the theme and in the FAQ, and your
repo does not mention it. And I will notice that the arm that clears the gate is
three rows better than the arm that did not."

**(b)** "The good: pre-registration, one shot, the ceiling effect disclosed before
the score, per-language intervals, and a scorer that refuses to run out of order.
The bad: five arms and an uncorrected p = 0.044 on 336 rows. That is a result to
report, not a result to build a claim on. Your own card says this; I am agreeing
with it, not attacking it."

**(c)** "I clicked the demo and it printed a table in under a minute, including a
row where the model was wrong. That is more than most hackathon entries give me. I
still cannot use this in a product: no endpoint, no UI, and every query is Latin
script."

## Remaining gaps, ranked by expected points per hour

| Rank | Fix | Points | Hours | Notes |
|---|---|---|---|---|
| 1 | Visualize session, cited in the docs | 5–6 | 1.5 | Needs the user's Adaption login; nothing else can substitute |
| 2 | A tiny served endpoint or UI a judge can poke | 2–3 | 2 | Not worth it against the Kaggle demo, unless there is spare time |
| 3 | Social post (optional form field, free reach) | 2 | 0.2 | User action |
| 4 | Native-script row in the demo, honest about arm 3 | 1–2 | 0.5 | Cheap, widens the audience |
| 5 | One-page "what we learned" PDF or artifact | 1 | 1 | Nice, not a criterion |

## The single most embarrassing thing, round 2

The entry's weakest criterion is now a product the organisers named three times
and the entry never opened. Every other gap has an answer; that one has a login
prompt.

## Stop rule

Gain is +11.3, above the 3-point threshold, so round 3 runs after the Visualize
work lands (or at Sunday evening, whichever comes first).
