# ESP32 Hardware Validation Log (`hardware_test`)

> **Important:** A successful firmware build proves software compilation only—never physical hardware correctness, safety, or sensor calibration. Do not fill in `Actual Result` or mark `Pass` until the physical test is executed on your hardware.

**Board:** ESP32-WROOM-32 | **Framework:** PlatformIO Arduino | **Baud:** `115200`  
**Test Date:** `2026-12-12` | **Tester:** `User (Physical Bench)` | **COM Port:** `COM3`

---

## 1. ESP32 Board & USB Communication

- **Test Procedure:**
  1. Connect ESP32-WROOM-32 via data-capable USB cable.
  2. Run `pio device list` to confirm COM port detection.
  3. Upload `hardware_test` firmware and open Serial Monitor at `115200` baud.
  4. Press `EN`/`RST` and verify boot banner + command menu (`r`, `b`, `l`, `1`, `2`, `3`, `4`, `0`, `c`, `h`).
- **Expected Result:** COM port detected cleanly; Serial Monitor prints `ESP32 Hardware Test Environment (Phase 2)` and accepts keyboard commands without garbled characters.
- **Actual Result:** `Detected Silicon Labs CP210x on COM3; upload succeeded in 19.34s (holding BOOT); Serial Monitor at 115200 baud printed boot banner, menu, and continuous 2s readouts cleanly.`
- **Status:** `PASS` (`[x] PASS  [ ] FAIL  [ ] BLOCKED  [ ] NOT TESTED`)
- **Notes:** Requires holding `BOOT` button during `esptool` connection on this board.

---

## 2. SCT Sensor 1 (`GPIO 33`)

- **Acceptance Criteria:**
  - Conditioning circuit verified (burden resistor + 1.65V DC bias + clamping protection).
  - Baseline noise measured under zero load (`adc_avg` near mid-scale, no `0` or `4095` rail clipping).
  - Responds independently when a known load is applied on Circuit 1 only.
  - Current conversion (`A`) remains disabled until calibrated.
- **Test Procedure:**
  1. With **no load** on Circuit 1, send `b` to capture baseline.
  2. Apply a **known resistive load** on Circuit 1 only (single live conductor through CT) and send `l`.
  3. Verify `Delta from Baseline` increases while SCT 2 remains near baseline.
- **Expected Result:** Stable mid-scale `adc_avg`, positive `Delta from Baseline` when loaded, no rail-clipping warnings.
- **Actual Result:** `Vrms = 347.05–464.63 mV; ADC avg = 1323.1–1547.2, min = 0, max = 2960–4095. [WARN] ADC hit rail (0 or 4095) triggered on every cycle. Baseline/load commands ('b'/'l') not yet run.`
- **Status:** `BLOCKED` (`[ ] PASS  [ ] FAIL  [x] BLOCKED  [ ] NOT TESTED`)
- **Notes:** `min=0` and `max=4095` with `avg~1350` indicates floating ADC input or missing/ungrounded 1.65V DC bias + burden conditioning circuit. Fix conditioning before running 'b'/'l'.

---

## 3. SCT Sensor 2 (`GPIO 32`)

- **Acceptance Criteria:**
  - Conditioning circuit verified (burden resistor + 1.65V DC bias + clamping protection).
  - Baseline noise measured under zero load (`adc_avg` near mid-scale, no `0` or `4095` rail clipping).
  - Responds independently when a known load is applied on Circuit 2 only.
  - Current conversion (`A`) remains disabled until calibrated.
- **Test Procedure:**
  1. With **no load** on Circuit 2, verify baseline from `b`.
  2. Apply a **known resistive load** on Circuit 2 only (single live conductor through CT) and send `l`.
  3. Verify `Delta from Baseline` increases while SCT 1 remains near baseline.
- **Expected Result:** Stable mid-scale `adc_avg`, positive `Delta from Baseline` when loaded, no rail-clipping warnings.
- **Actual Result:** `Vrms = 352.39–381.60 mV; ADC avg = 1271.3–1393.7, min = 0–16, max = 2816–3600. [WARN] ADC hit rail (0 or 4095) triggered. Baseline/load commands ('b'/'l') not yet run.`
- **Status:** `BLOCKED` (`[ ] PASS  [ ] FAIL  [x] BLOCKED  [ ] NOT TESTED`)
- **Notes:** Same rail-swing/bias issue as SCT 1 (`min=0`, `avg~1340`). Verify 1.65V DC bias divider, burden resistor, and common GND.

---

## 4. PZEM-004T V4.0 (`UART2 RX=GPIO 22, TX=GPIO 21`)

- **Acceptance Criteria:**
  - UART communication is stable (`9600` baud, crossed RX/TX, no `UNAVAILABLE (NaN)` drops).
  - Mains voltage and frequency (~50/60 Hz) are plausible.
  - Current and active power are verified with the PZEM's own external CT on a known load.
- **Test Procedure:**
  1. Confirm PZEM 5V supply, 3.3V/5V UART compatibility, and crossed RX/TX (`PZEM RX -> GPIO 21`, `PZEM TX -> GPIO 22`).
  2. Send `r` or observe 2-second streaming under no load, then under a known resistive load.
  3. Verify energy does not reset unexpectedly and `V`, `A`, `W`, `kWh`, `Hz`, `PF` match expected values.
