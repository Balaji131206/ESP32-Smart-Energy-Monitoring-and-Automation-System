"""Automated Phase 1 tests for telemetry schema validation and HTTP receiver."""

from __future__ import annotations

import copy
import http.client
import json
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from telemetry_receiver import TelemetryHandler, validate_telemetry  # noqa: E402


def make_valid_payload() -> dict:
    return {
        "schema_version": "1.0",
        "device_id": "ESP32_001",
        "reading_id": "4a7f12c0-000001",
        "ts": "2026-12-04T16:55:00Z",
        "ts_valid": True,
        "mode": "simulated",
        "voltage": 230.0,
        "total_current": 5.4,
        "total_power": 1242.0,
        "energy_kwh": 0.001725,
        "circuits": [
            {"id": "circuit_1", "current": 2.5, "power": 575.0, "valid": True},
            {"id": "circuit_2", "current": 0.8, "power": 184.0, "valid": True},
            {"id": "circuit_3", "current": 0.6, "power": 138.0, "valid": True},
            {"id": "circuit_4", "current": 0.5, "power": 115.0, "valid": True},
            {"id": "circuit_5", "current": 0.7, "power": 161.0, "valid": True},
            {"id": "circuit_6", "current": 0.3, "power": 69.0, "valid": True},
        ],
        "relays": [
            {"id": "relay_1", "commanded_state": False, "feedback_available": False, "actual_state": None},
            {"id": "relay_2", "commanded_state": False, "feedback_available": False, "actual_state": None},
            {"id": "relay_3", "commanded_state": False, "feedback_available": False, "actual_state": None},
            {"id": "relay_4", "commanded_state": False, "feedback_available": False, "actual_state": None},
        ],
    }


class QuietTelemetryHandler(TelemetryHandler):
    verbose = False


class TelemetryValidationUnitTests(unittest.TestCase):
    def test_valid_payload_passes(self) -> None:
        ok, reason = validate_telemetry(make_valid_payload())
        self.assertTrue(ok, reason)

    def test_unsynced_null_timestamp_passes_when_ts_valid_false(self) -> None:
        payload = make_valid_payload()
        payload["ts"] = None
        payload["ts_valid"] = False
        ok, reason = validate_telemetry(payload)
        self.assertTrue(ok, reason)

    def test_requires_exactly_six_circuits(self) -> None:
        payload = make_valid_payload()
        payload["circuits"].pop()
        ok, _ = validate_telemetry(payload)
        self.assertFalse(ok)

    def test_requires_exactly_four_relays(self) -> None:
        payload = make_valid_payload()
        payload["relays"].pop()
        ok, _ = validate_telemetry(payload)
        self.assertFalse(ok)

    def test_rejects_boolean_as_numeric_current(self) -> None:
        payload = make_valid_payload()
        payload["circuits"][0]["current"] = True
        ok, _ = validate_telemetry(payload)
        self.assertFalse(ok)

    def test_energy_integration_formula_consistency(self) -> None:
        payload = make_valid_payload()
        elapsed_s = 5.0
        expected_kwh = payload["total_power"] * elapsed_s / 3_600_000.0
        self.assertAlmostEqual(payload["energy_kwh"], expected_kwh, places=6)


class TelemetryHttpEndpointTests(unittest.TestCase):
    server: ThreadingHTTPServer
    thread: threading.Thread
    port: int

    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), QuietTelemetryHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def _post(self, path: str, body: bytes) -> tuple[int, dict]:
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        conn.request("POST", path, body=body, headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        data = json.loads(resp.read().decode("utf-8"))
        conn.close()
        return resp.status, data

    def test_post_valid_telemetry_returns_200(self) -> None:
        payload = make_valid_payload()
        status, data = self._post("/api/telemetry", json.dumps(payload).encode("utf-8"))
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["reading_id"], payload["reading_id"])

    def test_post_malformed_json_returns_400(self) -> None:
        status, data = self._post("/api/telemetry", b"{not-valid-json")
        self.assertEqual(status, 400)
        self.assertEqual(data["status"], "error")

    def test_post_invalid_schema_returns_422(self) -> None:
        payload = copy.deepcopy(make_valid_payload())
        del payload["voltage"]
        status, data = self._post("/api/telemetry", json.dumps(payload).encode("utf-8"))
        self.assertEqual(status, 422)
        self.assertEqual(data["status"], "error")

    def test_post_unknown_path_returns_404(self) -> None:
        status, _ = self._post("/api/other", b"{}")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
