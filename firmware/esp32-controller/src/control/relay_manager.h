#pragma once

#include <Arduino.h>
#include <array>

#include "pin_config.h"

struct RelayStatus {
    const char* id;
    bool commanded_state;
    bool feedback_available;
    bool has_actual_state;
    bool actual_state;
};

class RelayManager {
public:
    RelayManager(const std::array<uint8_t, pin_config::kRelayCount>& pins,
                 bool active_low);

    void begin();
    bool setRelay(size_t index, bool on);
    void allOff();

    size_t count() const { return pin_config::kRelayCount; }
    RelayStatus status(size_t index) const;

private:
    void writePin(uint8_t pin, bool on) const;

    std::array<uint8_t, pin_config::kRelayCount> pins_;
    bool active_low_;
    std::array<bool, pin_config::kRelayCount> commanded_states_;
    bool initialized_ = false;
};
