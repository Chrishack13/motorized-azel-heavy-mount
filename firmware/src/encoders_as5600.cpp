#include "encoders_as5600.h"
#include <cmath>

bool DualAS5600::begin(TwoWire& azBus, TwoWire& elBus) {
    _azBus = &azBus;
    _elBus = &elBus;

    // Load persisted zero offsets and slip threshold from NVS
    if (_prefs.begin(NVS_NS, true)) {
        _az.zeroOffset    = _prefs.getUShort(KEY_AZ_OFF, 0) & 0x0FFFu;
        _el.zeroOffset    = _prefs.getUShort(KEY_EL_OFF, 0) & 0x0FFFu;
        _slipThresholdDeg = _prefs.getFloat(KEY_SLIP, SLIP_THRESHOLD_DEG);
        _prefs.end();
    }
    if (_slipThresholdDeg < 0.05f || _slipThresholdDeg > 45.0f || !std::isfinite(_slipThresholdDeg)) {
        _slipThresholdDeg = SLIP_THRESHOLD_DEG;
    }

    _az.initialized = false;
    _el.initialized = false;

    // Perform an immediate initial read on both buses
    update(0.0f, 0.0f, true);
    return _az.present && _el.present;
}

void DualAS5600::update(float cmdAzDeg, float cmdElDeg, bool force) {
    const uint32_t nowMs = millis();
    if (!force && (nowMs - _lastPollMs) < ENCODER_POLL_MS) {
        return;
    }
    _lastPollMs = nowMs;

    if (_azBus != nullptr) {
        // Az wraps centered around 0 deg (-180..+180)
        pollSingle(*_azBus, _az, AZ_ENC_INVERT, AZ_ENC_GEAR_SCALE, 0.0f, cmdAzDeg, nowMs);
    }
    if (_elBus != nullptr) {
        // El wraps centered around +45 deg (-135..+225 covers -2..+92 comfortably)
        pollSingle(*_elBus, _el, EL_ENC_INVERT, EL_ENC_GEAR_SCALE, 45.0f, cmdElDeg, nowMs);
    }
}

bool DualAS5600::readRegisters(TwoWire& bus, uint8_t reg, uint8_t* buf, size_t len) {
    bus.beginTransmission(AS5600_I2C_ADDR);
    bus.write(reg);
    if (bus.endTransmission(false) != 0) {
        return false;
    }
    const size_t got = bus.requestFrom(AS5600_I2C_ADDR, len, true);
    if (got != len) {
        while (bus.available()) {
            (void)bus.read();
        }
        return false;
    }
    for (size_t i = 0; i < len; ++i) {
        buf[i] = static_cast<uint8_t>(bus.read());
    }
    return true;
}

float DualAS5600::countsToDeg(int32_t counts, bool invert, float gearScale) {
    const float signedCounts = invert ? static_cast<float>(-counts) : static_cast<float>(counts);
    return signedCounts * (360.0f / 4096.0f) * gearScale;
}

int32_t DualAS5600::degToCounts(float deg, bool invert, float gearScale) {
    if (fabsf(gearScale) < 1e-6f) {
        return 0;
    }
    const float raw = (deg / gearScale) * (4096.0f / 360.0f);
    return static_cast<int32_t>(lroundf(invert ? -raw : raw));
}

