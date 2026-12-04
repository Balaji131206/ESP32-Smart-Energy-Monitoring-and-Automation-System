"""PostgreSQL integration tests against smart_energy_monitor_test."""

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


def test_postgres_test_db_connection(test_engine: Engine) -> None:
    with test_engine.connect() as conn:
        result = conn.execute(text("SELECT current_database()")).scalar()
    assert result == "smart_energy_monitor_test"


def test_all_eight_tables_exist_in_test_db(test_engine: Engine) -> None:
    inspector = inspect(test_engine)
    tables = set(inspector.get_table_names())
    expected = {
        "devices",
        "readings",
        "circuits",
        "circuit_readings",
        "relay_states",
        "relay_events",
        "alerts",
        "schedules",
    }
    assert expected.issubset(tables)
