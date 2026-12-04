# System Architecture — Phase 1

## Overview

The Smart Energy Monitoring and Automation System is a **local Wi-Fi-only** architecture with zero cloud hosting or external database dependencies.

```text
ESP32 WROOM-32 (Phase 1: Simulated Sensors + 4 Relays)
  |
  | Local Wi-Fi (HTTP POST /api/telemetry every 5s)
  v
Wi-Fi Router (Local LAN)
  |
  v
Windows 11 Laptop
  |-- Phase 1: Temporary Python HTTP Receiver (scripts/telemetry_receiver.py)
  |-- Phase 2+: FastAPI Backend + PostgreSQL + Plotly Dash Dashboard
```

## Phase 1 Boundaries & Safety

- **No mains electrical connections** and **no physical CT/PZEM sensors** are connected in Phase 1.
- **No arbitrary network relay commands** are accepted in Phase 1; all 4 relays initialize to **SAFE OFF** at boot.
- **Offline resilience:** If Wi-Fi or the laptop receiver is unavailable, the ESP32 continues sensor simulation, energy integration, and safe relay management without blocking.
- **Future offline buffering:** `HttpTelemetryClient::send()` returns an explicit `HttpSendResult` (`attempted`, `acknowledged`, `status_code`, `error`) so a persistent ring buffer (e.g., LittleFS) can be layered in later without changing `TelemetryManager` or `SimulatedSensorManager`.
