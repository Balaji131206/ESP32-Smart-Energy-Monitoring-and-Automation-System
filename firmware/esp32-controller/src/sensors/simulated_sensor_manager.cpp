#include "sensors/simulated_sensor_manager.h"

#include <cmath>

namespace {

constexpr double kNominalVoltageV = 230.0;
constexpr double kWattSecondsPerKwh = 3600000.0;
constexpr double kTwoPi = 6.283185307179586;
// Simulated unmonitored mains load + power factor for overall PZEM-004T v3.0
// so total PZEM power is distinct from the sum of the two CT channels.
constexpr double kOtherMainsCurrentA = 1.15;
constexpr double kSimulatedPowerFactor = 0.96;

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
    Serial.println(F("[SENSORS] SimulatedSensorManager initialized (2 CT channels + PZEM overall)"));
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

    double ct_current_sum = 0.0;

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

        ct_current_sum += current;
    }

    // Overall PZEM-004T v3.0 readings (independent whole-system load)
    const double total_current = roundTo(ct_current_sum + kOtherMainsCurrentA, 3);
    const double total_power =
        roundTo(voltage * total_current * kSimulatedPowerFactor, 2);

    snapshot_.voltage_v = voltage;
    snapshot_.total_current_a = total_current;
    snapshot_.total_power_w = total_power;

    // Energy increment (kWh) = Power (W) * elapsed_s / 3,600,000
    if (elapsed_ms > 0) {
        const double elapsed_s = static_cast<double>(elapsed_ms) / 1000.0;
        snapshot_.energy_kwh += (snapshot_.total_power_w * elapsed_s) / kWattSecondsPerKwh;
    }
}
