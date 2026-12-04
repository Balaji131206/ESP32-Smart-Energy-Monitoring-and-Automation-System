"""Temporary Phase 1 HTTP telemetry receiver for ESP32 testing.

Listens on 0.0.0.0:8000 (configurable) and validates incoming JSON payloads
on POST /api/telemetry. Not for production use (FastAPI replaces this in Phase 2).
"""

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

EXPECTED_CIRCUITS = 2
EXPECTED_RELAYS = 4


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_telemetry(payload: Any) -> tuple[bool, str]:
    """Validate a Phase 1 telemetry payload against the v1.0 schema."""
    if not isinstance(payload, dict):
        return False, "Payload must be a JSON object"

    required_str_fields = ("schema_version", "device_id", "reading_id", "mode")
    for field in required_str_fields:
        if field not in payload or not isinstance(payload[field], str) or not payload[field]:
            return False, f"Missing or invalid string field: {field}"

    if "ts_valid" not in payload or not isinstance(payload["ts_valid"], bool):
        return False, "Missing or invalid boolean field: ts_valid"

    ts = payload.get("ts")
    if payload["ts_valid"]:
        if not isinstance(ts, str) or not ts:
            return False, "ts must be a non-empty ISO 8601 string when ts_valid is true"
    elif ts is not None and not isinstance(ts, str):
        return False, "ts must be null or a string when ts_valid is false"

    for field in ("voltage", "total_current", "total_power", "energy_kwh"):
        if field not in payload or not _is_number(payload[field]):
            return False, f"Missing or invalid numeric field: {field}"

    circuits = payload.get("circuits")
    if not isinstance(circuits, list) or len(circuits) != EXPECTED_CIRCUITS:
        return False, f"circuits must be a list of exactly {EXPECTED_CIRCUITS} items"

    for idx, circuit in enumerate(circuits):
        if not isinstance(circuit, dict):
            return False, f"circuits[{idx}] must be an object"
        if not isinstance(circuit.get("id"), str) or not circuit["id"]:
            return False, f"circuits[{idx}].id must be a non-empty string"
        if not _is_number(circuit.get("current")):
            return False, f"circuits[{idx}].current must be numeric"
        if not _is_number(circuit.get("power")):
            return False, f"circuits[{idx}].power must be numeric"
        if not isinstance(circuit.get("valid"), bool):
            return False, f"circuits[{idx}].valid must be boolean"

    relays = payload.get("relays")
    if not isinstance(relays, list) or len(relays) != EXPECTED_RELAYS:
        return False, f"relays must be a list of exactly {EXPECTED_RELAYS} items"

    for idx, relay in enumerate(relays):
        if not isinstance(relay, dict):
            return False, f"relays[{idx}] must be an object"
        if not isinstance(relay.get("id"), str) or not relay["id"]:
            return False, f"relays[{idx}].id must be a non-empty string"
        if not isinstance(relay.get("commanded_state"), bool):
            return False, f"relays[{idx}].commanded_state must be boolean"
        if not isinstance(relay.get("feedback_available"), bool):
            return False, f"relays[{idx}].feedback_available must be boolean"
        actual_state = relay.get("actual_state")
        if actual_state is not None and not isinstance(actual_state, bool):
            return False, f"relays[{idx}].actual_state must be boolean or null"

    return True, "ok"


class TelemetryHandler(BaseHTTPRequestHandler):
    """HTTP request handler for /api/telemetry."""

    verbose: bool = True

    def _send_json(self, status_code: int, body: dict[str, Any]) -> None:
        encoded = json.dumps(body).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: Any) -> None:
        if self.verbose:
            super().log_message(format, *args)

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/telemetry":
            self._send_json(404, {"status": "error", "detail": "Not found"})
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length)

        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            self._send_json(400, {"status": "error", "detail": f"Malformed JSON: {exc}"})
            return

        valid, reason = validate_telemetry(payload)
        if not valid:
            self._send_json(422, {"status": "error", "detail": reason})
            return

        if self.verbose:
            print(f"[TELEMETRY] reading_id={payload['reading_id']} "
                  f"V={payload['voltage']}V I={payload['total_current']}A "
                  f"P={payload['total_power']}W E={payload['energy_kwh']}kWh "
                  f"ts_valid={payload['ts_valid']}")

        self._send_json(200, {"status": "ok", "reading_id": payload["reading_id"]})


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), TelemetryHandler)
    print(f"Listening on http://{host}:{port}/api/telemetry (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down telemetry receiver.")
    finally:
        server.server_close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 1 temporary telemetry receiver")
    parser.add_argument("--host", default="0.0.0.0", help="Bind address (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="Listen port (default: 8000)")
    args = parser.parse_args()
    run_server(args.host, args.port)


if __name__ == "__main__":
    main()
