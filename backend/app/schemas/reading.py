"""Reading response schemas."""

from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict

from app.schemas.common import PaginationMeta
from app.schemas.relay import RelayStateOut


class CircuitReadingOut(BaseModel):
    circuit_id: str
    current: Decimal
    power: Decimal
    valid: bool


class ReadingSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reading_id: str
    device_id: str
    schema_version: str
    mode: str
    timestamp: datetime | None
    ts_valid: bool
    voltage: Decimal
    total_current: Decimal
    total_power: Decimal
    energy_kwh: Decimal
    received_at: datetime


class ReadingDetailOut(ReadingSummaryOut):
    circuits: list[CircuitReadingOut]
    relays: list[RelayStateOut]


class PaginatedReadingsOut(BaseModel):
    items: list[ReadingSummaryOut]
    pagination: PaginationMeta
