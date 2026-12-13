#include <Arduino.h>
#include <PZEM004Tv30.h>
#include <cmath>

#include "hardware_pins.h"

namespace {

PZEM004Tv30 pzem(Serial2, hw_pins::kPzemRxPin, hw_pins::kPzemTxPin);

struct SctStats {
    float dc_offset_mv = 0.0f;
    float v_rms_mv = 0.0f;
    float adc_avg = 0.0f;
    uint16_t adc_min = 0;
    uint16_t adc_max = 0;
    uint32_t rail_low_hits = 0;
    uint32_t rail_high_hits = 0;
    uint32_t samples = 0;
};

bool relay1_on = false;
bool relay2_on = false;
bool streaming = false;
uint32_t last_stream_ms = 0;
constexpr uint32_t kStreamIntervalMs = 2000;
constexpr uint32_t kSctWindowMs = 100;

// Non-blocking 10-reading PZEM stability sequence
uint8_t pzem_burst_remaining = 0;
uint8_t pzem_burst_errors = 0;
uint32_t last_pzem_burst_ms = 0;
constexpr uint32_t kPzemBurstIntervalMs = 1500;

bool has_baseline[2] = {false, false};
float baseline_rms_mv[2] = {0.0f, 0.0f};
bool has_load_ref[2] = {false, false};
float load_rms_mv[2] = {0.0f, 0.0f};

void writeRelay(uint8_t pin, bool on) {
    const uint8_t level = hw_pins::kRelayActiveLow ? (on ? LOW : HIGH) : (on ? HIGH : LOW);
    digitalWrite(pin, level);
}

void setRelay1(bool on) {
    relay1_on = on;
    writeRelay(hw_pins::kRelay1Pin, on);
}

void setRelay2(bool on) {
    relay2_on = on;
    writeRelay(hw_pins::kRelay2Pin, on);
}

void initRelaysSafeOff() {
    relay1_on = false;
    relay2_on = false;
    writeRelay(hw_pins::kRelay1Pin, false);
    writeRelay(hw_pins::kRelay2Pin, false);
    pinMode(hw_pins::kRelay1Pin, OUTPUT);
    pinMode(hw_pins::kRelay2Pin, OUTPUT);
    writeRelay(hw_pins::kRelay1Pin, false);
    writeRelay(hw_pins::kRelay2Pin, false);
}

SctStats sampleSctChannel(uint8_t adc_pin, uint32_t window_ms = kSctWindowMs) {
    constexpr size_t kMaxSamples = 1200;
    static uint16_t mv_buf[kMaxSamples];

    SctStats stats{};
    const uint32_t start = millis();
    double mv_sum = 0.0;
    double adc_sum = 0.0;
    uint16_t min_raw = 4095;
    uint16_t max_raw = 0;
    uint32_t low_hits = 0;
    uint32_t high_hits = 0;
    uint32_t count = 0;

    while ((millis() - start < window_ms) && (count < kMaxSamples)) {
        const uint16_t raw = static_cast<uint16_t>(analogRead(adc_pin));
        const uint16_t mv = static_cast<uint16_t>(analogReadMilliVolts(adc_pin));

        mv_buf[count] = mv;
        if (raw < min_raw) min_raw = raw;
        if (raw > max_raw) max_raw = raw;
        if (raw == 0) ++low_hits;
        if (raw >= 4095) ++high_hits;

        adc_sum += static_cast<double>(raw);
        mv_sum += static_cast<double>(mv);
        ++count;
    }

    if (count == 0) {
        return stats;
    }

    const double dc_mv = mv_sum / static_cast<double>(count);
    double ac_sq_sum = 0.0;
    for (uint32_t i = 0; i < count; ++i) {
        const double diff = static_cast<double>(mv_buf[i]) - dc_mv;
        ac_sq_sum += diff * diff;
    }

    stats.dc_offset_mv = static_cast<float>(dc_mv);
    stats.v_rms_mv = static_cast<float>(std::sqrt(ac_sq_sum / static_cast<double>(count)));
    stats.adc_avg = static_cast<float>(adc_sum / static_cast<double>(count));
    stats.adc_min = min_raw;
    stats.adc_max = max_raw;
    stats.rail_low_hits = low_hits;
    stats.rail_high_hits = high_hits;
    stats.samples = count;
    return stats;
}

void printSctSection(int channel_idx, uint8_t gpio_pin, const SctStats& s) {
    const int idx = channel_idx - 1;
    Serial.printf("=== SCT SENSOR %d (GPIO %u) ===\n", channel_idx, gpio_pin);
    Serial.printf("  DC Offset    : %.2f mV\n", s.dc_offset_mv);
    Serial.printf("  AC RMS (AC)  : %.2f mV (after DC removal, samples=%lu)\n",
                  s.v_rms_mv,
                  static_cast<unsigned long>(s.samples));
    Serial.printf("  ADC Raw      : avg=%.1f  min=%u  max=%u\n",
                  s.adc_avg,
                  static_cast<unsigned>(s.adc_min),
                  static_cast<unsigned>(s.adc_max));
    Serial.printf("  ADC Rail Hits: low(0)=%lu  high(4095)=%lu\n",
                  static_cast<unsigned long>(s.rail_low_hits),
                  static_cast<unsigned long>(s.rail_high_hits));

    if (has_baseline[idx]) {
        const float delta = s.v_rms_mv - baseline_rms_mv[idx];
        Serial.printf("  No-Load Base : %.2f mV  |  Delta from Baseline: %+.2f mV\n",
                      baseline_rms_mv[idx],
                      delta);
    } else {
        Serial.println(F("  No-Load Base : NOT CAPTURED (send 'b' with no load)"));
    }

    if (has_load_ref[idx]) {
        Serial.printf("  Known-Load   : %.2f mV (captured reference)\n", load_rms_mv[idx]);
    }
    if (s.rail_low_hits > 0 || s.rail_high_hits > 0) {
        Serial.println(F("  [WARN] ADC hit rail (0 or 4095). Check 1.65V DC bias & burden circuit!"));
    }
}

void printPzemValue(const char* label, float val, const char* unit, const char* fmt) {
    Serial.printf("  %-13s: ", label);
    if (std::isnan(val)) {
        Serial.println(F("UNAVAILABLE (NaN)"));
    } else {
        Serial.printf(fmt, val);
        Serial.printf(" %s\n", unit);
    }
}

bool readAndPrintPzem() {
    const float v = pzem.voltage();
    const float i = pzem.current();
    const float p = pzem.power();
    const float e = pzem.energy();
    const float f = pzem.frequency();
    const float pf = pzem.pf();

    const bool comm_err =
        std::isnan(v) && std::isnan(i) && std::isnan(p) &&
        std::isnan(e) && std::isnan(f) && std::isnan(pf);

    Serial.println(F("=== PZEM READINGS (UART2 RX=22, TX=21) ==="));
    if (comm_err) {
        Serial.println(F("  [ERROR] PZEM-004T not responding. Check 5V supply & crossed RX=21 / TX=22."));
    } else {
        printPzemValue("Voltage", v, "V", "%.2f");
        printPzemValue("Current", i, "A", "%.3f");
        printPzemValue("Active Power", p, "W", "%.2f");
        printPzemValue("Energy", e, "kWh", "%.3f");
        printPzemValue("Frequency", f, "Hz", "%.1f");
        printPzemValue("Power Factor", pf, "", "%.2f");
    }
    return !comm_err;
}

void printEsp32Diagnostics() {
    Serial.println(F("=== TEST 1: ESP32 DIAGNOSTICS ==="));
    Serial.printf("  Chip Model   : %s (rev %d)\n", ESP.getChipModel(), ESP.getChipRevision());
    Serial.printf("  CPU Freq     : %lu MHz\n", static_cast<unsigned long>(ESP.getCpuFreqMHz()));
    Serial.printf("  Flash Size   : %lu MB\n", static_cast<unsigned long>(ESP.getFlashChipSize() / (1024 * 1024)));
    Serial.printf("  Free Heap    : %lu bytes\n", static_cast<unsigned long>(ESP.getFreeHeap()));
    Serial.printf("  Uptime       : %lu ms\n", static_cast<unsigned long>(millis()));
    Serial.printf("  Reset Reason : %d\n", static_cast<int>(esp_reset_reason()));
    Serial.printf("  GPIO Map     : R1=%u R2=%u | SCT1=%u SCT2=%u | PZEM_RX(ESP_TX)=%u PZEM_TX(ESP_RX)=%u\n",
                  hw_pins::kRelay1Pin,
                  hw_pins::kRelay2Pin,
                  hw_pins::kSct1Pin,
                  hw_pins::kSct2Pin,
                  hw_pins::kPzemTxPin,
                  hw_pins::kPzemRxPin);
}

void printRelayStatus() {
    Serial.println(F("=== RELAY STATUS (GPIO 18, GPIO 19) ==="));
    Serial.printf("  Relay 1 (GPIO 18): Commanded %s\n", relay1_on ? "ON" : "OFF");
    Serial.printf("  Relay 2 (GPIO 19): Commanded %s\n", relay2_on ? "ON" : "OFF");
    Serial.printf("  Configured Logic : active_%s (confirm physically on module LEDs)\n",
                  hw_pins::kRelayActiveLow ? "LOW" : "HIGH");
}

void runCombinedTest() {
    Serial.println();
    Serial.println(F("******** COMBINED HARDWARE TEST ********"));
    const SctStats sct1 = sampleSctChannel(hw_pins::kSct1Pin);
    const SctStats sct2 = sampleSctChannel(hw_pins::kSct2Pin);
    printSctSection(1, hw_pins::kSct1Pin, sct1);
    printSctSection(2, hw_pins::kSct2Pin, sct2);
    const bool pzem_ok = readAndPrintPzem();
    printRelayStatus();
    Serial.println(F("=== SYSTEM WARNINGS ==="));
    Serial.println(F("  - SCT values are mV RMS only (NOT amperes). Calibration not yet established."));
    Serial.println(F("  - PZEM current requires its external CT & known-load verification."));
    Serial.printf("  - Free Heap: %lu bytes | PZEM UART: %s\n",
                  static_cast<unsigned long>(ESP.getFreeHeap()),
                  pzem_ok ? "OK" : "ERROR");
}

void captureBaseline() {
    const SctStats s1 = sampleSctChannel(hw_pins::kSct1Pin, 250);
    const SctStats s2 = sampleSctChannel(hw_pins::kSct2Pin, 250);
    baseline_rms_mv[0] = s1.v_rms_mv;
    baseline_rms_mv[1] = s2.v_rms_mv;
    has_baseline[0] = true;
    has_baseline[1] = true;
    Serial.printf("[BASELINE] Captured NO-LOAD baseline: SCT1=%.2f mV, SCT2=%.2f mV\n",
                  baseline_rms_mv[0],
                  baseline_rms_mv[1]);
}

void captureLoadSnapshot() {
    const SctStats s1 = sampleSctChannel(hw_pins::kSct1Pin, 250);
    const SctStats s2 = sampleSctChannel(hw_pins::kSct2Pin, 250);
    load_rms_mv[0] = s1.v_rms_mv;
    load_rms_mv[1] = s2.v_rms_mv;
    has_load_ref[0] = true;
    has_load_ref[1] = true;
    Serial.printf("[LOAD] Captured KNOWN-LOAD snapshot: SCT1=%.2f mV (delta=%+.2f), "
                  "SCT2=%.2f mV (delta=%+.2f)\n",
                  load_rms_mv[0],
                  has_baseline[0] ? (load_rms_mv[0] - baseline_rms_mv[0]) : 0.0f,
                  load_rms_mv[1],
                  has_baseline[1] ? (load_rms_mv[1] - baseline_rms_mv[1]) : 0.0f);
}

void printHelp() {
    Serial.println();
    Serial.println(F("====== ESP32 HARDWARE COMMISSIONING MENU ======"));
    Serial.println(F("  1 : ESP32 system & GPIO diagnostics"));
    Serial.println(F("  2 : SCT 1 diagnostics (GPIO 33)"));
    Serial.println(F("  3 : SCT 2 diagnostics (GPIO 32)"));
    Serial.println(F("  4 : PZEM-004T single readout"));
    Serial.println(F("  p : PZEM-004T 10-reading UART stability test"));
    Serial.println(F("  5 : Relay 1 (GPIO 18) toggle ON/OFF"));
    Serial.println(F("  6 : Relay 2 (GPIO 19) toggle ON/OFF"));
    Serial.println(F("  7 : Both Relays toggle ON/OFF"));
    Serial.println(F("  8 : Combined hardware test (SCT1+SCT2+PZEM+Relays)"));
    Serial.println(F("  b : Capture SCT no-load baseline"));
    Serial.println(F("  l : Capture SCT known-load snapshot"));
    Serial.println(F("  0 : All relays SAFE OFF"));
    Serial.println(F("  c : Toggle continuous 2s streaming"));
    Serial.println(F("  h : Show this menu"));
    Serial.println(F("==============================================="));
}

void handleSerialCommand() {
    while (Serial.available() > 0) {
        const char ch = static_cast<char>(Serial.read());
        if (ch == '\n' || ch == '\r' || ch == ' ') {
            continue;
        }
        switch (ch) {
            case '1':
                printEsp32Diagnostics();
                break;
            case '2':
                printSctSection(1, hw_pins::kSct1Pin, sampleSctChannel(hw_pins::kSct1Pin));
                break;
            case '3':
                printSctSection(2, hw_pins::kSct2Pin, sampleSctChannel(hw_pins::kSct2Pin));
                break;
            case '4':
                readAndPrintPzem();
                break;
            case 'p':
            case 'P':
                pzem_burst_remaining = 10;
                pzem_burst_errors = 0;
                last_pzem_burst_ms = 0;
                Serial.println(F("[PZEM] Starting 10-reading non-blocking stability test..."));
                break;
            case '5':
                setRelay1(!relay1_on);
                Serial.printf("[CMD] Relay 1 (GPIO 18) -> Commanded %s\n", relay1_on ? "ON" : "OFF");
                break;
            case '6':
                setRelay2(!relay2_on);
                Serial.printf("[CMD] Relay 2 (GPIO 19) -> Commanded %s\n", relay2_on ? "ON" : "OFF");
                break;
            case '7': {
                const bool target = !(relay1_on && relay2_on);
                setRelay1(target);
                setRelay2(target);
                Serial.printf("[CMD] Both Relays -> Commanded %s\n", target ? "ON" : "OFF");
                break;
            }
            case '8':
                runCombinedTest();
                break;
            case 'b':
            case 'B':
                captureBaseline();
                break;
            case 'l':
            case 'L':
                captureLoadSnapshot();
                break;
            case '0':
                setRelay1(false);
                setRelay2(false);
                Serial.println(F("[CMD] All relays -> SAFE OFF"));
                break;
            case 'c':
            case 'C':
                streaming = !streaming;
                Serial.printf("[CMD] Continuous 2s streaming: %s\n", streaming ? "ON" : "OFF");
                break;
            case 'h':
            case 'H':
            default:
                printHelp();
                break;
        }
    }
}

}  // namespace

