---
license: other
license_name: mixed-wikidata-cc0-and-aksharantar-clean-slice
language:
  - hi
  - ta
  - bn
  - mr
task_categories:
  - text-generation
size_categories:
  - 10K<n<100K
tags:
  - entity-linking
  - entity-resolution
  - transliteration
  - indic
---

# naam dataset card

Romanized Indic entity resolution: `(romanized name, Wikidata QID)` pairs, plus the
entity table they resolve against. Built from Wikidata labels/aliases joined to the
AI4Bharat Aksharantar romanization pairs, with a licence audit run **before** any join.

This card states what is in the dataset, what was excluded and why, and what is
missing. The audit is the point: the obvious build would have shipped rows that are
not ours to redistribute.

Code and the trained model are in the sibling release:
[github.com/apexxx01/naam](https://github.com/apexxx01/naam) and
[theundisputedgoat/naam-rerank](https://huggingface.co/theundisputedgoat/naam-rerank).

## Files in this release

| File | Rows | What |
|---|---|---|
| `entities.jsonl` | 16,246 | the entity table the queries resolve against |
| `queries.jsonl` | 1,665 | every joined query, before splitting |
| `train_sft.jsonl` | 10,632 | prompt/completion reranking rows, train entities only |
| `holdout_rerank.jsonl` | 336 | the sealed evaluation rows |
| `holdout_seal.json` | 1 | SHA-256 of the holdout file |
| `join_stats.json` | 1 | the join counters quoted above |

## Entity table

| Type | Entities | With an Indic-script label or alias |
|---|---|---|
| films | 4,000 | 2,702 |
| politicians | 4,000 | 3,179 |
| cricketers | 3,272 | 3,150 |
| companies | 2,187 | 762 |
| universities | 1,207 | 1,080 |
| districts | 826 | 825 |
| cities | 754 | 739 |
| **total** | **16,246** | **12,437** |

Built with a type allowlist crossed with "has an Indian link" (`P17`/`P27`/`P495`,
or `P106` occupation for people), paginated over **distinct items**, with surfaces
from both `skos:altLabel` and `rdfs:label` in `hi, ta, bn, kn, te, mr, ml, pa, gu,
or, as, ur`. Direct `P31` only where the subclass path times out.

Every type here was capped by page count rather than exhausted, so the table is a
sampled slice of these types, not a mirror of Wikidata.

## Licence audit of Aksharantar

Aksharantar's files carry per-pair source labels. Sources whose redistribution or
training terms are unclear are excluded **by name**, before the join:

| Lang | Pairs scanned | Clean | Blocked | Clean share |
|---|---|---|---|---|
| hin | 1,315,624 | 300,703 | 1,014,921 | 22.9% |
| ben | 1,256,870 | 133,376 | 1,123,494 | 10.6% |
| tam | 3,251,225 | 41,776 | 3,209,449 | 1.3% |
| mar | 1,472,584 | 34,265 | 1,438,319 | 2.3% |
| **total** | **7,296,303** | **510,120** | **6,786,183** | **7.0%** |

Blocked, summed over the four languages: `IndicCorp` 6,491,376 (CC BY-NC family),
`Dakshina` 242,662 (CC BY-SA, evaluation use only), `Wikidata` 52,145
(CC BY-SA share-alike). Clean: `Samanantar`, `AK-Freq`, `AK-NEI`, `AK-NEF`, and
the undisclosed label `Existing`.

**93% of Aksharantar is excluded under this reading.** Tamil is the extreme case:
3.21M of 3.25M pairs are IndicCorp, so the Tamil slice is 1.3% usable. That is a
result about the release, not about Tamil.

`Existing` (131,773 Hindi pairs, 1,918 Marathi, 5,478 Bengali, 1,545 Tamil) is a
source label with no upstream attribution in the release. It is treated as
**pending legal review**, not as clean by default. If it is dropped, the Hindi clean
pool falls from 300,703 to 168,930.

## Query set

| | |
|---|---|
| Pairs joined | 510,120 clean pairs |
| Matched to an entity alias | 2,586 |
| Queries written | 1,665 |
| Distinct entities covered | 834 |
| Mean queries per entity | 2.0 |
| Ambiguous roman forms dropped | 72 |

Join is exact on the **native script** side only: a native label or alias of an
entity, matched to a native column of a pair. The romanized column then becomes a
query whose gold answer is that QID.

### How 1,665 queries become 10,632 training rows

Each query is turned into a six-option shortlist repeatedly, with a fresh draw of
five distractors each time: `10,632 rows = 1,329 train-entity queries × 8
shortlists`. The five distractors are taken from the retriever's own top-50 for
that query (the hard cases, not random noise) and the gold entity is always one of
the six options, at a shuffled position. Rows whose prompt and answer repeat
exactly are dropped. The 336 rows that are not training rows are the sealed
holdout: `336 rows = 336 holdout-entity queries × 1 shortlist`, built the same way
but with the top-five retriever distractors taken in rank order and no shuffling,
so the sealed set is deterministic and re-derives to the same SHA-256. 1,329 + 336
= 1,665, and 667 + 167 = 834 entities: every query is used exactly once, either
to train or to test.

Two honesty rules are enforced in code, not prose:

* Latin-only native forms are skipped, so the English label cannot sneak into the
  query distribution and inflate every score.
* A roman string that points at more than one entity is **dropped**, not resolved.
  Those 72 cases are hard cases, not labels.

## What is not in this dataset

* **No natural "unattested romanization" slice.** Every real query's roman spelling
  comes from Aksharantar, so it is attested by construction. A hard slice would need
  roman spellings that no dictionary contains, or a perturbed-spelling slice, and
  that slice does not exist yet. Any synthetic spelling variants will be labelled
  synthetic and reported separately from the natural slice.
* **No generated rows.** Nothing here was produced by an LLM or by augmentation.
  Rows are pairs taken from a real corpus and joined to a real entity table.
* **No hidden or extra split.** The split *is* in the files, and it is the only
  one: `train_sft.jsonl` (667 entities, 1,329 queries, 10,632 rows) and
  `holdout_rerank.jsonl` (167 entities, 336 rows, with `holdout_seal.json` holding
  its SHA-256). A second, differently seeded splitting is not shipped, because a
  published alternative split would be one more place for a score to be chosen
  after the fact.
* **One field that looks like a split and is not.** `queries.jsonl` carries a
  `split` column (`train` / `test` / `valid`). It comes from the upstream
  Aksharantar pair and has nothing to do with the entity-disjoint split used for
  training and evaluation. Ignore it; use the two files above.

## Rebuilding

```bash
make data-wikidata     # entity table, cached per block
make data-langs        # download + audit + export hin/ben/tam/mar
make pairs-all         # union the clean pairs
make join              # join to entities -> data/processed/queries.jsonl
make eval              # metrics on whatever query file is passed
```

The raw downloads (~197 MB of zips) and the 510k-row clean pair set (56 MB) are
**not in git**; the commands above regenerate them. Downloads are only from the
public Aksharantar release and the Wikidata Query Service.
