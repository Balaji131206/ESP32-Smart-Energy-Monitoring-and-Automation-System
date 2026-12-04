"""Device and circuit query service."""

from __future__ import annotations

from typing import Any

from api import endpoints
from api.client import ApiResult, BackendApiClient


def fetch_health(client: BackendApiClient) -> dict[str, Any]:
    res = client.get_json(endpoints.HEALTH)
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


def fetch_circuits(client: BackendApiClient, device_id: str | None = None) -> ApiResult:
    params = {"device_id": device_id} if device_id else None
    return client.get_json(endpoints.CIRCUITS, params=params)
