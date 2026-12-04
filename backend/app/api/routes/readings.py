"""Read-only reading endpoints."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import SortOrder, pagination_params
from app.core.database import get_db
from app.schemas.reading import PaginatedReadingsOut, ReadingDetailOut
from app.services.reading_service import (
    get_latest_reading,
    get_reading_detail,
    list_readings,
)

router = APIRouter(tags=["readings"])


@router.get("/api/readings", response_model=PaginatedReadingsOut)
def get_readings(
    device_id: str | None = Query(default=None),
    start_time: datetime | None = Query(default=None),
    end_time: datetime | None = Query(default=None),
    sort_order: SortOrder = Query(default="desc"),
    pagination: tuple[int, int] = Depends(pagination_params),
    db: Session = Depends(get_db),
) -> PaginatedReadingsOut:
    limit, offset = pagination
    return list_readings(
        db=db,
        device_id=device_id,
        start_time=start_time,
        end_time=end_time,
        limit=limit,
        offset=offset,
        sort_order=sort_order,
    )


@router.get("/api/readings/latest", response_model=ReadingDetailOut)
def get_latest(
    device_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReadingDetailOut:
    latest = get_latest_reading(db, device_id=device_id)
    if latest is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No readings found",
        )
    return latest


@router.get("/api/readings/{reading_id}", response_model=ReadingDetailOut)
def get_reading_by_id(
    reading_id: str,
    device_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReadingDetailOut:
    detail = get_reading_detail(db, reading_id=reading_id, device_id=device_id)
    if detail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Reading '{reading_id}' not found",
        )
    return detail
