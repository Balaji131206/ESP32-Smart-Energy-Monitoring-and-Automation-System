"""Tests for /api/devices parsing, ESP32_001 status display, and API error isolation."""

from __future__ import annotations

import httpx

from api.client import BackendApiClient
from app import create_app
from pages.devices import render_devices
from services.device_service import extract_devices_list, fetch_esp32_device_status


CONFIRMED_DEVICES_PAYLOAD = {
    "value": [
        {
            "id": 1,
            "device_id": "ESP32_001",
            "device_name": "ESP32_001",
            "device_status": "online",
            "last_seen": "2026-12-12T20:07:38.791784+05:30",
        }
    ],
    "Count": 1,
}


def test_fetch_esp32_device_status_with_value_wrapper_online() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/devices"
        return httpx.Response(200, json=CONFIRMED_DEVICES_PAYLOAD)

    client = BackendApiClient(transport=httpx.MockTransport(handler))
    result = fetch_esp32_device_status(client, "ESP32_001")
    assert result["api_ok"] is True
    assert result["device_id"] == "ESP32_001"
    assert result["status"] == "online"
    assert result["last_seen"] == "2026-12-12T20:07:38.791784+05:30"
    assert result["error"] is None


def test_fetch_esp32_device_status_with_list_offline() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json=[{"id": 1, "device_id": "ESP32_001", "device_status": "offline", "last_seen": None}],
        )

    client = BackendApiClient(transport=httpx.MockTransport(handler))
    result = fetch_esp32_device_status(client, "ESP32_001")
    assert result["api_ok"] is True
    assert result["status"] == "offline"


def test_fetch_esp32_device_status_does_not_mask_api_or_parse_errors_as_offline() -> None:
    def err_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("Connection refused", request=request)

    err_client = BackendApiClient(transport=httpx.MockTransport(err_handler))
    err_res = fetch_esp32_device_status(err_client, "ESP32_001")
    assert err_res["api_ok"] is False
    assert err_res["status"] == "api_error"

    def bad_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"unexpected": "shape"})

    bad_client = BackendApiClient(transport=httpx.MockTransport(bad_handler))
    bad_res = fetch_esp32_device_status(bad_client, "ESP32_001")
    assert bad_res["api_ok"] is False
    assert bad_res["status"] == "parse_error"


def test_render_devices_displays_online_and_api_error_distinctly() -> None:
    devices = extract_devices_list(CONFIRMED_DEVICES_PAYLOAD)
    online_rendered = str(render_devices(devices, {"freshness": "stale"}, {}))
    assert "ESP32_001" in online_rendered
    assert "Status: ONLINE" in online_rendered

    err_rendered = str(render_devices([], {"freshness": "offline"}, {}, device_error="HTTP 500"))
    assert "API Error (HTTP 500)" in err_rendered
    assert "Status: OFFLINE" not in err_rendered


def test_topbar_callback_uses_device_store_status() -> None:
    dash_app = create_app()
    fn = dash_app.callback_map["..topbar-backend-pill.className...topbar-backend-pill.children...topbar-device-pill.className...topbar-device-pill.children...topbar-last-updated.children.."]["callback"].__wrapped__

    b_cls, _b_ch, d_cls, d_ch, ts_label = fn(
        {"backend_online": True},
        {"freshness": "offline", "reading": None},
        {
            "api_ok": True,
            "status": "online",
            "device_id": "ESP32_001",
            "last_seen": "2026-12-12T20:07:38.791784+05:30",
        },
    )
    assert "online" in b_cls
    assert "online" in d_cls
    assert "ESP32: ONLINE" in str(d_ch)
    assert "2026-12-12 14:37:38 UTC" in ts_label

    _b_cls2, _b_ch2, d_cls2, d_ch2, _ts2 = fn(
        {"backend_online": True},
        {"freshness": "offline", "reading": None},
        {"api_ok": False, "status": "parse_error", "error": "Unexpected /api/devices response format"},
    )
    assert "warning" in d_cls2
    assert "ESP32: API Error" in str(d_ch2)
