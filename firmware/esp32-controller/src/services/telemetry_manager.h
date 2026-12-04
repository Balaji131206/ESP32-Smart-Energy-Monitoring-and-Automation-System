#pragma once

#include <Arduino.h>

#include "control/relay_manager.h"
#include "sensors/simulated_sensor_manager.h"

class TelemetryManager {
public:
    TelemetryManager(const char* device_id, const char* schema_version);

    void begin();
    void onWifiConnected();

    bool isTimeValid() const;
    String nextReadingId();
    bool buildTelemetryJson(const EnergySnapshot& energy,
                            const RelayManager& relays,
                            String& out_json);

private:
    String currentUtcIso8601(bool& out_valid) const;

    const char* device_id_;
    const char* schema_version_;
    uint32_t boot_id_ = 0;
    uint64_t sequence_ = 0;
    bool ntp_configured_ = false;
};
