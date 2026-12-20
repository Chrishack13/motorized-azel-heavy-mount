#include "motion_controller.h"
#include <cmath>

MotionController::MotionController(DualAS5600& encoders)
    : _encoders(encoders),
      _azStepper(AccelStepper::DRIVER, AZ_STEP_PIN, AZ_DIR_PIN),
      _elStepper(AccelStepper::DRIVER, EL_STEP_PIN, EL_DIR_PIN)
#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
    , _tmcSerial(Serial1),
      _azDriver(&_tmcSerial, TMC_R_SENSE, AZ_TMC_ADDR),
      _elDriver(&_tmcSerial, TMC_R_SENSE, EL_TMC_ADDR)
#endif
{
}

void MotionController::begin() {
    // Configure driver enable pins (keep disabled until initialized)
    pinMode(AZ_EN_PIN, OUTPUT);
    pinMode(EL_EN_PIN, OUTPUT);
    setDriversEnabled(false);

    // Configure fail-safe NC limit / home / E-stop inputs (active HIGH on open/break)
    pinMode(AZ_HOME_PIN, INPUT_PULLUP);
    pinMode(EL_MIN_PIN, INPUT_PULLUP);
    pinMode(EL_MAX_PIN, INPUT_PULLUP);
    pinMode(ESTOP_SENSE_PIN, INPUT_PULLUP);

    const uint32_t nowMs = millis();
    _swAzHome = { AZ_HOME_PIN,     digitalRead(AZ_HOME_PIN) == SWITCH_ACTIVE_STATE,     digitalRead(AZ_HOME_PIN) == SWITCH_ACTIVE_STATE,     nowMs };
    _swElMin  = { EL_MIN_PIN,      digitalRead(EL_MIN_PIN) == SWITCH_ACTIVE_STATE,      digitalRead(EL_MIN_PIN) == SWITCH_ACTIVE_STATE,      nowMs };
    _swElMax  = { EL_MAX_PIN,      digitalRead(EL_MAX_PIN) == SWITCH_ACTIVE_STATE,      digitalRead(EL_MAX_PIN) == SWITCH_ACTIVE_STATE,      nowMs };
    _swEstop  = { ESTOP_SENSE_PIN, digitalRead(ESTOP_SENSE_PIN) == SWITCH_ACTIVE_STATE, digitalRead(ESTOP_SENSE_PIN) == SWITCH_ACTIVE_STATE, nowMs };

    _switches.azHome = _swAzHome.stableState;
    _switches.elMin  = _swElMin.stableState;
    _switches.elMax  = _swElMax.stableState;
    _switches.estop  = _swEstop.stableState;

    // Configure AccelStepper polarity, pulse width & kinematics
    _azStepper.setMinPulseWidth(STEP_PULSE_US);
    _elStepper.setMinPulseWidth(STEP_PULSE_US);
    _azStepper.setPinsInverted(AZ_DIR_INVERT, false, false);
    _elStepper.setPinsInverted(EL_DIR_INVERT, false, false);
    setMaxSpeed(DEFAULT_MAX_SPEED_DEG_S);
    setAcceleration(DEFAULT_ACCEL_DEG_S2);

#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
    initTmcDrivers();
#else
    _tmcAzOk     = true;
    _tmcElOk     = true;
    _azCurrentMa = 0;   // Set externally via DM542T / TB6600 / CMMO-ST
    _elCurrentMa = 0;
#endif

    // Seed initial stepper positions from healthy AS5600 encoders on boot
    _encoders.update(0.0f, 0.0f, true);
    if (_encoders.isAzHealthy()) {
        const float azBoot = clampAz(_encoders.getAzDeg());
        _azStepper.setCurrentPosition(degToSteps(azBoot));
        _targetAzDeg = azBoot;
    } else {
        _azStepper.setCurrentPosition(0);
        _targetAzDeg = 0.0f;
    }
    if (_encoders.isElHealthy()) {
        const float elBoot = clampEl(_encoders.getElDeg());
        _elStepper.setCurrentPosition(degToSteps(elBoot));
        _targetElDeg = elBoot;
    } else {
        _elStepper.setCurrentPosition(0);
        _targetElDeg = 0.0f;
    }

    _azIdleSinceMs = nowMs;
    _elIdleSinceMs = nowMs;

    // Check E-Stop at power-up before enabling motor drivers
    if (_switches.estop) {
        _estopLatched = true;
        _state        = MotionState::ESTOP;
        setDriversEnabled(false);
    } else {
        _estopLatched = false;
        _state        = MotionState::IDLE;
        setDriversEnabled(true);
    }
}

