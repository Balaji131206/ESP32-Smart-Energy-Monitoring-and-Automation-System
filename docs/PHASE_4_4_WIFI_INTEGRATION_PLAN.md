# Phase 4.4 — Local Wi-Fi Integration Plan (Audit & Preparation)

**Status:** Audit & Preparation Only (No firmware modified or uploaded yet)  
**Target:** `firmware/esp32-controller/` → Local Wi-Fi → FastAPI (`0.0.0.0:8000`) → PostgreSQL (`127.0.0.1:5433`)

---

## 1. Current Firmware Status (`firmware/esp32-controller/`)

- **Wi-Fi (`src/communication/wifi_manager.cpp`):** Implemented as a non-blocking STA state machine (`kConnecting`, `kConnected`, `kWaitingReconnect`) with `15000 ms` connect timeout, `10000 ms` reconnect interval, IP/RSSI logging, and `WiFi.setAutoReconnect(false)` so reconnection never blocks `loop()`.
- **HTTP Client (`src/communication/http_telemetry_client.cpp`):** Implemented with `HTTPClient`, `2000 ms` connect timeout, `3000 ms` response timeout, `2xx` acknowledgment check, and `15000 ms` backoff after `3` consecutive failures.
- **Telemetry (`src/services/telemetry_manager.cpp`):** Emits `schema_version: "1.0"`, `device_id: "ESP32_001"`, unique `<boot_id>-<seq>` `reading_id`, honest `ts` / `ts_valid` (`null` when SNTP unsynced), `mode: "simulated"`, **2** circuits (`circuit_1`, `circuit_2`), and **2** relays (`relay_1`, `relay_2`).
- **Relays (`src/control/relay_manager.cpp`):** `kRelayCount = 2`, `kRelayPins = {18, 19}`, SAFE OFF at boot.

## 2. Backend Schema Compatibility (`backend/app/schemas/telemetry.py`)

- **Status:** **100% Compatible** for `POST /api/telemetry`.
- `TelemetryIn` requires `schema_version == "1.0"`, `mode` in `("simulated", "live")`, `circuits` (`min_length=2, max_length=2`, `circuit_1` & `circuit_2`), and `relays` (`min_length=2, max_length=2`, `relay_1` & `relay_2`).
- **Sensor Integrity Rule:** Until SCT conditioning/calibration and PZEM-004T integration are completed in production, keep `mode = "simulated"` and never transmit uncalibrated SCT mV as real amperes.

## 3. Files Requiring Modification / Creation in Phase 4.4

1. **`firmware/esp32-controller/include/wifi_secrets.h`** *(created locally, gitignored — never commit)*:
   - `WIFI_SSID`: `"new"`
   - `WIFI_PASSWORD`: Set locally by user (never printed to Serial Monitor or committed)
   - `TELEMETRY_ENDPOINT_URL`: `"http://192.168.0.204:8000/api/telemetry"`
   - Template reference: `firmware/esp32-controller/include/wifi_secrets.example.h` (placeholder values only).
2. **Pin Alignment Note (`firmware/esp32-controller/include/pin_config.h`):**
   - Currently reserves `kReservedPzemRxPin = 16`, `kReservedPzemTxPin = 17`, and `kReservedCtAdc1Pins = {32, 33}`.
   - Before integrating real PZEM/SCT hardware into production firmware (post-Phase 4.4 Wi-Fi test), update to match confirmed physical pins: PZEM RX=`22`, TX=`21`, SCT1=`33`, SCT2=`32`.

## 4. Network & Security Configuration

- **Laptop Wi-Fi IPv4:** `192.168.0.204` (verified via `Get-NetIPAddress`; do **not** use `localhost` or `127.0.0.1` in ESP32 firmware).
- **FastAPI:** Run `uvicorn app.main:app --host 0.0.0.0 --port 8000` (LAN-accessible).
- **PostgreSQL:** Remains bound to `127.0.0.1:5433` (never exposed to LAN).
- **Windows Firewall:** Allow inbound TCP `8000` on Private/Home Wi-Fi profile only.
- **No Cloud / No Blynk:** Local Wi-Fi only; credentials stay in gitignored `wifi_secrets.h` and `backend/.env`.

## 5. Step-by-Step Phase 4.4 Testing Procedure

1. Open `firmware/esp32-controller/include/wifi_secrets.h` and replace `REPLACE_WITH_WIFI_PASSWORD` with the password for Wi-Fi network `new`.
2. Verify your Windows 11 laptop and ESP32 are on the same `new` Wi-Fi network (`192.168.0.204`).
2. Start PostgreSQL (`127.0.0.1:5433`) and FastAPI (`uvicorn app.main:app --host 0.0.0.0 --port 8000`).
3. Verify laptop reachability from another LAN device or local probe (`http://192.168.0.204:8000/api/health`).
4. Compile and upload `firmware/esp32-controller` to `COM3` (holding `BOOT`), then monitor Serial at `115200` baud.
5. Confirm `[WIFI] Connected! IP=... RSSI=...` and `[HTTP] ACK (201)` every 5 seconds.
6. Test resilience: stop FastAPI briefly → confirm `[HTTP] FAIL` + `15s` backoff without freezing relays; restart FastAPI → confirm automatic recovery (`201`).
7. Test Wi-Fi drop/restore → confirm `[WIFI] Connection lost` and automatic reconnection without duplicate `reading_id`s.
8. Verify stored rows in `smart_energy_monitor` (`GET /api/readings/latest?device_id=ESP32_001`) and live updates on `http://127.0.0.1:8050`.
