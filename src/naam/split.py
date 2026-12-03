"""Split construction and sealing.

The claim under test is generalisation, so splits are **entity-disjoint**: an
entity in eval never appears in train, whatever its spelling. A string-level
split would let the same entity leak through a different alias and inflate the
number.
"""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Iterable, Sequence


def entity_disjoint_split(
    qids: Sequence[str], holdout_fraction: float, seed: int = 0
) -> tuple[set[str], set[str]]:
    """Deterministically split entity IDs into (train, eval)."""
    if not 0.0 < holdout_fraction < 1.0:
        raise ValueError("holdout_fraction must be in (0, 1)")
    unique = sorted(set(qids))
    rng = random.Random(seed)
    shuffled = unique[:]
    rng.shuffle(shuffled)
    cut = max(1, int(round(len(shuffled) * (1.0 - holdout_fraction))))
    train = set(shuffled[:cut])
    holdout = set(shuffled[cut:])
    if not holdout:
        raise ValueError("holdout would be empty; lower holdout_fraction")
    return train, holdout


def assert_disjoint(train_qids: Iterable[str], eval_qids: Iterable[str]) -> None:
    overlap = set(train_qids) & set(eval_qids)
    if overlap:
        raise ValueError(f"entity leakage between splits: {sorted(overlap)[:5]}")


def sha256_of(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_seal(path: str | Path, seal_path: str | Path, note: str = "") -> dict:
    """Publish a hash of a held-out file *before* training starts.

    The seal record is committed to the repo, so "the split was frozen first"
    is checkable rather than asserted.
    """
    record = {"file": Path(path).name, "sha256": sha256_of(path), "note": note}
    Path(seal_path).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record