void MotionController::initTmcDrivers() {
#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
    _tmcSerial.begin(TMC_UART_BAUD, SERIAL_8N1, TMC_UART_RX_PIN, TMC_UART_TX_PIN);
    delay(20);

    auto configureOne = [](TMC2209Stepper& drv) -> bool {
        drv.begin();
        drv.pdn_disable(true);        // Enable UART control over PDN_UART pin
        drv.I_scale_analog(false);    // Use internal current reference (ignore Vref pot)
        drv.mstep_reg_select(true);   // Microstepping from MRES register
        drv.microsteps(MICROSTEPS);   // 1/16 microstepping
        drv.toff(4);                  // Enable driver chopper
        drv.blank_time(24);
        drv.en_spreadCycle(false);    // StealthChop quiet tracking
        drv.pwm_autoscale(true);
        drv.pwm_autograd(true);
        drv.iholddelay(TMC_IHOLD_DELAY);
        // Start safely in PETG hold current (0.55 A RMS)
        drv.rms_current(HOLD_CURRENT_MA, 1.0f);
        return (drv.test_connection() == 0);
    };

    _tmcAzOk     = configureOne(_azDriver);
    _tmcElOk     = configureOne(_elDriver);
    _azCurrentMa = HOLD_CURRENT_MA;
    _elCurrentMa = HOLD_CURRENT_MA;
    _azInRunMode = false;
    _elInRunMode = false;
#endif
}

void MotionController::setDriversEnabled(bool enable) {
    _driversEnabled = enable;
    const uint8_t level = STEP_EN_ACTIVE_LOW ? (enable ? LOW : HIGH) : (enable ? HIGH : LOW);
    digitalWrite(AZ_EN_PIN, level);
    digitalWrite(EL_EN_PIN, level);
}

void MotionController::update() {
    const uint32_t nowMs = millis();

    // 1. Poll fail-safe NC switches & E-Stop interlock
    updateSwitches(nowMs);

    // 2. If E-Stop latched, guarantee outputs stay disabled and skip stepping
    if (_estopLatched) {
        _encoders.update(getCmdAzDeg(), getCmdElDeg());
        return;
    }

    // 3. Run homing state machine if active
    if (_state == MotionState::HOMING) {
        updateHoming(nowMs);
    } else {
        enforceLimitInterlocks();
    }

    // 4. Switch TMC2209 current dynamically between 1.2 A run & 0.55 A idle hold
    updateCurrentScaling(nowMs);

    // 5. Generate non-blocking STEP/DIR pulses
    _azStepper.run();
    _elStepper.run();

    // 6. Poll AS5600 encoders (100 Hz) & run optional idle auto-sync
    _encoders.update(getCmdAzDeg(), getCmdElDeg());
    updateAutoSync(nowMs);

    // 7. Update high-level motion state
    updateState(nowMs);
}

void MotionController::updateDebounce(DebouncedInput& d, uint32_t nowMs) {
    const bool raw = (digitalRead(d.pin) == SWITCH_ACTIVE_STATE);
    if (raw != d.lastRaw) {
        d.lastRaw    = raw;
        d.lastEdgeMs = nowMs;
    }
    if ((nowMs - d.lastEdgeMs) >= SWITCH_DEBOUNCE_MS) {
        d.stableState = d.lastRaw;
    }
}

