# km_wachter.py
# KM-Waechter decides when a Vossberg Mobility car needs a service.
# Written in 2013.

from typing import Any

SERVICE_INTERVAL_KM = 15000
WARN_AT_PERCENT = 80


def wear_percent(km_since_service: float, interval: float) -> float:
    """Return the share of the service interval used up, in percent (decimals kept)."""
    return km_since_service / interval * 100


def needs_service(car: dict[str, Any]) -> bool:
    """Return True if the car has used up at least WARN_AT_PERCENT of its interval.

    A car with no last-service reading is never flagged: we cannot know its wear.
    """
    last = car.get("last_service_km")
    if last is None:
        return False
    pct = wear_percent(car["odometer"] - last, SERVICE_INTERVAL_KM)
    return pct >= WARN_AT_PERCENT


def check_fleet(fleet: list[dict[str, Any]]) -> list[str]:
    """Return the ids of all cars that need service, printing each one."""
    flagged = []
    for car in fleet:
        if needs_service(car):
            flagged.append(car["id"])
            print(f"SERVICE DUE: {car['id']}")
    return flagged
