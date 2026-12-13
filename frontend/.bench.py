"""Temporary benchmark: measures route render + API cost against a mock backend."""

import json
import statistics
import time
from datetime import datetime, timedelta, timezone

import httpx

from api.client import BackendApiClient, clear_api_cache
from pages.alerts import render_alerts
from pages.analytics import render_analytics
from pages.automation import render_automation
from pages.devices import render_devices
from pages.live_monitoring import render_live_monitoring
from pages.overview import render_overview
from pages.relay_control import render_relay_control
from pages.settings import render_settings

LATENCY = 0.012
NOW = datetime.now(timezone.utc)


def reading(i):
    ts = (NOW - timedelta(seconds=5 * i)).isoformat()
    return {
        "reading_id": f"r-{i:04d}",
        "received_at": ts,
        "voltage": 230.1,
        "total_current": 4.4,
        "total_power": 980.0 + i,
        "energy_kwh": 0.0125 + i * 0.0001,
        "circuits": [
            {"circuit_id": "circuit_1", "current": 2.5, "power": 575.0, "valid": True},
            {"circuit_id": "circuit_2", "current": 0.8, "power": 184.0, "valid": True},
        ],
        "relays": [
            {"relay_id": f"relay_{n}", "commanded_state": False, "feedback_available": False, "actual_state": None}
            for n in range(1, 5)
        ],
    }


READINGS = [reading(i) for i in range(120)]
LATEST = reading(0)


def handler(request: httpx.Request) -> httpx.Response:
    time.sleep(LATENCY)
    path = request.url.path
    if path == "/api/health":
        return httpx.Response(200, json={"status": "ok", "database": "connected", "version": "0.2.0"})
    if path == "/api/readings/latest":
        return httpx.Response(200, json=LATEST)
    if path == "/api/readings":
        return httpx.Response(200, json={"items": READINGS[:40], "total": len(READINGS)})
    if path.startswith("/api/circuits/"):
        return httpx.Response(200, json=[{**READINGS[i], "power": 575.0} for i in range(40)])
    if path == "/api/relays":
        return httpx.Response(200, json=[{"relay_id": f"relay_{n}", "commanded_state": False, "feedback_available": False, "actual_state": None} for n in range(1, 5)])
    if "/history" in path:
        return httpx.Response(200, json=READINGS[:5])
    if path == "/api/alerts":
        return httpx.Response(200, json=[{"severity": "warning", "message": "test", "created_at": NOW.isoformat(), "alert_type": "test"}])
    if path == "/api/devices":
        return httpx.Response(200, json=[{"device_id": "ESP32_001", "device_status": "online", "last_seen": NOW.isoformat()}])
    return httpx.Response(404, json={"detail": "not found"})


TRANSPORT = httpx.MockTransport(handler)
TELEMETRY = {"has_data": True, "is_stale": False, "freshness": "fresh", "reading": LATEST, "error": None}
SETTINGS = {"tariff_per_kwh": 0.15, "currency_symbol": "$", "device_1_name": "AC Unit", "device_2_name": "Fridge"}


def client():
    return BackendApiClient(transport=TRANSPORT)


def render(path):
    c = client()
    if path == "/":
        r, c1, c2, a = c.get_many([
            ("/api/readings", {"limit": 25, "offset": 0, "sort_order": "desc"}),
            ("/api/circuits/circuit_1/readings", {"limit": 25}),
            ("/api/circuits/circuit_2/readings", {"limit": 25}),
            ("/api/alerts", {"limit": 5}),
        ])
        return render_overview(TELEMETRY, SETTINGS, r.data["items"], c1.data, c2.data, a.data)
    if path == "/live":
        r = c.get_json("/api/readings", params={"limit": 25, "offset": 0, "sort_order": "desc"})
        return render_live_monitoring(TELEMETRY, SETTINGS, r.data["items"])
    if path == "/analytics":
        r, c1, c2 = c.get_many([
            ("/api/readings", {"limit": 100, "offset": 0, "sort_order": "desc"}),
            ("/api/circuits/circuit_1/readings", {"limit": 100}),
            ("/api/circuits/circuit_2/readings", {"limit": 100}),
        ])
        return render_analytics(r.data["items"], c1.data, c2.data, SETTINGS)
    if path == "/relays":
        res = c.get_many([("/api/relays", None)] + [(f"/api/relays/relay_{n}/history", {"limit": 5}) for n in range(1, 5)])
        return render_relay_control(res[0].data, {f"relay_{n}": res[n].data for n in range(1, 5)})
    if path == "/automation":
        return render_automation()
    if path == "/alerts":
        a = c.get_json("/api/alerts", params={"limit": 50})
        return render_alerts(a.data)
    if path == "/devices":
        d = c.get_json("/api/devices")
        return render_devices(d.data, TELEMETRY, SETTINGS)
    return render_settings(SETTINGS, {"backend_online": True, "database": "connected", "version": "0.2.0"})


def payload_kb(node):
    return len(json.dumps(str(node))) / 1024


paths = ["/", "/live", "/analytics", "/relays", "/automation", "/alerts", "/devices", "/settings"]
print(f"mock latency per request: {LATENCY*1000:.0f} ms | requests/refresh cycle: health + latest + page-data")
nav_times = {}
for p in paths:
    samples = []
    for _ in range(5):
        clear_api_cache()
        t0 = time.perf_counter()
        node = render(p)
        samples.append((time.perf_counter() - t0) * 1000)
    nav_times[p] = 30
    print(f"nav {p:<11} render+fetch median {statistics.median(samples):7.1f} ms  payload {payload_kb(node):6.1f} KB")

# Current 5s refresh behaviour: health + latest + full page re-render (cache TTL 4.5s < 5s).
for p in ["/", "/live"]:
    samples = []
    for _ in range(3):
        c = client()
        t0 = time.perf_counter()
        c.get_json("/api/health")
        c.get_json("/api/readings/latest")
        render(p)
        samples.append((time.perf_counter() - t0) * 1000)
    print(f"refresh {p:<11} full rebuild median {statistics.median(samples):7.1f} ms")
