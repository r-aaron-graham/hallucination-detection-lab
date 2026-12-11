import sys
from pathlib import Path
from decimal import Decimal
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from numeric_screen import numbers, screen_numbers


def test_wrong_quantity():
    r = screen_numbers("The tank holds 900 liters [1].", {"1": "The tank holds 100 liters."})
    assert r.flagged
    assert r.unsupported_numbers == (Decimal("900"),)


def test_supported_quantity():
    assert not screen_numbers("The tank holds 100 liters [1].", {"1": "The tank holds 100 liters."}).flagged


def test_citation_not_quantity():
    assert numbers("Water freezes [999].") == ()


def test_decimal_normalization():
    assert numbers("1,000.50 and 1000.5 and -2.5.") == (Decimal("1000.5"), Decimal("-2.5"))


def test_uncited_number():
    r = screen_numbers("The tank holds 900 liters [1].", {"1": "The tank holds 100 liters.", "2": "900 liters"})
    assert r.unsupported_numbers == (Decimal("900"),)


def test_same_number_wrong_entity_is_known_limitation():
    r = screen_numbers("Tank A holds 900 liters [1].", {"1": "Tank A holds 100 liters. Tank B holds 900 liters."})
    assert not r.flagged
