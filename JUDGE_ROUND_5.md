# Judge round 5

Same method and the same caveat as rounds 1–4: no agent in this session can read a
repo, so this is one process running three critic personas. It is a checklist, not
an independent panel.

State judged: 14 Dec 2026, evening — the Visualize session (five questions, five
answers, six screenshots), `VISUALIZE_FINDINGS.md`, `scripts/visualize_crosscheck.py`
and its result file, and the submission, brief, pre-flight, results index and pitch
updated from them.

## Scores

| Criterion (20 each) | (a) Adaption's judge | (b) ML statistician | (c) Indic product judge |
|---|---|---|---|
| Measurable improvement over baseline | 16 | 14 | 13 |
| Dataset quality and originality | 17 | 16 | 17 |
| Real-world applicability and impact | 18 | 14 | 18 |
| Adaptive Data / AutoScientist / Visualize | 16 | 17 | 15 |
| Open release quality, HF + Kaggle | 17 | 17 | 17 |
| **Total /100** | **84** | **78** | **80** |

Average **80.7 / 100**. Round 4 was 79.0, a gain of **+1.7**.

Why not higher, and why not the 84–85 on the first row that round 4 predicted: the
prediction was for a session that existed. Now it does, and the session brought its
own limits with it. Visualize loads 5,000 of the 10,632 rows and has no language
column. Those are facts about the product, but a critic reads them as facts about
what was verified, so (b) and (c) do not get the full 5–6 that the omission cost.

## What moved, and why it is real

| Change | Judge who pays | Why it counts |
|---|---|---|
| Five Visualize answers, each quoted word for word, with the screenshot committed | (a), (c) | The criterion the challenge names is now met, and a judge can read the evidence without an Adaption login |
| "Completely uniform: all 5,000 rows contain exactly 6 candidate options" | (b), (c) | The six-option task is the whole training signal; this shows no row teaches a wrong answer slot |
| "No rows match" for a completion that is not a single digit | (b) | A clean-data result, obtained by asking for the failures |
| The entity-type chart: films 35.6 %, cities 32.0 % | (c) | It makes the shortlist's bias visible, and the entry now says the reranker should not be trusted on universities |
| `scripts/visualize_crosscheck.py`: every answer re-checked on all 10,632 rows | (b) | 5,000-row answers were checked against the whole file and all held; 63,792 option lines = 10,632 × 6 |
| The 5,000-row limit stated by the entry, before a judge finds it | (a), (b) | The one number in this round that could have been hidden and was not |
| The language split reported as unverifiable, with the reason | (b) | The upload has two columns; the claim is moved to where it belongs, the generator |

## Still open

| Item | Points | Blocker |
|---|---|---|
| Social post (optional form field) | 1–2 | Owner action |
| Per-type abstention thresholds | 1–2 | A new measurement; a post-hackathon direction, not a 14 Dec change |
| A served endpoint | 2–3 | The Kaggle demo already answers "can I try it" |
| A language column in the uploaded dataset | 1 | Would need a re-upload and a retrain to stay honest; not before 17 Dec |

## Honest ceiling

About **81** with the current artefacts. The remaining points are not in the files:
one needs the owner's form, one needs a measurement that cannot be made in three
days, and two would be padding.

## Stop rule

**Stop.** Gain is +1.7, below the 3-point threshold this repo has used since round 3.
No round 6. From here the work is the form.
