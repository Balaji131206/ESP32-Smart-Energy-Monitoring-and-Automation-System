#include "app/app_controller.h"

#include "app_config.h"

AppController::AppController()
    : wifi_manager_(WIFI_SSID,
                    WIFI_PASSWORD,
                    app_config::kWifiConnectTimeoutMs,
                    app_config::kWifiReconnectIntervalMs) {}

void AppController::begin() {
    Serial.begin(app_config::kSerialBaud);
    delay(200);

    Serial.println();
    Serial.println(F("=========================================="));
    Serial.println(F("ESP32 Smart Energy Monitoring System"));
    Serial.println(F("Phase 1 - Milestone 2: Wi-Fi & App Controller"));
    Serial.printf("Device ID: %s\n", app_config::kDeviceId);
    Serial.println(F("=========================================="));

    wifi_manager_.begin();
}

void AppController::loop() {
    const uint32_t now_ms = millis();
    wifi_manager_.update(now_ms);
    logStatus(now_ms);
}

void AppController::logStatus(uint32_t now_ms) {
    if (now_ms - last_status_log_ms_ < app_config::kStatusLogIntervalMs) {
        return;
    }
    last_status_log_ms_ = now_ms;

    if (wifi_manager_.isConnected()) {
        Serial.printf("[STATUS] uptime_ms=%lu wifi=%s ip=%s rssi=%ld dBm\n",
                      static_cast<unsigned long>(now_ms),
                      wifi_manager_.stateName(),
                      wifi_manager_.ipAddress().c_str(),
                      static_cast<long>(wifi_manager_.rssi()));
    } else {
        Serial.printf("[STATUS] uptime_ms=%lu wifi=%s (offline-safe)\n",
                      static_cast<unsigned long>(now_ms),
                      wifi_manager_.stateName());
    }
}
