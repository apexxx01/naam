"""In-memory entity index: aliases, phonetic buckets, script metadata."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Iterator

from .normalize import normalize, phonetic_key


@dataclass(frozen=True)
class Entity:
    qid: str
    label: str
    aliases: tuple[str, ...] = ()
    type: str = ""
    script: str = ""

    @classmethod
    def from_dict(cls, row: dict) -> "Entity":
        qid = row.get("qid")
        label = row.get("label")
        if not qid or not label:
            raise ValueError(f"entity needs qid and label: {row!r}")
        aliases = tuple(a for a in row.get("aliases", []) if a)
        return cls(
            qid=qid,
            label=label,
            aliases=aliases,
            type=row.get("type", ""),
            script=row.get("script", ""),
        )

    @property
    def surfaces(self) -> tuple[str, ...]:
        """Every romanized surface form we know for this entity."""
        return (self.label, *self.aliases)


@dataclass
class Index:
    exact: dict[str, set[str]] = field(default_factory=dict)
    phonetic: dict[str, set[str]] = field(default_factory=dict)
    surfaces: dict[str, list[str]] = field(default_factory=dict)
    entities: dict[str, Entity] = field(default_factory=dict)

    def add(self, entity: Entity) -> None:
        if entity.qid in self.entities:
            raise ValueError(f"duplicate qid {entity.qid}")
        self.entities[entity.qid] = entity
        forms = []
        for surface in entity.surfaces:
            norm = normalize(surface)
            if not norm:
                continue
            forms.append(norm)
            self.exact.setdefault(norm, set()).add(entity.qid)
            key = phonetic_key(norm)
            if key:
                self.phonetic.setdefault(key, set()).add(entity.qid)
        self.surfaces[entity.qid] = forms

    def __len__(self) -> int:
        return len(self.entities)

    def __iter__(self) -> Iterator[Entity]:
        return iter(self.entities.values())


def load_entities(path: str | Path) -> list[Entity]:
    """Read JSONL entities. Blank lines and ``#`` comments are skipped."""
    path = Path(path)
    out: list[Entity] = []
    with path.open(encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                out.append(Entity.from_dict(json.loads(line)))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{lineno}: {exc}") from exc
    return out


def build_index(entities: Iterable[Entity]) -> Index:
    index = Index()
    for entity in entities:
        index.add(entity)
    return index
