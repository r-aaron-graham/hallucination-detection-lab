import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from source_screen import screen


def test_valid_source():
    result = screen("Water freezes [1].", {"1": "Water freezes."})
    assert not result.flagged
    assert result.overlap == 1


def test_unknown_source_even_with_valid_source():
    result = screen("Water freezes [1] [999].", {"1": "Water freezes."})
    assert result.flagged
    assert result.unknown_ids == ("999",)


def test_uncited_context_does_not_help():
    assert screen("Water freezes [2].", {"1": "Water freezes.", "2": "Fire burns."}).flagged


@pytest.mark.parametrize("answer", ["", "[1]", "Water freezes"])
def test_missing_claim_or_citation(answer):
    assert screen(answer, {"1": "Water freezes."}, 0).flagged


@pytest.mark.parametrize("threshold", [-1, 2, float("nan"), float("inf")])
def test_invalid_threshold(threshold):
    with pytest.raises(ValueError):
        screen("Water freezes [1]", {"1": "Water freezes."}, threshold)


def test_negation_remains_a_limitation():
    assert not screen("The valve is not open [1].", {"1": "The valve is open."}).flagged
