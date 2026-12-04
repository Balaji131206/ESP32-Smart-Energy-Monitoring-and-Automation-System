"""Read API tests for readings, pagination, filtering, circuits, and relays."""

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from tests.test_validation import make_valid_telemetry


def test_latest_and_detail_reading(api_client: TestClient) -> None:
    api_client.post("/api/telemetry", json=make_valid_telemetry("r-000001"))
    p2 = make_valid_telemetry("r-000002")
    p2["total_power"] = 1500.0
    api_client.post("/api/telemetry", json=p2)

    latest = api_client.get("/api/readings/latest?device_id=ESP32_001")
    assert latest.status_code == 200
    data = latest.json()
    assert data["reading_id"] == "r-000002"
    assert len(data["circuits"]) == 6
    assert len(data["relays"]) == 4

    by_id = api_client.get("/api/readings/r-000001?device_id=ESP32_001")
    assert by_id.status_code == 200
    assert by_id.json()["reading_id"] == "r-000001"


def test_readings_pagination_sorting_and_filtering(api_client: TestClient) -> None:
    for idx in range(1, 4):
        p = make_valid_telemetry(f"page-{idx:06d}")
        api_client.post("/api/telemetry", json=p)

    other = make_valid_telemetry("other-000001")
    other["device_id"] = "ESP32_002"
    api_client.post("/api/telemetry", json=other)

    res = api_client.get("/api/readings?device_id=ESP32_001&limit=2&offset=1&sort_order=asc")
    assert res.status_code == 200
    body = res.json()
    assert body["pagination"]["total"] == 3
    assert body["pagination"]["limit"] == 2
    assert body["pagination"]["offset"] == 1
    assert [item["reading_id"] for item in body["items"]] == ["page-000002", "page-000003"]

    now = datetime.now(timezone.utc)
    start = (now - timedelta(minutes=5)).isoformat().replace("+00:00", "Z")
    end = (now + timedelta(minutes=5)).isoformat().replace("+00:00", "Z")
    time_res = api_client.get(
        "/api/readings",
        params={"device_id": "ESP32_001", "start_time": start, "end_time": end},
    )
    assert time_res.status_code == 200
    assert time_res.json()["pagination"]["total"] == 3


def test_circuit_readings_and_relay_history(api_client: TestClient) -> None:
    api_client.post("/api/telemetry", json=make_valid_telemetry("hist-000001"))
    api_client.post("/api/telemetry", json=make_valid_telemetry("hist-000002"))

    c_res = api_client.get("/api/circuits/circuit_1/readings?device_id=ESP32_001")
    assert c_res.status_code == 200
    c_items = c_res.json()
    assert len(c_items) == 2
    assert c_items[0]["reading_id"] == "hist-000002"

    r_list = api_client.get("/api/relays?device_id=ESP32_001")
    assert r_list.status_code == 200
    assert len(r_list.json()) == 4

    r_hist = api_client.get("/api/relays/relay_1/history?device_id=ESP32_001")
    assert r_hist.status_code == 200
    assert len(r_hist.json()) == 2
    assert r_hist.json()[0]["actual_state"] is None
    assert r_hist.json()[0]["feedback_available"] is False
