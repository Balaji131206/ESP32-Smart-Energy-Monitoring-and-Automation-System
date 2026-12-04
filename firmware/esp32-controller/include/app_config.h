#pragma once

#if __has_include("wifi_secrets.h")
#include "wifi_secrets.h"
#else
#include "wifi_secrets.example.h"
#endif

namespace app_config {

constexpr uint32_t kSerialBaud = 115200;
constexpr const char* kDeviceId = "ESP32_001";
constexpr const char* kSchemaVersion = "1.0";

// Wi-Fi timing configuration (non-blocking)
constexpr uint32_t kWifiConnectTimeoutMs = 15000;
constexpr uint32_t kWifiReconnectIntervalMs = 10000;
constexpr uint32_t kStatusLogIntervalMs = 5000;

// Telemetry & time sync configuration
constexpr uint32_t kTelemetryIntervalMs = 5000;
constexpr uint32_t kSensorSampleIntervalMs = 1000;
constexpr const char* kNtpServer1 = "pool.ntp.org";
constexpr const char* kNtpServer2 = "time.nist.gov";

}  // namespace app_config
