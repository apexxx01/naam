# Visualize findings

Five questions asked of the dataset in Adaption's Visualize, answered by the
product, quoted below word for word, then checked against the whole file with
`scripts/visualize_crosscheck.py`. Screenshots in `docs/visualize/`.

Session run by Apex on Adaption, 14 Dec 2026. Dataset `naam-rerank-train-raw2`,
id `abfac43a-f0d5-4fa9-bb3b-29e80fde1895`. Answers are quoted from the product.
Where an answer conflicts with our own record, both are printed.

## Q1. "How are the rows split across the four languages?"

**Result: cannot verify.** The answer:

> The dataset has 5,000 rows, but no language field — the prompts are all written
> in English and only contain Romanized names. Therefore, the language split
> cannot be verified directly from the available columns.

This matches the file we uploaded: two columns only, `prompt` and `completion`.
A language split is a property of our generator (`data/processed/queries.jsonl`
carries the language tag), not of the uploaded two-column file. The entry must
not claim that the platform verified the split.

## Q1b. "Does this view use all 10,632 rows, or only a sample of 5,000?"

**Result: 5,000 rows, and Visualize reports that as the full view.** The answer:

> This view uses 5,000 rows, not all 10,632. All 5,000 rows have values in both
> `original_prompt` and `original_completion`. So 5,632 rows are not included in
> the current source view. This is the full loaded view — not merely a sample
> drawn from a 10,632-row table.

Conflict, recorded as-is: the platform's own dataset record says 10,632 of 10,632
rows `succeeded` (`results/adaption-platform.json`), and the training run used the
dataset. Visualize, by contrast, loads 5,000 rows. So the Visualize answers describe
47 % of the training rows, not all of them.

This has one consequence for the submission: no Visualize number may be described
as covering the whole dataset.

## Q2. "Do the prompts have a consistent instruction style?"

**Result: yes, one template.** The answer:

> Yes. All 5,000 prompts use one consistent instruction template: 1. the same
> entity-linking task instruction 2. a `Query:` line 3. a `Candidates:` heading
> 4. exactly six numbered candidates 5. the same closing instruction: "Reply with
> the option number only." Every prompt has 10 lines, and masking the query and
> candidate contents leaves one unique template. Prompt lengths vary from 318 to
> 528 characters, but that reflects the variable names and candidate descriptions
> — not differences in instruction style.

This is the answer the entry needed: the task the model was trained on is the same
task every row, with exactly six options.

## Q3. "What is the distribution of the number of candidate options per row?"

**Result: perfectly uniform, six in every row.** The answer:

> The distribution is completely uniform: all 5,000 rows (100 %) contain exactly 6
> candidate options, numbered 1 through 6. There are no rows with missing, fewer,
> extra, or misnumbered options, so there is no meaningful variation to plot.

Cross-checked on all 10,632 rows: six options in every row, option lines 63,792.

## Q4. "Which entity types appear most often in the candidate lists?"

**Result: films, then cities; together about two-thirds.** The answer, with the bar
chart `Entity types in candidate lists` (subtitle: "Films and cities appear most
often, together making up about two-thirds of all candidates"):

> Films appear most often, with 10,672 of 30,000 candidate slots (35.57 %), followed
> by cities with 9,587 (31.96 %). Together, they make up about two-thirds of all
> candidates and occur in more than four-fifths of the 5,000 candidate lists. The
> remaining five entity types are much less frequent: universities are the rarest,
> accounting for 517 candidates (1.72 %).

30,000 slots is `5,000 × 6`, so the percentage base is the view size, not the file.
Cross-check on all 10,632 rows (63,792 option lines): films 22,846 (35.8 %), cities
20,182 (31.6 %), companies 5,782 (9.1 %), cricketers 5,763 (9.0 %), politicians
5,183 (8.1 %), districts 2,957 (4.6 %), universities 1,079 (1.7 %). The same shape.

## Q5. "Show rows where the completion is not a single digit."

**Result: no rows match, and that is the good answer.** The answer:

> No rows match. All 5,000 `original_completion` values are single digits from 1 to
> 6, with no missing or malformed values.

Cross-checked on all 10,632 rows: completions are 1 to 6 only, between 1,725 and
1,865 rows each. No other value exists in the file.

## The screenshots

Six images, saved from the session and committed, so a judge can read the answers
without a login:

| File | What it shows |
|---|---|
| `docs/visualize/00-session-start.webp` | Visualize open on `naam-rerank-train-raw2`, before the first question |
| `docs/visualize/01-language-split.webp` | Q1: no language column, so the split cannot be verified |
| `docs/visualize/02-one-template.webp` | Q2: one template, 10 lines, six options, 318–528 characters |
| `docs/visualize/03-six-options.webp` | Q3: six options in all 5,000 rows, nothing else |
| `docs/visualize/04-entity-types.webp` | Q4: the bar chart, films 35.6 % then cities 31.96 % |
| `docs/visualize/05-single-digit.webp` | Q5: no rows with a malformed completion |

Names inside the screenshots are the browser's own tabs and are not part of the
analysis.

## Cross-checks against the local file

`scripts/visualize_crosscheck.py` reads all 10,632 rows and prints the same facts,
so a number from the 5,000-row Visualize view can be checked against the whole
training file. Output: `results/visualize-crosscheck.json`.

| Fact | Visualize (5,000 rows) | Whole file (10,632 rows) | Agrees |
|---|---|---|---|
| prompt length | 318 to 528 characters | 318 to 528 characters | yes |
| lines per prompt | 10 | 10 in all 10,632 | yes |
| options per row | exactly six | six in all 10,632 | yes |
| distinct templates | one | one | yes |
| both columns filled | 5,000 of 5,000 | 10,632 of 10,632 | yes |

The six option lines are confirmed by arithmetic: 63,792 option lines in the file,
and `10,632 × 6 = 63,792`.

Entity types over the whole file: films 22,846, cities 20,182, companies 5,782,
cricketers 5,763, politicians 5,183, districts 2,957, universities 1,079. Seven
types, as the entry states.

Completion values are single digits only: 1 to 6, between 1,725 and 1,865 rows each.
