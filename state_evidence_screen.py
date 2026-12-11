"""Conservative evidence matching for recognized entity-state claims."""
from dataclasses import dataclass
from typing import Mapping
from polarity_screen import PolarityResult, State, states, screen_polarity

@dataclass(frozen=True)
class StateEvidenceResult:
    baseline: PolarityResult
    unsupported_states: tuple[State, ...]

    @property
    def flagged(self) -> bool:
        return self.baseline.flagged or bool(self.unsupported_states)

def screen_state_evidence(answer: str, sources: Mapping[str, str],
                          threshold: float = 0.5) -> StateEvidenceResult:
    baseline = screen_polarity(answer, sources, threshold)
    ids = baseline.entity_result.numeric_result.source_result.cited_ids
    evidence = {state for i in ids if i in sources for state in states(sources[i])}
    unsupported = tuple(state for state in baseline.recognized_states
                        if state not in evidence)
    return StateEvidenceResult(baseline, unsupported)
