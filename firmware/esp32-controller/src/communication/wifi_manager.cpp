#include "communication/wifi_manager.h"

#include <WiFi.h>
#include <cstring>

WifiManager::WifiManager(const char* ssid,
                         const char* password,
                         uint32_t connect_timeout_ms,
                         uint32_t reconnect_interval_ms)
    : ssid_(ssid),
      password_(password),
      connect_timeout_ms_(connect_timeout_ms),
      reconnect_interval_ms_(reconnect_interval_ms) {}

void WifiManager::begin() {
    WiFi.mode(WIFI_STA);
    WiFi.setAutoReconnect(false);

    if (ssid_ == nullptr || std::strlen(ssid_) == 0 ||
        std::strcmp(ssid_, "YOUR_LOCAL_WIFI_SSID") == 0) {
        Serial.println(F("[WIFI] Warning: placeholder or empty SSID configured."));
    }

    startConnect(millis());
}

void WifiManager::startConnect(uint32_t now_ms) {
    Serial.printf("[WIFI] Connecting to SSID '%s'...\n", ssid_ != nullptr ? ssid_ : "");
    WiFi.disconnect(false);
    WiFi.begin(ssid_, password_);
    connect_start_ms_ = now_ms;
    state_ = State::kConnecting;
}

void WifiManager::update(uint32_t now_ms) {
    const wl_status_t status = WiFi.status();

    switch (state_) {
        case State::kUninitialized:
            break;

        case State::kConnecting:
            if (status == WL_CONNECTED) {
                state_ = State::kConnected;
                Serial.printf("[WIFI] Connected! IP=%s RSSI=%ld dBm\n",
                              WiFi.localIP().toString().c_str(),
                              static_cast<long>(WiFi.RSSI()));
            } else if (now_ms - connect_start_ms_ >= connect_timeout_ms_) {
                Serial.printf("[WIFI] Connection attempt timed out (status=%d). "
                              "Retrying in %lu ms.\n",
                              static_cast<int>(status),
                              static_cast<unsigned long>(reconnect_interval_ms_));
                WiFi.disconnect(false);
                last_disconnect_ms_ = now_ms;
                state_ = State::kWaitingReconnect;
            }
            break;

        case State::kConnected:
            if (status != WL_CONNECTED) {
                Serial.printf("[WIFI] Connection lost (status=%d). "
                              "Reconnecting in %lu ms.\n",
                              static_cast<int>(status),
                              static_cast<unsigned long>(reconnect_interval_ms_));
                WiFi.disconnect(false);
                last_disconnect_ms_ = now_ms;
                state_ = State::kWaitingReconnect;
            }
            break;

        case State::kWaitingReconnect:
            if (now_ms - last_disconnect_ms_ >= reconnect_interval_ms_) {
                startConnect(now_ms);
            }
            break;
    }
}

bool WifiManager::isConnected() const {
    return state_ == State::kConnected && WiFi.status() == WL_CONNECTED;
}

String WifiManager::ipAddress() const {
    if (!isConnected()) {
        return String("0.0.0.0");
    }
    return WiFi.localIP().toString();
}

int32_t WifiManager::rssi() const {
    if (!isConnected()) {
        return 0;
    }
    return WiFi.RSSI();
}

const char* WifiManager::stateName() const {
    switch (state_) {
        case State::kUninitialized:
            return "UNINITIALIZED";
        case State::kConnecting:
            return "CONNECTING";
        case State::kConnected:
            return "CONNECTED";
        case State::kWaitingReconnect:
            return "WAITING_RECONNECT";
    }
    return "UNKNOWN";
}
