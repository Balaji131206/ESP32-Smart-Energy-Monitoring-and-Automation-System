"""Shared Pydantic schemas."""

from datetime import datetime
from pydantic import BaseModel


class ApiMessage(BaseModel):
    status: str
    detail: str


class PaginationMeta(BaseModel):
    total: int
    limit: int
    offset: int


class TimestampedResponse(BaseModel):
    received_at: datetime
