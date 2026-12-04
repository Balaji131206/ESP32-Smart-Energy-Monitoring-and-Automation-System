"""Read API tests for devices and circuits against smart_energy_monitor_test."""

from fastapi.testclient import TestClient

from tests.test_validation import make_valid_telemetry


def test_list_and_get_device(api_client: TestClient) -> None:
    res = api_client.post("/api/telemetry", json=make_valid_telemetry("dev-000001"))
    assert res.status_code == 201

    list_res = api_client.get("/api/devices")
    assert list_res.status_code == 200
    devices = list_res.json()
    assert len(devices) == 1
    assert devices[0]["device_id"] == "ESP32_001"

    detail_res = api_client.get("/api/devices/ESP32_001")
    assert detail_res.status_code == 200
    assert detail_res.json()["device_id"] == "ESP32_001"


def test_get_unknown_device_returns_404(api_client: TestClient) -> None:
    res = api_client.get("/api/devices/DOES_NOT_EXIST")
    assert res.status_code == 404


def test_list_circuits_returns_six(api_client: TestClient) -> None:
    res = api_client.post("/api/telemetry", json=make_valid_telemetry("dev-000002"))
    assert res.status_code == 201

    circuits_res = api_client.get("/api/circuits?device_id=ESP32_001")
    assert circuits_res.status_code == 200
    circuits = circuits_res.json()
    assert len(circuits) == 6
    assert [c["circuit_id"] for c in circuits] == [f"circuit_{i}" for i in range(1, 7)]
