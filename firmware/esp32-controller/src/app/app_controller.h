#pragma once

#include <Arduino.h>

#include "communication/wifi_manager.h"

class AppController {
public:
    AppController();

    void begin();
    void loop();

private:
    void logStatus(uint32_t now_ms);

    WifiManager wifi_manager_;
    uint32_t last_status_log_ms_ = 0;
};
