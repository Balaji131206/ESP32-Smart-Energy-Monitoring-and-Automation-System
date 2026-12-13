#include "sensors/hardware_sensor_manager.h"

#include <cmath>

namespace {

constexpr std::array<const char*, pin_config::kCircuitCount> kCircuitIds = {
    "circuit_1", "circuit_2"};
constexpr uint32_t kClipLowMv = 50;
constexpr uint32_t kClipHighMv = 3050;

}  // namespace

HardwareSensorManager::HardwareSensorManager()
    : pzem_(Serial2, pin_config::kPzemRxPin, pin_config::kPzemTxPin) {}

void HardwareSensorManager::begin(uint32_t now_ms) {
    (void)now_ms;
    analogReadResolution(12);
    analogSetPinAttenuation(pin_config::kCtAdc1Pins[0], ADC_11db);
    analogSetPinAttenuation(pin_config::kCtAdc1Pins[1], ADC_11db);

    Serial2.begin(pin_config::kPzemBaud,
                  SERIAL_8N1,
                  pin_config::kPzemRxPin,
                  pin_config::kPzemTxPin);

    initialized_ = true;
    Serial.printf("[SENSORS] HardwareSensorManager initialized (CT1=GPIO%u, CT2=GPIO%u, PZEM RX=%u TX=%u)\n",
                  pin_config::kCtAdc1Pins[0],
                  pin_config::kCtAdc1Pins[1],
                  pin_config::kPzemRxPin,
                  pin_config::kPzemTxPin);
    update(millis());
}

HardwareSensorManager::CtSampleResult HardwareSensorManager::sampleCtChannel(
    uint8_t adc_pin, uint32_t window_ms) const {
    CtSampleResult res{};
    const uint32_t start_ms = millis();
    double sum = 0.0;
    double sum_squares = 0.0;
    uint32_t min_mv = 3300;
    uint32_t max_mv = 0;
    uint32_t samples = 0;

    while (millis() - start_ms < window_ms) {
        const uint32_t mv = analogReadMilliVolts(adc_pin);
        if (mv < min_mv) min_mv = mv;
        if (mv > max_mv) max_mv = mv;
        const double val = static_cast<double>(mv);
        sum += val;
        sum_squares += val * val;
        ++samples;
    }

    if (samples == 0) {
        res.clipped = true;
        return res;
    }

    const double mean = sum / static_cast<double>(samples);
    const double mean_square = sum_squares / static_cast<double>(samples);
    double variance = mean_square - (mean * mean);
    if (variance < 0.0) {
        variance = 0.0;
    }

    res.rms_mv = static_cast<float>(std::sqrt(variance));
    res.clipped = (min_mv <= kClipLowMv || max_mv >= kClipHighMv);
    res.samples = samples;
    return res;
}

void HardwareSensorManager::readPzem() {
    const float v = pzem_.voltage();
    const float i = pzem_.current();
    const float p = pzem_.power();
    const float e = pzem_.energy();
    const float f = pzem_.frequency();
    const float pf = pzem_.pf();

    const bool all_valid =
        !std::isnan(v) && v >= 0.0f &&
        !std::isnan(i) && i >= 0.0f &&
        !std::isnan(p) && p >= 0.0f &&
        !std::isnan(e) && e >= 0.0f &&
        !std::isnan(f) && f >= 0.0f &&
        !std::isnan(pf) && pf >= 0.0f;

    snapshot_.pzem_valid = all_valid;
    if (all_valid) {
        snapshot_.voltage_v = static_cast<double>(v);
        snapshot_.total_current_a = static_cast<double>(i);
        snapshot_.total_power_w = static_cast<double>(p);
        snapshot_.energy_kwh = static_cast<double>(e);
        snapshot_.frequency_hz = static_cast<double>(f);
        snapshot_.power_factor = static_cast<double>(pf);
    } else {
        snapshot_.voltage_v = 0.0;
        snapshot_.total_current_a = 0.0;
        snapshot_.total_power_w = 0.0;
        snapshot_.energy_kwh = 0.0;
        snapshot_.frequency_hz = 0.0;
        snapshot_.power_factor = 0.0;
    }
}

void HardwareSensorManager::update(uint32_t now_ms) {
    (void)now_ms;
    if (!initialized_) {
        return;
    }

    readPzem();

    for (size_t i = 0; i < pin_config::kCircuitCount; ++i) {
        const CtSampleResult ct = sampleCtChannel(pin_config::kCtAdc1Pins[i]);
        const bool calibrated = pin_config::kCtCalibrated[i];
        const bool valid = calibrated && !ct.clipped && snapshot_.pzem_valid;

        double current_a = 0.0;
        double est_power_w = 0.0;
        if (valid) {
            current_a = static_cast<double>(ct.rms_mv) * pin_config::kCtAmpsPerMv[i];
            est_power_w = snapshot_.voltage_v * current_a;
        }

        snapshot_.circuits[i] = CircuitReading{
            kCircuitIds[i],
            current_a,
            est_power_w,
            ct.rms_mv,
            ct.clipped,
            valid,
        };
    }
}
