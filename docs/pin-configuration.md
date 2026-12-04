# ESP32 WROOM-32 Pin Configuration (Provisional)

> **Status:** **PROVISIONAL** — Phase 1 uses simulated sensors and does not connect physical CT sensors, PZEM-004T, or mains loads. Verify all pins against your physical ESP32 DevKit V1 / WROOM-32 board and relay module before wiring.

## ESP32-WROOM-32 Pin Restrictions

- **GPIO 6–11:** Connected to internal SPI flash. **Never use.**
- **GPIO 34–39:** **Input-only**, no internal pull-up/pull-down resistors. Cannot drive relay outputs; suitable for analog inputs (ADC1).
- **GPIO 0, 2, 5, 12, 15:** Boot-strapping pins. Avoid for relay outputs to prevent unintended boot-mode changes or startup glitches.
- **ADC2 (GPIO 0, 2, 4, 12–15, 25–27):** Unavailable for analog readings while Wi-Fi is active.
- **UART0 (GPIO 1 TX, GPIO 3 RX):** Reserved for USB Serial / programming / debug logs.

## Provisional Pin Assignments

### 1. Relay Outputs (4 Channels — Active in Phase 1)

| Channel | GPIO | Notes |
| --- | --- | --- |
| `relay_1` | `18` | Safe general-purpose output |
| `relay_2` | `19` | Safe general-purpose output |
| `relay_3` | `23` | Safe general-purpose output |
| `relay_4` | `25` | Safe general-purpose output (ADC2 unused since Wi-Fi is active) |

- **Polarity:** Configurable via `pin_config::kRelayActiveLow` in [pin_config.h](file:///C:/Projects/smart-energy-monitor/firmware/esp32-controller/include/pin_config.h) (defaults to `true` for standard active-low 5V relay modules).
- **Startup Safety:** Output registers are driven to the **OFF** logic level before/at `pinMode(..., OUTPUT)` during `RelayManager::begin()`, preventing startup relay chatter.

### 2. Reserved for Future PZEM-004T v3.0 (Phase 2+)

| Function | GPIO | Notes |
| --- | --- | --- |
| `UART2 RX` | `16` | Requires 3.3V/5V level-compatible interface |
| `UART2 TX` | `17` | Requires 3.3V/5V level-compatible interface |

### 3. Reserved for Future 6× SCT-013 CT Sensors (Phase 2+)

| Channel | Provisional ADC1 GPIO | Notes |
| --- | --- | --- |
| `circuit_1` | `32` | ADC1_CH4 (requires burden resistor + DC bias conditioning) |
| `circuit_2` | `33` | ADC1_CH5 (requires burden resistor + DC bias conditioning) |
| `circuit_3` | `34` | ADC1_CH6 (input-only, ADC1) |
| `circuit_4` | `35` | ADC1_CH7 (input-only, ADC1) |
| `circuit_5` | `36` | ADC1_CH0 / VP (input-only, ADC1) |
| `circuit_6` | `39` | ADC1_CH3 / VN (input-only, ADC1) |

> **Safety Warning:** Never connect an SCT-013 sensor directly to ESP32 ADC pins without proper burden resistor sizing (if voltage-output/current-output type) and 1.65V DC bias + clamping protection.
