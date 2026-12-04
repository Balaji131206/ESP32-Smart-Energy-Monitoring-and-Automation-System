"""Read-only relay status service (never fabricates actual physical state)."""

from __future__ import annotations

from typing import Any

from api import endpoints
from api.client import ApiResult, BackendApiClient


def format_relay_actual_state(relay: dict[str, Any]) -> str:
    """Return 'ON', 'OFF', or 'Unknown' based strictly on feedback_available."""
    if not relay.get("feedback_available") or relay.get("actual_state") is None:
        return "Unknown"
    return "ON" if relay["actual_state"] else "OFF"


def fetch_relays(client: BackendApiClient, device_id: str | None = None) -> ApiResult:
    params = {"device_id": device_id} if device_id else None
    return client.get_json(endpoints.RELAYS, params=params)


def fetch_relay_history(
    client: BackendApiClient,
    relay_id: str,
    device_id: str | None = None,
    limit: int = 20,
) -> ApiResult:
    params: dict[str, Any] = {"limit": limit}
    if device_id:
        params["device_id"] = device_id
    return client.get_json(endpoints.RELAY_HISTORY.format(relay_id=relay_id), params=params)