bool DualAS5600::pollSingle(TwoWire& bus,
                            EncoderState& st,
                            bool invert,
                            float gearScale,
                            float wrapCenterDeg,
                            float cmdDeg,
                            uint32_t nowMs) {
    st.commandedDeg = cmdDeg;

    // Read STATUS (0x0B) + RAW_ANGLE_H (0x0C) + RAW_ANGLE_L (0x0D) in one burst
    uint8_t statusAndAngle[3] = {0, 0, 0};
    if (!readRegisters(bus, REG_STATUS, statusAndAngle, 3)) {
        st.present         = false;
        st.magnetDetected  = false;
        st.magnetTooWeak   = false;
        st.magnetTooStrong = false;
        st.readErrors++;
        st.slipStartMs     = 0;
        st.slipAlarm       = false;
        return false;
    }

    st.present         = true;
    st.statusReg       = statusAndAngle[0];
    st.magnetDetected  = (st.statusReg & STATUS_MD) != 0;
    st.magnetTooWeak   = (st.statusReg & STATUS_ML) != 0;
    st.magnetTooStrong = (st.statusReg & STATUS_MH) != 0;

    const uint16_t raw = static_cast<uint16_t>(
        ((static_cast<uint16_t>(statusAndAngle[1] & 0x0F) << 8) | statusAndAngle[2]) & 0x0FFF
    );

    // Optional AGC diagnostic read (throttled every ~100 ms to cut I2C traffic)
    if ((nowMs - st.lastUpdateMs) >= 100 || !st.initialized) {
        uint8_t agcByte = 0;
        if (readRegisters(bus, REG_AGC, &agcByte, 1)) {
            st.agc = agcByte;
        }
        st.lastUpdateMs = nowMs;
    }

    if (!st.initialized) {
        st.rawAngle     = raw;
        st.prevRawAngle = raw;
        // Initialize multiTurn so initial reading lies closest to wrapCenterDeg
        const int32_t centerCounts = degToCounts(wrapCenterDeg, invert, gearScale);
        int32_t base = static_cast<int32_t>(raw) - static_cast<int32_t>(st.zeroOffset);
        st.multiTurn = 0;
        while ((base + st.multiTurn * 4096) - centerCounts > 2048) {
            st.multiTurn--;
        }
        while ((base + st.multiTurn * 4096) - centerCounts < -2048) {
            st.multiTurn++;
        }
        st.initialized = true;
    } else {
        // Continuous multi-turn unwrap across 0 <-> 4095 boundary
        const int32_t delta = static_cast<int32_t>(raw) - static_cast<int32_t>(st.prevRawAngle);
        if (delta > 2048) {
            st.multiTurn--;
        } else if (delta < -2048) {
            st.multiTurn++;
        }
        st.prevRawAngle = raw;
        st.rawAngle     = raw;
    }

    const int32_t totalCounts = st.multiTurn * 4096 + static_cast<int32_t>(st.rawAngle)
                                - static_cast<int32_t>(st.zeroOffset);
    st.angleDeg     = countsToDeg(totalCounts, invert, gearScale);
    st.slipErrorDeg = st.angleDeg - cmdDeg;

    // Closed-loop debounced slip check (only when magnet is valid)
    if (st.magnetDetected && fabsf(st.slipErrorDeg) > _slipThresholdDeg) {
        if (st.slipStartMs == 0) {
            st.slipStartMs = nowMs;
        } else if ((nowMs - st.slipStartMs) >= SLIP_DEBOUNCE_MS) {
            st.slipAlarm = true;
        }
    } else {
        st.slipStartMs = 0;
        st.slipAlarm   = false;
    }

    return true;
}

bool DualAS5600::calibrateSingle(TwoWire& bus,
                                 EncoderState& st,
                                 bool invert,
                                 float gearScale,
                                 float referenceDeg,
                                 const char* nvsKey) {
    uint8_t angleBuf[2] = {0, 0};
    if (!readRegisters(bus, REG_RAW_ANGLE_H, angleBuf, 2)) {
        return false;
    }
    const uint16_t raw = static_cast<uint16_t>(
        ((static_cast<uint16_t>(angleBuf[0] & 0x0F) << 8) | angleBuf[1]) & 0x0FFF
    );

    const int32_t refCounts = degToCounts(referenceDeg, invert, gearScale);
    const int32_t offsetRaw = ((static_cast<int32_t>(raw) - refCounts) % 4096 + 4096) % 4096;

    st.zeroOffset   = static_cast<uint16_t>(offsetRaw);
    st.rawAngle     = raw;
    st.prevRawAngle = raw;
    st.multiTurn    = (refCounts + static_cast<int32_t>(st.zeroOffset) - static_cast<int32_t>(raw)) / 4096;
    st.initialized  = true;
    st.angleDeg     = countsToDeg(
        st.multiTurn * 4096 + static_cast<int32_t>(st.rawAngle) - static_cast<int32_t>(st.zeroOffset),
        invert, gearScale
    );
    st.slipErrorDeg = 0.0f;
    st.slipStartMs  = 0;
    st.slipAlarm    = false;

    if (_prefs.begin(NVS_NS, false)) {
        _prefs.putUShort(nvsKey, st.zeroOffset);
        _prefs.end();
        return true;
    }
    return false;
}

