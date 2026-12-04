"""Resilient HTTP client for the local FastAPI backend."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx


@dataclass(frozen=True)
class ApiResult:
    ok: bool
    data: Any = None
    error: str | None = None
    status_code: int | None = None


class BackendApiClient:
    """Thin wrapper around httpx.Client with explicit error reporting."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8000",
        timeout_s: float = 3.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        self._transport = transport

    def get_json(self, path: str, params: dict[str, Any] | None = None) -> ApiResult:
        try:
            with httpx.Client(
                base_url=self.base_url,
                timeout=self.timeout_s,
                transport=self._transport,
            ) as client:
                resp = client.get(path, params=params)
                if 200 <= resp.status_code < 300:
                    return ApiResult(ok=True, data=resp.json(), status_code=resp.status_code)
                return ApiResult(
                    ok=False,
                    error=f"HTTP {resp.status_code}",
                    status_code=resp.status_code,
                )
        except httpx.TimeoutException:
            return ApiResult(ok=False, error="Backend request timed out")
        except httpx.RequestError as exc:
            return ApiResult(ok=False, error=f"Backend unreachable: {exc.__class__.__name__}")
        except ValueError:
            return ApiResult(ok=False, error="Invalid JSON response from backend")
