"""Tests for Milestone 4 pages (Analytics, Relay Control, Automation, Alerts, Devices)."""

from pages.alerts import render_alerts
from pages.analytics import render_analytics
from pages.automation import render_automation
from pages.devices import render_devices
from pages.relay_control import render_relay_control


def test_analytics_handles_empty_readings_honestly() -> None:
    rendered = str(render_analytics([], [], [], {"tariff_per_kwh": 0.15, "currency_symbol": "$"}))
    assert "No data" in rendered
    assert "Samples: 0" in rendered


def test_relay_control_shows_unknown_without_feedback_and_no_switch() -> None:
    relays = [
        {"relay_id": f"relay_{i}", "commanded_state": False, "feedback_available": False, "actual_state": None}
        for i in range(1, 5)
    ]
    rendered = str(render_relay_control(relays, {}))
    assert "Unknown" in rendered
    assert "Monitoring Only" in rendered
    assert "Relay 4" in rendered


def test_automation_displays_coming_in_phase_5() -> None:
    rendered = str(render_automation())
    assert "Coming in Phase 5" in rendered


def test_alerts_empty_state() -> None:
    rendered = str(render_alerts([]))
    assert "No Alerts" in rendered


def test_devices_shows_two_ct_only() -> None:
    rendered = str(render_devices([], {"freshness": "offline"}, {}))
    assert "circuit_1" in rendered
    assert "circuit_2" in rendered
    assert "circuit_3" not in rendered
    assert "PZEM-004T v3.0" in rendered
