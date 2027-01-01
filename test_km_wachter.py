# test_km_wachter.py
import pytest

import km_wachter
from config_loader import get_int, load_settings
from km_wachter import needs_service, wear_percent


def test_almost_due_car_is_flagged():
    # A car at 14,900 of its 15,000 km window is about 99% worn and MUST be flagged.
    assert needs_service({"id": "VOS-4471", "odometer": 14900, "last_service_km": 0}) is True


def test_missing_reading_is_not_treated_as_zero():
    # A car with NO last-service reading must not be treated as fully worn.
    assert needs_service({"id": "VOS-7788", "odometer": 92000}) is False


# --- the maths -------------------------------------------------------------

def test_wear_keeps_decimals():
    assert wear_percent(14900, 15000) == pytest.approx(99.3333, abs=1e-3)


def test_wear_is_proportional():
    assert wear_percent(0, 15000) == 0
    assert wear_percent(7500, 15000) == pytest.approx(50.0)
    assert wear_percent(15000, 15000) == pytest.approx(100.0)
    assert wear_percent(30000, 15000) == pytest.approx(200.0)   # overdue cars exceed 100%


def test_small_distances_are_not_floored_to_zero():
    assert wear_percent(150, 15000) == pytest.approx(1.0)


def test_warning_threshold_boundary():
    # 80% of 15000 km is exactly 12000 km: flagged at 12000, not at 11999.
    assert needs_service({"id": "x", "odometer": 12000, "last_service_km": 0}) is True
    assert needs_service({"id": "x", "odometer": 11999, "last_service_km": 0}) is False


def test_wear_counts_from_last_service():
    car = {"id": "VOS-2210", "odometer": 48400, "last_service_km": 36400}
    assert needs_service(car) is True               # 12000 km since service


def test_rules_are_unchanged_and_match_settings_cfg():
    settings = load_settings()
    assert km_wachter.SERVICE_INTERVAL_KM == 15000 == get_int(settings, "service_interval_km", -1)
    assert km_wachter.WARN_AT_PERCENT == 80 == get_int(settings, "warn_at_percent", -1)
