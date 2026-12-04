"""Validated local settings persistence."""

from __future__ import annotations

import json
import os
from pathlib import Path

from pydantic import BaseModel, Field, field_validator

DEFAULT_SETTINGS_PATH = Path(__file__).resolve().parents[1] / ".dashboard_settings.json"


class DashboardSettings(BaseModel):
    backend_url: str = Field(default_factory=lambda: os.environ.get("BACKEND_BASE_URL", "http://127.0.0.1:8000"))
    refresh_interval_ms: int = Field(default=5000, ge=2000, le=60000)
    stale_threshold_s: int = Field(default=20, ge=5, le=300)
    tariff_per_kwh: float | None = Field(default=0.15, ge=0.0, le=100.0)
    currency_symbol: str = Field(default="$", min_length=1, max_length=4)
    device_1_name: str = Field(default="Device 1 (CT 1)", min_length=1, max_length=40)
    device_2_name: str = Field(default="Device 2 (CT 2)", min_length=1, max_length=40)
    notifications_enabled: bool = True

    @field_validator("backend_url")
    @classmethod
    def check_url(cls, value: str) -> str:
        cleaned = value.strip().rstrip("/")
        if not (cleaned.startswith("http://") or cleaned.startswith("https://")):
            raise ValueError("Backend URL must start with http:// or https://")
        return cleaned


def load_settings(path: Path = DEFAULT_SETTINGS_PATH) -> DashboardSettings:
    if not path.exists():
        return DashboardSettings()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return DashboardSettings.model_validate(raw)
    except Exception:
        return DashboardSettings()


def save_settings(settings: DashboardSettings, path: Path = DEFAULT_SETTINGS_PATH) -> DashboardSettings:
    path.write_text(settings.model_dump_json(indent=2), encoding="utf-8")
    return settings
