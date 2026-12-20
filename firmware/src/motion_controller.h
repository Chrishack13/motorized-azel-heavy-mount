#pragma once

#include <Arduino.h>
#include <AccelStepper.h>
#include "config.h"
#include "encoders_as5600.h"

#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
#include <TMCStepper.h>
#endif

// ============================================================================
// Dual-Axis Closed-Loop Motion Controller
//   - AccelStepper non-blocking STEP/DIR generation on both axes
//   - Dual Driver Architecture:
//       * TMC2209 UART (1.2 A run / 0.55 A idle hold for PETG thermal safety)
//       * External Industrial STEP/DIR (DM542T / TB6600 / Festo CMMO-ST)
//   - Backlash compensation toggle (zero-drift directional offset)
//   - Fail-safe NC limit / home / E-stop interlocks with debounce
//   - Non-blocking homing state machine & Zenith Wind-Stow Park (Az=0, El=90)
//   - AS5600 slip monitoring & optional idle auto-sync
// ============================================================================

enum class MotionState : uint8_t {
    IDLE = 0,
    MOVING,
    JOGGING,
    HOMING,
    PARKING,
    PARKED,
    ESTOP,
    FAULT
};

enum class HomingState : uint8_t {
    IDLE = 0,
    EL_SEEK_MIN,
    EL_BACKOFF,
    EL_FINISH,
    AZ_SEEK_HOME,
    AZ_BACKOFF,
    AZ_FINISH,
    DONE,
    FAILED
};

struct SwitchStates {
    bool azHome = false;   // Active HIGH (NC broken or triggered)
    bool elMin  = false;
    bool elMax  = false;
    bool estop  = false;
};

class MotionController {
public:
    explicit MotionController(DualAS5600& encoders);

    // Configure GPIOs, steppers, TMC2209 UART (if enabled), and initial encoder poll
    void begin();

    // Must be called every loop() iteration for smooth non-blocking stepping
    void update();

    // Motion commands
    bool gotoAngles(float azDeg, float elDeg, float speedDegS = -1.0f);
    bool gotoAz(float azDeg, float speedDegS = -1.0f);
    bool gotoEl(float elDeg, float speedDegS = -1.0f);
    bool parkZenith();
    void stopAll(bool hard = false);
    void stopAz(bool hard = false);
    void stopEl(bool hard = false);

    // Continuous manual jog (dir: -1 = negative, 0 = stop, +1 = positive)
    bool jogAz(int8_t dir, float speedDegS = -1.0f);
    bool jogEl(int8_t dir, float speedDegS = -1.0f);

    // Homing routine (non-blocking)
    bool startHoming(bool homeAz = true, bool homeEl = true);
    void abortHoming();

    // Calibration & Fault management
    bool zeroEncoders(bool zeroAz = true, bool zeroEl = true,
                      float azRefDeg = 0.0f, float elRefDeg = 0.0f);
    void syncSteppersToEncoders();
    bool resetFaults();  // Clears latched E-Stop (if physical switch released) + slip alarms

    // Runtime configuration
    void  setMaxSpeed(float degPerSec);
    float getMaxSpeed() const { return _maxSpeedDegS; }
    void  setAcceleration(float degPerSec2);
    float getAcceleration() const { return _accelDegS2; }
    void  setBacklashEnabled(bool enable);
    bool  isBacklashEnabled() const { return _backlashEnabled; }
    void  setAutoSyncEnabled(bool enable);
    bool  isAutoSyncEnabled() const { return _autoSyncEnabled; }

    // Telemetry accessors
    float getCmdAzDeg() const;
    float getCmdElDeg() const;
    float getActualAzDeg() const;   // AS5600 if healthy, else commanded stepper angle
    float getActualElDeg() const;
    float getTargetAzDeg() const { return _targetAzDeg; }
    float getTargetElDeg() const { return _targetElDeg; }

    bool isMoving() const;
    bool isAzMoving() const { return _azStepper.distanceToGo() != 0; }
    bool isElMoving() const { return _elStepper.distanceToGo() != 0; }
    bool isEstopLatched() const { return _estopLatched; }
    bool isParked() const { return _state == MotionState::PARKED; }
    bool isHoming() const { return _state == MotionState::HOMING; }
    bool isDriversEnabled() const { return _driversEnabled; }

