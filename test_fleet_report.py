# test_fleet_report.py
import pytest

from fleet_report import car_wear, fleet_summary

SAMPLE = [
    {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
    {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
]


def test_summary_counts_due_cars():
    # Only VOS-4471 is nearly worn, so exactly one car is due.
    assert fleet_summary(SAMPLE)["due"] == 1


def test_summary_does_not_crash_on_missing_reading():
    # A car with no "last_service_km" (like VOS-7788) must not crash the report.
    fleet = SAMPLE + [{"id": "VOS-7788", "odometer": 92000}]
    summary = fleet_summary(fleet)
    assert summary["count"] == 3
    assert summary["due"] == 1                      # the unknown car is not flagged
    assert "average_wear" in summary


def test_average_wear_keeps_decimals():
    # 14900 km -> 99.333...%, 3000 km -> 20%, average 59.666...% (not floored to 59 or 0).
    fleet = [
        {"id": "A", "odometer": 14900, "last_service_km": 0},
        {"id": "B", "odometer": 3000, "last_service_km": 0},
    ]
    assert fleet_summary(fleet)["average_wear"] == pytest.approx(59.6667, abs=1e-3)


def test_average_ignores_cars_without_reading():
    fleet = SAMPLE + [{"id": "VOS-7788", "odometer": 92000}]
    expected = (14900 / 15000 * 100 + 3400 / 15000 * 100) / 2
    assert fleet_summary(fleet)["average_wear"] == pytest.approx(expected)


def test_empty_fleet_has_zero_average():
    assert fleet_summary([]) == {"count": 0, "due": 0, "average_wear": 0.0}


def test_car_wear_is_none_without_reading():
    assert car_wear({"id": "VOS-7788", "odometer": 92000}) is None
