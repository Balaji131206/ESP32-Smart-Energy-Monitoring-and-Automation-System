"""Relay response schemas (read-only in Phase 2)."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class RelayStateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    relay_id: str
    commanded_state: bool
    feedback_available: bool
    actual_state: bool | None


class RelayHistoryItemOut(BaseModel):
    reading_id: str
    device_id: str
    relay_id: str
    commanded_state: bool
    feedback_available: bool
    actual_state: bool | None
    timestamp: datetime | None
    received_at: datetime