    MotionState         getState() const { return _state; }
    HomingState         getHomingState() const { return _homingState; }
    const SwitchStates& getSwitches() const { return _switches; }
    const char*         getStateText() const;
    const char*         getHomingStateText() const;
    const char*         getDriverModeName() const { return DRIVER_MODE_NAME; }

    uint16_t getAzCurrentMa() const { return _azCurrentMa; }
    uint16_t getElCurrentMa() const { return _elCurrentMa; }
    bool     isTmcAzOk() const { return _tmcAzOk; }
    bool     isTmcElOk() const { return _tmcElOk; }
    bool     isExternalDriver() const {
        return (DRIVER_MODE == DRIVER_MODE_EXTERNAL_STEPDIR);
    }

    // Utility: normalize 0..360 input into shortest angle inside [AZ_MIN_DEG, AZ_MAX_DEG]
    static float normalizeAzInput(float azDeg);
    static float clampAz(float azDeg);
    static float clampEl(float elDeg);

private:
    struct DebouncedInput {
        uint8_t  pin         = 0;
        bool     stableState = false;
        bool     lastRaw     = false;
        uint32_t lastEdgeMs  = 0;
    };

    DualAS5600&  _encoders;
    AccelStepper _azStepper;
    AccelStepper _elStepper;

#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
    HardwareSerial& _tmcSerial;
    TMC2209Stepper  _azDriver;
    TMC2209Stepper  _elDriver;
#endif

    MotionState  _state       = MotionState::IDLE;
    HomingState  _homingState = HomingState::IDLE;
    bool         _homeDoAz    = false;
    bool         _homeDoEl    = false;
    uint32_t     _homeStartMs = 0;

    bool         _driversEnabled = false;
    bool         _estopLatched   = false;
    bool         _tmcAzOk        = false;
    bool         _tmcElOk        = false;
    uint16_t     _azCurrentMa    = HOLD_CURRENT_MA;
    uint16_t     _elCurrentMa    = HOLD_CURRENT_MA;
    uint32_t     _azIdleSinceMs  = 0;
    uint32_t     _elIdleSinceMs  = 0;
    bool         _azInRunMode    = false;
    bool         _elInRunMode    = false;

    float        _maxSpeedDegS   = DEFAULT_MAX_SPEED_DEG_S;
    float        _accelDegS2     = DEFAULT_ACCEL_DEG_S2;
    float        _targetAzDeg    = 0.0f;
    float        _targetElDeg    = 0.0f;

    bool         _joggingAz      = false;
    bool         _joggingEl      = false;

    bool         _backlashEnabled      = BACKLASH_ENABLE_DEFAULT;
    int8_t       _azBacklashDir        = 0;
    int8_t       _elBacklashDir        = 0;
    long         _azBacklashCompSteps  = 0;
    long         _elBacklashCompSteps  = 0;

    bool         _autoSyncEnabled      = SLIP_AUTO_SYNC_DEFAULT;
    uint32_t     _lastAutoSyncMs       = 0;

    DebouncedInput _swAzHome;
    DebouncedInput _swElMin;
    DebouncedInput _swElMax;
    DebouncedInput _swEstop;
    SwitchStates   _switches;

    // Internal helpers
    void initTmcDrivers();
    void setDriversEnabled(bool enable);
    void updateCurrentScaling(uint32_t nowMs);
    void updateSwitches(uint32_t nowMs);
    void updateDebounce(DebouncedInput& d, uint32_t nowMs);
    void enforceLimitInterlocks();
    void updateHoming(uint32_t nowMs);
    void updateState(uint32_t nowMs);
    void updateAutoSync(uint32_t nowMs);

    void commandAxisTarget(AccelStepper& st,
                           long targetLogicalSteps,
                           bool isAz,
                           float speedDegS);

    static long  degToSteps(float deg);
    static float stepsToDeg(long steps);
    static float clampSpeed(float speedDegS);
};
