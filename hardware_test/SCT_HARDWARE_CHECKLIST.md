# SCT-013-000 Hardware Inspection & Correction Checklist

**Project:** `C:\Projects\smart-energy-monitor\hardware_test`  
**Sensors:** 2 × SCT-013-000 (`100 A : 50 mA`, turns ratio `2000:1`, **current-output — no internal burden resistor**)  
**Channels:** SCT 1 → `GPIO 33` | SCT 2 → `GPIO 32`

> **Safety Warning:** Perform all continuity, resistor, and bias-voltage checks with **mains power disconnected and CTs unclamped**. Never leave a current-output CT secondary open while clamped around an energized conductor. Have any mains-side inspection performed by a qualified electrician.

---

## 1. Independent Signal-Conditioning Circuit Diagram (Per Channel)

Each channel (`GPIO 33` and `GPIO 32`) **must** have its own independent circuit:

```text
  ESP32 3.3V ────┬─────────────────────────┐
                 │                         │
               [R1: 10kΩ]               [D1: Schottky] (cathode to 3.3V)
                 │                         │
  SCT-013 Tip ───┼──┬──────────[R_prot]────┴──┬──► ESP32 ADC (GPIO 33 or 32)
                 │  │           1 kΩ          │
            [R_burden]                        │
                 │  │                   [D2: Schottky] (anode to GND)
  SCT-013 Sleeve─┼──┘                         │
                 │                            │
               [R2: 10kΩ]    [C1: 10µF]       │
                 │               │            │
  ESP32 GND ─────┴───────────────┴────────────┴──► Common GND
```

*(Note: A `10 kΩ / 10 kΩ` divider + `10 µF` capacitor alone only creates the `1.65 V` bias—it does **not** convert CT current to voltage or protect the ADC. You **must** include `R_burden` across the CT leads and input protection `R_prot` + clamping diodes.)*

---

## 2. Burden Resistor Calculation (`SCT-013-000`, `100 A : 50 mA`)

- ESP32 `ADC_11db` calibrated linear range: `~0.15 V` to `~3.10 V` (centered at `1.65 V` bias → safe AC peak $\le 1.20\text{ V}$).
- Formula:
  $$I_{\text{sec,peak}} = \frac{I_{\text{max,rms}}}{2000} \times \sqrt{2}, \qquad R_{\text{burden}} \le \frac{1.20\text{ V}}{I_{\text{sec,peak}}}$$

| Target Max Primary Current ($I_{\text{max,rms}}$) | Secondary Peak ($I_{\text{sec,peak}}$) | Max Safe $R_{\text{burden}}$ | Recommended 1% Resistor |
| ---: | ---: | ---: | --- |
| `100 A` (full CT rating) | `70.71 mA` | `16.97 Ω` | **`15 Ω`** (or `12 Ω`) |
| `50 A` | `35.36 mA` | `33.94 Ω` | **`33 Ω`** (or `27 Ω`) |
| `30 A` | `21.21 mA` | `56.57 Ω` | **`47 Ω`** (or `33 Ω`) |

*(Using `33 Ω` on a `100 A` load produces `2.33 V` peak and will clip the ADC. Match `R_burden` to your actual maximum load current.)*

---

## 3. Unpowered Continuity & Component Checklist (USB Unplugged, CTs Unclamped)

### Channel 1 (`GPIO 33`)
- [ ] **Burden Resistor (`R_burden`):** Measured directly across CT 1 jack/leads = `______ Ω` (not open-circuit).
- [ ] **Bias Divider:** `R1` (`3.3V` to bias node) ≈ `10 kΩ`; `R2` (bias node to `GND`) ≈ `10 kΩ`.
- [ ] **Decoupling Capacitor (`C1`):** `10 µF` connected from bias node to `GND` (check polarity if electrolytic).
- [ ] **ADC Input Protection:** Series `R_prot` (`~1 kΩ`) + Schottky clamps (`3.3V` / `GND`) installed on `GPIO 33`.
- [ ] **Common Ground:** Resistance between Channel 1 `GND` and `ESP32 GND` pin `< 1 Ω`.

### Channel 2 (`GPIO 32`)
- [ ] **Burden Resistor (`R_burden`):** Measured directly across CT 2 jack/leads = `______ Ω` (not open-circuit).
- [ ] **Bias Divider:** `R1` (`3.3V` to bias node) ≈ `10 kΩ`; `R2` (bias node to `GND`) ≈ `10 kΩ`.
- [ ] **Decoupling Capacitor (`C1`):** `10 µF` connected from bias node to `GND` (check polarity if electrolytic).
- [ ] **ADC Input Protection:** Series `R_prot` (`~1 kΩ`) + Schottky clamps (`3.3V` / `GND`) installed on `GPIO 32`.
- [ ] **Common Ground:** Resistance between Channel 2 `GND` and `ESP32 GND` pin `< 1 Ω`.

---

## 4. Safe Low-Voltage Bias Measurement (USB Connected, CTs Unclamped, NO Mains)

1. Plug ESP32 into USB (CTs still **unclamped** from mains).
2. Set multimeter to **DC Volts** (black probe on `ESP32 GND`):
   - [ ] `GPIO 33` DC Voltage = `______ V` (Expected: `1.55 V – 1.75 V`)
   - [ ] `GPIO 32` DC Voltage = `______ V` (Expected: `1.55 V – 1.75 V`)
3. If either pin reads near `0 V`, `3.3 V`, or drifts wildly, **stop** and fix the divider / `3.3V` / `GND` solder joint before retesting.

---

## 5. Post-Correction Firmware Retest

1. Upload the Phase 4.1 diagnostic firmware (`hardware_test`) to `COM3` and open Serial Monitor (`115200` baud).
2. Verify with **zero load**:
   - `DC Offset ≈ 1600–1700 mV`
   - `ADC Raw avg ≈ 2000–2150`, `ADC Rail Hits: low(0)=0  high(4095)=0`
   - `AC RMS < 30 mV`
3. Send `b` to capture the clean no-load baseline, then test a known resistive load with `l` and record all values in [TEST_RESULTS.md](TEST_RESULTS.md).
