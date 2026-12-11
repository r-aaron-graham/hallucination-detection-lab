"""Exact entity–quantity matching for a deliberately narrow claim grammar."""
from dataclasses import dataclass
from decimal import Decimal
import re
from typing import Mapping

from numeric_screen import NumericResult, screen_numbers
from source_screen import MARKER

CLAIM = re.compile(
    r"(?P<entity>[A-Za-z][A-Za-z0-9 ]*?)\s+"
    r"(?P<relation>holds|contains|weighs|produces)\s+"
    r"(?P<value>[-+]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?)\s+"
    r"(?P<unit>[A-Za-z]+)", re.IGNORECASE
)


@dataclass(frozen=True)
class Claim:
    entity: str
    relation: str
    value: Decimal
    unit: str


def claims(text: str) -> tuple[Claim, ...]:
    clean = MARKER.sub(" ", text)
    result = []
    for sentence in re.split(r"(?<!\d)[.!?]\s*|\.(?=\s|$)|[!?;\n]", clean):
        match = CLAIM.fullmatch(sentence.strip())
        if match:
            result.append(Claim(
                " ".join(match["entity"].lower().split()),
                match["relation"].lower(),
                Decimal(match["value"].replace(",", "")),
                match["unit"].lower(),
            ))
    return tuple(dict.fromkeys(result))


@dataclass(frozen=True)
class EntityResult:
    numeric_result: NumericResult
    recognized_claims: tuple[Claim, ...]
    unsupported_claims: tuple[Claim, ...]

    @property
    def flagged(self) -> bool:
        return self.numeric_result.flagged or bool(self.unsupported_claims)


def screen_entities(answer: str, sources: Mapping[str, str],
                    threshold: float = 0.5) -> EntityResult:
    base = screen_numbers(answer, sources, threshold)
    available = {c for i in base.source_result.cited_ids if i in sources
                 for c in claims(sources[i])}
    recognized = claims(answer)
    return EntityResult(base, recognized, tuple(c for c in recognized if c not in available))
