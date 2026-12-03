# naam

Romanized Indic entity resolution: given a name as people actually type it (`sachan`, `vaaranasi`, `zomato`), resolve it to a Wikidata entity — or abstain.

Adaptive Intelligence Challenge entry.

## Status

Phase 3 scaffold. The harness and the **deterministic baseline** exist; nothing is trained yet and no platform credits have been spent. SOTA-style claims do not belong in this repo until `results/` contains a measured number.

## Why the baseline exists first

The entry's credibility rests on beating the dumb solution, not the zero-shot model. Four arms are reported for every metric:

1. base model, zero-shot
2. **deterministic retriever** (this repo) — normalised alias index + phonetic skeleton + fuzzy match
3. transliterate-then-match
4. our tuned model

If arm 4 does not beat arm 2 with a CI that excludes zero, the honest result is "no gain" and the card says so.

## Run

```bash
make test     # unit tests + fixture smoke eval
make eval     # baseline metrics on the fixtures
```

Stdlib only for the harness — no dependency install required to reproduce a number.
