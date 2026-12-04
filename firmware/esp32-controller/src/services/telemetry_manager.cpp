#include "services/telemetry_manager.h"

#include <ArduinoJson.h>
#include <cmath>
#include <ctime>

#include "app_config.h"

namespace {
// Epoch threshold: 2023-11-14T22:13:20Z — anything below indicates unsynced RTC.
constexpr time_t kMinValidEpoch = 1700000000;

double roundTo(double value, int decimals) {
    const double factor = std::pow(10.0, decimals);
    return std::round(value * factor) / factor;
}
}  // namespace

TelemetryManager::TelemetryManager(const char* device_id,
                                   const char* schema_version)
    : device_id_(device_id), schema_version_(schema_version) {}

void TelemetryManager::begin() {
    boot_id_ = esp_random();
    if (boot_id_ == 0) {
        boot_id_ = 0x1A2B3C4D;
    }
    sequence_ = 0;
    Serial.printf("[TELEMETRY] Initialized boot_id=%08lx\n",
                  static_cast<unsigned long>(boot_id_));
}

void TelemetryManager::onWifiConnected() {
    if (!ntp_configured_) {
        configTime(0, 0, app_config::kNtpServer1, app_config::kNtpServer2);
        ntp_configured_ = true;
        Serial.println(F("[TIME] SNTP configured (UTC)"));
    }
}

bool TelemetryManager::isTimeValid() const {
    const time_t now = std::time(nullptr);
    return now >= kMinValidEpoch;
}

String TelemetryManager::currentUtcIso8601(bool& out_valid) const {
    const time_t now = std::time(nullptr);
    if (now < kMinValidEpoch) {
        out_valid = false;
        return String();
    }

    struct tm utc_tm {};
    gmtime_r(&now, &utc_tm);
    char buf[25];
    std::strftime(buf, sizeof(buf), "%Y-%m-%dT%H:%M:%SZ", &utc_tm);
    out_valid = true;
    return String(buf);
}

String TelemetryManager::nextReadingId() {
    ++sequence_;
    char buf[32];
    std::snprintf(buf,
                  sizeof(buf),
                  "%08lx-%06llu",
                  static_cast<unsigned long>(boot_id_),
                  static_cast<unsigned long long>(sequence_));
    return String(buf);
}

bool TelemetryManager::buildTelemetryJson(const EnergySnapshot& energy,
                                          const RelayManager& relays,
                                          String& out_json) {
    JsonDocument doc;

    doc["schema_version"] = schema_version_;
    doc["device_id"] = device_id_;
    doc["reading_id"] = nextReadingId();

    bool ts_valid = false;
    const String ts = currentUtcIso8601(ts_valid);
    if (ts_valid) {
        doc["ts"] = ts;
    } else {
        doc["ts"] = nullptr;
    }
    doc["ts_valid"] = ts_valid;
    doc["mode"] = "simulated";

    doc["voltage"] = roundTo(energy.voltage_v, 2);
    doc["total_current"] = roundTo(energy.total_current_a, 3);
    doc["total_power"] = roundTo(energy.total_power_w, 2);
    doc["energy_kwh"] = roundTo(energy.energy_kwh, 6);

    JsonArray circuits = doc["circuits"].to<JsonArray>();
    for (const auto& c : energy.circuits) {
        JsonObject item = circuits.add<JsonObject>();
        item["id"] = c.id;
        item["current"] = roundTo(c.current_a, 3);
        item["power"] = roundTo(c.estimated_power_w, 2);
        item["valid"] = c.valid;
    }

    JsonArray relay_arr = doc["relays"].to<JsonArray>();
    for (size_t i = 0; i < relays.count(); ++i) {
        const RelayStatus rs = relays.status(i);
        JsonObject item = relay_arr.add<JsonObject>();
        item["id"] = rs.id;
        item["commanded_state"] = rs.commanded_state;
        item["feedback_available"] = rs.feedback_available;
        if (rs.has_actual_state) {
            item["actual_state"] = rs.actual_state;
        } else {
            item["actual_state"] = nullptr;
        }
    }

    out_json.clear();
    return serializeJson(doc, out_json) > 0;
}
