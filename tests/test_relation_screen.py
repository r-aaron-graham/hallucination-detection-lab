import pytest
from relation_screen import screen_relations

@pytest.mark.parametrize("source,answer,expected", [
    ("The pump stopped. The valve closed.", "The pump stopped because the valve closed [1].", True),
    ("The pump may fail.", "The pump will fail [1].", True),
    ("The pump stopped because the valve closed.", "The pump stopped because the valve closed [1].", False),
    ("The pump may fail.", "The pump may fail [1].", False),
    ("The pump must stop.", "The pump could stop [1].", True),
])
def test_sensitive_claims(source, answer, expected):
    assert screen_relations(answer, {"1": source}).flagged is expected

def test_uncited_causal_evidence():
    result = screen_relations("The pump stopped because the valve closed [1].",
        {"1": "The pump stopped. The valve closed.", "2": "The pump stopped because the valve closed."})
    assert result.flagged
    assert result.unsupported_relations

def test_implicit_causality_limitation():
    result = screen_relations("The valve closure caused the pump failure [1].",
        {"1": "The valve closure and the pump failure occurred."})
    assert not result.unsupported_relations