void setup() {
    initRelaysSafeOff();

    Serial.begin(hw_pins::kSerialBaud);
    delay(300);

    analogReadResolution(12);
    analogSetAttenuation(ADC_11db);

    Serial2.begin(hw_pins::kPzemBaud, SERIAL_8N1, hw_pins::kPzemRxPin, hw_pins::kPzemTxPin);

    Serial.println();
    Serial.println(F("================================================="));
    Serial.println(F("ESP32 Unified Hardware Commissioning (Phase 4.3)"));
    Serial.println(F("2x SCT-013-000 | 1x PZEM-004T V4.0 | 2 Relays"));
    Serial.println(F("================================================="));
    printEsp32Diagnostics();
    printRelayStatus();
    printHelp();
}

void loop() {
    handleSerialCommand();

    const uint32_t now = millis();
    if (pzem_burst_remaining > 0 &&
        (last_pzem_burst_ms == 0 || (now - last_pzem_burst_ms >= kPzemBurstIntervalMs))) {
        last_pzem_burst_ms = now;
        const uint8_t idx = static_cast<uint8_t>(11 - pzem_burst_remaining);
        Serial.printf("\n[PZEM STABILITY %u/10]\n", static_cast<unsigned>(idx));
        if (!readAndPrintPzem()) {
            ++pzem_burst_errors;
        }
        --pzem_burst_remaining;
        if (pzem_burst_remaining == 0) {
            Serial.printf("[PZEM STABILITY DONE] errors=%u/10\n",
                          static_cast<unsigned>(pzem_burst_errors));
        }
    }

    if (streaming && (now - last_stream_ms >= kStreamIntervalMs)) {
        last_stream_ms = now;
        runCombinedTest();
    }
}
