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

## Milestone 1 — Build Commands (Windows PowerShell)

```powershell
cd C:\Projects\smart-energy-monitor\firmware\esp32-controller
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run
```

## Upload & Serial Monitor (when ESP32 is connected on COM3)

`platformio.ini` is pre-configured with `upload_port = COM3` and `monitor_port = COM3`:

```powershell
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run --target upload
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" device monitor
```
