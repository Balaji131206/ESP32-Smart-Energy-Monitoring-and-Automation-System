"""Validation tests for POST /api/telemetry against smart_energy_monitor_test."""

from __future__ import annotations

import copy
from fastapi.testclient import TestClient


def make_valid_telemetry(reading_id: str = "4a7f12c0-000001") -> dict:
    return {
        "schema_version": "1.0",
        "device_id": "ESP32_001",
        "reading_id": reading_id,
        "ts": "2026-12-04T16:55:00Z",
        "ts_valid": True,
        "mode": "simulated",
        "voltage": 230.0,
        "total_current": 4.45,
        "total_power": 982.56,
        "energy_kwh": 0.001365,
        "circuits": [
            {"id": "circuit_1", "current": 2.5, "power": 575.0, "valid": True},
            {"id": "circuit_2", "current": 0.8, "power": 184.0, "valid": True},
        ],
        "relays": [
            {"id": "relay_1", "commanded_state": False, "feedback_available": False, "actual_state": None},
            {"id": "relay_2", "commanded_state": False, "feedback_available": False, "actual_state": None},
        ],
    }


def test_invalid_json_returns_422(api_client: TestClient) -> None:
    res = api_client.post(
        "/api/telemetry",
        content=b"{not-valid-json",
        headers={"Content-Type": "application/json"},
    )
    assert res.status_code == 422


def test_missing_required_field_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    del payload["voltage"]
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_one_circuit_rejected_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    payload["circuits"].pop()
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_three_circuits_rejected_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    payload["circuits"].append({"id": "circuit_3", "current": 0.6, "power": 138.0, "valid": True})
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_six_circuits_rejected_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    for idx in range(3, 7):
        payload["circuits"].append(
            {"id": f"circuit_{idx}", "current": 0.5, "power": 115.0, "valid": True}
        )
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_one_relay_rejected_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    payload["relays"].pop()
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_three_relays_rejected_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    payload["relays"].append(
        {"id": "relay_3", "commanded_state": False, "feedback_available": False, "actual_state": None}
    )
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_four_relays_rejected_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    for idx in (3, 4):
        payload["relays"].append(
            {"id": f"relay_{idx}", "commanded_state": False, "feedback_available": False, "actual_state": None}
        )
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_invalid_relay_id_rejected_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    payload["relays"][1]["id"] = "relay_3"
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_boolean_as_numeric_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    payload["circuits"][0]["current"] = True
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_negative_measurement_returns_422(api_client: TestClient) -> None:
    payload = make_valid_telemetry()
    payload["total_power"] = -10.0
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422


def test_actual_state_without_feedback_returns_422(api_client: TestClient) -> None:
    payload = copy.deepcopy(make_valid_telemetry())
    payload["relays"][0]["feedback_available"] = False
    payload["relays"][0]["actual_state"] = True
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 422
