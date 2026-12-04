# Phase 2 API Documentation

Interactive Swagger UI is available at `http://localhost:8000/docs`.

## Endpoints

### Health
- `GET /api/health` → Returns `{"status": "ok", "database": "connected", "version": "0.2.0"}`.

### Telemetry Ingestion
- `POST /api/telemetry` → Validates and atomically stores a telemetry packet.
  - `201 Created`: `{"status": "accepted", "device_id": "ESP32_001", "reading_id": "...", "received_at": "..."}`
  - `200 OK`: `{"status": "duplicate", ...}` when identical `(device_id, reading_id)` is retried.
  - `409 Conflict`: Same `reading_id` with conflicting data.
  - `422 Unprocessable Entity`: Schema, type, count, or range validation failure.

Example payload:
```json
{
  "schema_version": "1.0",
  "device_id": "ESP32_001",
  "reading_id": "4a7f12c0-000001",
  "ts": "2026-12-04T16:55:00Z",
  "ts_valid": true,
  "mode": "simulated",
  "voltage": 230.0,
  "total_current": 5.4,
  "total_power": 1242.0,
  "energy_kwh": 0.001725,
  "circuits": [
    {"id": "circuit_1", "current": 2.5, "power": 575.0, "valid": true},
    {"id": "circuit_2", "current": 0.8, "power": 184.0, "valid": true},
    {"id": "circuit_3", "current": 0.6, "power": 138.0, "valid": true},
    {"id": "circuit_4", "current": 0.5, "power": 115.0, "valid": true},
    {"id": "circuit_5", "current": 0.7, "power": 161.0, "valid": true},
    {"id": "circuit_6", "current": 0.3, "power": 69.0, "valid": true}
  ],
  "relays": [
    {"id": "relay_1", "commanded_state": false, "feedback_available": false, "actual_state": null},
    {"id": "relay_2", "commanded_state": false, "feedback_available": false, "actual_state": null},
    {"id": "relay_3", "commanded_state": false, "feedback_available": false, "actual_state": null},
    {"id": "relay_4", "commanded_state": false, "feedback_available": false, "actual_state": null}
  ]
}
```

### Read-Only Queries
- `GET /api/devices` & `GET /api/devices/{device_id}`
- `GET /api/readings?device_id=ESP32_001&limit=50&offset=0&sort_order=desc` (also supports `start_time`, `end_time`)
- `GET /api/readings/latest?device_id=ESP32_001`
- `GET /api/readings/{reading_id}?device_id=ESP32_001`
- `GET /api/circuits?device_id=ESP32_001`
- `GET /api/circuits/{circuit_id}/readings?device_id=ESP32_001&limit=50&offset=0`
- `GET /api/relays?device_id=ESP32_001`
- `GET /api/relays/{relay_id}/history?device_id=ESP32_001&limit=50&offset=0`
- `GET /api/alerts?device_id=ESP32_001`
