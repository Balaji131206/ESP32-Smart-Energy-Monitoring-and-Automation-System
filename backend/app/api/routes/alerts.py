"""Read-only alert endpoints (prepared for future alerting)."""

from datetime import datetime
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.api.dependencies import pagination_params
from app.core.database import get_db
from app.services.device_service import list_alerts

router = APIRouter(tags=["alerts"])


class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: int
    alert_type: str
    severity: str
    message: str
    created_at: datetime
    acknowledged_at: datetime | None
    status: str


@router.get("/api/alerts", response_model=list[AlertOut])
def get_alerts(
    device_id: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    pagination: tuple[int, int] = Depends(pagination_params),
    db: Session = Depends(get_db),
) -> list[AlertOut]:
    limit, offset = pagination
    rows = list_alerts(
        db=db,
        device_id=device_id,
        status_filter=status_filter,
        limit=limit,
        offset=offset,
    )
    return [AlertOut.model_validate(a) for a in rows]
