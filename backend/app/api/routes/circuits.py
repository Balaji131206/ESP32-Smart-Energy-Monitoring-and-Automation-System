"""Read-only circuit endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import pagination_params
from app.core.database import get_db
from app.schemas.circuit import CircuitOut, CircuitReadingItemOut
from app.services.device_service import list_circuits
from app.services.reading_service import get_circuit_readings

router = APIRouter(tags=["circuits"])


@router.get("/api/circuits", response_model=list[CircuitOut])
def get_circuits(
    device_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[CircuitOut]:
    return [CircuitOut.model_validate(c) for c in list_circuits(db, device_id=device_id)]


@router.get("/api/circuits/{circuit_id}/readings", response_model=list[CircuitReadingItemOut])
def get_circuit_measurement_history(
    circuit_id: str,
    device_id: str | None = Query(default=None),
    pagination: tuple[int, int] = Depends(pagination_params),
    db: Session = Depends(get_db),
) -> list[CircuitReadingItemOut]:
    limit, offset = pagination
    return get_circuit_readings(
        db=db,
        circuit_id=circuit_id,
        device_id=device_id,
        limit=limit,
        offset=offset,
    )
