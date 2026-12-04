"""RelayState snapshot ORM model."""

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class RelayState(Base):
    __tablename__ = "relay_states"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    reading_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("readings.id", ondelete="CASCADE"), index=True, nullable=False
    )
    relay_id: Mapped[str] = mapped_column(String(32), nullable=False)
    commanded_state: Mapped[bool] = mapped_column(Boolean, nullable=False)
    feedback_available: Mapped[bool] = mapped_column(Boolean, nullable=False)
    actual_state: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    reading = relationship("Reading", back_populates="relay_states")
