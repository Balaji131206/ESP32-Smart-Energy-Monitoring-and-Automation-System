"""Read-only queries for readings, circuit measurements, and relay snapshots."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.circuit import Circuit
from app.models.circuit_reading import CircuitReading
from app.models.device import Device
from app.models.reading import Reading
from app.models.relay_state import RelayState
from app.schemas.circuit import CircuitReadingItemOut
from app.schemas.common import PaginationMeta
from app.schemas.reading import (
    CircuitReadingOut,
    PaginatedReadingsOut,
    ReadingDetailOut,
    ReadingSummaryOut,
)
from app.schemas.relay import RelayHistoryItemOut, RelayStateOut
from app.utils.timestamps import ensure_utc


def _to_summary(reading: Reading) -> ReadingSummaryOut:
    return ReadingSummaryOut(
        id=reading.id,
        reading_id=reading.reading_id,
        device_id=reading.device.device_id,
        schema_version=reading.schema_version,
        mode=reading.mode,
        timestamp=reading.timestamp,
        ts_valid=reading.ts_valid,
        voltage=reading.voltage,
        total_current=reading.total_current,
        total_power=reading.total_power,
        energy_kwh=reading.energy_kwh,
        received_at=reading.received_at,
    )


def _to_detail(reading: Reading) -> ReadingDetailOut:
    circuits = sorted(
        [
            CircuitReadingOut(
                circuit_id=cr.circuit.circuit_id,
                current=cr.current,
                power=cr.power,
                valid=cr.valid,
            )
            for cr in reading.circuit_readings
        ],
        key=lambda c: c.circuit_id,
    )
    relays = sorted(
        [RelayStateOut.model_validate(rs) for rs in reading.relay_states],
        key=lambda r: r.relay_id,
    )
    return ReadingDetailOut(
        **_to_summary(reading).model_dump(),
        circuits=circuits,
        relays=relays,
    )


def list_readings(
    db: Session,
    device_id: str | None = None,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
    limit: int = 50,
    offset: int = 0,
    sort_order: str = "desc",
) -> PaginatedReadingsOut:
    base_stmt = select(Reading).join(Device, Reading.device_id == Device.id)
    count_stmt = select(func.count(Reading.id)).join(Device, Reading.device_id == Device.id)

    if device_id:
        base_stmt = base_stmt.where(Device.device_id == device_id)
        count_stmt = count_stmt.where(Device.device_id == device_id)

    start_utc = ensure_utc(start_time)
    end_utc = ensure_utc(end_time)
    if start_utc is not None:
        base_stmt = base_stmt.where(Reading.received_at >= start_utc)
        count_stmt = count_stmt.where(Reading.received_at >= start_utc)
    if end_utc is not None:
        base_stmt = base_stmt.where(Reading.received_at <= end_utc)
        count_stmt = count_stmt.where(Reading.received_at <= end_utc)

    total = int(db.scalar(count_stmt) or 0)

    order_cols = (
        (Reading.received_at.asc(), Reading.id.asc())
        if sort_order.lower() == "asc"
        else (Reading.received_at.desc(), Reading.id.desc())
    )
    stmt = (
        base_stmt.options(selectinload(Reading.device))
        .order_by(*order_cols)
        .limit(limit)
        .offset(offset)
    )
    rows = list(db.scalars(stmt))
    return PaginatedReadingsOut(
        items=[_to_summary(r) for r in rows],
        pagination=PaginationMeta(total=total, limit=limit, offset=offset),
    )


def get_latest_reading(db: Session, device_id: str | None = None) -> ReadingDetailOut | None:
    stmt = (
        select(Reading)
        .join(Device, Reading.device_id == Device.id)
        .options(
            selectinload(Reading.device),
            selectinload(Reading.circuit_readings).selectinload(CircuitReading.circuit),
            selectinload(Reading.relay_states),
        )
        .order_by(Reading.received_at.desc(), Reading.id.desc())
        .limit(1)
    )
    if device_id:
        stmt = stmt.where(Device.device_id == device_id)
    reading = db.scalar(stmt)
    return _to_detail(reading) if reading is not None else None


def get_reading_detail(
    db: Session, reading_id: str, device_id: str | None = None
) -> ReadingDetailOut | None:
    stmt = (
        select(Reading)
        .join(Device, Reading.device_id == Device.id)
        .options(
            selectinload(Reading.device),
            selectinload(Reading.circuit_readings).selectinload(CircuitReading.circuit),
            selectinload(Reading.relay_states),
        )
        .where(Reading.reading_id == reading_id)
        .order_by(Reading.received_at.desc())
        .limit(1)
    )
    if device_id:
        stmt = stmt.where(Device.device_id == device_id)
    reading = db.scalar(stmt)
    return _to_detail(reading) if reading is not None else None


def get_circuit_readings(
    db: Session,
    circuit_id: str,
    device_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[CircuitReadingItemOut]:
    stmt = (
        select(CircuitReading, Reading, Device, Circuit)
        .join(Reading, CircuitReading.reading_id == Reading.id)
        .join(Device, Reading.device_id == Device.id)
        .join(Circuit, CircuitReading.circuit_id == Circuit.id)
        .where(Circuit.circuit_id == circuit_id)
    )
    if device_id:
        stmt = stmt.where(Device.device_id == device_id)

    stmt = stmt.order_by(Reading.received_at.desc(), Reading.id.desc()).limit(limit).offset(offset)
    rows = db.execute(stmt).all()
    return [
        CircuitReadingItemOut(
            reading_id=reading.reading_id,
            device_id=device.device_id,
            circuit_id=circuit.circuit_id,
            current=cr.current,
            power=cr.power,
            valid=cr.valid,
            timestamp=reading.timestamp,
            received_at=reading.received_at,
        )
        for cr, reading, device, circuit in rows
    ]


ACTIVE_RELAY_IDS = {"relay_1", "relay_2"}


def list_relays(db: Session, device_id: str | None = None) -> list[RelayHistoryItemOut]:
    latest = get_latest_reading(db, device_id=device_id)
    if latest is None:
        return []
    return [
        RelayHistoryItemOut(
            reading_id=latest.reading_id,
            device_id=latest.device_id,
            relay_id=r.relay_id,
            commanded_state=r.commanded_state,
            feedback_available=r.feedback_available,
            actual_state=r.actual_state,
            timestamp=latest.timestamp,
            received_at=latest.received_at,
        )
        for r in latest.relays
        if r.relay_id in ACTIVE_RELAY_IDS
    ]


def get_relay_history(
    db: Session,
    relay_id: str,
    device_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[RelayHistoryItemOut]:
    stmt = (
        select(RelayState, Reading, Device)
        .join(Reading, RelayState.reading_id == Reading.id)
        .join(Device, Reading.device_id == Device.id)
        .where(RelayState.relay_id == relay_id)
    )
    if device_id:
        stmt = stmt.where(Device.device_id == device_id)

    stmt = stmt.order_by(Reading.received_at.desc(), Reading.id.desc()).limit(limit).offset(offset)
    rows = db.execute(stmt).all()
    return [
        RelayHistoryItemOut(
            reading_id=reading.reading_id,
            device_id=device.device_id,
            relay_id=rs.relay_id,
            commanded_state=rs.commanded_state,
            feedback_available=rs.feedback_available,
            actual_state=rs.actual_state,
            timestamp=reading.timestamp,
            received_at=reading.received_at,
        )
        for rs, reading, device in rows
    ]
