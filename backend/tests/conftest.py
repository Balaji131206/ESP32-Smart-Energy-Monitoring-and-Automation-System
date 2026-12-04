"""Pytest fixtures targeting the separate PostgreSQL test database."""

from __future__ import annotations

import os
from collections.abc import Generator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.core.database import get_db
from app.main import app


def get_test_database_url() -> str:
    """Return URL for smart_energy_monitor_test without modifying production DB."""
    explicit = os.environ.get("TEST_DATABASE_URL")
    if explicit:
        return explicit

    base_url = get_settings().database_url
    if not base_url:
        pytest.skip("DATABASE_URL not configured; PostgreSQL test skipped")

    parsed = make_url(base_url)
    return parsed.set(database="smart_energy_monitor_test").render_as_string(
        hide_password=False
    )


@pytest.fixture(scope="session")
def test_db_url() -> str:
    return get_test_database_url()


@pytest.fixture(scope="session")
def test_engine(test_db_url: str) -> Generator[Engine, None, None]:
    backend_dir = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("sqlalchemy.url", test_db_url)

    # Temporarily point settings.database_url to test DB for alembic/env.py
    prev_db_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = test_db_url
    get_settings.cache_clear()
    try:
        command.upgrade(alembic_cfg, "head")
    finally:
        if prev_db_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = prev_db_url
        get_settings.cache_clear()

    engine = create_engine(test_db_url, pool_pre_ping=True)
    yield engine
    engine.dispose()


@pytest.fixture()
def db_session(test_engine: Engine) -> Generator[Session, None, None]:
    with test_engine.begin() as conn:
        conn.execute(
            text(
                "TRUNCATE TABLE relay_states, circuit_readings, readings, "
                "circuits, relay_events, alerts, schedules, devices "
                "RESTART IDENTITY CASCADE"
            )
        )
    factory = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    session = factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture()
def api_client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
