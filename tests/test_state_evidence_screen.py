import pytest
from state_evidence_screen import screen_state_evidence

@pytest.mark.parametrize("source,answer,expected", [
    ("The service was active.", "The service is active [1].", True),
    ("The valve is open.", "The pump is open [1].", True),
    ("The valve is closed.", "The valve is not open [1].", False),
    ("The service was active.", "The service was active [1].", False),
    ("The valve is open. The pump is active.", "The pump is active. The valve is open [1].", False),
    ("The valve is open.", "The valve is closed [1].", True),
])
def test_state_evidence(source, answer, expected):
    assert screen_state_evidence(answer, {"1": source}).flagged is expected

def test_uncited_state_not_accepted():
    result = screen_state_evidence("The pump is open [1].",
        {"1": "The valve is open.", "2": "The pump is open."})
    assert result.flagged
    assert len(result.unsupported_states) == 1

def test_unrecognized_grammar_is_not_semantic_verification():
    result = screen_state_evidence("The pump may fail [1].",
        {"1": "The pump may fail."})
    assert not result.baseline.recognized_states
