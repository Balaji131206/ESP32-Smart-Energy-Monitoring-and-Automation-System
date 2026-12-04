#include "sensors/simulated_sensor_manager.h"

#include <cmath>

namespace {

constexpr double kNominalVoltageV = 230.0;
constexpr double kWattSecondsPerKwh = 3600000.0;
constexpr double kTwoPi = 6.283185307179586;

struct CircuitProfile {
    const char* id;
    double base_current_a;
    double amplitude_a;
    double period_s;
    double phase_rad;
};

constexpr std::array<CircuitProfile, pin_config::kCircuitCount> kProfiles = {{
    {"circuit_1", 2.50, 0.35, 60.0, 0.0},
    {"circuit_2", 0.80, 0.15, 45.0, 1.0},
    {"circuit_3", 0.60, 0.10, 90.0, 2.1},
    {"circuit_4", 0.50, 0.12, 75.0, 3.2},
    {"circuit_5", 0.70, 0.18, 50.0, 4.1},
    {"circuit_6", 0.30, 0.08, 120.0, 5.0},
}};

double roundTo(double value, int decimals) {
    const double factor = std::pow(10.0, decimals);
    return std::round(value * factor) / factor;
}

}  // namespace

void SimulatedSensorManager::begin(uint32_t now_ms) {
    last_update_ms_ = now_ms;
    snapshot_.energy_kwh = 0.0;
    initialized_ = true;
    update(now_ms);
    Serial.println(F("[SENSORS] SimulatedSensorManager initialized (6 circuits)"));
}

void SimulatedSensorManager::update(uint32_t now_ms) {
    if (!initialized_) {
        return;
    }

    const uint32_t elapsed_ms = now_ms - last_update_ms_;
    last_update_ms_ = now_ms;

    const double time_s = static_cast<double>(now_ms) / 1000.0;
    const double voltage =
        roundTo(kNominalVoltageV + 1.5 * std::sin(kTwoPi * time_s / 120.0), 2);

    double total_current = 0.0;
    double total_power = 0.0;

    for (size_t i = 0; i < kProfiles.size(); ++i) {
        const auto& p = kProfiles[i];
        const double raw_current =
            p.base_current_a +
            p.amplitude_a * std::sin((kTwoPi * time_s / p.period_s) + p.phase_rad);
        const double current = roundTo(raw_current > 0.0 ? raw_current : 0.0, 3);
        const double est_power = roundTo(voltage * current, 2);

        snapshot_.circuits[i] = CircuitReading{
            p.id,
            current,
            est_power,
            true,
        };

        total_current += current;
        total_power += est_power;
    }

    snapshot_.voltage_v = voltage;
    snapshot_.total_current_a = roundTo(total_current, 3);
    snapshot_.total_power_w = roundTo(total_power, 2);

    // Energy increment (kWh) = Power (W) * elapsed_s / 3,600,000
    if (elapsed_ms > 0) {
        const double elapsed_s = static_cast<double>(elapsed_ms) / 1000.0;
        snapshot_.energy_kwh += (snapshot_.total_power_w * elapsed_s) / kWattSecondsPerKwh;
    }
}
