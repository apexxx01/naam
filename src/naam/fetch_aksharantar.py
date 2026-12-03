"""Aksharantar ingestion + licence audit.

Aksharantar supplies the missing half of this dataset: native-script word ->
romanized spelling pairs. Joined against a Wikidata label or alias, that yields
(romanized query, QID) pairs nobody had to annotate.

Files ship as `.json` but are line-delimited JSON, and `hin_train.json` alone is
~196 MB, so everything streams from the zip instead of being read into memory.

Licence is why `--audit` runs before any join: sources are counted, and any
source whose redistribution/training terms are unclear is excluded by name. The
exclusion table is a released artefact.
"""

from __future__ import annotations

import argparse
import collections
import io
import json
import urllib.request
import zipfile
from pathlib import Path

REPO = "ai4bharat/Aksharantar"
RESOLVE = f"https://huggingface.co/datasets/{REPO}/resolve/main"

# Substrings (lowercase) that disqualify a source from the released training
# data. Extend only with a written reason, never to rescue a nice-looking split.
BLOCKED_SOURCES = (
    "indiccorp",   # CC BY-NC family; no commercial or derivative redistribution
    "wiki",        # Wikipedia/Wikidata text; CC BY-SA, share-alike obligations
    "oscar",       # web crawl, per-snapshot terms
    "commoncrawl", # same
    "dakshina",    # CC BY-SA; evaluation use only
    "urlhaus",
    "openphish",
)

ROMAN_KEYS = ("english word", "english", "roman", "romanized", "latin")
NATIVE_KEYS = ("native word", "native", "indic", "word")
SOURCE_KEYS = ("source", "src_dataset", "dataset")
SPLIT_HINTS = ("train", "valid", "test")


def _pick(row: dict, keys: tuple[str, ...]) -> str:
    for key in keys:
        value = row.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def _split_of(member: str) -> str:
    stem = Path(member).stem.lower()
    for hint in SPLIT_HINTS:
        if hint in stem:
            return hint
    return "unknown"


def download_lang(lang: str, dest: Path, timeout: int = 300) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"cached: {dest} ({dest.stat().st_size / 1e6:.1f} MB)")
        return dest
    url = f"{RESOLVE}/{lang}.zip"
    print(f"downloading {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "naam-hackathon/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = response.read()
    dest.write_bytes(data)
    print(f"wrote {dest} ({len(data) / 1e6:.1f} MB)")
    return dest


def _rows_from_member(archive: zipfile.ZipFile, member: str, splits: tuple[str, ...]):
    """Stream (roman, native, source, split) out of one archive member."""
    split = _split_of(member)
    if splits and split not in splits:
        return
    with archive.open(member) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace")
        for line in text:
            line = line.strip()
            if not line or line[0] not in "{[":
                continue
            if line[0] == "[":
                try:
                    rows = json.loads(line)
                except json.JSONDecodeError:
                    continue
                for row in rows:
                    if isinstance(row, dict):
                        yield _emit(row, split)
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(row, dict):
                yield _emit(row, split)


def _emit(row: dict, split: str):
    roman = _pick(row, ROMAN_KEYS)
    native = _pick(row, NATIVE_KEYS)
    if not (roman and native):
        return None
    return roman, native, (_pick(row, SOURCE_KEYS) or "unknown"), split


def iter_pairs(zip_path: Path, splits: tuple[str, ...] = ()):
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.namelist():
            if member.endswith("/"):
                continue
            for item in _rows_from_member(archive, member, splits):
                if item:
                    yield item


def is_blocked(source: str) -> bool:
    lowered = source.lower()
    return any(bad in lowered for bad in BLOCKED_SOURCES)


def audit(lang: str, zip_path: Path, out_dir: Path, splits: tuple[str, ...]) -> dict:
    counts: collections.Counter = collections.Counter()
    per_split: dict[str, int] = collections.Counter()
    total = 0
    for _, _, source, split in iter_pairs(zip_path, splits):
        counts[source] += 1
        per_split[split] += 1
        total += 1
    blocked = {s: n for s, n in counts.items() if is_blocked(s)}
    clean = {s: n for s, n in counts.items() if not is_blocked(s)}
    record = {
        "lang": lang,
        "splits_scanned": list(splits) or ["all"],
        "total_pairs": total,
        "clean_pairs": sum(clean.values()),
        "blocked_pairs": sum(blocked.values()),
        "clean_share": round(sum(clean.values()) / total, 4) if total else 0.0,
        "per_split": dict(per_split),
        "sources_clean": dict(sorted(clean.items(), key=lambda kv: kv[1], reverse=True)),
        "sources_blocked": dict(sorted(blocked.items(), key=lambda kv: kv[1], reverse=True)),
        "blocked_patterns": list(BLOCKED_SOURCES),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{lang}_sources.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: record[k] for k in
                      ("lang", "total_pairs", "clean_pairs", "blocked_pairs",
                       "clean_share", "per_split")}, indent=2))
    if blocked:
        print("blocked:", ", ".join(sorted(blocked)))
    return record


def export_clean(lang: str, zip_path: Path, out_path: Path,
                 splits: tuple[str, ...]) -> int:
    """Write only licence-clean (roman, native, source, split) rows."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    kept = 0
    with out_path.open("w", encoding="utf-8") as handle:
        for roman, native, source, split in iter_pairs(zip_path, splits):
            if is_blocked(source):
                continue
            handle.write(json.dumps(
                {"roman": roman, "native": native, "source": source,
                 "split": split, "lang": lang}, ensure_ascii=False) + "\n")
            kept += 1
    print(f"{lang}: kept {kept} clean pairs -> {out_path}")
    return kept


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", action="append", required=True)
    parser.add_argument("--zip-dir", type=Path, default=Path("data/raw/aksharantar"))
    parser.add_argument("--out", type=Path, default=Path("data/processed"))
    parser.add_argument("--splits", default="", help="comma list, e.g. valid,test")
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args(argv)

    splits = tuple(s.strip() for s in args.splits.split(",") if s.strip())

    for lang in args.lang:
        zip_path = args.zip_dir / f"{lang}.zip"
        try:
            download_lang(lang, zip_path)
        except Exception as exc:  # network or 404; report, do not pretend
            print(f"{lang}: download failed: {exc}")
            continue
        audit(lang, zip_path, args.out / "aksharantar_audit", splits)
        if not args.audit_only:
            export_clean(lang, zip_path, args.out / f"aksharantar_{lang}.jsonl", splits)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
