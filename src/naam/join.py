"""Join licence-clean transliteration pairs to the Wikidata entity table.

The join is exact on the **native** side only: a native-script label or alias of
a known entity, matched against the native column of an Aksharantar pair. The
romanized column then becomes a query whose gold answer is that entity's QID.

Two honesty rules are enforced here rather than in prose:

* Ambiguous joins are dropped, not resolved. If one romanized string points at
  several entities, it is not a labelled example, it is a hard case — those are
  counted separately and used as an *unanswerable* set, never as gold.
* Latin-only native forms are skipped. Joining on an already-Latin string would
  sneak the English label into the query distribution and inflate every score.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import unicodedata
from pathlib import Path

from .index import Entity, load_entities

LATIN_ONLY = re.compile(r"^[A-Za-z0-9 .,'\-]+$")
MIN_ROMAN_LEN = 3


def nfc(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def is_native(text: str) -> bool:
    """True when the string carries at least one non-Latin character."""
    return bool(text) and not LATIN_ONLY.match(text)


def is_latin_word(text: str) -> bool:
    return bool(text) and bool(LATIN_ONLY.match(text))


def load_entity_dir(path: Path) -> list[Entity]:
    seen: dict[str, Entity] = {}
    for file in sorted(Path(path).glob("*.jsonl")):
        for entity in load_entities(file):
            seen.setdefault(entity.qid, entity)
    return list(seen.values())


def build_native_lookup(entities: list[Entity]) -> dict[str, set[str]]:
    lookup: dict[str, set[str]] = collections.defaultdict(set)
    for entity in entities:
        for surface in entity.surfaces:
            if is_native(surface):
                lookup[nfc(surface)].add(entity.qid)
    return lookup


def iter_pairs(path: Path):
    with Path(path).open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                yield json.loads(line)


def join(entities: list[Entity], pairs_path: Path, out_path: Path) -> dict:
    lookup = build_native_lookup(entities)
    stats: collections.Counter = collections.Counter()
    by_roman: dict[str, set[str]] = collections.defaultdict(set)
    rows: dict[tuple[str, str], dict] = {}

    for pair in iter_pairs(pairs_path):
        native = nfc(pair.get("native", ""))
        roman = nfc(pair.get("roman", ""))
        stats["pairs_seen"] += 1
        if not is_native(native):
            stats["skipped_latin_native"] += 1
            continue
        qids = lookup.get(native)
        if not qids:
            stats["no_entity_for_native"] += 1
            continue
        if not is_latin_word(roman) or len(roman.replace(" ", "")) < MIN_ROMAN_LEN:
            stats["skipped_bad_roman"] += 1
            continue
        stats["matched"] += 1
        key = roman.lower()
        for qid in qids:
            by_roman[key].add(qid)
            rows[(key, qid)] = {
                "text": roman,
                "gold_qid": qid,
                "native": native,
                "lang": pair.get("lang", ""),
                "source": pair.get("source", ""),
                "split": pair.get("split", ""),
            }

    ambiguous = {roman: qids for roman, qids in by_roman.items() if len(qids) > 1}
    kept = [
        row for (roman, _), row in rows.items() if roman not in ambiguous
    ]
    kept.sort(key=lambda r: (r["gold_qid"], r["text"]))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as handle:
        for row in kept:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    summary = {
        **stats,
        "entities_in_table": len(entities),
        "entities_with_native_surface": len(
            {qid for qids in lookup.values() for qid in qids}
        ),
        "distinct_native_surfaces": len(lookup),
        "ambiguous_roman_forms": len(ambiguous),
        "queries_written": len(kept),
        "distinct_entities_in_queries": len({row["gold_qid"] for row in kept}),
        "queries_per_entity_mean": round(
            len(kept) / max(1, len({row["gold_qid"] for row in kept})), 2
        ),
    }
    (out_path.parent / "join_stats.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entities", type=Path, default=Path("data/raw/wikidata"))
    parser.add_argument("--pairs", type=Path, required=True,
                        help="clean pairs jsonl from fetch_aksharantar")
    parser.add_argument("--out", type=Path,
                        default=Path("data/processed/queries.jsonl"))
    args = parser.parse_args(argv)

    entities = load_entity_dir(args.entities)
    if not entities:
        parser.error(f"no entities under {args.entities}")
    summary = join(entities, args.pairs, args.out)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
