#include "app/app_controller.h"

#include "app_config.h"
#include "pin_config.h"

AppController::AppController()
    : relay_manager_(pin_config::kRelayPins, pin_config::kRelayActiveLow),
      telemetry_manager_(app_config::kDeviceId, app_config::kSchemaVersion),
      wifi_manager_(WIFI_SSID,
                    WIFI_PASSWORD,
                    app_config::kWifiConnectTimeoutMs,
                    app_config::kWifiReconnectIntervalMs),
      http_client_(TELEMETRY_ENDPOINT_URL,
                   app_config::kHttpConnectTimeoutMs,
                   app_config::kHttpResponseTimeoutMs,
                   app_config::kHttpMaxConsecutiveFailures,
                   app_config::kHttpFailureBackoffMs) {}

void AppController::begin() {
    // Establish safe relay OFF state immediately on startup.
    relay_manager_.begin();

    Serial.begin(app_config::kSerialBaud);
    delay(200);

    Serial.println();
    Serial.println(F("=========================================="));
    Serial.println(F("ESP32 Smart Energy Monitoring System"));
    Serial.println(F("Phase 1 - Milestone 4: Full Phase 1 Firmware"));
    Serial.printf("Device ID: %s\n", app_config::kDeviceId);
    Serial.printf("Endpoint : %s\n", TELEMETRY_ENDPOINT_URL);
    Serial.println(F("=========================================="));

    const uint32_t now_ms = millis();
    sensor_manager_.begin(now_ms);
    telemetry_manager_.begin();
    wifi_manager_.begin();

    last_sensor_update_ms_ = now_ms;
    last_telemetry_ms_ = now_ms;
}

void AppController::loop() {
    const uint32_t now_ms = millis();

    wifi_manager_.update(now_ms);
    const bool wifi_connected = wifi_manager_.isConnected();
    if (wifi_connected && !was_wifi_connected_) {
        telemetry_manager_.onWifiConnected();
    }
    was_wifi_connected_ = wifi_connected;

    if (now_ms - last_sensor_update_ms_ >= app_config::kSensorSampleIntervalMs) {
        last_sensor_update_ms_ = now_ms;
        sensor_manager_.update(now_ms);
    }

    handleTelemetry(now_ms);
}

void AppController::handleTelemetry(uint32_t now_ms) {
    if (now_ms - last_telemetry_ms_ < app_config::kTelemetryIntervalMs) {
        return;
    }
    last_telemetry_ms_ = now_ms;

    // Ensure energy is integrated up to the exact telemetry instant.
    sensor_manager_.update(now_ms);
    last_sensor_update_ms_ = now_ms;

    String json_payload;
    if (!telemetry_manager_.buildTelemetryJson(
            sensor_manager_.snapshot(), relay_manager_, json_payload)) {
        Serial.println(F("[TELEMETRY] Error: JSON serialization failed"));
        return;
    }

    const HttpSendResult res =
        http_client_.send(json_payload, wifi_manager_.isConnected(), now_ms);

    if (res.acknowledged) {
        Serial.printf("[HTTP] ACK (%d) total_ack=%lu payload=%s\n",
                      res.status_code,
                      static_cast<unsigned long>(http_client_.acknowledgedCount()),
                      json_payload.c_str());
    } else if (res.attempted) {
        Serial.printf("[HTTP] FAIL status=%d err='%s' consec_fail=%lu\n",
                      res.status_code,
                      res.error.c_str(),
                      static_cast<unsigned long>(http_client_.consecutiveFailures()));
    } else {
        Serial.printf("[HTTP] SKIPPED (%s) wifi=%s payload=%s\n",
                      res.error.c_str(),
                      wifi_manager_.stateName(),
                      json_payload.c_str());
    }
}
