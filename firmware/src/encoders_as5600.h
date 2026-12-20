#pragma once

#include <Arduino.h>
#include <Wire.h>
#include <Preferences.h>
#include "config.h"

// ============================================================================
// Dual AS5600 12-bit Magnetic Encoder Driver (Zero-Mux Dual Hardware I2C)
//   Wire  (I2C0): Azimuth AS5600 @ 0x36 (shared with SSD1306 OLED @ 0x3C)
//   Wire1 (I2C1): Elevation AS5600 @ 0x36
//
// Features:
//   - Raw 12-bit angle read (0x0C / 0x0D)
//   - Magnet diagnostics from STATUS register (0x0B: MD, ML, MH) + AGC (0x1A)
//   - NVS Preferences persistence for zero offsets and slip threshold
//   - Continuous multi-turn unwrap across 0 <-> 4095 transitions
//   - Debounced closed-loop slip check vs commanded stepper angle
// ============================================================================

struct EncoderState {
    bool     present          = false;  // I2C device responded
    bool     magnetDetected   = false;  // STATUS bit 5 (MD)
    bool     magnetTooWeak    = false;  // STATUS bit 4 (ML)
    bool     magnetTooStrong  = false;  // STATUS bit 3 (MH)
    uint8_t  statusReg        = 0;
    uint8_t  agc              = 0;
    uint16_t rawAngle         = 0;      // 0..4095
    uint16_t prevRawAngle     = 0;      // Used for multi-turn unwrap
    uint16_t zeroOffset       = 0;      // 0..4095 stored in NVS
    int32_t  multiTurn        = 0;      // Full turn wrap counter
    bool     initialized      = false;  // First valid read completed
    float    angleDeg         = 0.0f;   // Unwrapped calibrated angle (deg)
    float    commandedDeg     = 0.0f;   // Last commanded angle from controller
    float    slipErrorDeg     = 0.0f;   // angleDeg - commandedDeg
    bool     slipAlarm        = false;  // True if error > threshold for debounce
    uint32_t slipStartMs      = 0;
    uint32_t readErrors       = 0;
    uint32_t lastUpdateMs     = 0;
};

class DualAS5600 {
public:
    DualAS5600() = default;

    // Bind already-initialized Wire and Wire1 buses and load NVS offsets
    bool begin(TwoWire& azBus, TwoWire& elBus);

    // Poll both sensors (throttled internally to ENCODER_POLL_MS unless force=true)
    void update(float cmdAzDeg, float cmdElDeg, bool force = false);

    // Calibrate current physical position to referenceDeg and save to NVS
    bool calibrateZeroAz(float referenceDeg = 0.0f);
    bool calibrateZeroEl(float referenceDeg = 0.0f);
    bool calibrateZeroBoth(float azRef = 0.0f, float elRef = 0.0f);

    // Align multi-turn wrap counter so reading matches currentDeg without changing NVS zero
    void alignMultiTurnAz(float currentDeg);
    void alignMultiTurnEl(float currentDeg);

    // Slip configuration & alarm management
    void  setSlipThreshold(float deg, bool persist = true);
    float getSlipThreshold() const { return _slipThresholdDeg; }
    void  clearSlipAlarms();

    // Accessors
    const EncoderState& az() const { return _az; }
    const EncoderState& el() const { return _el; }
    float getAzDeg() const { return _az.angleDeg; }
    float getElDeg() const { return _el.angleDeg; }

    bool isAzHealthy() const;
    bool isElHealthy() const;
    bool hasAnySlip()  const { return _az.slipAlarm || _el.slipAlarm; }
    bool hasAnyFault() const { return !isAzHealthy() || !isElHealthy(); }

    // Human-readable diagnostic tag ("OK", "NO_DEV", "NO_MAG", "WEAK", "STRONG")
    static const char* statusText(const EncoderState& s);

private:
    static constexpr uint8_t REG_STATUS      = 0x0B;
    static constexpr uint8_t REG_RAW_ANGLE_H = 0x0C;
    static constexpr uint8_t REG_AGC         = 0x1A;

    static constexpr uint8_t STATUS_MH = (1u << 3);  // Magnet too strong
    static constexpr uint8_t STATUS_ML = (1u << 4);  // Magnet too weak
    static constexpr uint8_t STATUS_MD = (1u << 5);  // Magnet detected

    static constexpr const char* NVS_NS     = "azel_enc";
    static constexpr const char* KEY_AZ_OFF = "az_off";
    static constexpr const char* KEY_EL_OFF = "el_off";
    static constexpr const char* KEY_SLIP   = "slip_th";

    TwoWire*     _azBus = nullptr;
    TwoWire*     _elBus = nullptr;
    Preferences  _prefs;
    EncoderState _az;
    EncoderState _el;
    float        _slipThresholdDeg = SLIP_THRESHOLD_DEG;
    uint32_t     _lastPollMs       = 0;

    bool readRegisters(TwoWire& bus, uint8_t reg, uint8_t* buf, size_t len);
    bool pollSingle(TwoWire& bus,
                    EncoderState& st,
                    bool invert,
                    float gearScale,
                    float wrapCenterDeg,
                    float cmdDeg,
                    uint32_t nowMs);
    bool calibrateSingle(TwoWire& bus,
                         EncoderState& st,
                         bool invert,
                         float gearScale,
                         float referenceDeg,
                         const char* nvsKey);
    void alignSingle(EncoderState& st,
                     bool invert,
                     float gearScale,
                     float currentDeg);
    static float countsToDeg(int32_t counts, bool invert, float gearScale);
    static int32_t degToCounts(float deg, bool invert, float gearScale);
};
