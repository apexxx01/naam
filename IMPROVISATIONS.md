# IMPROVISATIONS

Ideas ranked by what a judge would pay for them. Cost is in my hours; credits are
Adaption credits. Status is DONE, DONE (unrequested), NEEDS APPROVAL, or SKIP.

## DONE

| Idea | Why it helps a judge | Hours | Status |
|---|---|---|---|
| Arm 5 fusion of retriever score and reranker probabilities, pre-registered | The only honest route to a CI-excluding-zero gain without new data | 3 | DONE (unrequested) — see `PREREGISTRATION_ARM5.md` |
| Kaggle demo kernel that runs the real checkpoint and the retriever side by side | Criterion 3 is unarguable once a judge can click and read a table | 1 | DONE — `apex001/naam-rerank-demo` |
| Failure case built into the demo (`sarnath`, no correct option) | Shows the model never abstains; honesty a judge cannot fake | 0.2 | DONE (unrequested) |
| Error analysis of the 44 vs 29 discordant rows | Turns "a wash" into "we know where each arm wins" | 1 | DONE (unrequested) — `scripts/error_analysis.py` |
| Challenge brief with PASS/FAIL/UNKNOWN per published criterion | Prevents building things the rules never asked for | 0.7 | DONE — `CHALLENGE_BRIEF.md` |
| Judge round 1 with a merged gap list ranked by points per hour | The fix order stops being a guess | 0.7 | DONE — `JUDGE_ROUND_1.md` |
| Runnable single-example script, tested against the training template | A card that runs is the cheapest credibility in the release | 0.5 | DONE — `examples/rerank_one.py` |
| Dataset card row arithmetic (1,329 × 8 = 10,632) and the real split | One of the two card gaps a judge found | 0.3 | DONE |
| Model card base-model reconciliation and `enable_thinking=False` warning | Two statements that disagreed with each other | 0.3 | DONE |
| Native-script row (`वाराणसी`) in the demo, beside the Latin row | Shows the limit stated in the submission instead of hiding it | 0.3 | DONE (unrequested) — demo v3 |
| Visualize session, every answer saved to `VISUALIZE_FINDINGS.md` | The one criterion the entry could not reach from a script | 1.5 | DONE — Apex ran the session 14 Dec |
| LinkedIn post draft and its live link recorded in the form file | The LinkedIn field is required, so the entry cannot save without it; the post is now published | 0.3 | DONE — post activity `7538971014672617472` |
| `FORM_FILL.md`: paste-ready value for every field on the real form | The form was seen at last; the text is cut to the fields it has, not to imagined ones | 0.4 | DONE (unrequested) — built from the 14 Dec screenshot |
| Record that the Visualize view loads 5,000 of 10,632 rows | A judge who opens Visualize will see 5,000; better that the entry says so first | 0.2 | DONE (unrequested) |

## NEEDS APPROVAL

| Idea | Why it helps | Hours | Credits | Risk | Ask |
|---|---|---|---|---|---|
| Second LoRA run with the 2B model at a lower target win rate | The first run missed its own 0.70 bar at 0.6537 | 4 | ~600–1,000 | New run, same 336 rows, same power limit; may still be a wash | Budget approval |


## SKIP, with the reason

| Idea | Why not |
|---|---|
| Grow the holdout to ~848 rows | Every clean query on the 167 holdout entities is already used. More rows need new entities, which means a v2 dataset and a retrain. Not reachable before 17 Dec. |
| Re-slice the holdout until the CI excludes zero | That is the exact failure mode the submission criticises. No. |
| Score arm 5 with several λ values and keep the best | Tuning on the holdout. The pre-registration fixes one λ from train rows only. |
| Use Expand to generate more rows | A rephrase rewrites the candidate lists the task is built on, and would make every published number incomparable. Already refused once, for the same reason. |
| Full Space with live CPU inference | A 2B fp16 model on 2 free CPU cores is slow and I cannot verify it from this machine. The Kaggle kernel does the same job on a GPU and I can read its logs. |
| A second entity-disjoint sealed set | Not honestly reachable: the query supply is exhausted, see above. |

## Post-hackathon directions

| Idea | Why |
|---|---|
| Dataset v2 with entity types beyond the current seven and an unattested-romanization slice | That slice is the real test, and it does not exist yet |
| Calibrated abstention with per-type thresholds | Companies and films behave differently; one threshold cannot be right for both |
| Distillation into a 0.6B model | If a 2B model only ties a retriever, a smaller one that ties it cheaply is the product answer |
| Serve the retriever, not the model | The honest production choice today: 0.753 free and instant, against 0.798 with a 4.5 GB dependency |
