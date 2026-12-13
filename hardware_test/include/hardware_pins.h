#pragma once

#include <Arduino.h>

namespace hw_pins {

// Confirmed Relay Outputs (1 x 2-channel 5V relay module)
constexpr uint8_t kRelay1Pin = 18;
constexpr uint8_t kRelay2Pin = 19;

// Configurable relay polarity (PROVISIONAL: verify against physical 5V relay module):
// true  = active-LOW (HIGH = OFF, LOW = ON)
// false = active-HIGH (LOW = OFF, HIGH = ON)
constexpr bool kRelayActiveLow = true;

// Confirmed SCT-013-000 (100A:50mA) ADC1 Inputs
// Note: Requires external burden resistor, 1.65V DC bias, and clamping protection.
// Do NOT calculate amperes until conditioning circuit & calibration are verified.
constexpr uint8_t kSct1Pin = 33;
constexpr uint8_t kSct2Pin = 32;

// Confirmed PZEM-004T V4.0 UART2 Pins (crossed RX/TX)
// PZEM TX -> ESP32 GPIO 22 (RX)
// PZEM RX -> ESP32 GPIO 21 (TX)
constexpr uint8_t kPzemRxPin = 22;
constexpr uint8_t kPzemTxPin = 21;
constexpr uint32_t kPzemBaud = 9600;

constexpr uint32_t kSerialBaud = 115200;

}  // namespace hw_pins
