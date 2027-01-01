# test_fleet_utils.py
import pytest

from fleet_utils import format_number, km_to_miles


def test_100_km_is_about_62_miles():
    assert km_to_miles(100) == pytest.approx(62.1371, abs=1e-3)


def test_zero_km_is_zero_miles():
    assert km_to_miles(0) == 0


def test_miles_are_fewer_than_km():
    assert km_to_miles(1000) < 1000


def test_one_mile_is_1_609_km():
    assert km_to_miles(1.609344) == pytest.approx(1.0, abs=1e-4)


def test_format_number_has_one_decimal():
    assert format_number(62.137) == "62.1"
