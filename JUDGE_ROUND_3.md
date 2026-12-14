# Judge round 3

## Read this first

This is **not** an independent panel. No agent in this session can read a repo, so
round 3 is one process running three critic personas over the current files, the
same method as rounds 1 and 2. The scores are my own reading of this entry, and
they should be treated as a checklist, not as a forecast of the real judges.

State judged: 12 Dec 2026, after demo v3 (`cad5812`) and before the fixes listed
below. Scores are out of 100, five criteria at 20 each.

## Scores

| Criterion (20 each) | (a) Adaption's judge | (b) ML statistician | (c) Indic product judge |
|---|---|---|---|
| Measurable improvement over baseline | 16 | 14 | 13 |
| Dataset quality and originality | 17 | 15 | 17 |
| Real-world applicability and impact | 18 | 13 | 17 |
| Adaptive Data / AutoScientist / Visualize | 13 | 14 | 11 |
| Open release quality, HF + Kaggle | 18 | 17 | 17 |
| **Total /100** | **82** | **73** | **75** |

Average **76.7 / 100**. Round 1 was 61.7, round 2 was 73.0. Gain this round:
**+3.7**, so the improvement per round is now falling under the 3-point stop rule
from round 2 — the method has stopped finding big things, which is what a stop rule
is for.

The Visualize column did not move and cannot move without the user's login. That is
11–13 points of the 100 sitting behind a password.

## What each critic said

**(a) Adaption's judge.** "The demo now shows a Devanagari row and the model gets it
right while your own retriever fails. That reads as confidence, not as a sales
pitch. Two deductions: Visualize is still untouched, and the AutoScientist run
missed its own 0.70 target — you say so, but a judge scanning for a win sees a
0.6537 first."

**(b) ML statistician.** "Pre-registration, one shot, the ceiling written down
before the score, the score refusing to run out of order, per-language intervals,
power stated. This is better practice than most published papers on this task. The
finding is still 3 rows and p = 0.044 uncorrected for five arms, and you repeat that
everywhere, which is the only reason I am at 14 and not at 10."

**(c) Indic product judge.** "I ran the notebook. Four rows, one failure, one
Devanagari. I would still not ship this: no endpoint, no UI, no per-type threshold.
But I now know exactly what it does and does not do, which is rarer than a demo."

## Defects found this round, and the fix

| Rank | Defect | Where | Fixed |
|---|---|---|---|
| 1 | Arm 5 printed **twice** in the results table | `MODEL_CARD.md` | YES — duplicate row removed, re-uploaded to the Hub |
| 2 | "Four arms" in the approach, while five are scored | `SUBMISSION.md` | YES |
| 3 | "Five arms are reported" followed by a list of four | `README.md` | YES — arm 5 added |
| 4 | "the gate and the four arms were fixed before arm 4" | `MODEL_CARD.md` | YES — reworded, arm 5 pre-registration named |
| 5 | `CHALLENGE_BRIEF.md` still showed FAIL for a demo, a runnable card, row arithmetic and Kaggle weights, all since fixed | `CHALLENGE_BRIEF.md` | YES — rewritten to the 12 Dec state |
| 6 | No stated position on Visualize, so the omission looked like an oversight | `SUBMISSION.md` | YES — a plain line: not used, not claimed |
| 7 | Demo did not show the native-script limit it claims in prose | demo kernel | YES — demo v3, `COMPLETE`, verified from the log |

Ranks 1–4 are the kind of defect that costs points for carelessness, not for the
science. They were all found by reading the files against each other, which is
what this round is good for.

## Still open, and honest about why

| Item | Points | Why it is not done |
|---|---|---|
| Visualize, cited in the docs | 5–6 | Needs the user's Adaption login. No substitute exists |
| Social post (optional field) | 2 | User action |
| A served endpoint or UI | 2–3 | The Kaggle demo covers "can I try it"; a second surface adds little before 17 Dec |
| Per-type abstention thresholds | 1–2 | Needs a new measurement on train entities; it is a post-hackathon direction, not a 12 Dec change |

## Stop rule

Gain fell to +3.7, and every remaining gap needs the user or a new measurement. No
round 4. The next action that can raise the score is the user's Visualize session.
