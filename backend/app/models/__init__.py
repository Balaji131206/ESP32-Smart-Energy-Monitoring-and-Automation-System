"""ORM model exports for Alembic metadata discovery."""

from app.models.alert import Alert
from app.models.circuit import Circuit
from app.models.circuit_reading import CircuitReading
from app.models.device import Device
from app.models.reading import Reading
from app.models.relay_event import RelayEvent
from app.models.relay_state import RelayState
from app.models.schedule import Schedule

__all__ = [
    "Alert",
    "Circuit",
    "CircuitReading",
    "Device",
    "Reading",
    "RelayEvent",
    "RelayState",
    "Schedule",
]
