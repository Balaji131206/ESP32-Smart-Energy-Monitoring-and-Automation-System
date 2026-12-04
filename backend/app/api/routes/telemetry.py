"""Telemetry ingestion API route."""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.telemetry import TelemetryAck, TelemetryIn
from app.services.telemetry_service import TelemetryConflictError, ingest_telemetry

router = APIRouter(tags=["telemetry"])


@router.post("/api/telemetry", response_model=TelemetryAck)
def post_telemetry(
    payload: TelemetryIn,
    response: Response,
    db: Session = Depends(get_db),
) -> TelemetryAck:
    """Validate and atomically store an ESP32 telemetry packet."""
    try:
        outcome, reading = ingest_telemetry(db, payload)
    except TelemetryConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    response.status_code = (
        status.HTTP_201_CREATED if outcome == "accepted" else status.HTTP_200_OK
    )
    return TelemetryAck(
        status=outcome,  # type: ignore[arg-type]
        device_id=payload.device_id,
        reading_id=reading.reading_id,
        received_at=reading.received_at,
    )