- **Expected Result:** Consistent non-NaN readings matching nominal mains voltage/frequency and known-load wattage.
- **Actual Result:**
  - **UART Communication (Test A):** **9 consecutive Phase 2 readings** recorded with `0` `NaN` / communication errors:
    1. `245.40 V | 0.116 A | 28.30 W | 0.011 kWh | 49.8 Hz | PF 0.99`
    2. `245.60 V | 0.116 A | 28.40 W | 0.011 kWh | 49.8 Hz | PF 1.00`
    3. `245.50 V | 0.116 A | 28.40 W | 0.011 kWh | 49.8 Hz | PF 1.00`
    4. `245.40 V | 0.116 A | 28.40 W | 0.011 kWh | 49.8 Hz | PF 1.00`
    5. `245.30 V | 0.116 A | 28.30 W | 0.011 kWh | 49.8 Hz | PF 0.99`
    6. `245.30 V | 0.116 A | 28.30 W | 0.011 kWh | 49.8 Hz | PF 0.99`
    7. `246.00 V | 0.116 A | 28.40 W | 0.011 kWh | 49.8 Hz | PF 1.00`
    8. `246.50 V | 0.116 A | 28.60 W | 0.011 kWh | 49.8 Hz | PF 1.00`
    9. `246.40 V | 0.116 A | 28.50 W | 0.011 kWh | 49.8 Hz | PF 1.00`
  - **CT Availability:** Non-zero `0.116 A` / `28.4 W` (`PF ≈ 1.00`) indicates an external CT is connected, but physical CT model & installation must be confirmed.
  - **Measurement Validation (Test B):** **Not Tested** — no independent reference meter or known-load comparison recorded yet.
- **Status:** `PASS (UART) / NOT TESTED (Accuracy)` (`[x] PASS (UART)  [ ] FAIL  [ ] BLOCKED  [x] NOT TESTED (Accuracy)`)
- **Notes:** Capture at least 10 consecutive readings and compare against a known load + reference meter before marking accuracy as Pass.

---

## 5. Relay Channel 1 (`GPIO 18`)

- **Acceptance Criteria:**
  - Initializes **OFF** at boot/reset with no startup chatter.
  - Switches **ON** (`1`) and **OFF** (`2`) independently of Relay 2.
  - Physical LED/contact state is confirmed (active-LOW vs active-HIGH verified).
- **Test Procedure (NO MAINS LOAD CONNECTED):**
  1. Power/reset ESP32 and verify Relay 1 starts **OFF**.
  2. Send `1` (ON) and observe Relay 1 LED/click; verify Relay 2 stays OFF.
  3. Send `2` (OFF) and verify Relay 1 returns OFF.
- **Expected Result:** Starts OFF; `1` energizes only Relay 1; `2` de-energizes Relay 1.
- **Actual Result:** ``
- **Status:** `NOT TESTED` (`[ ] PASS  [ ] FAIL  [ ] BLOCKED  [x] NOT TESTED`)
- **Notes:**

---

## 6. Relay Channel 2 (`GPIO 19`)

- **Acceptance Criteria:**
  - Initializes **OFF** at boot/reset with no startup chatter.
  - Switches **ON** (`3`) and **OFF** (`4`) independently of Relay 1.
  - Physical LED/contact state is confirmed (active-LOW vs active-HIGH verified).
- **Test Procedure (NO MAINS LOAD CONNECTED):**
  1. Power/reset ESP32 and verify Relay 2 starts **OFF**.
  2. Send `3` (ON) and observe Relay 2 LED/click; verify Relay 1 stays OFF.
  3. Send `4` (OFF) and verify Relay 2 returns OFF; test `0` (Both OFF) with both energized.
- **Expected Result:** Starts OFF; `3` energizes only Relay 2; `4` and `0` de-energize cleanly.
- **Actual Result:** ``
- **Status:** `NOT TESTED` (`[ ] PASS  [ ] FAIL  [ ] BLOCKED  [x] NOT TESTED`)
- **Notes:**

---

## 7. Combined Hardware Test (`8`) & Overall Validation Status

- **Combined Test (`8`):** `NOT TESTED` (run after Tests 2–4)
- **Software Compilation (`pio run`):** `PASS` (verified in offline build)
- **Physical Hardware Validation:** `BLOCKED` (pending SCT conditioning checklist & relay/PZEM-accuracy tests)
- **Ready for Production Firmware Integration:** `[ ] Yes  [x] No (pending physical validation)`

---

## Measurement Recording Format

### A. No-Load SCT Baseline (`b`)

| Channel | GPIO | `Vrms (mV)` | `ADC Avg` | `ADC Min` | `ADC Max` | Rail Clipping? |
| --- | ---: | --- | --- | --- | --- | --- |
| SCT 1 | `33` | | | | | `[ ] Yes [ ] No` |
| SCT 2 | `32` | | | | | `[ ] Yes [ ] No` |

### B. Known-Load SCT Readings (`l`)

| Channel | Known Load (W / A) | `Vrms (mV)` | `Delta from Baseline (mV)` | `ADC Min` | `ADC Max` | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| SCT 1 (`GPIO 33`) | | | | | | |
| SCT 2 (`GPIO 32`) | | | | | | |

### C. PZEM-004T V4.0 Readings

| Condition | Voltage (V) | Current (A) | Power (W) | Energy (kWh) | Freq (Hz) | PF | Comm Errors? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| No Load | | | | | | | `[ ] Yes [ ] No` |
| Known Load | | | | | | | `[ ] Yes [ ] No` |

### D. Relay Switching Results (No Mains Load)

| Test Step | Command | Expected R1 / R2 | Physical R1 / R2 Observed | Polarity Confirmed (`active_LOW` / `active_HIGH`) |
| --- | --- | --- | --- | --- |
| Boot / Reset | — | OFF / OFF | | |
| Relay 1 ON | `1` | ON / OFF | | |
| Relay 1 OFF | `2` | OFF / OFF | | |
| Relay 2 ON | `3` | OFF / ON | | |
| Relay 2 OFF | `4` | OFF / OFF | | |
| Both OFF | `0` | OFF / OFF | | |
