"""Reading query service with staleness detection and last-valid fallback."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from api import endpoints
from api.client import ApiResult, BackendApiClient


def parse_iso_utc(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        normalized = value.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def compute_freshness_status(
    received_at_iso: str | None,
    stale_threshold_s: int = 20,
    now_utc: datetime | None = None,
) -> str:
    dt = parse_iso_utc(received_at_iso)
    if dt is None:
        return "offline"
    now = now_utc or datetime.now(timezone.utc)
    age_s = (now - dt.astimezone(timezone.utc)).total_seconds()
    if age_s <= stale_threshold_s:
        return "fresh"
    if age_s <= max(stale_threshold_s * 3, 60):
        return "stale"
    return "offline"


def fetch_latest_with_fallback(
    client: BackendApiClient,
    previous_state: dict[str, Any] | None = None,
    device_id: str | None = None,
    stale_threshold_s: int = 20,
) -> dict[str, Any]:
    """Fetch latest reading, preserving last valid reading on temporary failure."""
    params = {"device_id": device_id} if device_id else None
    res: ApiResult = client.get_json(endpoints.READINGS_LATEST, params=params)
    if res.ok and isinstance(res.data, dict):
        freshness = compute_freshness_status(
            res.data.get("received_at"), stale_threshold_s=stale_threshold_s
        )
        return {
            "has_data": True,
            "is_stale": freshness != "fresh",
            "freshness": freshness,
            "reading": res.data,
            "error": None,
        }

    prev_reading = (previous_state or {}).get("reading")
    if prev_reading:
        return {
            "has_data": True,
            "is_stale": True,
            "freshness": "stale",
            "reading": prev_reading,
            "error": res.error or "Failed to refresh telemetry",
        }

    return {
        "has_data": False,
        "is_stale": False,
        "freshness": "offline" if res.status_code != 404 else "no_data",
        "reading": None,
        "error": res.error,
    }


def fetch_readings(
    client: BackendApiClient,
    device_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
    sort_order: str = "desc",
    start_time: str | None = None,
    end_time: str | None = None,
) -> ApiResult:
    params: dict[str, Any] = {"limit": limit, "offset": offset, "sort_order": sort_order}
    if device_id:
        params["device_id"] = device_id
    if start_time:
        params["start_time"] = start_time
    if end_time:
        params["end_time"] = end_time
    return client.get_json(endpoints.READINGS, params=params)


def fetch_circuit_readings(
    client: BackendApiClient,
    circuit_id: str,
    device_id: str | None = None,
    limit: int = 40,
) -> ApiResult:
    params: dict[str, Any] = {"limit": limit}
    if device_id:
        params["device_id"] = device_id
    return client.get_json(endpoints.CIRCUIT_READINGS.format(circuit_id=circuit_id), params=params)
