#pragma once

#include <Arduino.h>
#include <array>

// ============================================================================
// PROVISIONAL ESP32 WROOM-32 PIN CONFIGURATION (PHASE 1)
// ============================================================================
// Status: PROVISIONAL — verify against physical board and relay module before
// hardware assembly. Do not use boot-strapping pins (0, 2, 5, 12, 15),
// flash-connected pins (6..11), or input-only pins (34..39) for relay outputs.
// ============================================================================

namespace pin_config {

constexpr size_t kRelayCount = 4;
constexpr size_t kCircuitCount = 6;

// Relay output GPIOs (general-purpose, non-boot-strapping, non-flash)
constexpr std::array<uint8_t, kRelayCount> kRelayPins = {18, 19, 23, 25};

// Relay electrical polarity:
// true  = active-LOW (typical 5V optocoupler relay module: HIGH=OFF, LOW=ON)
// false = active-HIGH (LOW=OFF, HIGH=ON)
constexpr bool kRelayActiveLow = true;

// Reserved UART2 pins for future PZEM-004T v3.0 energy meter (Phase 2+)
constexpr uint8_t kReservedPzemRxPin = 16;
constexpr uint8_t kReservedPzemTxPin = 17;

// Reserved ADC1 pins for future 6x SCT-013 CT channels (Phase 2+)
// Note: ADC1 works concurrently with Wi-Fi; ADC2 cannot be used with Wi-Fi.
constexpr std::array<uint8_t, kCircuitCount> kReservedCtAdc1Pins = {
    32, 33, 34, 35, 36, 39};

}  // namespace pin_config
