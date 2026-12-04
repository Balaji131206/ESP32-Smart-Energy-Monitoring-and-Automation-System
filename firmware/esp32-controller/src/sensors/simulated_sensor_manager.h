#pragma once

#include <Arduino.h>
#include <array>

#include "pin_config.h"

struct CircuitReading {
    const char* id;
    double current_a;
    double estimated_power_w;
    bool valid;
};

struct EnergySnapshot {
    double voltage_v;
    double total_current_a;
    double total_power_w;
    double energy_kwh;
    std::array<CircuitReading, pin_config::kCircuitCount> circuits;
};

class SimulatedSensorManager {
public:
    SimulatedSensorManager() = default;

    void begin(uint32_t now_ms);
    void update(uint32_t now_ms);

    const EnergySnapshot& snapshot() const { return snapshot_; }

private:
    EnergySnapshot snapshot_{};
    uint32_t last_update_ms_ = 0;
    bool initialized_ = false;
};
