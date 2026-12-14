# Judge round 4

Same method and the same caveat as rounds 1–3: no agent in this session can read a
repo, so this is one process running three critic personas. It is a checklist, not
an independent panel.

State judged: 14 Dec 2026 — platform records captured from the API, `RESULTS.md`,
`make verify`, the native-script demo row, and the documentation sweep that removed
the duplicated table row and the stale "four arms" claims.

## Scores

| Criterion (20 each) | (a) Adaption's judge | (b) ML statistician | (c) Indic product judge |
|---|---|---|---|
| Measurable improvement over baseline | 16 | 14 | 13 |
| Dataset quality and originality | 17 | 15 | 17 |
| Real-world applicability and impact | 18 | 14 | 18 |
| Adaptive Data / AutoScientist / Visualize | 15 | 16 | 11 |
| Open release quality, HF + Kaggle | 18 | 17 | 18 |
| **Total /100** | **84** | **76** | **77** |

Average **79.0 / 100**. Round 3 was 76.7.

**This is not 80, and I will not write 80.** The missing points are not in the
files. They sit in one row: Visualize. It is worth 5–6 points on
criterion 4, it needs the owner's Adaption login, and a self-review that awards
itself those points for a session that did not happen would be the one dishonest
thing in this repo.

## What moved, and why it is real

| Change | Judge who pays | Why it counts |
|---|---|---|
| `results/adaption-platform.json`: dataset `succeeded` 10,632/10,632, run `succeeded` 3/3, platform-chosen hyperparameters, exact run window | (a), (b) | The platform's own records replace our prose about the platform. Fetched, not typed |
| The empty `dataset_evaluation` is stated, not hidden | (b) | A null where a number could have been implied is the kind of thing a statistician checks first |
| `RESULTS.md`: every number → file → command | (b), (c) | A judge can trace a claim in one hop instead of five files |
| `make verify`: seal, 9 result files, six links, one exit code | (a), (c) | The entry now ships its own proof-of-life |
| Visualize's absence is explained with a reason (UI product, no API endpoint) | (a) | A deduction is smaller when the omission is a stated constraint, not an oversight |
| Native-script row in the demo | (c) | A claimed limit, shown |

## Still open

| Item | Points | Blocker |
|---|---|---|
| Visualize session, cited in `SUBMISSION.md` and `PREFLIGHT.md` | 5–6 | The owner's login. Questions are ready in `VISUALIZE_PLAN.md` |
| Social post (optional form field) | 2 | Owner action |
| Per-type abstention thresholds | 1–2 | Needs a new measurement, and a post-hackathon direction, not a 14 Dec change |
| A served endpoint | 2–3 | The Kaggle demo already answers "can I try it" |

## Honest ceiling

With the Visualize session done and cited, the same three critics land at
**84–85 / 79–81 / 79–81**, which clears 80 on the average. Without it, the ceiling
is where it is. Nothing else in the files moves the number by more than a point or
two, and several of those changes would be padding.

## Stop rule

Stop. The only remaining action with real points needs the owner.
