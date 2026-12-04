# Firmware Design — Phase 1

## Architecture Overview

The ESP32 firmware uses a modular C++ design under `firmware/esp32-controller/src/` with non-blocking `millis()`-based scheduling so that Wi-Fi reconnection or HTTP timeouts never freeze safety or monitoring tasks.

### Implemented Modules (Milestones 2–3)

1. **`AppController` (`src/app/app_controller.h`, `src/app/app_controller.cpp`)**
   - Initializes `RelayManager` **first** to guarantee safe OFF states at boot.
   - Coordinates non-blocking `loop()` execution (`1000 ms` sensor sampling, `5000 ms` telemetry generation, continuous Wi-Fi state updates).

2. **`WifiManager` (`src/communication/wifi_manager.h`, `src/communication/wifi_manager.cpp`)**
   - Manages local Wi-Fi STA connectivity without internet dependency.
   - Non-blocking state machine: `kUninitialized` -> `kConnecting` -> `kConnected` -> `kWaitingReconnect`.

3. **`RelayManager` (`src/control/relay_manager.h`, `src/control/relay_manager.cpp`)**
   - Controls 4 relay channels (`relay_1`..`relay_4`) with configurable polarity (`kRelayActiveLow`).
   - Pre-loads the OFF logic level before setting `OUTPUT` mode to prevent startup glitches.
   - Tracks `commanded_state` separately from `feedback_available` (`false`) and `actual_state` (`null`).

4. **`SimulatedSensorManager` (`src/sensors/simulated_sensor_manager.h`, `src/sensors/simulated_sensor_manager.cpp`)**
   - Generates deterministic smooth load profiles for 2 CT channels (`circuit_1`, `circuit_2`).
   - Computes per-channel estimated power (`voltage * current`), separate overall PZEM-004T v3.0 totals (`voltage`, `total_current`, `total_power`), and elapsed-time energy integration (`kWh`).

5. **`TelemetryManager` (`src/services/telemetry_manager.h`, `src/services/telemetry_manager.cpp`)**
   - Generates unique `reading_id` values (`<boot_id>-<seq>`).
   - Configures SNTP on Wi-Fi connection and tracks `ts_valid` honestly (`ts: null` when unsynced).
   - Serializes the Phase 1 JSON payload using `ArduinoJson` v7.

6. **`HttpTelemetryClient` (`src/communication/http_telemetry_client.h`, `src/communication/http_telemetry_client.cpp`)**
   - Sends `POST` requests with `Content-Type: application/json` to `TELEMETRY_ENDPOINT_URL`.
   - Enforces connect (`2000 ms`) and response (`3000 ms`) timeouts.
   - Only marks a reading as `acknowledged` on HTTP `2xx` responses.
   - Applies a `15000 ms` backoff after `3` consecutive failures to prevent unlimited rapid retries.
