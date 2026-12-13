"""Tests for Milestone 4 pages (Analytics, Devices)."""

from pages.analytics import render_analytics
from pages.devices import render_devices


def test_analytics_handles_empty_readings_honestly() -> None:
    rendered = str(render_analytics([], [], [], {"tariff_per_kwh": 0.15, "currency_symbol": "$"}))
    assert "No data" in rendered
    assert "Samples: 0" in rendered


def test_devices_shows_two_ct_only() -> None:
    rendered = str(render_devices([], {"freshness": "offline"}, {}))
    assert "circuit_1" in rendered
    assert "circuit_2" in rendered
    assert "circuit_3" not in rendered
    assert "PZEM-004T v3.0" in rendered
