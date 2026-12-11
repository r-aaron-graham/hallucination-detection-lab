"""Narrow copular polarity screening, not general semantic entailment."""
from dataclasses import dataclass
import re
from typing import Mapping

from entity_screen import EntityResult, screen_entities
from source_screen import MARKER

PATTERN = re.compile(
    r"(?P<subject>[A-Za-z][A-Za-z0-9 ]*?)\s+(?:is|are|was|were)\s+"
    r"(?P<negation>not\s+)?(?P<state>open|closed|active|inactive|enabled|disabled|available|unavailable)",
    re.IGNORECASE,
)
STATES = {"open": ("open", True), "closed": ("open", False),
          "active": ("active", True), "inactive": ("active", False),
          "enabled": ("enabled", True), "disabled": ("enabled", False),
          "available": ("available", True), "unavailable": ("available", False)}


@dataclass(frozen=True)
class State:
    subject: str
    attribute: str
    positive: bool
    tense: str


def states(text: str) -> tuple[State, ...]:
    result = []
    for sentence in re.split(r"[.!?;\n]", MARKER.sub(" ", text)):
        match = PATTERN.fullmatch(sentence.strip())
        if match:
            attribute, positive = STATES[match["state"].lower()]
            # The verb immediately after the matched subject determines tense.
            tail = match.group()[match.end("subject") - match.start():].strip()
            tense = "past" if tail.split()[0].lower() in {"was", "were"} else "present"
            result.append(State(" ".join(match["subject"].lower().split()),
                                attribute, positive != bool(match["negation"]), tense))
    return tuple(dict.fromkeys(result))


@dataclass(frozen=True)
class PolarityResult:
    entity_result: EntityResult
    recognized_states: tuple[State, ...]
    contradictions: tuple[State, ...]

    @property
    def flagged(self) -> bool:
        return self.entity_result.flagged or bool(self.contradictions)


def screen_polarity(answer: str, sources: Mapping[str, str],
                    threshold: float = 0.5) -> PolarityResult:
    base = screen_entities(answer, sources, threshold)
    ids = base.numeric_result.source_result.cited_ids
    evidence = {s for i in ids if i in sources for s in states(sources[i])}
    recognized = states(answer)
    contradictions = tuple(s for s in recognized
                           if State(s.subject, s.attribute, not s.positive, s.tense) in evidence)
    return PolarityResult(base, recognized, contradictions)
