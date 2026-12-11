"""Source-aware lexical screening; not semantic entailment."""
from dataclasses import dataclass
import math
import re
from typing import Mapping

from detector import groundedness_score

MARKER = re.compile(r"\[([0-9A-Za-z]+)\]")


@dataclass(frozen=True)
class ScreeningResult:
    flagged: bool
    overlap: float
    cited_ids: tuple[str, ...]
    unknown_ids: tuple[str, ...]
    reasons: tuple[str, ...]


def screen(answer: str, sources: Mapping[str, str], threshold: float = 0.5) -> ScreeningResult:
    """Screen against cited source text only; IDs are case-sensitive."""
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be finite and between zero and one")
    ids = tuple(dict.fromkeys(MARKER.findall(answer)))
    unknown = tuple(i for i in ids if i not in sources)
    evidence = " ".join(sources[i] for i in ids if i in sources)
    claim = MARKER.sub(" ", answer).strip()
    overlap = groundedness_score(evidence, claim)
    reasons = []
    if not ids:
        reasons.append("missing_citation")
    if unknown:
        reasons.append("unknown_source")
    if not evidence.strip():
        reasons.append("missing_evidence")
    if not claim:
        reasons.append("empty_answer")
    if overlap < threshold:
        reasons.append("low_overlap")
    return ScreeningResult(bool(reasons), overlap, ids, unknown, tuple(reasons))
