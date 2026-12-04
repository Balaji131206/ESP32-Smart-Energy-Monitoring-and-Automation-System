#include <Arduino.h>

namespace {
constexpr uint32_t kSerialBaud = 115200;
constexpr uint32_t kHeartbeatIntervalMs = 5000;
uint32_t last_heartbeat_ms = 0;
}  // namespace

void setup() {
    Serial.begin(kSerialBaud);
    delay(500);
    Serial.println();
    Serial.println(F("=========================================="));
    Serial.println(F("ESP32 Smart Energy Monitoring System"));
    Serial.println(F("Phase 1 - Milestone 1: Base Firmware Boot"));
    Serial.println(F("=========================================="));
}

void loop() {
    const uint32_t now = millis();
    if (now - last_heartbeat_ms >= kHeartbeatIntervalMs) {
        last_heartbeat_ms = now;
        Serial.printf("[HEARTBEAT] uptime_ms=%lu\n", static_cast<unsigned long>(now));
    }
}
