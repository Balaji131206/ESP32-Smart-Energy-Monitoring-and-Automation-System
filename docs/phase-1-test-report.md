# Phase 1 Test Report

## 1. Test Environment

- **OS:** Windows 11 Home Single Language (`10.0.26300`)
- **PlatformIO Core:** `6.2.0` (`espressif32@6.13.0`, `framework-arduinoespressif32@3.20017.241212`)
- **Python:** `3.13.2`
- **Hardware Status:** ESP32-WROOM-32 **not physically connected** (`COM3` pre-configured in `platformio.ini`, not opened).

## 2. Executed Tests (Passing)

### A. Firmware Build Tests (`pio run`)
- **Command:** `& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run`
- **Result:** **PASS** (`49.43s`, `0` errors, `0` warnings with `-Wall -Wextra`)
- **Memory Usage:**
  - RAM: `14.2%` (`46,612 / 327,680` bytes)
  - Flash: `62.6%` (`820,717 / 1,310,720` bytes)
- **Dependencies Resolved:** `ArduinoJson @ 7.4.3`, `HTTPClient @ 2.0.0`, `WiFi @ 2.0.0`

### B. Automated Python Schema & HTTP Receiver Tests (`unittest`)
- **Command:** `python -m unittest discover -s tests/phase1 -v`
- **Result:** **PASS** (`10` tests ran in `0.545s`, `OK`)
- **Covered Cases:**
  1. `test_valid_payload_passes` — Full v1.0 schema accepted.
  2. `test_unsynced_null_timestamp_passes_when_ts_valid_false` — Honest `ts: null` when `ts_valid: false`.
  3. `test_requires_exactly_six_circuits` — Rejects != 6 circuits.
  4. `test_requires_exactly_four_relays` — Rejects != 4 relays.
  5. `test_rejects_boolean_as_numeric_current` — Rejects `bool` masquerading as number.
  6. `test_energy_integration_formula_consistency` — Verifies `W * elapsed_s / 3,600,000`.
  7. `test_post_valid_telemetry_returns_200` — Live `ThreadingHTTPServer` returns HTTP `200`.
  8. `test_post_malformed_json_returns_400` — Returns HTTP `400` on invalid JSON.
  9. `test_post_invalid_schema_returns_422` — Returns HTTP `422` on missing required fields.
  10. `test_post_unknown_path_returns_404` — Returns HTTP `404` on non-telemetry routes.

## 3. Hardware Tests (Blocked / Deferred Until ESP32 Connected)

The following tests require a physical ESP32-WROOM-32 connected on `COM3` and could not be executed in offline mode:
- Firmware upload (`pio run --target upload`) on `COM3`
- Serial Monitor (`115200` baud) boot banner & JSON output inspection
- Physical relay GPIO `18, 19, 23, 25` boot-time OFF verification
- Live Wi-Fi router connection, invalid password, and disconnect/reconnect recovery
- Live ESP32-to-laptop `POST http://<LAPTOP_LAN_IP>:8000/api/telemetry` end-to-end delivery and receiver restart recovery

## 4. Known Limitations (By Design for Phase 1)

- Sensor values are simulated (`mode: "simulated"`); no SCT-013 or PZEM-004T hardware is integrated.
- Relays have `feedback_available: false` and `actual_state: null`.
- `scripts/telemetry_receiver.py` is a temporary testing server (replaced by FastAPI + PostgreSQL in Phase 2).
- Failed HTTP readings are logged and backed off (`15000 ms` after 3 failures) without persistent flash buffering yet.
