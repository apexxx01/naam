# Pre-registration: arm 5, retriever + reranker fusion

Written **before** arm 5 is scored, and committed before the sealed holdout is
read for it. If the result is a wash, this file stays as written and the wash is
reported. Nothing here may be edited after the first holdout score exists.

Date: 11 Dec 2026.

## Why another arm

Arm 4 (the tuned reranker) scores 0.7976 and arm 2 (the deterministic retriever)
scores 0.7530 on the same 336 sealed rows, but the paired CI is −0.0060…0.0982,
so the pre-registered gate ("CI excludes zero") was not cleared. The two arms
disagree on 73 rows, 44 of them in the model's favour. A fusion can only help if
those disagreements carry information about which arm to trust on a given row.

## The model, stated fully

For each row (one query, six options):

1. **Model term.** One forward pass with the chat template and
   `enable_thinking=False`. The logits at the first reply position over the six
   number tokens `"1"…"6"` give `log p_model(option)` after a softmax over those
   six values only. No sampling, no second pass, no prompt change.
2. **Retriever term.** `s_ret(option)` is the score the deterministic retriever
   already assigns that entity for this query (exact 1.0, phonetic 0.92, fuzzy
   0.85 × `SequenceMatcher` ratio; a surface score of 0.0 if the entity has no
   matching surface at all). This is arm 2's own number, not a new one.
3. **Fusion.** `score(option) = log p_model(option) + λ · s_ret(option)`, and the
   answer is the argmax. λ = 0 reproduces arm 4 exactly; large λ approaches arm 2.

## What is fitted, and on what

One scalar, λ, from the grid `{0, 0.5, 1, 2, 4, 8, 16, 32}`.

- Fitted on **train entities only**, one shortlist per train query (1,329 rows),
  never on the sealed holdout.
- Selected by top-1 accuracy. Ties go to the **smaller** λ, so a gain cannot come
  from the retriever by accident.
- Reported with **5-fold, entity-disjoint cross-validation inside the train
  split** as well as the in-sample number, so the reader can see how much of the
  selection is memorisation. If the CV curve is flat, that is reported as flat.

## Amendment 1, written before the holdout was scored for this arm

Added after the λ selection ran on train rows and **before** any arm-5 holdout
score existed. It changes no rule; it records what the selection found, because
the finding is itself evidence.

| λ | 0 | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|---|---|
| in-sample accuracy | 0.9985 | 0.9985 | 0.9985 | 0.9992 | 0.9992 | 0.9992 | 0.9985 | 0.9684 |
| entity-disjoint CV | 0.9985 | 0.9985 | 0.9985 | 0.9992 | 0.9992 | 0.9992 | 0.9985 | 0.9684 |

**Ceiling effect.** At λ = 0 the model already scores 0.9985 on the 1,329 train
rows it was trained on, so the curve has almost no room to separate λ values and
the "best" λ (2.0) is a 1-row tie-break. The entity-disjoint CV does not help:
the folds hold out entities, but the prompts are ones the model already saw.

Two consequences, both stated before seeing the holdout:

1. The arm is scored exactly as pre-registered, with λ = 2.0, and the ceiling is
   reported next to the result. It is **not** a well-fitted weight.
2. The ceiling is evidence about the model, not about the fusion: 0.9985 on train
   rows against 0.7976 on unseen entities is a memorisation gap of ~20 points.
   That is the most likely reason a 2B model on 10,632 rows only ties a retriever.

## What is scored, and how often

The 336-row sealed holdout, **once**, with the λ fixed by the rule above and no
further choices. Reported:

- top-1 accuracy, paired bootstrap CI and exact McNemar **against arm 2** (the
  gate) and **against arm 4** (does fusion beat the plain reranker?);
- unparsable replies, if any (there should be none: nothing is generated as text);
- every figure next to the arm 4 numbers already published.

## What would count as a win

`beats_arm2` = the paired CI's lower bound above zero. Anything else is reported
as "no established gain", exactly as arm 4 was.

## Known weaknesses, stated before the result

- λ is fitted on rows the model trained on, so the in-sample curve is optimistic.
  The CV number is the honest one for selection quality.
- The number tokens `"1"…"6"` may not each be a single token; if any is not, the
  fusion uses the model's greedy reply for that row instead, and the count of such
  rows is reported.
- A fusion cannot fix a row where both signals are wrong, which is most of the
  retriever's remaining 29 wins over the model.
