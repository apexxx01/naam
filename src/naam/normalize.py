"""Normalisation for Romanized Indic names. Stdlib only, deterministic.

Two keys are produced for every string:

* ``normalize`` — case-folded, diacritics stripped, punctuation collapsed.
* ``phonetic_key`` — a crude consonant skeleton, so that the spelling drift real
  users produce (``vaaranasi`` / ``varanasi`` / ``banares``) lands in the same
  bucket. This is deliberately explainable: a reviewer must be able to read the
  rules and predict the output.
"""

from __future__ import annotations

import re
import unicodedata

_NON_ALNUM = re.compile(r"[^a-z0-9]+")

# Ordered digraph folds. Applied left to right on the consonant stream.
_DIGRAPHS = (
    ("ph", "f"),
    ("th", "t"),
    ("kh", "k"),
    ("gh", "g"),
    ("ch", "c"),
    ("sh", "s"),
    ("bh", "b"),
    ("dh", "d"),
    ("jh", "j"),
    ("rh", "r"),
    ("zh", "l"),
    ("aa", "a"),
    ("ee", "i"),
    ("ii", "i"),
    ("oo", "u"),
    ("uu", "u"),
)

_VOWELS = frozenset("aeiou")


def strip_diacritics(text: str) -> str:
    """Drop combining marks (``Varanāsi`` -> ``Varanasi``)."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def normalize(text: str) -> str:
    """Case-fold, strip diacritics, collapse punctuation to single spaces."""
    if not isinstance(text, str):
        raise TypeError("normalize expects str")
    lowered = strip_diacritics(text).lower()
    spaced = _NON_ALNUM.sub(" ", lowered)
    return " ".join(spaced.split())


def phonetic_key(text: str) -> str:
    """Consonant skeleton used for tolerant matching.

    >>> phonetic_key("vaaranasi") == phonetic_key("varanasi")
    True
    """
    joined = normalize(text).replace(" ", "")
    if not joined:
        return ""
    for src, dst in _DIGRAPHS:
        joined = joined.replace(src, dst)
    out: list[str] = []
    for ch in joined:
        if ch in _VOWELS and out:
            continue
        if out and out[-1] == ch:
            continue
        out.append(ch)
    return "".join(out)
