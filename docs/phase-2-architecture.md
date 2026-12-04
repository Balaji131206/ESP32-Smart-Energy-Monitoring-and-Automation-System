# Phase 2 Architecture — Backend & Local Database

## Network & Deployment Topology

```text
ESP32 WROOM-32 (Local Wi-Fi)
  |
  | HTTP POST http://<LAPTOP_LAN_IP>:8000/api/telemetry (every 5s)
  v
Local Wi-Fi Router
  |
  v
Windows 11 Laptop
  |-- FastAPI + Uvicorn (0.0.0.0:8000)
  |-- PostgreSQL 14.25 (127.0.0.1:5433 — localhost only, never LAN-exposed)
```

## Design Principles

- **Local-only:** No cloud hosting, no Blynk, no external database, and no router port forwarding.
- **Transactional Integrity:** Every telemetry packet (`Device` upsert + `Reading` + 6 `CircuitReading`s + 4 `RelayState`s) commits in a single PostgreSQL transaction. Any error rolls back the entire packet.
- **Idempotency & Conflict Protection:** `(device_id, reading_id)` uniquely identifies each packet. Identical retries return `200 OK` (`"status": "duplicate"`). Conflicting payloads under the same `reading_id` return `409 Conflict`.
- **Honest Time & Relay State:** `timestamp` is nullable when `ts_valid` is `false`; `received_at` records server UTC ingestion time. `actual_state` remains `null` when `feedback_available` is `false`.
- **Phase 2 Scope Boundaries:** No relay switching endpoints, no automation execution, no dashboard UI yet, and no authentication (planned for a later phase; keep on a trusted local Wi-Fi network only).
