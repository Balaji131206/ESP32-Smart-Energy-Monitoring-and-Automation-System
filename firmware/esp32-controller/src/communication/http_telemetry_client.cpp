#include "communication/http_telemetry_client.h"

#include <HTTPClient.h>
#include <WiFiClient.h>
#include <cstring>

HttpTelemetryClient::HttpTelemetryClient(const char* endpoint_url,
                                         uint16_t connect_timeout_ms,
                                         uint16_t response_timeout_ms,
                                         uint8_t max_consecutive_failures,
                                         uint32_t failure_backoff_ms)
    : endpoint_url_(endpoint_url),
      connect_timeout_ms_(connect_timeout_ms),
      response_timeout_ms_(response_timeout_ms),
      max_consecutive_failures_(max_consecutive_failures),
      failure_backoff_ms_(failure_backoff_ms) {}

HttpSendResult HttpTelemetryClient::send(const String& json_payload,
                                         bool wifi_connected,
                                         uint32_t now_ms) {
    HttpSendResult result;

    if (!wifi_connected) {
        result.error = "Wi-Fi disconnected";
        return result;
    }

    if (endpoint_url_ == nullptr || std::strlen(endpoint_url_) == 0) {
        result.error = "Empty endpoint URL";
        return result;
    }

    if (consecutive_failures_ >= max_consecutive_failures_ &&
        static_cast<int32_t>(now_ms - backoff_until_ms_) < 0) {
        result.error = "In failure backoff";
        return result;
    }

    WiFiClient client;
    HTTPClient http;
    http.setConnectTimeout(connect_timeout_ms_);
    http.setTimeout(response_timeout_ms_);

    if (!http.begin(client, endpoint_url_)) {
        result.error = "http.begin() failed";
        ++consecutive_failures_;
        if (consecutive_failures_ >= max_consecutive_failures_) {
            backoff_until_ms_ = now_ms + failure_backoff_ms_;
        }
        return result;
    }

    http.addHeader("Content-Type", "application/json");
    result.attempted = true;
    result.status_code = http.POST(json_payload);

    if (result.status_code >= 200 && result.status_code < 300) {
        result.acknowledged = true;
        consecutive_failures_ = 0;
        ++acknowledged_count_;
    } else {
        result.acknowledged = false;
        if (result.status_code < 0) {
            result.error = HTTPClient::errorToString(result.status_code);
        } else {
            result.error = "Unexpected HTTP status";
        }
        ++consecutive_failures_;
        if (consecutive_failures_ >= max_consecutive_failures_) {
            backoff_until_ms_ = now_ms + failure_backoff_ms_;
        }
    }

    http.end();
    return result;
}
