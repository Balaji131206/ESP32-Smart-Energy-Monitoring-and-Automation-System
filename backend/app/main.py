"""FastAPI application entrypoint."""

import logging

from fastapi import FastAPI

from app.api.routes.alerts import router as alerts_router
from app.api.routes.circuits import router as circuits_router
from app.api.routes.devices import router as devices_router
from app.api.routes.health import router as health_router
from app.api.routes.readings import router as readings_router
from app.api.routes.relays import router as relays_router
from app.api.routes.telemetry import router as telemetry_router
from app.core.config import get_settings

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

app = FastAPI(
    title="Smart Energy Monitoring & Automation API",
    version=settings.app_version,
    description="Local Wi-Fi backend for ESP32 energy telemetry and monitoring.",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(health_router)
app.include_router(telemetry_router)
app.include_router(devices_router)
app.include_router(readings_router)
app.include_router(circuits_router)
app.include_router(relays_router)
app.include_router(alerts_router)
