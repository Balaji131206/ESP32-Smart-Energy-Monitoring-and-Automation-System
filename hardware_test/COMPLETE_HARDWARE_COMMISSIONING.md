# Complete Hardware Commissioning Guide (Phase 4.3)

**Project:** `C:\Projects\smart-energy-monitor\hardware_test`  
**Scope:** Unified bench commissioning for ESP32-WROOM-32, 2× SCT-013-000, 1× PZEM-004T V4.0 (100A), and 1× 2-channel 5V relay module.

> **Status Vocabulary:** `PASS` | `FAIL` | `BLOCKED` | `NOT TESTED`  
> A firmware build alone never counts as `PASS`.

---

## 1. Confirmed Wiring Reference

| Component | ESP32 GPIO | Direction / Notes |
| --- | ---: | --- |
| Relay 1 (`IN1`) | `18` | Output — SAFE OFF at boot |
| Relay 2 (`IN2`) | `19` | Output — SAFE OFF at boot |
| SCT Sensor 1 (`100A:50mA`) | `33` | ADC1_CH5 (burden + 1.65V bias + clamp) |
| SCT Sensor 2 (`100A:50mA`) | `32` | ADC1_CH4 (burden + 1.65V bias + clamp) |
| PZEM-004T V4.0 `RX` | `21` | ESP32 `TX2` (`Serial2` 9600 8N1) |
| PZEM-004T V4.0 `TX` | `22` | ESP32 `RX2` (`Serial2` 9600 8N1) |

---

## 2. Pre-Test Safety & Inspection Checklist

- [ ] Both SCT channels have independent burden resistors, `1.65V` bias dividers, `10 µF` caps, and ADC input protection (see [SCT_HARDWARE_CHECKLIST.md](SCT_HARDWARE_CHECKLIST.md)).
- [ ] Multimeter DC bias verified (`1.55–1.75 V DC`) at `GPIO 33` and `GPIO 32` with CTs unclamped.
- [ ] PZEM external CT installed; 5V supply & 3.3V/5V UART compatibility verified.
- [ ] **No mains loads** connected to Relay 1 or Relay 2 during commissioning.

---

## 3. Unified Serial Monitor Menu (`115200` baud)

| Key | Action | Expected Behavior |
| --- | --- | --- |
| `1` | ESP32 diagnostics | Prints chip model, CPU MHz, Flash MB, heap, GPIO/UART map |
| `2` | SCT 1 diagnostics (`GPIO 33`) | Prints `DC Offset`, `AC RMS`, `ADC avg/min/max`, `Rail Hits` |
| `3` | SCT 2 diagnostics (`GPIO 32`) | Prints `DC Offset`, `AC RMS`, `ADC avg/min/max`, `Rail Hits` |
| `4` | PZEM single readout | Prints `V`, `A`, `W`, `kWh`, `Hz`, `PF` (or `UNAVAILABLE`) |
| `p` | PZEM 10-reading stability test | Non-blocking 10-reading sequence + error count |
| `5` | Relay 1 (`GPIO 18`) toggle | Toggles Relay 1 only; verify physical LED/click |
| `6` | Relay 2 (`GPIO 19`) toggle | Toggles Relay 2 only; verify physical LED/click |
| `7` | Both relays toggle | Toggles Relay 1 + Relay 2 together |
| `8` | Combined hardware test | Runs SCT1 + SCT2 + PZEM + Relay status + heap check |
| `b` | SCT no-load baseline | Captures zero-load baseline for SCT 1 & SCT 2 |
| `l` | SCT known-load snapshot | Captures loaded `mV RMS` + delta from baseline |
| `0` | All relays SAFE OFF | Forces Relay 1 & Relay 2 OFF |
| `c` | Toggle 2s continuous stream | Starts/stops periodic combined readout |
| `h` | Help menu | Prints command menu |

---

## 4. Commissioning Status Summary

| Test | Component | Current Status | Notes |
| --- | --- | --- | --- |
| Test 1 | ESP32 & Serial (`COM3`) | `PASS` | Verified USB upload & `115200` Serial Monitor |
| Test 2 | SCT 1 (`GPIO 33`) & SCT 2 (`GPIO 32`) | `BLOCKED` | Prior run hit ADC rails (`0`/`4095`); awaiting physical conditioning checklist |
| Test 3 | PZEM-004T V4.0 (`GPIO 21/22`) | `PASS` (UART) / `NOT TESTED` (Accuracy) | 9/10 readings observed with 0 errors; run `p` + reference meter |
| Test 4 | 2-Channel Relays (`GPIO 18/19`) | `NOT TESTED` | Run `5`, `6`, `7`, `0` with no mains load |
| Test 5 | Combined Hardware Test (`8`) | `NOT TESTED` | Run after Tests 2–4 |

---

## 5. Next Phase Plan — Phase 4.4 Wi-Fi & Backend Integration

Once hardware commissioning is complete, Phase 4.4 will validate the **production** local Wi-Fi pipeline (no cloud, no Blynk):
1. **Wi-Fi Connection:** Connect ESP32 to local Wi-Fi router using `firmware/esp32-controller/include/wifi_secrets.h`.
2. **Backend Reachability:** Confirm FastAPI (`uvicorn app.main:app --host 0.0.0.0 --port 8000`) is reachable from the ESP32 over LAN.
3. **HTTP POST Telemetry:** Transmit 5-second JSON payloads (`2` CT channels + `1` PZEM overall + `2` relays) to `POST http://<LAPTOP_LAN_IP>:8000/api/telemetry`.
4. **Response & Retry Handling:** Verify `201 Created` / `200 Duplicate` acknowledgments, `15s` failure backoff on backend downtime, and non-blocking Wi-Fi reconnection after router interruption.
5. **End-to-End Persistence:** Verify stored readings in PostgreSQL (`smart_energy_monitor`) and live rendering on the Plotly Dash dashboard (`http://127.0.0.1:8050`).
