#pragma once

#include <Arduino.h>
#include <array>

// ============================================================================
// AUTHORITATIVE ESP32 WROOM-32 PIN CONFIGURATION
// ============================================================================

#define RELAY1_PIN 18
#define RELAY2_PIN 19

#define CT1_PIN 33
#define CT2_PIN 32

#define PZEM_RX_PIN 22
#define PZEM_TX_PIN 21

namespace pin_config {

constexpr size_t kRelayCount = 2;
constexpr size_t kCircuitCount = 2;

// Relay output GPIOs (2-channel 5V relay module)
constexpr std::array<uint8_t, kRelayCount> kRelayPins = {RELAY1_PIN, RELAY2_PIN};
constexpr bool kRelayActiveLow = true;

// PZEM-004T V4.0 UART2 Pins (crossed RX/TX)
constexpr uint8_t kPzemRxPin = PZEM_RX_PIN;
constexpr uint8_t kPzemTxPin = PZEM_TX_PIN;
constexpr uint32_t kPzemBaud = 9600;

// SCT-013-000 ADC1 Channels
constexpr std::array<uint8_t, kCircuitCount> kCtAdc1Pins = {CT1_PIN, CT2_PIN};

// CT Calibration Gate:
// Keep false until each channel is physically conditioned and calibrated
// against a trusted reference meter. Never report mV RMS as amperes.
constexpr std::array<bool, kCircuitCount> kCtCalibrated = {false, false};
constexpr std::array<double, kCircuitCount> kCtAmpsPerMv = {0.0, 0.0};

}  // namespace pin_config
