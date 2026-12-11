"""Conservative screening for explicit causal and modal claims."""
from dataclasses import dataclass
import re
from typing import Mapping
from source_screen import MARKER
from state_evidence_screen import StateEvidenceResult, screen_state_evidence

CAUSAL = re.compile(r"\bbecause\b", re.I)
MODAL = re.compile(r"\b(?:may|might|could|will|must|shall)\b", re.I)

def sensitive_claims(text: str) -> tuple[str, ...]:
    result = []
    for sentence in re.split(r"[!?;\n]|\.(?=\s|$)", MARKER.sub(" ", text)):
        normalized = " ".join(sentence.lower().split())
        if normalized and (CAUSAL.search(normalized) or MODAL.search(normalized)):
            result.append(normalized)
    return tuple(dict.fromkeys(result))

@dataclass(frozen=True)
class RelationResult:
    baseline: StateEvidenceResult
    unsupported_relations: tuple[str, ...]

    @property
    def flagged(self) -> bool:
        return self.baseline.flagged or bool(self.unsupported_relations)

def screen_relations(answer: str, sources: Mapping[str, str],
                     threshold: float = 0.5) -> RelationResult:
    baseline = screen_state_evidence(answer, sources, threshold)
    ids = baseline.baseline.entity_result.numeric_result.source_result.cited_ids
    evidence = {claim for i in ids if i in sources for claim in sensitive_claims(sources[i])}
    unsupported = tuple(claim for claim in sensitive_claims(answer) if claim not in evidence)
    return RelationResult(baseline, unsupported)