void MotionController::updateSwitches(uint32_t nowMs) {
    updateDebounce(_swAzHome, nowMs);
    updateDebounce(_swElMin,  nowMs);
    updateDebounce(_swElMax,  nowMs);
    updateDebounce(_swEstop,  nowMs);

    _switches.azHome = _swAzHome.stableState;
    _switches.elMin  = _swElMin.stableState;
    _switches.elMax  = _swElMax.stableState;
    _switches.estop  = _swEstop.stableState;

    // Immediate E-Stop safety trip (latching until cleared)
    if (_switches.estop && !_estopLatched) {
        _estopLatched = true;
        _homingState  = HomingState::IDLE;
        _joggingAz    = false;
        _joggingEl    = false;
        stopAll(true);
        setDriversEnabled(false);
        _state = MotionState::ESTOP;
    }
}

void MotionController::enforceLimitInterlocks() {
#if ENABLE_LIMIT_SWITCHES
    // Block negative elevation motion if EL_MIN is active (allow positive escape)
    if (_switches.elMin && _elStepper.distanceToGo() < 0) {
        stopEl(true);
    }
    // Block positive elevation motion if EL_MAX is active (allow negative escape)
    if (_switches.elMax && _elStepper.distanceToGo() > 0) {
        stopEl(true);
    }
#endif
}

void MotionController::updateCurrentScaling(uint32_t nowMs) {
#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
    const bool azBusy = (_azStepper.distanceToGo() != 0);
    const bool elBusy = (_elStepper.distanceToGo() != 0);

    // Azimuth axis current transition
    if (azBusy) {
        _azIdleSinceMs = nowMs;
        if (!_azInRunMode && _driversEnabled) {
            _azDriver.rms_current(RUN_CURRENT_MA,
                                  static_cast<float>(HOLD_CURRENT_MA) / static_cast<float>(RUN_CURRENT_MA));
            _azCurrentMa = RUN_CURRENT_MA;
            _azInRunMode = true;
        }
    } else if (_azInRunMode && (nowMs - _azIdleSinceMs) >= HOLD_DELAY_MS) {
        _azDriver.rms_current(HOLD_CURRENT_MA, 1.0f);
        _azCurrentMa = HOLD_CURRENT_MA;
        _azInRunMode = false;
    }

    // Elevation axis current transition
    if (elBusy) {
        _elIdleSinceMs = nowMs;
        if (!_elInRunMode && _driversEnabled) {
            _elDriver.rms_current(RUN_CURRENT_MA,
                                  static_cast<float>(HOLD_CURRENT_MA) / static_cast<float>(RUN_CURRENT_MA));
            _elCurrentMa = RUN_CURRENT_MA;
            _elInRunMode = true;
        }
    } else if (_elInRunMode && (nowMs - _elIdleSinceMs) >= HOLD_DELAY_MS) {
        _elDriver.rms_current(HOLD_CURRENT_MA, 1.0f);
        _elCurrentMa = HOLD_CURRENT_MA;
        _elInRunMode = false;
    }
#else
    (void)nowMs;
#endif
}

void MotionController::commandAxisTarget(AccelStepper& st,
                                         long targetLogicalSteps,
                                         bool isAz,
                                         float speedDegS) {
    const float useSpeed = (speedDegS > 0.0f) ? clampSpeed(speedDegS) : _maxSpeedDegS;
    st.setMaxSpeed(useSpeed * static_cast<float>(STEPS_PER_DEG));

    long&   compSteps = isAz ? _azBacklashCompSteps : _elBacklashCompSteps;
    int8_t& lastDir   = isAz ? _azBacklashDir       : _elBacklashDir;
    const long currLogical = st.currentPosition() - compSteps;

    if (_backlashEnabled && targetLogicalSteps != currLogical) {
        const int8_t dir = (targetLogicalSteps > currLogical) ? 1 : -1;
        const long backlashSteps = degToSteps(isAz ? AZ_BACKLASH_DEG : EL_BACKLASH_DEG);
        if (dir != lastDir) {
            lastDir   = dir;
            compSteps = (dir > 0) ? 0 : -backlashSteps;
        }
    }

    st.moveTo(targetLogicalSteps + compSteps);
}

