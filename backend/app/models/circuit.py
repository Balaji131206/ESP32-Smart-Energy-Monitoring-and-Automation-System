"""Circuit definition ORM model."""

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Circuit(Base):
    __tablename__ = "circuits"
    __table_args__ = (
        UniqueConstraint("device_id", "circuit_id", name="uq_circuits_device_circuit_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("devices.id", ondelete="CASCADE"), index=True, nullable=False
    )
    circuit_id: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    circuit_name: Mapped[str] = mapped_column(String(128), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    device = relationship("Device", back_populates="circuits")
    circuit_readings = relationship(
        "CircuitReading", back_populates="circuit", cascade="all, delete-orphan"
    )
