"""Tests for BackendApiClient, staleness detection, fallback, and services."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import pytest

from api.client import BackendApiClient
from services.analytics_service import summarize_readings
from services.device_service import fetch_health
from services.reading_service import compute_freshness_status, fetch_latest_with_fallback
from services.relay_service import format_relay_actual_state
from services.settings_service import DashboardSettings, load_settings, save_settings


def test_api_client_handles_200_and_404() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/health":
            return httpx.Response(200, json={"status": "ok", "database": "connected", "version": "0.2.0"})
        return httpx.Response(404, json={"detail": "Not found"})

    client = BackendApiClient(transport=httpx.MockTransport(handler))
    health = fetch_health(client)
    assert health["backend_online"] is True
    assert health["database"] == "connected"

    missing = client.get_json("/api/readings/latest")
    assert missing.ok is False
    assert missing.status_code == 404


def test_api_client_handles_connection_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("Connection refused", request=request)

    client = BackendApiClient(transport=httpx.MockTransport(handler))
    health = fetch_health(client)
    assert health["backend_online"] is False
    assert "ConnectError" in (health["error"] or "")


def test_latest_reading_preserves_previous_on_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("Timed out", request=request)

    client = BackendApiClient(transport=httpx.MockTransport(handler))
    prev = {"has_data": True, "reading": {"reading_id": "abc-001", "total_power": 500.0}}
    state = fetch_latest_with_fallback(client, previous_state=prev)
    assert state["has_data"] is True
    assert state["is_stale"] is True
    assert state["freshness"] == "stale"
    assert state["reading"]["reading_id"] == "abc-001"


def test_freshness_status_thresholds() -> None:
    now = datetime(2026, 12, 5, 0, 0, 30, tzinfo=timezone.utc)
    assert compute_freshness_status((now - timedelta(seconds=5)).isoformat(), 20, now) == "fresh"
    assert compute_freshness_status((now - timedelta(seconds=35)).isoformat(), 20, now) == "stale"
    assert compute_freshness_status((now - timedelta(seconds=120)).isoformat(), 20, now) == "offline"
    assert compute_freshness_status(None, 20, now) == "offline"


def test_relay_actual_state_never_fabricates_without_feedback() -> None:
    assert format_relay_actual_state({"commanded_state": True, "feedback_available": False, "actual_state": None}) == "Unknown"
    assert format_relay_actual_state({"commanded_state": True, "feedback_available": True, "actual_state": True}) == "ON"
    assert format_relay_actual_state({"commanded_state": False, "feedback_available": True, "actual_state": False}) == "OFF"


def test_analytics_does_not_invent_missing_data() -> None:
    empty = summarize_readings([], tariff_per_kwh=0.15)
    assert empty["has_data"] is False
    assert empty["peak_power_w"] is None
    assert empty["estimated_cost"] is None


def test_settings_validation_and_persistence(tmp_path: Path) -> None:
    cfg_path = tmp_path / "settings.json"
    s = DashboardSettings(refresh_interval_ms=10000, tariff_per_kwh=0.22)
    save_settings(s, path=cfg_path)
    loaded = load_settings(path=cfg_path)
    assert loaded.refresh_interval_ms == 10000
    assert loaded.tariff_per_kwh == 0.22

    with pytest.raises(ValueError):
        DashboardSettings(backend_url="ftp://invalid")