bool MotionController::gotoAngles(float azDeg, float elDeg, float speedDegS) {
    if (_estopLatched) return false;
    if (_state == MotionState::HOMING) abortHoming();

    const float cAz = clampAz(azDeg);
    const float cEl = clampEl(elDeg);

    // Respect NC limit switches when requesting new moves
#if ENABLE_LIMIT_SWITCHES
    if (_switches.elMin && cEl < getCmdElDeg()) return false;
    if (_switches.elMax && cEl > getCmdElDeg()) return false;
#endif

    _joggingAz   = false;
    _joggingEl   = false;
    _targetAzDeg = cAz;
    _targetElDeg = cEl;

    if (!_driversEnabled) setDriversEnabled(true);

    commandAxisTarget(_azStepper, degToSteps(cAz), true,  speedDegS);
    commandAxisTarget(_elStepper, degToSteps(cEl), false, speedDegS);

    _state = MotionState::MOVING;
    return true;
}

bool MotionController::gotoAz(float azDeg, float speedDegS) {
    return gotoAngles(azDeg, _targetElDeg, speedDegS);
}

bool MotionController::gotoEl(float elDeg, float speedDegS) {
    return gotoAngles(_targetAzDeg, elDeg, speedDegS);
}

bool MotionController::parkZenith() {
    if (!gotoAngles(PARK_AZ_DEG, PARK_EL_DEG, _maxSpeedDegS)) {
        return false;
    }
    _state = MotionState::PARKING;
    return true;
}

void MotionController::stopAz(bool hard) {
    _joggingAz = false;
    if (hard) {
        _azStepper.setCurrentPosition(_azStepper.currentPosition());
        _targetAzDeg = getCmdAzDeg();
    } else {
        _azStepper.stop();
        _targetAzDeg = stepsToDeg(_azStepper.targetPosition() - _azBacklashCompSteps);
    }
}

void MotionController::stopEl(bool hard) {
    _joggingEl = false;
    if (hard) {
        _elStepper.setCurrentPosition(_elStepper.currentPosition());
        _targetElDeg = getCmdElDeg();
    } else {
        _elStepper.stop();
        _targetElDeg = stepsToDeg(_elStepper.targetPosition() - _elBacklashCompSteps);
    }
}

void MotionController::stopAll(bool hard) {
    if (_state == MotionState::HOMING) {
        _homingState = HomingState::IDLE;
    }
    stopAz(hard);
    stopEl(hard);
    if (!_estopLatched) {
        _state = MotionState::IDLE;
    }
}

bool MotionController::jogAz(int8_t dir, float speedDegS) {
    if (_estopLatched) return false;
    if (_state == MotionState::HOMING) abortHoming();

    if (dir == 0) {
        stopAz(false);
        return true;
    }
    if (!_driversEnabled) setDriversEnabled(true);

    const float tgt = (dir > 0) ? AZ_MAX_DEG : AZ_MIN_DEG;
    _joggingAz   = true;
    _targetAzDeg = tgt;
    commandAxisTarget(_azStepper, degToSteps(tgt), true, speedDegS);
    _state = MotionState::JOGGING;
    return true;
}

