#pragma once

#include <Arduino.h>

struct HttpSendResult {
    bool attempted = false;
    bool acknowledged = false;
    int status_code = 0;
    String error;
};

class HttpTelemetryClient {
public:
    HttpTelemetryClient(const char* endpoint_url,
                        uint16_t connect_timeout_ms,
                        uint16_t response_timeout_ms,
                        uint8_t max_consecutive_failures,
                        uint32_t failure_backoff_ms);

    HttpSendResult send(const String& json_payload,
                        bool wifi_connected,
                        uint32_t now_ms);

    uint32_t consecutiveFailures() const { return consecutive_failures_; }
    uint32_t acknowledgedCount() const { return acknowledged_count_; }

private:
    const char* endpoint_url_;
    uint16_t connect_timeout_ms_;
    uint16_t response_timeout_ms_;
    uint8_t max_consecutive_failures_;
    uint32_t failure_backoff_ms_;

    uint32_t consecutive_failures_ = 0;
    uint32_t acknowledged_count_ = 0;
    uint32_t backoff_until_ms_ = 0;
};
