"""The deterministic baseline the tuned model must beat.

This is intentionally strong for its size: exact alias hit, then phonetic
skeleton hit, then fuzzy ratio. It is the arm a judge would write in twenty
lines to discount the entry, so it lives in the repo as arm 2 of four.
"""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher

from .index import Index
from .normalize import normalize, phonetic_key

EXACT_SCORE = 1.0
PHONETIC_SCORE = 0.92
FUZZY_WEIGHT = 0.85


@dataclass(frozen=True)
class Candidate:
    qid: str
    score: float


def _pair_score(query: str, surface: str) -> float:
    if not query or not surface:
        return 0.0
    if query == surface:
        return EXACT_SCORE
    qkey = phonetic_key(query)
    if qkey and qkey == phonetic_key(surface):
        return PHONETIC_SCORE
    return FUZZY_WEIGHT * SequenceMatcher(None, query, surface).ratio()


def retrieve(index: Index, text: str, k: int = 20) -> list[Candidate]:
    """Rank entities for a raw query string, best first."""
    query = normalize(text)
    if not query:
        return []
    best: dict[str, float] = {}
    for qid, forms in index.surfaces.items():
        score = max((_pair_score(query, form) for form in forms), default=0.0)
        if score > 0.0:
            best[qid] = score
    ranked = sorted(
        (Candidate(qid, round(score, 6)) for qid, score in best.items()),
        key=lambda c: (-c.score, c.qid),
    )
    return ranked[: max(k, 1)]


def decide(ranked: list[Candidate], threshold: float) -> str | None:
    """Return the top QID, or None when the evidence is below threshold."""
    if not ranked:
        return None
    top = ranked[0]
    return top.qid if top.score >= threshold else None