bool MotionController::jogEl(int8_t dir, float speedDegS) {
    if (_estopLatched) return false;
    if (_state == MotionState::HOMING) abortHoming();

    if (dir == 0) {
        stopEl(false);
        return true;
    }
#if ENABLE_LIMIT_SWITCHES
    if (dir < 0 && _switches.elMin) return false;
    if (dir > 0 && _switches.elMax) return false;
#endif
    if (!_driversEnabled) setDriversEnabled(true);

    const float tgt = (dir > 0) ? EL_MAX_DEG : EL_MIN_DEG;
    _joggingEl   = true;
    _targetElDeg = tgt;
    commandAxisTarget(_elStepper, degToSteps(tgt), false, speedDegS);
    _state = MotionState::JOGGING;
    return true;
}

bool MotionController::startHoming(bool homeAz, bool homeEl) {
    if (_estopLatched) return false;
    if (!homeAz && !homeEl) return false;

    stopAll(true);
    if (!_driversEnabled) setDriversEnabled(true);

    _homeDoAz    = homeAz;
    _homeDoEl    = homeEl;
    _state       = MotionState::HOMING;
    _homeStartMs = millis();

    const float homeSpeedSteps = HOMING_SPEED_DEG_S * static_cast<float>(STEPS_PER_DEG);
    _azStepper.setMaxSpeed(homeSpeedSteps);
    _elStepper.setMaxSpeed(homeSpeedSteps);

    if (_homeDoEl) {
        _homingState = HomingState::EL_SEEK_MIN;
        if (_switches.elMin) {
            // Already resting on EL_MIN: back off first
            _homingState = HomingState::EL_BACKOFF;
            _elStepper.moveTo(_elStepper.currentPosition() + degToSteps(HOMING_BACKOFF_DEG));
        } else {
            _elStepper.moveTo(_elStepper.currentPosition() - degToSteps(110.0f));
        }
    } else {
        _homingState = HomingState::AZ_SEEK_HOME;
        if (_switches.azHome) {
            _homingState = HomingState::AZ_BACKOFF;
            _azStepper.moveTo(_azStepper.currentPosition() + degToSteps(HOMING_BACKOFF_DEG));
        } else {
            _azStepper.moveTo(_azStepper.currentPosition() - degToSteps(380.0f));
        }
    }
    return true;
}

void MotionController::abortHoming() {
    if (_state == MotionState::HOMING) {
        _homingState = HomingState::IDLE;
        stopAll(true);
    }
}

