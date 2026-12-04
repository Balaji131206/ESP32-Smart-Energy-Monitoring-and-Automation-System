#pragma once

#include <Arduino.h>

class WifiManager {
public:
    enum class State {
        kUninitialized,
        kConnecting,
        kConnected,
        kWaitingReconnect
    };

    WifiManager(const char* ssid,
                const char* password,
                uint32_t connect_timeout_ms,
                uint32_t reconnect_interval_ms);

    void begin();
    void update(uint32_t now_ms);

    bool isConnected() const;
    String ipAddress() const;
    int32_t rssi() const;
    const char* stateName() const;

private:
    void startConnect(uint32_t now_ms);

    const char* ssid_;
    const char* password_;
    uint32_t connect_timeout_ms_;
    uint32_t reconnect_interval_ms_;

    State state_ = State::kUninitialized;
    uint32_t connect_start_ms_ = 0;
    uint32_t last_disconnect_ms_ = 0;
};
