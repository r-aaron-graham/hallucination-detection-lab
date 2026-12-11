"""Characterize known lexical-baseline failure modes without claiming factual verification."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from detector import evaluate_answer


def test_negation_can_pass_lexical_screen():
    flagged, score = evaluate_answer(
        "The valve is open.", "The valve is not open [1].", 0.5
    )
    assert score == 4 / 6
    assert not flagged


def test_unverified_citation_can_pass():
    flagged, score = evaluate_answer(
        "Water freezes at zero degrees.", "Water freezes at zero degrees [999].", 0.5
    )
    assert score == 5 / 6
    assert not flagged


def test_wrong_quantity_can_pass():
    flagged, score = evaluate_answer(
        "The tank holds 100 liters.", "The tank holds 900 liters [1].", 0.5
    )
    assert score == 4 / 6
    assert not flagged


def test_faithful_paraphrase_can_be_flagged():
    flagged, score = evaluate_answer(
        "The device stopped operating.", "Equipment ceased functioning [1].", 0.5
    )
    assert score == 0
    assert flagged
