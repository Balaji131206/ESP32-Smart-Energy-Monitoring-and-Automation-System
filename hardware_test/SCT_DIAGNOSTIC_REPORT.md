# SCT ADC Rail-Clipping Diagnostic Report

**Project:** `C:\Projects\smart-energy-monitor\hardware_test`  
**Channels:** SCT 1 (`GPIO 33`, ADC1_CH5) & SCT 2 (`GPIO 32`, ADC1_CH4)  
**Observed Issue:** Both channels reported `ADC avg ≈ 1271–1547`, `min = 0–16`, `max = 2816–4095`, `RMS ≈ 347–464 mV`, and triggered ADC rail warnings.

---

## 1. Software Findings

1. **GPIO & ADC Configuration:**
   - `GPIO 33` and `GPIO 32` are valid **ADC1** channels (safe alongside Wi-Fi and not strapping/flash pins).
   - `analogReadResolution(12)` (`0–4095`) and `analogSetAttenuation(ADC_11db)` (full-scale ~`3.1V` calibrated range) are correctly configured.
2. **Sampling Window & Rate:**
   - Sampling runs for `100 ms` (~5 full cycles at `50 Hz`) at ~`4.9 kS/s` (`~492` samples/channel). This is sufficient to capture multiple AC cycles cleanly.
3. **DC Bias Removal & Numerical Precision:**
   - The previous single-pass `E[x^2] - E[x]^2` variance calculation has been upgraded in `src/main.cpp` to **explicit two-pass DC offset removal** (`sqrt(mean((mv[i] - dc_offset_mv)^2))`), and now explicitly reports `DC Offset (mV)`, `AC RMS (mV)`, `ADC avg/min/max`, and `ADC Rail Hits (low=0, high=4095)`.
4. **Software Diagnostic Limitation:**
   - Software **cannot** distinguish on its own between a floating/disconnected ADC pin, a missing 1.65V DC bias divider, a missing common ground, or an oversized AC swing—because all of those conditions can drive the ADC to `0` and `4095`. Physical multimeter verification is required.

---

## 2. Possible Hardware Causes

1. **Floating / Disconnected ADC Input:** If `GPIO 33` or `GPIO 32` is not firmly connected to a low-impedance bias node, high-impedance CMOS inputs pick up 50 Hz ambient hum that swings rail-to-rail (`0` to `4095`).
2. **Missing or Ungrounded 1.65V DC Bias Divider:** Without a midpoint bias (~`1.65 V`), negative half-cycles of any AC signal or noise clip at `0 V` (`ADC = 0`), dragging `ADC avg` below `2048` (`~1350`) while positive peaks climb high.
3. **Missing Common Ground:** Conditioning circuit ground must be tied directly to ESP32 `GND`.
4. **Missing or Unsized Burden Resistor:** The **SCT-013-000** (`100A:50mA`) is a current-output transformer with **no internal burden resistor**. Leave-open or oversized burden resistors cause excessive voltage swings.

---

## 3. Safe Multimeter Inspection Procedure (Low-Voltage Only)

> **Safety Warning:** Never touch exposed mains wiring or an energized CT secondary. Disconnect/unclamp CTs from any energized conductor and have any mains-side work inspected by a qualified electrician.

1. **Unpowered Resistance / Continuity Check (USB unplugged, CTs unclamped):**
   - Measure continuity between the conditioning circuit's `GND` node and the ESP32 `GND` pin (`< 1 Ω`).
   - Measure resistance across each CT input's burden resistor terminals (verify it matches your intended burden resistor and is **not** open-circuit).
   - Measure the bias divider resistors (e.g., equal `10 kΩ` to `3.3V` and `10 kΩ` to `GND`).
2. **Low-Voltage Powered Bias Check (USB plugged in, CTs unclamped, NO mains):**
   - Set multimeter to **DC Volts**.
   - Measure between `ESP32 GND` and `GPIO 33`: expected **~1.65 V DC** (`1.55–1.75 V`).
   - Measure between `ESP32 GND` and `GPIO 32`: expected **~1.65 V DC** (`1.55–1.75 V`).
   - If you measure near `0 V` or fluctuating voltage, the 1.65V bias divider or `3.3V`/`GND` connection is open/incorrect.

---

## 4. Expected ADC Behavior With No Current

Once a proper burden resistor + 1.65V DC bias + `10 µF` decoupling capacitor + common `GND` are connected (with zero current through the CT):
- **DC Offset:** `~1600–1700 mV`
- **ADC Average:** `~2000–2150` counts
- **ADC Min / Max:** Tightly clustered around `adc_avg` (e.g., `1950–2200`)
- **ADC Rail Hits (`0` or `4095`):** `0`
- **AC RMS (after DC removal):** Low baseline noise (typically `< 15–30 mV`)

---

## 5. Recommended Corrective Actions & Burden Calculation

For an **SCT-013-000** (`100 A : 50 mA`, ratio `2000:1`), choose the burden resistor $R_{\text{burden}}$ for your target maximum primary current $I_{\text{max,rms}}$ so the peak-to-peak voltage stays safely within `±1.1 V` around the `1.65 V` bias (leaving headroom inside `0–3.1 V`):

$$R_{\text{burden}} \le \frac{V_{\text{peak,max}} \times 2000}{I_{\text{max,rms}} \times \sqrt{2}}$$

*(For example, for $V_{\text{peak,max}} = 1.0\text{ V}$ at $I_{\text{max,rms}} = 100\text{ A}$, $R_{\text{burden}} \approx 14.1\,\Omega$; for lower max current ranges, calculate for your actual target range and clamp with Schottky diodes to `3.3V` and `GND`.)*

---

## 6. Post-Correction Test Procedure

1. Upload the updated `hardware_test` firmware to `COM3` and open Serial Monitor at `115200` baud.
2. With **no load**, verify `ADC Rail Hits: low(0)=0 high(4095)=0` and `DC Offset ≈ 1650 mV`.
3. Send `b` to capture the no-load baseline, then test a known resistive load on Circuit 1 and Circuit 2 (`l`) and record results in [TEST_RESULTS.md](TEST_RESULTS.md).
