"""Updated health endpoint with live database connectivity check."""

from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.core.database import check_database_status

router = APIRouter(tags=["health"])


@router.get("/api/health")
def get_health(settings: Settings = Depends(get_settings)) -> dict[str, str]:
    """Return API status, database connection status, and backend version."""
    db_status = check_database_status()
    return {
        "status": "ok",
        "database": db_status,
        "version": settings.app_version,
    }
