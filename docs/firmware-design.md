# Firmware Design — Phase 1

## Architecture Overview

The ESP32 firmware uses a modular C++ design under `firmware/esp32-controller/src/` with non-blocking `millis()`-based scheduling so that Wi-Fi reconnection or HTTP timeouts never freeze safety or monitoring tasks.

### Implemented Modules (Milestone 2)

1. **`AppController` (`src/app/app_controller.h`, `src/app/app_controller.cpp`)**
   - Initializes Serial (`115200` baud) and all subsystems.
   - Coordinates the non-blocking `loop()` execution.
   - Logs periodic application and Wi-Fi status every `5000 ms`.

2. **`WifiManager` (`src/communication/wifi_manager.h`, `src/communication/wifi_manager.cpp`)**
   - Manages local Wi-Fi STA connectivity without internet dependency.
   - Non-blocking state machine:
     - `kUninitialized` -> `kConnecting` -> `kConnected`
     - On connection timeout (`15000 ms`) or link loss -> `kWaitingReconnect` (`10000 ms`) -> `kConnecting`
   - Exposes `isConnected()`, `ipAddress()`, `rssi()`, and `stateName()`.
   - Never uses blocking `delay()` loops during reconnection.

### Configuration

- `include/app_config.h`: Timing constants, device ID (`ESP32_001`), and conditional inclusion of `wifi_secrets.h` (falling back to `wifi_secrets.example.h` for clean builds without committed credentials).
- `include/wifi_secrets.example.h`: Template for local Wi-Fi SSID and password.
- `include/wifi_secrets.h`: Private local credentials (excluded from Git via `.gitignore`).
