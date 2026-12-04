"""Tests for Settings page rendering."""

from pages.settings import render_settings


def test_settings_page_renders_two_ct_fields() -> None:
    rendered = str(
        render_settings(
            {
                "backend_url": "http://127.0.0.1:8000",
                "device_1_name": "CT One",
                "device_2_name": "CT Two",
                "refresh_interval_ms": 5000,
                "stale_threshold_s": 20,
                "tariff_per_kwh": 0.15,
                "currency_symbol": "$",
            },
            {"backend_online": True, "database": "connected", "version": "0.2.0"},
        )
    )
    assert "Device 1 Name (CT Channel 1)" in rendered
    assert "Device 2 Name (CT Channel 2)" in rendered
    assert "2 × SCT-013 CT clamps" in rendered
