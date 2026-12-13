"""Resilient HTTP client with pooling, TTL cache, single-flight dedupe, batching."""

from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any

import httpx


@dataclass(frozen=True)
class ApiResult:
    ok: bool
    data: Any = None
    error: str | None = None
    status_code: int | None = None


_POOL_LOCK = threading.Lock()
_SHARED_CLIENTS: dict[tuple[str, float], httpx.Client] = {}
_CACHE_LOCK = threading.Lock()
# key -> (expires_at, result)
_RESPONSE_CACHE: dict[tuple[str, str, tuple[tuple[str, Any], ...]], tuple[float, ApiResult]] = {}
# key -> in-flight request shared by concurrent callbacks
_INFLIGHT: dict[tuple[str, str, tuple[tuple[str, Any], ...]], "_Flight"] = {}


class _Flight:
    __slots__ = ("event", "result")

    def __init__(self) -> None:
        self.event = threading.Event()
        self.result: ApiResult | None = None


def _get_shared_client(base_url: str, timeout_s: float) -> httpx.Client:
    key = (base_url, timeout_s)
    with _POOL_LOCK:
        client = _SHARED_CLIENTS.get(key)
        if client is None or client.is_closed:
            client = httpx.Client(
                base_url=base_url,
                timeout=httpx.Timeout(timeout_s, connect=min(0.6, timeout_s)),
                limits=httpx.Limits(max_keepalive_connections=12, max_connections=24),
            )
            _SHARED_CLIENTS[key] = client
        return client


def clear_api_cache() -> None:
    """Clear cached responses (useful for tests or manual refresh)."""
    with _CACHE_LOCK:
        _RESPONSE_CACHE.clear()


def _cache_key(base_url: str, path: str, params: dict[str, Any] | None) -> tuple[str, str, tuple[tuple[str, Any], ...]]:
    return (base_url, path, tuple(sorted((params or {}).items())))


class BackendApiClient:
    """Thin wrapper around httpx.Client with pooling, TTL cache and single-flight."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8000",
        timeout_s: float = 1.5,
        cache_ttl_s: float = 4.5,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        self.cache_ttl_s = cache_ttl_s
        self._transport = transport

    def get_json(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        use_cache: bool = True,
        cache_ttl_s: float | None = None,
    ) -> ApiResult:
        """GET a JSON endpoint.

        ``cache_ttl_s`` overrides the instance TTL for this call (0 disables reuse),
        which lets slow-changing endpoints such as /api/health be polled far less
        often than live telemetry without changing any API contract.
        """
        ttl = self.cache_ttl_s if cache_ttl_s is None else cache_ttl_s
        cacheable = use_cache and self._transport is None and ttl > 0
        key = _cache_key(self.base_url, path, params)

        if cacheable:
            cached = self._cache_get(key)
            if cached is not None:
                return cached

        if self._transport is not None:
            return self._fetch_uncached(path, params)

        # Single-flight: concurrent callbacks asking for the same data share one request.
        is_owner = False
        with _CACHE_LOCK:
            flight = _INFLIGHT.get(key)
            if flight is None:
                flight = _Flight()
                _INFLIGHT[key] = flight
                is_owner = True

        if not is_owner:
            flight.event.wait(timeout=self.timeout_s + 1.0)
            if flight.result is not None:
                return flight.result
            return ApiResult(ok=False, error="Backend request timed out")

        try:
            result = self._fetch_uncached(path, params)
            flight.result = result
            if cacheable and result.ok:
                with _CACHE_LOCK:
                    _RESPONSE_CACHE[key] = (time.monotonic() + ttl, result)
            return result
        finally:
            with _CACHE_LOCK:
                _INFLIGHT.pop(key, None)
            flight.event.set()

    def _cache_get(self, key: tuple[str, str, tuple[tuple[str, Any], ...]]) -> ApiResult | None:
        now = time.monotonic()
        with _CACHE_LOCK:
            entry = _RESPONSE_CACHE.get(key)
            if entry is None:
                return None
            if now >= entry[0]:
                _RESPONSE_CACHE.pop(key, None)
                return None
            return entry[1]

    def get_many(self, requests_spec: list[tuple[str, dict[str, Any] | None]]) -> list[ApiResult]:
        """Fetch multiple endpoints concurrently using the pooled client."""
        if not requests_spec:
            return []
        if len(requests_spec) == 1:
            p, prm = requests_spec[0]
            return [self.get_json(p, params=prm)]
        with ThreadPoolExecutor(max_workers=min(6, len(requests_spec))) as pool:
            futures = [pool.submit(self.get_json, p, prm) for p, prm in requests_spec]
            return [f.result() for f in futures]

    def _fetch_uncached(self, path: str, params: dict[str, Any] | None = None) -> ApiResult:
        try:
            if self._transport is not None:
                with httpx.Client(
                    base_url=self.base_url,
                    timeout=self.timeout_s,
                    transport=self._transport,
                ) as client:
                    resp = client.get(path, params=params)
            else:
                client = _get_shared_client(self.base_url, self.timeout_s)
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
