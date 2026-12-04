# Phase 2 Test Report

## 1. Test Environment

- **OS:** Windows 11 Home Single Language (`10.0.26300`)
- **Python:** `3.13.2` (`backend/.venv`)
- **Database:** PostgreSQL `14.25` on `127.0.0.1:5433`
  - Production/dev database: `smart_energy_monitor`
  - Isolated test database: `smart_energy_monitor_test`
- **ESP32 Hardware:** Not connected (all Phase 2 tests use simulated telemetry payloads).

## 2. Executed Tests

### A. Phase 2 PostgreSQL Integration & API Suite (`pytest`)
- **Command:** `.\.venv\Scripts\pytest.exe -v`
- **Result:** **PASS** (`22 passed` against `smart_energy_monitor_test`)
- **Coverage:**
  - `test_database.py` (2): PostgreSQL connection & all 8 Alembic-migrated tables.
  - `test_health.py` (2): `GET /api/health` and Swagger `/docs`.
  - `test_validation.py` (7): Invalid JSON, missing fields, wrong circuit/relay counts, boolean-as-numeric, negative power, `actual_state` without feedback.
  - `test_telemetry.py` (5): Full packet persistence (device + reading + 6 circuits + 4 relays), `ts: null` when `ts_valid: false`, idempotent duplicate (`200`), conflicting duplicate (`409`), full transaction rollback.
  - `test_devices.py` (3): Device list/detail, `404` unknown device, 6 circuits list.
  - `test_readings.py` (3): Latest/detail reading, pagination/sorting/filtering, circuit readings & relay history.

### B. Live Uvicorn + PostgreSQL E2E Verification
- **Server:** `uvicorn app.main:app --host 127.0.0.1 --port 8000` connected to `smart_energy_monitor`
- **Observed Results:**
  - `GET /api/health` → `{"status":"ok","database":"connected","version":"0.2.0"}`
  - `POST /api/telemetry` (`e2e-sim-000001`) → `status: "accepted"`
  - `POST /api/telemetry` (retry `e2e-sim-000001`) → `status: "duplicate"`
  - `GET /api/readings/latest?device_id=ESP32_001` → `reading_id=e2e-sim-000001`, `circuits=6`, `relays=4`

### C. Phase 1 Regression Tests (`unittest`)
- **Command:** `python -m unittest discover -s tests/phase1 -v`
- **Result:** **PASS** (`10` tests)

## 3. Deferred Hardware Verification

- Live ESP32-to-FastAPI over local Wi-Fi (`POST http://<LAPTOP_LAN_IP>:8000/api/telemetry`) remains deferred until the ESP32-WROOM-32 is connected and flashed.
