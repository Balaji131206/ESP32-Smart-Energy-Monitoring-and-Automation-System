# ESP32 Hardware Testing Environment (Phase 2)

Standalone PlatformIO test bench for physical hardware validation on **ESP32-WROOM-32**, completely separate from production firmware (`../firmware/esp32-controller`).

## 1. Confirmed Hardware & Wiring Table

| Component | ESP32 GPIO | Notes |
| --- | ---: | --- |
| Relay IN1 | `18` | Defaults to SAFE OFF at boot |
| Relay IN2 | `19` | Defaults to SAFE OFF at boot |
| SCT Sensor 1 (`100A:50mA`) | `33` | ADC1 (requires burden resistor + 1.65V DC bias + clamping) |
| SCT Sensor 2 (`100A:50mA`) | `32` | ADC1 (requires burden resistor + 1.65V DC bias + clamping) |
| PZEM-004T V4.0 RX | `21` | Connected to ESP32 TX (`Serial2`) |
| PZEM-004T V4.0 TX | `22` | Connected to ESP32 RX (`Serial2`) |

UART initialization: `Serial2.begin(9600, SERIAL_8N1, 22, 21);`

## 2. Required SCT-013-000 Conditioning Circuit

The **SCT-013-000** is a `100A:50mA` **current-output** transformer (no internal burden resistor). Before connecting to `GPIO 33` or `GPIO 32`:
1. **Burden Resistor:** Place a precision burden resistor across the CT secondary leads (never leave the secondary open while clamped on an energized conductor).
2. **1.65V DC Bias Divider:** Bias the AC signal to `3.3V / 2 = 1.65V` using two equal resistors (e.g., `10kΩ` to `3.3V` and `10kΩ` to `GND`) + a `10µF` decoupling capacitor to `GND`.
3. **Over-Voltage Clamping:** Add Schottky clamping diodes or TVS protection so ADC pins never see `< 0V` or `> 3.3V`.

## 3. Safety Warnings

- **Never** connect raw SCT-013-000 outputs directly to ESP32 ADC pins.
- **Never** leave a current-output CT secondary open around an energized conductor.
- **Never** clamp a CT around both live and neutral conductors together (readings cancel out).
- **Never** work on exposed mains wiring; perform initial relay tests **without** mains loads connected.
- Verify `kRelayActiveLow` in [include/hardware_pins.h](include/hardware_pins.h) against your physical 5V relay module.

## 4. Serial Monitor Commands (`115200` baud)

- `1` — ESP32 system & GPIO diagnostics
- `2` — SCT 1 diagnostics (`GPIO 33`)
- `3` — SCT 2 diagnostics (`GPIO 32`)
- `4` — PZEM-004T single readout
- `p` — PZEM-004T 10-reading non-blocking UART stability test
- `5` — Relay 1 (`GPIO 18`) toggle ON/OFF
- `6` — Relay 2 (`GPIO 19`) toggle ON/OFF
- `7` — Both relays toggle ON/OFF
- `8` — Combined hardware test (SCT1 + SCT2 + PZEM + Relays)
- `b` — Capture **no-load baseline** (`mV RMS`) for SCT1 & SCT2
- `l` — Capture **known-load snapshot** (`mV RMS` + delta from baseline)
- `0` — Both relays SAFE OFF
- `c` — Toggle continuous 2-second streaming
- `h` — Show command menu

See [COMPLETE_HARDWARE_COMMISSIONING.md](COMPLETE_HARDWARE_COMMISSIONING.md) for the full commissioning checklist and Phase 4.4 Wi-Fi plan.

## 5. Test Procedures

1. **Baseline Test (No Load):** Ensure zero current passes through both SCT clamps, open Serial Monitor, and send `b`. Verify `adc_avg` is near mid-scale (~`1800–2100` for 1.65V bias) and `adc_min`/`adc_max` do not hit `0` or `4095`.
2. **Known-Load Test:** Clamp SCT 1 (then SCT 2) around a single live conductor feeding a known resistive load (e.g., `60W–1000W` heater/bulb). Send `l` and verify `Delta from Baseline` increases proportionally.
3. **PZEM Verification:** Confirm PZEM external CT is installed on the same live conductor and compare `PZEM READINGS` (`V`, `A`, `W`, `kWh`, `Hz`, `PF`) against the known load.
4. **Relay Test (No Mains Load):** Verify both relays start OFF at boot, then test `1`, `2`, `3`, `4`, and `0` while observing relay LEDs/clicks.

## 6. Build, Upload & Monitor Commands (Windows PowerShell)

```powershell
cd C:\Projects\smart-energy-monitor\hardware_test
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run --target upload --upload-port COM3
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" device monitor --port COM3 -b 115200
```

## 7. Current Limitations

- SCT readings are reported in **mV RMS** only (not amperes) until your physical burden resistor and known-load calibration are verified.
- Compilation proves syntax and dependencies only—physical sensor accuracy and relay polarity require live hardware testing.
