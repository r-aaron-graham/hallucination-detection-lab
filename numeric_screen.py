"""Conservative literal-number screening, not quantity entailment."""
from dataclasses import dataclass
from decimal import Decimal
import re
from typing import Mapping

from source_screen import MARKER, ScreeningResult, screen

NUMBER = re.compile(r"(?<![\w.,])[-+]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?(?!\w|[.,][0-9])")


def numbers(text: str) -> tuple[Decimal, ...]:
    """Extract distinct signed decimal literals, excluding citation markers."""
    return tuple(dict.fromkeys(
        Decimal(m.group().replace(",", ""))
        for m in NUMBER.finditer(MARKER.sub(" ", text))
    ))


@dataclass(frozen=True)
class NumericResult:
    source_result: ScreeningResult
    unsupported_numbers: tuple[Decimal, ...]

    @property
    def flagged(self) -> bool:
        return self.source_result.flagged or bool(self.unsupported_numbers)


def screen_numbers(answer: str, sources: Mapping[str, str],
                   threshold: float = 0.5) -> NumericResult:
    base = screen(answer, sources, threshold)
    available = {n for i in base.cited_ids if i in sources for n in numbers(sources[i])}
    unsupported = tuple(n for n in numbers(answer) if n not in available)
    return NumericResult(base, unsupported)
