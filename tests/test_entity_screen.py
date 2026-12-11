import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from entity_screen import claims, screen_entities

SOURCES = {"1": "Tank A holds 100 liters. Tank B holds 900 liters."}


def test_wrong_entity():
    result = screen_entities("Tank A holds 900 liters [1].", SOURCES)
    assert not result.numeric_result.flagged
    assert result.flagged
    assert result.unsupported_claims[0].entity == "tank a"


def test_correct_entity():
    assert not screen_entities("Tank B holds 900 liters [1].", SOURCES).flagged


def test_uncited_entity():
    result = screen_entities("Tank A holds 900 liters [1].",
                             {**SOURCES, "2": "Tank A holds 900 liters."})
    assert result.unsupported_claims


def test_decimal_claim():
    assert len(claims("Tank A holds 100.5 liters.")) == 1


def test_unrecognized_grammar_is_not_entity_verified():
    assert claims("There are 100 liters in Tank A.") == ()
