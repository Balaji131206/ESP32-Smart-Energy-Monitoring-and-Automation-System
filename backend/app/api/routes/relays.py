"""Read-only relay endpoints (no relay switching in Phase 2)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import pagination_params
from app.core.database import get_db
from app.schemas.relay import RelayHistoryItemOut
from app.services.reading_service import get_relay_history, list_relays

router = APIRouter(tags=["relays"])


@router.get("/api/relays", response_model=list[RelayHistoryItemOut])
def get_relays(
    device_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[RelayHistoryItemOut]:
    return list_relays(db=db, device_id=device_id)


@router.get("/api/relays/{relay_id}/history", response_model=list[RelayHistoryItemOut])
def get_relay_snapshot_history(
    relay_id: str,
    device_id: str | None = Query(default=None),
    pagination: tuple[int, int] = Depends(pagination_params),
    db: Session = Depends(get_db),
) -> list[RelayHistoryItemOut]:
    limit, offset = pagination
    return get_relay_history(
        db=db,
        relay_id=relay_id,
        device_id=device_id,
        limit=limit,
        offset=offset,
    )
