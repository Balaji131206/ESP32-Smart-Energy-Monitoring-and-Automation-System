"""Device response schemas."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class DeviceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: str
    device_name: str
    firmware_version: str | None
    device_status: str
    last_seen: datetime | None
    created_at: datetime
    updated_at: datetime
