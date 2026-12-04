"""Transactional telemetry ingestion service with idempotency and conflict detection."""

from __future__ import annotations

import logging
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.circuit import Circuit
from app.models.circuit_reading import CircuitReading
from app.models.device import Device
from app.models.reading import Reading
from app.models.relay_state import RelayState
from app.schemas.telemetry import TelemetryIn
from app.utils.timestamps import ensure_utc, utc_now

logger = logging.getLogger(__name__)


class TelemetryConflictError(Exception):
    """Raised when a duplicate reading_id has conflicting measurement data."""


def _dec(value: float, places: str) -> Decimal:
    return Decimal(str(value)).quantize(Decimal(places))


def _is_matching_reading(existing: Reading, payload: TelemetryIn) -> bool:
    return (
        existing.schema_version == payload.schema_version
        and existing.mode == payload.mode
        and existing.ts_valid == payload.ts_valid
        and ensure_utc(existing.timestamp) == ensure_utc(payload.ts)
        and existing.voltage == _dec(payload.voltage, "0.01")
        and existing.total_current == _dec(payload.total_current, "0.001")
        and existing.total_power == _dec(payload.total_power, "0.01")
        and existing.energy_kwh == _dec(payload.energy_kwh, "0.000001")
    )


def ingest_telemetry(db: Session, payload: TelemetryIn) -> tuple[str, Reading]:
    """Persist a telemetry packet in a single atomic transaction.

    Returns ("accepted", reading) or ("duplicate", existing_reading).
    Raises TelemetryConflictError on conflicting duplicate reading_id.
    """
    now = utc_now()
    try:
        device = db.scalar(select(Device).where(Device.device_id == payload.device_id))
        if device is None:
            device = Device(
                device_id=payload.device_id,
                device_name=payload.device_id,
                device_status="online",
                last_seen=now,
            )
            db.add(device)
            db.flush()
        else:
            device.device_status = "online"
            device.last_seen = now

        existing = db.scalar(
            select(Reading).where(
                Reading.device_id == device.id,
                Reading.reading_id == payload.reading_id,
            )
        )
        if existing is not None:
            if _is_matching_reading(existing, payload):
                db.rollback()
                logger.info(
                    "Duplicate telemetry ignored: device_id=%s reading_id=%s",
                    payload.device_id,
                    payload.reading_id,
                )
                return "duplicate", existing
            db.rollback()
            raise TelemetryConflictError(
                f"Conflicting payload for existing reading_id '{payload.reading_id}'"
            )

        reading = Reading(
            reading_id=payload.reading_id,
            device_id=device.id,
            schema_version=payload.schema_version,
            mode=payload.mode,
            timestamp=ensure_utc(payload.ts),
            ts_valid=payload.ts_valid,
            voltage=_dec(payload.voltage, "0.01"),
            total_current=_dec(payload.total_current, "0.001"),
            total_power=_dec(payload.total_power, "0.01"),
            energy_kwh=_dec(payload.energy_kwh, "0.000001"),
            received_at=now,
        )
        db.add(reading)
        db.flush()

        existing_circuits = {
            c.circuit_id: c
            for c in db.scalars(select(Circuit).where(Circuit.device_id == device.id))
        }

        for circuit_in in payload.circuits:
            circuit = existing_circuits.get(circuit_in.id)
            if circuit is None:
                circuit = Circuit(
                    device_id=device.id,
                    circuit_id=circuit_in.id,
                    circuit_name=circuit_in.id,
                    is_active=True,
                )
                db.add(circuit)
                db.flush()
                existing_circuits[circuit_in.id] = circuit

            db.add(
                CircuitReading(
                    reading_id=reading.id,
                    circuit_id=circuit.id,
                    current=_dec(circuit_in.current, "0.001"),
                    power=_dec(circuit_in.power, "0.01"),
                    valid=circuit_in.valid,
                )
            )

        for relay_in in payload.relays:
            db.add(
                RelayState(
                    reading_id=reading.id,
                    relay_id=relay_in.id,
                    commanded_state=relay_in.commanded_state,
                    feedback_available=relay_in.feedback_available,
                    actual_state=relay_in.actual_state,
                )
            )

        db.commit()
        db.refresh(reading)
        logger.info(
            "Telemetry stored: device_id=%s reading_id=%s power=%sW",
            payload.device_id,
            payload.reading_id,
            payload.total_power,
        )
        return "accepted", reading
    except Exception:
        db.rollback()
        raise
