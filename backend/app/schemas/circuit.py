"""Circuit response schemas."""

from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class CircuitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: int
    circuit_id: str
    circuit_name: str
    is_active: bool
    created_at: datetime


class CircuitReadingItemOut(BaseModel):
    reading_id: str
    device_id: str
    circuit_id: str
    current: Decimal
    power: Decimal
    valid: bool
    timestamp: datetime | None
    received_at: datetime
