"""CircuitReading ORM model."""

from decimal import Decimal

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CircuitReading(Base):
    __tablename__ = "circuit_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    reading_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("readings.id", ondelete="CASCADE"), index=True, nullable=False
    )
    circuit_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("circuits.id", ondelete="CASCADE"), index=True, nullable=False
    )
    current: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    power: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    valid: Mapped[bool] = mapped_column(Boolean, nullable=False)

    reading = relationship("Reading", back_populates="circuit_readings")
    circuit = relationship("Circuit", back_populates="circuit_readings")
