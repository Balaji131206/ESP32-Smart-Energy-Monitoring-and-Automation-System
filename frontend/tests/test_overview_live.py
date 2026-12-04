"""Tests for Overview and Live Monitoring pages (2 CT + PZEM + 4 relays)."""

from pages.live_monitoring import render_live_monitoring
from pages.overview import render_overview


def _sample_telemetry_state() -> dict:
    return {
        "has_data": True,
        "is_stale": False,
        "freshness": "fresh",
        "reading": {
            "reading_id": "test-000001",
            "voltage": 230.0,
            "total_current": 4.45,
            "total_power": 982.56,
            "energy_kwh": 0.0125,
            "received_at": "2026-12-05T00:00:00Z",
            "circuits": [
                {"circuit_id": "circuit_1", "current": 2.5, "power": 575.0, "valid": True},
                {"circuit_id": "circuit_2", "current": 0.8, "power": 184.0, "valid": True},
            ],
            "relays": [
                {"relay_id": f"relay_{i}", "commanded_state": False, "feedback_available": False, "actual_state": None}
                for i in range(1, 5)
            ],
        },
        "error": None,
    }


def test_overview_renders_two_ct_and_four_relays() -> None:
    layout = render_overview(
        telemetry_state=_sample_telemetry_state(),
        settings_data={"tariff_per_kwh": 0.15, "currency_symbol": "$", "device_1_name": "AC Unit", "device_2_name": "Fridge"},
        recent_readings=[],
        ct1_readings=[],
        ct2_readings=[],
        alerts=[],
    )
    rendered = str(layout)
    assert "AC Unit" in rendered
    assert "Fridge" in rendered
    assert "circuit_3" not in rendered
    assert "Relay 4" in rendered
    assert "Unknown" in rendered


def test_live_monitoring_renders_without_data() -> None:
    layout = render_live_monitoring(
        telemetry_state={"has_data": False, "is_stale": False, "freshness": "no_data", "reading": None},
        settings_data={},
        recent_readings=[],
    )
    rendered = str(layout)
    assert "Live Monitoring" in rendered
    assert "Unavailable" in rendered
