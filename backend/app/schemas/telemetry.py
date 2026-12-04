"""Pydantic schemas for ESP32 telemetry ingestion (Phase 1 v1.0 contract)."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator, model_validator

EXPECTED_CIRCUIT_IDS = {f"circuit_{i}" for i in range(1, 7)}
EXPECTED_RELAY_IDS = {f"relay_{i}" for i in range(1, 5)}


def _validate_non_negative_number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Must be a numeric value (booleans are not allowed)")
    if value < 0:
        raise ValueError("Electrical measurement must be non-negative")
    return float(value)


NonNegativeNumber = Annotated[float, field_validator]


class CircuitTelemetryIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=1, max_length=32)
    current: float
    power: float
    valid: StrictBool

    @field_validator("current", "power", mode="before")
    @classmethod
    def check_numeric(cls, v: object) -> float:
        return _validate_non_negative_number(v)


class RelayTelemetryIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=1, max_length=32)
    commanded_state: StrictBool
    feedback_available: StrictBool
    actual_state: StrictBool | None = None

    @model_validator(mode="after")
    def check_feedback_consistency(self) -> RelayTelemetryIn:
        if not self.feedback_available and self.actual_state is not None:
            raise ValueError("actual_state must be null when feedback_available is false")
        return self


class TelemetryIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"]
    device_id: str = Field(..., min_length=1, max_length=64)
    reading_id: str = Field(..., min_length=1, max_length=64)
    ts: datetime | None = None
    ts_valid: StrictBool
    mode: Literal["simulated", "live"]
    voltage: float
    total_current: float
    total_power: float
    energy_kwh: float
    circuits: list[CircuitTelemetryIn] = Field(..., min_length=6, max_length=6)
    relays: list[RelayTelemetryIn] = Field(..., min_length=4, max_length=4)

    @field_validator("voltage", "total_current", "total_power", "energy_kwh", mode="before")
    @classmethod
    def check_non_negative(cls, v: object) -> float:
        return _validate_non_negative_number(v)

    @model_validator(mode="after")
    def check_payload_integrity(self) -> TelemetryIn:
        if self.ts_valid and self.ts is None:
            raise ValueError("ts must be provided when ts_valid is true")

        circuit_ids = [c.id for c in self.circuits]
        if len(set(circuit_ids)) != 6 or set(circuit_ids) != EXPECTED_CIRCUIT_IDS:
            raise ValueError(
                "circuits must contain exactly circuit_1 through circuit_6 with no duplicates"
            )

        relay_ids = [r.id for r in self.relays]
        if len(set(relay_ids)) != 4 or set(relay_ids) != EXPECTED_RELAY_IDS:
            raise ValueError(
                "relays must contain exactly relay_1 through relay_4 with no duplicates"
            )

        return self


class TelemetryAck(BaseModel):
    status: Literal["accepted", "duplicate"]
    device_id: str
    reading_id: str
    received_at: datetime
