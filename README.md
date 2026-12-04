# ESP32 Smart Energy Monitoring and Automation System

Local Wi-Fi-based smart energy monitoring and automation system built on the ESP32 WROOM-32, FastAPI, PostgreSQL, and Plotly Dash.

> **Current Stage:** Phase 1 — ESP32 Project Setup & Firmware Development (Simulated Readings Only)

## Project Structure

```text
smart-energy-monitor/
├── firmware/
│   └── esp32-controller/
│       ├── src/
│       │   └── main.cpp
│       ├── platformio.ini
│       └── README.md
├── .gitignore
└── README.md
```

## Prerequisites (Windows 11)

- Python 3.13+
- Git
- PlatformIO Core (installed in `%USERPROFILE%\.platformio\penv`)

## Wi-Fi Configuration (Local Network Only)

1. Copy `firmware/esp32-controller/include/wifi_secrets.example.h` to `firmware/esp32-controller/include/wifi_secrets.h`.
2. Set your local router `WIFI_SSID` and `WIFI_PASSWORD` inside `wifi_secrets.h`.
3. `wifi_secrets.h` is excluded from Git via `.gitignore`. If omitted, the firmware still compiles using placeholder values from `wifi_secrets.example.h`.

## Build Commands (Windows PowerShell)

```powershell
cd C:\Projects\smart-energy-monitor\firmware\esp32-controller
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run
```

## Temporary HTTP Receiver (Phase 1 Testing)

Start the temporary Python receiver on your Windows 11 laptop:

```powershell
cd C:\Projects\smart-energy-monitor
python scripts/telemetry_receiver.py --host 0.0.0.0 --port 8000
```

Set `TELEMETRY_ENDPOINT_URL` in `firmware/esp32-controller/include/wifi_secrets.h` to `http://<LAPTOP_LAN_IP>:8000/api/telemetry` (do not use `localhost`).

## Automated Phase 1 Tests

```powershell
cd C:\Projects\smart-energy-monitor
python -m unittest discover -s tests/phase1 -v
```

## Upload & Serial Monitor (when ESP32 is connected on COM3)

`platformio.ini` is pre-configured with `upload_port = COM3` and `monitor_port = COM3`:

```powershell
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run --target upload
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" device monitor
```
