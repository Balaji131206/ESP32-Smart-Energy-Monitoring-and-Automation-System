#pragma once

#include <Arduino.h>

#include "communication/http_telemetry_client.h"
#include "communication/wifi_manager.h"
#include "control/relay_manager.h"
#include "sensors/simulated_sensor_manager.h"
#include "services/telemetry_manager.h"

class AppController {
public:
    AppController();

    void begin();
    void loop();

private:
    void handleTelemetry(uint32_t now_ms);

    RelayManager relay_manager_;
    SimulatedSensorManager sensor_manager_;
    TelemetryManager telemetry_manager_;
    WifiManager wifi_manager_;
    HttpTelemetryClient http_client_;

    uint32_t last_sensor_update_ms_ = 0;
    uint32_t last_telemetry_ms_ = 0;
    bool was_wifi_connected_ = false;
};
