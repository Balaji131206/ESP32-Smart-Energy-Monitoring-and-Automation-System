"""Read-only queries for devices, circuits, and alerts."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.circuit import Circuit
from app.models.device import Device


def list_devices(db: Session) -> list[Device]:
    return list(db.scalars(select(Device).order_by(Device.id.asc())))


def get_device_by_device_id(db: Session, device_id: str) -> Device | None:
    return db.scalar(select(Device).where(Device.device_id == device_id))


def list_circuits(db: Session, device_id: str | None = None) -> list[Circuit]:
    stmt = select(Circuit).join(Device, Circuit.device_id == Device.id)
    if device_id:
        stmt = stmt.where(Device.device_id == device_id)
    stmt = stmt.order_by(Circuit.device_id.asc(), Circuit.circuit_id.asc())
    return list(db.scalars(stmt))


def list_alerts(
    db: Session,
    device_id: str | None = None,
    status_filter: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Alert]:
    stmt = select(Alert).join(Device, Alert.device_id == Device.id)
    if device_id:
        stmt = stmt.where(Device.device_id == device_id)
    if status_filter:
        stmt = stmt.where(Alert.status == status_filter)
    stmt = stmt.order_by(Alert.created_at.desc(), Alert.id.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt))
