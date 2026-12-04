"""Reading ORM model."""

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Reading(Base):
    __tablename__ = "readings"
    __table_args__ = (
        UniqueConstraint("device_id", "reading_id", name="uq_readings_device_reading_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    reading_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    device_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("devices.id", ondelete="CASCADE"), index=True, nullable=False
    )
    schema_version: Mapped[str] = mapped_column(String(16), nullable=False)
    mode: Mapped[str] = mapped_column(String(32), nullable=False)
    timestamp: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), index=True, nullable=True
    )
    ts_valid: Mapped[bool] = mapped_column(Boolean, nullable=False)
    voltage: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    total_current: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    total_power: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    energy_kwh: Mapped[Decimal] = mapped_column(Numeric(14, 6), nullable=False)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True, nullable=False
    )

    device = relationship("Device", back_populates="readings")
    circuit_readings = relationship(
        "CircuitReading", back_populates="reading", cascade="all, delete-orphan"
    )
    relay_states = relationship(
        "RelayState", back_populates="reading", cascade="all, delete-orphan"
    )
