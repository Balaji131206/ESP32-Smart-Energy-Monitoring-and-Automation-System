#pragma once

#if __has_include("wifi_secrets.h")
#include "wifi_secrets.h"
#else
#include "wifi_secrets.example.h"
#endif

namespace app_config {

constexpr uint32_t kSerialBaud = 115200;
constexpr const char* kDeviceId = "ESP32_001";

// Wi-Fi timing configuration (non-blocking)
constexpr uint32_t kWifiConnectTimeoutMs = 15000;
constexpr uint32_t kWifiReconnectIntervalMs = 10000;
constexpr uint32_t kStatusLogIntervalMs = 5000;

}  // namespace app_config
