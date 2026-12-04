"""Read-only device endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.device import DeviceOut
from app.services.device_service import get_device_by_device_id, list_devices

router = APIRouter(tags=["devices"])


@router.get("/api/devices", response_model=list[DeviceOut])
def get_devices(db: Session = Depends(get_db)) -> list[DeviceOut]:
    return [DeviceOut.model_validate(d) for d in list_devices(db)]


@router.get("/api/devices/{device_id}", response_model=DeviceOut)
def get_device(device_id: str, db: Session = Depends(get_db)) -> DeviceOut:
    device = get_device_by_device_id(db, device_id)
    if device is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    return DeviceOut.model_validate(device)
