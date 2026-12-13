#pragma once

#include <Arduino.h>
#include <PZEM004Tv30.h>
#include <array>

#include "pin_config.h"

struct CircuitReading {
    const char* id;
    double current_a;
    double estimated_power_w;
    float rms_mv;
    bool clipped;
    bool valid;
};

struct EnergySnapshot {
    bool pzem_valid;
    double voltage_v;
    double total_current_a;
    double total_power_w;
    double energy_kwh;
    double frequency_hz;
    double power_factor;
    std::array<CircuitReading, pin_config::kCircuitCount> circuits;
};

class HardwareSensorManager {
public:
    HardwareSensorManager();

    void begin(uint32_t now_ms);
    void update(uint32_t now_ms);

    const EnergySnapshot& snapshot() const { return snapshot_; }

private:
    struct CtSampleResult {
        float rms_mv = 0.0f;
        bool clipped = false;
        uint32_t samples = 0;
    };

    CtSampleResult sampleCtChannel(uint8_t adc_pin, uint32_t window_ms = 60) const;
    void readPzem();

    PZEM004Tv30 pzem_;
    EnergySnapshot snapshot_{};
    bool initialized_ = false;
};