void MotionController::updateHoming(uint32_t nowMs) {
    switch (_homingState) {
        case HomingState::EL_SEEK_MIN:
            if (_switches.elMin) {
                stopEl(true);
                _elStepper.setMaxSpeed(HOMING_SPEED_DEG_S * static_cast<float>(STEPS_PER_DEG));
                _elStepper.moveTo(_elStepper.currentPosition() + degToSteps(HOMING_BACKOFF_DEG));
                _homingState = HomingState::EL_BACKOFF;
                _homeStartMs = nowMs;
            } else if ((nowMs - _homeStartMs) > EL_HOME_TIMEOUT_MS || _elStepper.distanceToGo() == 0) {
                stopAll(true);
                _homingState = HomingState::FAILED;
                _state       = MotionState::FAULT;
            }
            break;

        case HomingState::EL_BACKOFF:
            if (_elStepper.distanceToGo() == 0) {
                _homingState = HomingState::EL_FINISH;
            } else if ((nowMs - _homeStartMs) > EL_HOME_TIMEOUT_MS) {
                stopAll(true);
                _homingState = HomingState::FAILED;
                _state       = MotionState::FAULT;
            }
            break;

        case HomingState::EL_FINISH:
            _elBacklashCompSteps = 0;
            _elBacklashDir       = 0;
            _elStepper.setCurrentPosition(0);
            _targetElDeg = 0.0f;
            if (_encoders.el().present) {
                _encoders.calibrateZeroEl(0.0f);
            }
            if (_homeDoAz) {
                _homingState = HomingState::AZ_SEEK_HOME;
                _homeStartMs = nowMs;
                _azStepper.setMaxSpeed(HOMING_SPEED_DEG_S * static_cast<float>(STEPS_PER_DEG));
                if (_switches.azHome) {
                    _azStepper.moveTo(_azStepper.currentPosition() + degToSteps(HOMING_BACKOFF_DEG));
                    _homingState = HomingState::AZ_BACKOFF;
                } else {
                    _azStepper.moveTo(_azStepper.currentPosition() - degToSteps(380.0f));
                }
            } else {
                _homingState = HomingState::DONE;
                _state       = MotionState::IDLE;
                _azStepper.setMaxSpeed(_maxSpeedDegS * static_cast<float>(STEPS_PER_DEG));
                _elStepper.setMaxSpeed(_maxSpeedDegS * static_cast<float>(STEPS_PER_DEG));
            }
            break;

        case HomingState::AZ_SEEK_HOME:
            if (_switches.azHome) {
                stopAz(true);
                _azStepper.setMaxSpeed(HOMING_SPEED_DEG_S * static_cast<float>(STEPS_PER_DEG));
                _azStepper.moveTo(_azStepper.currentPosition() + degToSteps(HOMING_BACKOFF_DEG));
                _homingState = HomingState::AZ_BACKOFF;
                _homeStartMs = nowMs;
            } else if ((nowMs - _homeStartMs) > AZ_HOME_TIMEOUT_MS || _azStepper.distanceToGo() == 0) {
                stopAll(true);
                _homingState = HomingState::FAILED;
                _state       = MotionState::FAULT;
            }
            break;

        case HomingState::AZ_BACKOFF:
            if (_azStepper.distanceToGo() == 0) {
                _homingState = HomingState::AZ_FINISH;
            } else if ((nowMs - _homeStartMs) > AZ_HOME_TIMEOUT_MS) {
                stopAll(true);
                _homingState = HomingState::FAILED;
                _state       = MotionState::FAULT;
            }
            break;

        case HomingState::AZ_FINISH:
            _azBacklashCompSteps = 0;
            _azBacklashDir       = 0;
            _azStepper.setCurrentPosition(0);
            _targetAzDeg = 0.0f;
            if (_encoders.az().present) {
                _encoders.calibrateZeroAz(0.0f);
            }
            _homingState = HomingState::DONE;
            _state       = MotionState::IDLE;
            _azStepper.setMaxSpeed(_maxSpeedDegS * static_cast<float>(STEPS_PER_DEG));
            _elStepper.setMaxSpeed(_maxSpeedDegS * static_cast<float>(STEPS_PER_DEG));
            break;

        default:
            _state = MotionState::IDLE;
            break;
    }
}

void MotionController::updateAutoSync(uint32_t nowMs) {
    if (!_autoSyncEnabled || _estopLatched || isMoving() || _state == MotionState::HOMING) {
        return;
    }
    // Wait at least 500 ms after last move and throttle sync attempts
    if ((nowMs - _lastAutoSyncMs) < 1000) return;
    if ((nowMs - _azIdleSinceMs) < 500 || (nowMs - _elIdleSinceMs) < 500) return;

    bool synced = false;
    if (_encoders.isAzHealthy() && fabsf(_encoders.az().slipErrorDeg) > _encoders.getSlipThreshold()) {
        const float azClamped = clampAz(_encoders.getAzDeg());
        _azBacklashCompSteps = 0;
        _azBacklashDir       = 0;
        _azStepper.setCurrentPosition(degToSteps(azClamped));
        _targetAzDeg = azClamped;
        synced = true;
    }
    if (_encoders.isElHealthy() && fabsf(_encoders.el().slipErrorDeg) > _encoders.getSlipThreshold()) {
        const float elClamped = clampEl(_encoders.getElDeg());
        _elBacklashCompSteps = 0;
        _elBacklashDir       = 0;
        _elStepper.setCurrentPosition(degToSteps(elClamped));
        _targetElDeg = elClamped;
        synced = true;
    }
    if (synced) {
        _encoders.clearSlipAlarms();
        _lastAutoSyncMs = nowMs;
    }
}

