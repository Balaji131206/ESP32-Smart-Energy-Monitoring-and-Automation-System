"""Alert query service."""

from __future__ import annotations

from typing import Any

from api import endpoints
from api.client import ApiResult, BackendApiClient


def fetch_alerts(
    client: BackendApiClient,
    device_id: str | None = None,
    status_filter: str | None = None,
    limit: int = 50,
) -> ApiResult:
    params: dict[str, Any] = {"limit": limit}
    if device_id:
        params["device_id"] = device_id
    if status_filter:
        params["status"] = status_filter
    return client.get_json(endpoints.ALERTS, params=params)