bool DualAS5600::calibrateZeroAz(float referenceDeg) {
    if (_azBus == nullptr) return false;
    return calibrateSingle(*_azBus, _az, AZ_ENC_INVERT, AZ_ENC_GEAR_SCALE, referenceDeg, KEY_AZ_OFF);
}

bool DualAS5600::calibrateZeroEl(float referenceDeg) {
    if (_elBus == nullptr) return false;
    return calibrateSingle(*_elBus, _el, EL_ENC_INVERT, EL_ENC_GEAR_SCALE, referenceDeg, KEY_EL_OFF);
}

bool DualAS5600::calibrateZeroBoth(float azRef, float elRef) {
    const bool okAz = calibrateZeroAz(azRef);
    const bool okEl = calibrateZeroEl(elRef);
    return okAz && okEl;
}

void DualAS5600::alignSingle(EncoderState& st, bool invert, float gearScale, float currentDeg) {
    if (!st.initialized) return;
    const int32_t targetCounts = degToCounts(currentDeg, invert, gearScale);
    const int32_t base = static_cast<int32_t>(st.rawAngle) - static_cast<int32_t>(st.zeroOffset);
    st.multiTurn = 0;
    while ((base + st.multiTurn * 4096) - targetCounts > 2048) {
        st.multiTurn--;
    }
    while ((base + st.multiTurn * 4096) - targetCounts < -2048) {
        st.multiTurn++;
    }
    st.angleDeg     = countsToDeg(base + st.multiTurn * 4096, invert, gearScale);
    st.slipStartMs  = 0;
    st.slipAlarm    = false;
}

void DualAS5600::alignMultiTurnAz(float currentDeg) {
    alignSingle(_az, AZ_ENC_INVERT, AZ_ENC_GEAR_SCALE, currentDeg);
}

void DualAS5600::alignMultiTurnEl(float currentDeg) {
    alignSingle(_el, EL_ENC_INVERT, EL_ENC_GEAR_SCALE, currentDeg);
}

void DualAS5600::setSlipThreshold(float deg, bool persist) {
    if (deg < 0.05f) deg = 0.05f;
    if (deg > 45.0f) deg = 45.0f;
    _slipThresholdDeg = deg;
    if (persist && _prefs.begin(NVS_NS, false)) {
        _prefs.putFloat(KEY_SLIP, _slipThresholdDeg);
        _prefs.end();
    }
}

void DualAS5600::clearSlipAlarms() {
    _az.slipAlarm   = false;
    _az.slipStartMs = 0;
    _el.slipAlarm   = false;
    _el.slipStartMs = 0;
}

bool DualAS5600::isAzHealthy() const {
    return _az.present && _az.magnetDetected && !_az.magnetTooWeak && !_az.magnetTooStrong;
}

bool DualAS5600::isElHealthy() const {
    return _el.present && _el.magnetDetected && !_el.magnetTooWeak && !_el.magnetTooStrong;
}

const char* DualAS5600::statusText(const EncoderState& s) {
    if (!s.present)         return "NO_DEV";
    if (!s.magnetDetected)  return "NO_MAG";
    if (s.magnetTooWeak)    return "WEAK";
    if (s.magnetTooStrong)  return "STRONG";
    return "OK";
}
