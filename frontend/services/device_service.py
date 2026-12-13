"""Device and circuit query service."""

from __future__ import annotations

from typing import Any

from api import endpoints
from api.client import ApiResult, BackendApiClient


def fetch_health(client: BackendApiClient) -> dict[str, Any]:
    # Health changes slowly; reuse it for 15s instead of re-probing every 5s poll.
    res = client.get_json(endpoints.HEALTH, cache_ttl_s=15.0)
    if res.ok and isinstance(res.data, dict):
        return {
            "backend_online": True,
            "database": res.data.get("database", "unknown"),
            "version": res.data.get("version", "unknown"),
            "error": None,
        }
    return {
        "backend_online": False,
        "database": "unreachable",
        "version": "unavailable",
        "error": res.error or "Backend offline",
    }


def fetch_devices(client: BackendApiClient) -> ApiResult:
    return client.get_json(endpoints.DEVICES)


def extract_devices_list(payload: Any) -> list[dict[str, Any]]:
    """Normalize /api/devices payloads (raw list, {'value': [...]}, or {'items': [...]})."""
    if isinstance(payload, list):
        if not all(isinstance(item, dict) for item in payload):
            raise ValueError("Invalid /api/devices list element")
        return payload
    if isinstance(payload, dict):
        for key in ("value", "items", "devices"):
            if key in payload:
                items = payload[key]
                if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
                    raise ValueError(f"Invalid /api/devices '{key}' payload")
                return items
        if "device_id" in payload:
            return [payload]
    raise ValueError("Unexpected /api/devices response format")


def fetch_esp32_device_status(
    client: BackendApiClient,
    target_device_id: str = "ESP32_001",
) -> dict[str, Any]:
    """Fetch and normalize ESP32 device status from /api/devices without masking API errors as offline."""
    res = fetch_devices(client)
    if not res.ok:
        return {
            "api_ok": False,
            "device_id": target_device_id,
            "status": "api_error",
            "last_seen": None,
            "device": None,
            "error": res.error or f"HTTP {res.status_code}",
        }

    try:
        devices = extract_devices_list(res.data)
    except ValueError as exc:
        return {
            "api_ok": False,
            "device_id": target_device_id,
            "status": "parse_error",
            "last_seen": None,
            "device": None,
            "error": str(exc),
        }

    matched = next((d for d in devices if d.get("device_id") == target_device_id), None)
    if matched is None and devices:
        matched = devices[0]

    if matched is None:
        return {
            "api_ok": True,
            "device_id": target_device_id,
            "status": "not_found",
            "last_seen": None,
            "device": None,
            "error": None,
        }

    raw_status = str(matched.get("device_status") or "").strip().lower()
    if raw_status in ("online", "offline"):
        status = raw_status
    elif raw_status:
        status = raw_status
    else:
        status = "unknown"

    return {
        "api_ok": True,
        "device_id": matched.get("device_id") or target_device_id,
        "status": status,
        "last_seen": matched.get("last_seen"),
        "device": matched,
        "error": None,
    }


def fetch_circuits(client: BackendApiClient, device_id: str | None = None) -> ApiResult:
    params = {"device_id": device_id} if device_id else None
    return client.get_json(endpoints.CIRCUITS, params=params)
