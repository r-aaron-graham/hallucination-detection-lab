import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from polarity_screen import screen_polarity, states


def test_explicit_negation():
    r = screen_polarity("The valve is not open [1].", {"1": "The valve is open."})
    assert not r.entity_result.flagged
    assert r.flagged and r.contradictions


def test_opposite_state():
    assert screen_polarity("The valve is closed [1].", {"1": "The valve is open."}).contradictions


def test_matching_state():
    assert not screen_polarity("The valve is open [1].", {"1": "The valve is open."}).flagged


def test_uncited_contradiction():
    assert not screen_polarity("The valve is open [1].", {"1": "The valve is open.", "2": "The valve is closed."}).contradictions


def test_different_tense():
    assert not screen_polarity("The valve is open [1].", {"1": "The valve was closed."}).contradictions


def test_unrecognized_language():
    assert states("The valve might be open.") == ()


def test_conflicting_sources():
    assert screen_polarity("The valve is open [1] [2].", {"1": "The valve is open.", "2": "The valve is closed."}).contradictions
