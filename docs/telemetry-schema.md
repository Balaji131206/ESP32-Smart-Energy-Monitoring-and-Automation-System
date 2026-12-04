# Telemetry Schema (`v1.0`)

## Units & Conventions

- `voltage`: Volts (`V`)
- `current` / `total_current`: Amperes (`A`)
- `power` / `total_power`: Estimated power in Watts (`W`, derived from `voltage * current` in simulated/CT mode — not true active power until PZEM-004T integration)
- `energy_kwh`: Kilowatt-hours (`kWh`), integrated using actual elapsed time:
  $$\Delta E_{\text{kWh}} = \frac{P_{\text{W}} \times \Delta t_{\text{s}}}{3{,}600{,}000}$$
- `ts`: UTC ISO 8601 (`YYYY-MM-DDTHH:MM:SSZ`) when SNTP time is valid, or `null` when unsynced.
- `ts_valid`: Boolean indicating whether `ts` is a valid synchronized UTC timestamp (`false` prevents fabricating timestamps when offline).

## Reading IDs & Time Strategy

- `reading_id` uses `<8-hex-boot-id>-<6-digit-monotonic-seq>` (e.g., `4a7f12c0-000001`).
- `boot_id` is generated once per boot via `esp_random()`, ensuring IDs never repeat across Wi-Fi reconnects.
- When `ts_valid` is `false`, the future FastAPI backend will record `device_ts = null`, `ts_valid = false`, and store `server_received_at` (UTC) as the authoritative ingestion timestamp.

## Example Payload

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
    { "id": "circuit_1", "current": 2.5, "power": 575.0, "valid": true },
    { "id": "circuit_2", "current": 0.8, "power": 184.0, "valid": true },
    { "id": "circuit_3", "current": 0.6, "power": 138.0, "valid": true },
    { "id": "circuit_4", "current": 0.5, "power": 115.0, "valid": true },
    { "id": "circuit_5", "current": 0.7, "power": 161.0, "valid": true },
    { "id": "circuit_6", "current": 0.3, "power": 69.0, "valid": true }
  ],
  "relays": [
    { "id": "relay_1", "commanded_state": false, "feedback_available": false, "actual_state": null },
    { "id": "relay_2", "commanded_state": false, "feedback_available": false, "actual_state": null },
    { "id": "relay_3", "commanded_state": false, "feedback_available": false, "actual_state": null },
    { "id": "relay_4", "commanded_state": false, "feedback_available": false, "actual_state": null }
  ]
}
```
