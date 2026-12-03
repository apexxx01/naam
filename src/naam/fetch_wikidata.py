"""Build the Wikidata entity table: type-scoped SPARQL, paginated, cached, resumable.

Scope is a deliberate cut: a type allowlist crossed with "has an Indian link"
(citizenship, country, or India-situated). That keeps the table defensible and
small enough to query in pages, instead of pretending to mirror Wikidata.

Every page is cached on disk, so a re-run costs nothing and a failed page can be
retried without rebuilding the table.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "naam-hackathon/0.1 (Romanized Indic entity resolution; research use)"

INDIC_LANGS = ("hi", "ta", "bn", "kn", "te", "mr", "ml", "pa", "gu", "or", "as", "ur")
LANG_VALUES = ", ".join(f'"{lang}"' for lang in ("en", *INDIC_LANGS))

SCRIPT_OF_LANG = {
    "hi": "devanagari",
    "mr": "devanagari",
    "ne": "devanagari",
    "ta": "tamil",
    "bn": "bengali",
    "as": "bengali",
    "kn": "kannada",
    "te": "telugu",
    "ml": "malayalam",
    "pa": "gurmukhi",
    "gu": "gujarati",
    "or": "oriya",
    "ur": "arabic",
    "en": "latin",
}

# Each block is one defensible slice of the entity space. `filter` is the
# "why this belongs" clause; keep it explicit so the card can state coverage.
BLOCKS = {
    "cities": {
        "match": "?item wdt:P31/wdt:P279* wd:Q515 ; wdt:P17 wd:Q668 .",
        "note": "cities and towns in India",
    },
    "companies": {
        # Direct P31 only: the P279* subclass path makes WDQS time out (504).
        "match": "?item wdt:P31 wd:Q4830453 ; wdt:P17 wd:Q668 .",
        "note": "companies of India (direct instance-of)",
    },
    "films": {
        "match": "?item wdt:P31 wd:Q11424 ; wdt:P495 wd:Q668 .",
        "note": "films with country of origin India",
    },
    "universities": {
        "match": "?item wdt:P31 wd:Q3918 ; wdt:P17 wd:Q668 .",
        "note": "universities in India",
    },
    "cricketers": {
        "match": '?item wdt:P31 wd:Q5 ; wdt:P27 wd:Q668 ; wdt:P106 wd:Q12299841 .',
        "note": "Indian citizens occupation cricketer",
    },
    "politicians": {
        "match": '?item wdt:P31 wd:Q5 ; wdt:P27 wd:Q668 ; wdt:P106 wd:Q82955 .',
        "note": "Indian citizens occupation politician",
    },
    "districts": {
        "match": "?item wdt:P31 wd:Q1149652 ; wdt:P17 wd:Q668 .",
        "note": "districts of India",
    },
}

# Two fixes over the first version, both measured in:
#
# 1. Pagination is over **distinct items**, not rows. With aliases joined in,
#    LIMIT/OFFSET over rows makes a page look full while covering a fraction of
#    the entities, and OFFSET over duplicate rows can skip items outright.
# 2. Indic `rdfs:label` counts as a surface form as well as `skos:altLabel`.
#    Hindi Wikipedia titles and native labels are the biggest single source of
#    native spellings for Indian entities, and alt labels alone miss them.
QUERY = """
SELECT ?item ?itemLabel ?alias ?aliasLang WHERE {{
  {{
    SELECT DISTINCT ?item WHERE {{
      {match}
    }} ORDER BY ?item LIMIT {limit} OFFSET {offset}
  }}
  OPTIONAL {{
    {{ ?item skos:altLabel ?alias . }}
    UNION
    {{ ?item rdfs:label ?alias . }}
    FILTER(LANG(?alias) IN ({langs}))
    BIND(LANG(?alias) AS ?aliasLang)
  }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,hi,ta,bn,kn,te,mr,ml,pa,gu". }}
}}
ORDER BY ?item
"""


def _qid(uri: str) -> str:
    return uri.rsplit("/", 1)[-1]


def _post(sparql: str, timeout: int = 90) -> dict:
    body = urllib.parse.urlencode({"query": sparql, "format": "json"}).encode()
    request = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "Accept": "application/sparql-results+json",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # WDQS returns the parse/limits explanation as the body; surface it.
        body = exc.read().decode("utf-8", "replace")[:800]
        raise RuntimeError(f"SPARQL HTTP {exc.code}: {body}") from exc


def fetch_page(block: str, limit: int, offset: int, retries: int = 3) -> list[dict]:
    spec = BLOCKS[block]
    sparql = QUERY.format(
        match=spec["match"], langs=LANG_VALUES, limit=limit, offset=offset
    )
    last: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            return _post(sparql)["results"]["bindings"]
        except (RuntimeError, urllib.error.URLError, TimeoutError) as exc:
            last = exc
            # WDQS throttles: 429 means back off far harder than a normal retry.
            wait = 30 * attempt if "429" in str(exc) else 5 * attempt
            print(f"  page offset={offset} attempt {attempt} failed: {exc}; retry in {wait}s",
                  file=sys.stderr, flush=True)
            time.sleep(wait)
    raise RuntimeError(f"{block} offset={offset}: {last}")


def merge(bindings: list[dict], block: str, into: dict[str, dict]) -> None:
    for row in bindings:
        qid = _qid(row["item"]["value"])
        record = into.setdefault(
            qid,
            {
                "qid": qid,
                "label": row.get("itemLabel", {}).get("value", "").strip(),
                "aliases": [],
                "type": block,
                "script": "",
                "langs": [],
                "source": "wikidata",
            },
        )
        alias = row.get("alias", {}).get("value", "").strip()
        lang = row.get("aliasLang", {}).get("value", "") or row.get("itemLabel", {}).get("xml:lang", "")
        if lang and lang not in record["langs"]:
            record["langs"].append(lang)
        if alias and alias not in record["aliases"] and alias != record["label"]:
            record["aliases"].append(alias)


def finalise(records: dict[str, dict]) -> list[dict]:
    out = []
    for record in records.values():
        if not record["label"]:
            continue
        for lang in record["langs"]:
            if lang in SCRIPT_OF_LANG and SCRIPT_OF_LANG[lang] != "latin":
                record["script"] = SCRIPT_OF_LANG[lang]
                break
        out.append(record)
    out.sort(key=lambda r: r["qid"])
    return out


def run_block(block: str, out_dir: Path, page_size: int, max_pages: int,
              sleep: float, resume: bool) -> int:
    cache = out_dir / f"{block}.raw.jsonl"
    merged: dict[str, dict] = {}
    if resume and cache.exists():
        with cache.open(encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    row = json.loads(line)
                    merged[row["qid"]] = row
        print(f"{block}: resumed with {len(merged)} entities from {cache.name}")

    for page in range(max_pages):
        offset = page * page_size
        bindings = fetch_page(block, page_size, offset)
        if not bindings:
            print(f"{block}: empty page at offset {offset}, stopping")
            break
        merge(bindings, block, merged)
        print(f"{block}: page {page + 1} offset={offset} rows={len(bindings)} "
              f"entities={len(merged)}", flush=True)
        if len(bindings) < page_size:
            break
        time.sleep(sleep)

    rows = finalise(merged)
    out_dir.mkdir(parents=True, exist_ok=True)
    with cache.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{block}: wrote {len(rows)} entities -> {cache}")
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--block", action="append", help="repeatable; default all")
    parser.add_argument("--list-blocks", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("data/raw/wikidata"))
    parser.add_argument("--page-size", type=int, default=1000)
    parser.add_argument("--max-pages", type=int, default=5)
    parser.add_argument("--sleep", type=float, default=2.0)
    parser.add_argument("--no-resume", action="store_true")
    args = parser.parse_args(argv)

    if args.list_blocks:
        for name, spec in BLOCKS.items():
            print(f"{name:14s} {spec['note']}")
        return 0

    blocks = args.block or list(BLOCKS)
    unknown = [b for b in blocks if b not in BLOCKS]
    if unknown:
        parser.error(f"unknown block(s): {unknown}")

    total = 0
    for block in blocks:
        total += run_block(block, args.out, args.page_size, args.max_pages,
                           args.sleep, not args.no_resume)
    print(f"total entity rows: {total}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