void MotionController::updateState(uint32_t nowMs) {
    (void)nowMs;
    if (_estopLatched) {
        _state = MotionState::ESTOP;
        return;
    }
    if (_state == MotionState::HOMING || _state == MotionState::FAULT) {
        return;
    }

    const bool moving = isMoving();
    if (_state == MotionState::PARKING) {
        if (!moving) {
            _state = MotionState::PARKED;
        }
        return;
    }
    if (!moving) {
        _joggingAz = false;
        _joggingEl = false;
        if (_state != MotionState::PARKED) {
            _state = MotionState::IDLE;
        }
    } else if (_joggingAz || _joggingEl) {
        _state = MotionState::JOGGING;
    } else {
        _state = MotionState::MOVING;
    }
}

bool MotionController::zeroEncoders(bool zeroAz, bool zeroEl, float azRefDeg, float elRefDeg) {
    bool ok = true;
    if (zeroAz) {
        const bool encOk = _encoders.calibrateZeroAz(azRefDeg);
        _azBacklashCompSteps = 0;
        _azBacklashDir       = 0;
        _azStepper.setCurrentPosition(degToSteps(azRefDeg));
        _targetAzDeg = azRefDeg;
        ok = ok && encOk;
    }
    if (zeroEl) {
        const bool encOk = _encoders.calibrateZeroEl(elRefDeg);
        _elBacklashCompSteps = 0;
        _elBacklashDir       = 0;
        _elStepper.setCurrentPosition(degToSteps(elRefDeg));
        _targetElDeg = elRefDeg;
        ok = ok && encOk;
    }
    return ok;
}

void MotionController::syncSteppersToEncoders() {
    if (_encoders.isAzHealthy()) {
        const float az = clampAz(_encoders.getAzDeg());
        _azBacklashCompSteps = 0;
        _azBacklashDir       = 0;
        _azStepper.setCurrentPosition(degToSteps(az));
        _targetAzDeg = az;
    }
    if (_encoders.isElHealthy()) {
        const float el = clampEl(_encoders.getElDeg());
        _elBacklashCompSteps = 0;
        _elBacklashDir       = 0;
        _elStepper.setCurrentPosition(degToSteps(el));
        _targetElDeg = el;
    }
    _encoders.clearSlipAlarms();
}

bool MotionController::resetFaults() {
    _encoders.clearSlipAlarms();
    if (_switches.estop) {
        // Cannot clear latched E-Stop while physical switch is still open/pressed
        return false;
    }
    _estopLatched = false;
    _homingState  = HomingState::IDLE;
    _state        = MotionState::IDLE;
    setDriversEnabled(true);
    return true;
}

void MotionController::setMaxSpeed(float degPerSec) {
    _maxSpeedDegS = clampSpeed(degPerSec);
    const float stepsPerSec = _maxSpeedDegS * static_cast<float>(STEPS_PER_DEG);
    _azStepper.setMaxSpeed(stepsPerSec);
    _elStepper.setMaxSpeed(stepsPerSec);
}

void MotionController::setAcceleration(float degPerSec2) {
    if (degPerSec2 < 0.5f)  degPerSec2 = 0.5f;
    if (degPerSec2 > 60.0f) degPerSec2 = 60.0f;
    _accelDegS2 = degPerSec2;
    const float stepsPerSec2 = _accelDegS2 * static_cast<float>(STEPS_PER_DEG);
    _azStepper.setAcceleration(stepsPerSec2);
    _elStepper.setAcceleration(stepsPerSec2);
}

void MotionController::setBacklashEnabled(bool enable) {
    if (_backlashEnabled == enable) return;
    _backlashEnabled = enable;
    if (!enable) {
        // Preserve logical position without jump when disabling compensation
        const long azLogical = _azStepper.currentPosition() - _azBacklashCompSteps;
        const long elLogical = _elStepper.currentPosition() - _elBacklashCompSteps;
        _azBacklashCompSteps = 0;
        _elBacklashCompSteps = 0;
        _azBacklashDir       = 0;
        _elBacklashDir       = 0;
        _azStepper.setCurrentPosition(azLogical);
        _elStepper.setCurrentPosition(elLogical);
    }
}

