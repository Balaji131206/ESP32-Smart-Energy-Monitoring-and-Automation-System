"""PostgreSQL integration tests for telemetry ingestion, idempotency, and rollback."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.circuit import Circuit
from app.models.circuit_reading import CircuitReading
from app.models.device import Device
from app.models.reading import Reading
from app.models.relay_state import RelayState
from tests.test_validation import make_valid_telemetry


def test_valid_telemetry_persists_all_records(
    api_client: TestClient, db_session: Session
) -> None:
    payload = make_valid_telemetry("boot1-000001")
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["status"] == "accepted"
    assert data["reading_id"] == "boot1-000001"

    assert db_session.scalar(select(func.count(Device.id))) == 1
    assert db_session.scalar(select(func.count(Reading.id))) == 1
    assert db_session.scalar(select(func.count(Circuit.id))) == 2
    assert db_session.scalar(select(func.count(CircuitReading.id))) == 2
    assert db_session.scalar(select(func.count(RelayState.id))) == 4

    reading = db_session.scalar(select(Reading).where(Reading.reading_id == "boot1-000001"))
    assert reading is not None
    assert float(reading.total_power) == 982.56


def test_null_timestamp_accepted_when_ts_valid_false(
    api_client: TestClient, db_session: Session
) -> None:
    payload = make_valid_telemetry("boot1-000002")
    payload["ts"] = None
    payload["ts_valid"] = False
    res = api_client.post("/api/telemetry", json=payload)
    assert res.status_code == 201

    reading = db_session.scalar(select(Reading).where(Reading.reading_id == "boot1-000002"))
    assert reading is not None
    assert reading.timestamp is None
    assert reading.ts_valid is False


def test_duplicate_telemetry_is_idempotent(
    api_client: TestClient, db_session: Session
) -> None:
    payload = make_valid_telemetry("boot1-000003")
    res1 = api_client.post("/api/telemetry", json=payload)
    assert res1.status_code == 201

    res2 = api_client.post("/api/telemetry", json=payload)
    assert res2.status_code == 200
    assert res2.json()["status"] == "duplicate"

    assert db_session.scalar(select(func.count(Reading.id))) == 1
    assert db_session.scalar(select(func.count(CircuitReading.id))) == 2
    assert db_session.scalar(select(func.count(RelayState.id))) == 4


def test_conflicting_duplicate_reading_id_returns_409(
    api_client: TestClient, db_session: Session
) -> None:
    payload1 = make_valid_telemetry("boot1-000004")
    res1 = api_client.post("/api/telemetry", json=payload1)
    assert res1.status_code == 201

    payload2 = make_valid_telemetry("boot1-000004")
    payload2["total_power"] = 9999.0
    res2 = api_client.post("/api/telemetry", json=payload2)
    assert res2.status_code == 409

    reading = db_session.scalar(select(Reading).where(Reading.reading_id == "boot1-000004"))
    assert reading is not None
    assert float(reading.total_power) == 982.56


def test_transaction_rollback_leaves_no_partial_rows(
    api_client: TestClient, db_session: Session
) -> None:
    payload = make_valid_telemetry("boot1-000005")
    with patch.object(db_session, "commit", side_effect=RuntimeError("Simulated DB failure")):
        with pytest.raises(RuntimeError, match="Simulated DB failure"):
            api_client.post("/api/telemetry", json=payload)

    assert db_session.scalar(select(func.count(Device.id))) == 0
    assert db_session.scalar(select(func.count(Reading.id))) == 0
    assert db_session.scalar(select(func.count(CircuitReading.id))) == 0
    assert db_session.scalar(select(func.count(RelayState.id))) == 0
