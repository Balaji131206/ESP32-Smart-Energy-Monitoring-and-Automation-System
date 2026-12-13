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
    Serial.println(F("Production Firmware — Live Hardware Acquisition"));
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

    sensor_manager_.update(now_ms);
    last_sensor_update_ms_ = now_ms;

    const EnergySnapshot& snap = sensor_manager_.snapshot();
    Serial.printf("[SENSORS] PZEM=%s CT1=%.1fmV(valid=%d,clip=%d) CT2=%.1fmV(valid=%d,clip=%d)\n",
                  snap.pzem_valid ? "OK" : "INVALID",
                  snap.circuits[0].rms_mv,
                  snap.circuits[0].valid ? 1 : 0,
                  snap.circuits[0].clipped ? 1 : 0,
                  snap.circuits[1].rms_mv,
                  snap.circuits[1].valid ? 1 : 0,
                  snap.circuits[1].clipped ? 1 : 0);

    if (!snap.pzem_valid) {
        Serial.println(F("[TELEMETRY] Skipped: PZEM readings unavailable (NaN/invalid); refusing to fabricate."));
        return;
    }

    String json_payload;
    if (!telemetry_manager_.buildTelemetryJson(snap, relay_manager_, json_payload)) {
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