void MotionController::setAutoSyncEnabled(bool enable) {
    _autoSyncEnabled = enable;
}

float MotionController::getCmdAzDeg() const {
    return stepsToDeg(_azStepper.currentPosition() - _azBacklashCompSteps);
}

float MotionController::getCmdElDeg() const {
    return stepsToDeg(_elStepper.currentPosition() - _elBacklashCompSteps);
}

float MotionController::getActualAzDeg() const {
    return _encoders.isAzHealthy() ? _encoders.getAzDeg() : getCmdAzDeg();
}

float MotionController::getActualElDeg() const {
    return _encoders.isElHealthy() ? _encoders.getElDeg() : getCmdElDeg();
}

bool MotionController::isMoving() const {
    return (_azStepper.distanceToGo() != 0) || (_elStepper.distanceToGo() != 0);
}

const char* MotionController::getStateText() const {
    switch (_state) {
        case MotionState::IDLE:    return "IDLE";
        case MotionState::MOVING:  return "MOVING";
        case MotionState::JOGGING: return "JOGGING";
        case MotionState::HOMING:  return "HOMING";
        case MotionState::PARKING: return "PARKING";
        case MotionState::PARKED:  return "PARKED";
        case MotionState::ESTOP:   return "E-STOP";
        case MotionState::FAULT:   return "FAULT";
        default:                   return "UNKNOWN";
    }
}

const char* MotionController::getHomingStateText() const {
    switch (_homingState) {
        case HomingState::IDLE:         return "IDLE";
        case HomingState::EL_SEEK_MIN:  return "EL_SEEK_MIN";
        case HomingState::EL_BACKOFF:   return "EL_BACKOFF";
        case HomingState::EL_FINISH:    return "EL_FINISH";
        case HomingState::AZ_SEEK_HOME: return "AZ_SEEK_HOME";
        case HomingState::AZ_BACKOFF:   return "AZ_BACKOFF";
        case HomingState::AZ_FINISH:    return "AZ_FINISH";
        case HomingState::DONE:         return "DONE";
        case HomingState::FAILED:       return "FAILED";
        default:                        return "UNKNOWN";
    }
}

float MotionController::normalizeAzInput(float azDeg) {
    while (azDeg > AZ_MAX_DEG && (azDeg - 360.0f) >= AZ_MIN_DEG) {
        azDeg -= 360.0f;
    }
    while (azDeg < AZ_MIN_DEG && (azDeg + 360.0f) <= AZ_MAX_DEG) {
        azDeg += 360.0f;
    }
    return clampAz(azDeg);
}

float MotionController::clampAz(float azDeg) {
    if (azDeg < AZ_MIN_DEG) return AZ_MIN_DEG;
    if (azDeg > AZ_MAX_DEG) return AZ_MAX_DEG;
    return azDeg;
}

float MotionController::clampEl(float elDeg) {
    if (elDeg < EL_MIN_DEG) return EL_MIN_DEG;
    if (elDeg > EL_MAX_DEG) return EL_MAX_DEG;
    return elDeg;
}

long MotionController::degToSteps(float deg) {
    return lround(static_cast<double>(deg) * STEPS_PER_DEG);
}

float MotionController::stepsToDeg(long steps) {
    return static_cast<float>(static_cast<double>(steps) / STEPS_PER_DEG);
}

float MotionController::clampSpeed(float speedDegS) {
    if (speedDegS < 0.1f) return 0.1f;
    if (speedDegS > MAX_THEORETICAL_DEG_S) return MAX_THEORETICAL_DEG_S;
    return speedDegS;
}
