#include "control/relay_manager.h"

namespace {
constexpr std::array<const char*, pin_config::kRelayCount> kRelayIds = {
    "relay_1", "relay_2", "relay_3", "relay_4"};
}  // namespace

RelayManager::RelayManager(
    const std::array<uint8_t, pin_config::kRelayCount>& pins, bool active_low)
    : pins_(pins), active_low_(active_low), commanded_states_{false, false, false, false} {}

void RelayManager::begin() {
    for (size_t i = 0; i < pins_.size(); ++i) {
        commanded_states_[i] = false;
        // Pre-load OFF logic level before configuring OUTPUT to avoid startup glitches.
        writePin(pins_[i], false);
        pinMode(pins_[i], OUTPUT);
        writePin(pins_[i], false);
    }
    initialized_ = true;
    Serial.printf("[RELAY] Initialized %u channels to SAFE OFF (active_%s)\n",
                  static_cast<unsigned>(pins_.size()),
                  active_low_ ? "low" : "high");
}

bool RelayManager::setRelay(size_t index, bool on) {
    if (!initialized_ || index >= pins_.size()) {
        return false;
    }
    commanded_states_[index] = on;
    writePin(pins_[index], on);
    return true;
}

void RelayManager::allOff() {
    for (size_t i = 0; i < pins_.size(); ++i) {
        commanded_states_[i] = false;
        if (initialized_) {
            writePin(pins_[i], false);
        }
    }
}

RelayStatus RelayManager::status(size_t index) const {
    if (index >= pins_.size()) {
        return RelayStatus{"unknown", false, false, false, false};
    }
    return RelayStatus{
        kRelayIds[index],
        commanded_states_[index],
        false,  // No physical feedback hardware in Phase 1
        false,
        false,
    };
}

void RelayManager::writePin(uint8_t pin, bool on) const {
    const uint8_t level = active_low_ ? (on ? LOW : HIGH) : (on ? HIGH : LOW);
    digitalWrite(pin, level);
}
