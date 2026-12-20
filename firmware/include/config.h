#pragma once

#include <Arduino.h>

// ============================================================================
// Firmware Identity
// ============================================================================
#define FW_NAME     "AzEl-HeavyMount"
#define FW_VERSION  "1.0.0"
#define FW_HW_REV   "66:1-DualBelt"

// ============================================================================
// Driver Mode Selection (set via platformio.ini -DDRIVER_MODE=...)
// ============================================================================
#define DRIVER_MODE_TMC2209_UART      1
#define DRIVER_MODE_EXTERNAL_STEPDIR  2

#ifndef DRIVER_MODE
#define DRIVER_MODE DRIVER_MODE_TMC2209_UART
#endif

// ============================================================================
// Hardware Pinout
// ============================================================================
#ifdef BOARD_ESP32_WROOM
// --- Fallback: ESP32-WROOM-32 (MKS DLC32 v2.1 compatible pin class) ---------
// Note: Avoids flash pins (6-11), boot-strapping failures (0, 2, 12), and
// input-only pins (34-39) that lack internal INPUT_PULLUP for NC switches.
// On a stock MKS DLC32 v2.1 board, map STEP/DIR/EN to its 74HCT595 outputs or
// use a standard ESP32-WROOM DevKit wired directly with the pins below.
#define BOARD_NAME       "ESP32-WROOM-32"

// Azimuth stepper
#define AZ_STEP_PIN      25
#define AZ_DIR_PIN       26
#define AZ_EN_PIN        27

// Elevation stepper
#define EL_STEP_PIN      32
#define EL_DIR_PIN       33
#define EL_EN_PIN        14

// TMC2209 Half-Duplex UART (1k resistor between TX and RX/PDN_UART)
#define TMC_UART_TX_PIN  17
#define TMC_UART_RX_PIN  16
#define AZ_TMC_ADDR      0
#define EL_TMC_ADDR      1

// Dual Hardware I2C Buses for 2x AS5600 (both fixed 0x36 — zero mux!)
#define I2C0_SDA_PIN     21   // Wire  : Az AS5600 (0x36) + SSD1306 OLED (0x3C)
#define I2C0_SCL_PIN     22
#define I2C1_SDA_PIN     18   // Wire1 : El AS5600 (0x36)
#define I2C1_SCL_PIN     19

// Fail-Safe NC Limit / Home / E-Stop Switches (INPUT_PULLUP, active HIGH)
#define AZ_HOME_PIN      13
#define EL_MIN_PIN       23
#define EL_MAX_PIN       4
#define ESTOP_SENSE_PIN  5

#else
// --- Primary: ESP32-S3 DevKitC-1 --------------------------------------------
#define BOARD_NAME       "ESP32-S3-DevKitC-1"

// Azimuth stepper
#define AZ_STEP_PIN      4
#define AZ_DIR_PIN       5
#define AZ_EN_PIN        6

// Elevation stepper
#define EL_STEP_PIN      7
#define EL_DIR_PIN       15
#define EL_EN_PIN        16

// TMC2209 Half-Duplex UART (115200 baud, 1k resistor on TX)
#define TMC_UART_TX_PIN  17
#define TMC_UART_RX_PIN  18
#define AZ_TMC_ADDR      0
#define EL_TMC_ADDR      1

// Dual Hardware I2C Buses for 2x AS5600 (both fixed 0x36 — zero mux!)
#define I2C0_SDA_PIN     8    // Wire  : Az AS5600 (0x36) + SSD1306 OLED (0x3C)
#define I2C0_SCL_PIN     9
#define I2C1_SDA_PIN     10   // Wire1 : El AS5600 (0x36)
#define I2C1_SCL_PIN     11

// Fail-Safe NC Limit / Home / E-Stop Switches (INPUT_PULLUP, active HIGH)
#define AZ_HOME_PIN      12
#define EL_MIN_PIN       13
#define EL_MAX_PIN       14
#define ESTOP_SENSE_PIN  21
#endif

// ============================================================================
// Umbilical Reference (Documentation Only)
//   GX16-4 : El Motor (A+, A-, B+, B-)
//   GX16-6 : El AS5600 (3V3, GND, SDA, SCL) + El Limit Switches (MIN, MAX)
// ============================================================================

// ============================================================================
// Driver Electrical Timing & Polarity
// ============================================================================
#define STEP_EN_ACTIVE_LOW        true
#define AZ_DIR_INVERT             false
#define EL_DIR_INVERT             false

#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
  #define DRIVER_MODE_NAME        "TMC2209-UART"
  #define STEP_PULSE_US           2       // TMC2209 min ~0.1 us
#elif DRIVER_MODE == DRIVER_MODE_EXTERNAL_STEPDIR
  #define DRIVER_MODE_NAME        "EXT-STEP/DIR"
  // 10 us satisfies DM542T (>=2.5 us), TB6600 (>=2.2-5 us), Festo CMMO-ST (>=5 us)
  #define STEP_PULSE_US           10
#else
  #error "Invalid DRIVER_MODE selected!"
#endif

// ============================================================================
// Dual-Stage Belt Drive Kinematics (EXACT 66.0 : 1 on both axes)
//   Stage 1: 16T -> 96T  GT2    (6.0 : 1)
//   Stage 2: 16T -> 176T HTD-3M (11.0 : 1)
//   Total  : 6.0 * 11.0 = 66.0 : 1
//   Motors : 2x NEMA 17 17HS4401 (1.8 deg = 200 full steps/rev)
// ============================================================================
static constexpr double STAGE1_RATIO            = 96.0 / 16.0;   // 6.0
static constexpr double STAGE2_RATIO            = 176.0 / 16.0;  // 11.0
static constexpr double GEAR_RATIO              = STAGE1_RATIO * STAGE2_RATIO; // 66.0
static constexpr int32_t MOTOR_FULL_STEPS_REV   = 200;
static constexpr int32_t MICROSTEPS             = 16;            // 1/16 microstepping
static constexpr double MOTOR_USTEPS_REV        = (double)(MOTOR_FULL_STEPS_REV * MICROSTEPS); // 3200
static constexpr double AXIS_USTEPS_REV         = MOTOR_USTEPS_REV * GEAR_RATIO;               // 211200.0
static constexpr double STEPS_PER_DEG           = AXIS_USTEPS_REV / 360.0;                     // 586.6666667
static constexpr double ARCSEC_PER_STEP         = 3600.0 / STEPS_PER_DEG;                      // 6.1363636"

// ============================================================================
// TMC2209 UART Configuration & PETG Thermal Protection Currents
// Keeps NEMA 17 17HS4401 <= 52 C on PETG structural mounts
// ============================================================================
static constexpr uint32_t TMC_UART_BAUD         = 115200;
static constexpr float    TMC_R_SENSE           = 0.11f;  // Ohm (standard SilentStepStick/BTT)
static constexpr uint16_t RUN_CURRENT_MA        = 1200;   // 1.20 A RMS while moving
static constexpr uint16_t HOLD_CURRENT_MA       = 550;    // 0.55 A RMS auto-reduced when idle
static constexpr uint32_t HOLD_DELAY_MS         = 1500;   // Idle delay before dropping to hold
static constexpr uint8_t  TMC_IHOLD_DELAY       = 6;      // Hardware ramp-down steps (0..15)

// ============================================================================
// Speed, Acceleration, Soft Limits & Park Coordinates
// ============================================================================
static constexpr float MAX_THEORETICAL_DEG_S    = 27.3f;
static constexpr float DEFAULT_MAX_SPEED_DEG_S  = 12.0f;  // Safe default slew cap
static constexpr float DEFAULT_ACCEL_DEG_S2     = 10.0f;
static constexpr float HOMING_SPEED_DEG_S       = 4.0f;
static constexpr float HOMING_BACKOFF_DEG       = 2.5f;

// Soft travel limits (degrees)
static constexpr float AZ_MIN_DEG               = -185.0f;
static constexpr float AZ_MAX_DEG               =  185.0f;
static constexpr float EL_MIN_DEG               =   -2.0f;
static constexpr float EL_MAX_DEG               =   92.0f;

// Zenith Wind-Stow Park position
static constexpr float PARK_AZ_DEG              =   0.0f;
static constexpr float PARK_EL_DEG              =  90.0f;

// Homing phase timeouts (ms)
static constexpr uint32_t AZ_HOME_TIMEOUT_MS    = 120000;
static constexpr uint32_t EL_HOME_TIMEOUT_MS    =  45000;

// Backlash compensation defaults (off by default; toggleable at runtime)
static constexpr bool  BACKLASH_ENABLE_DEFAULT  = false;
static constexpr float AZ_BACKLASH_DEG          = 0.08f;
static constexpr float EL_BACKLASH_DEG          = 0.08f;

// ============================================================================
// AS5600 Dual Encoders & SSD1306 OLED
// ============================================================================
static constexpr uint8_t  AS5600_I2C_ADDR       = 0x36;
static constexpr uint8_t  OLED_I2C_ADDR         = 0x3C;
static constexpr uint16_t OLED_WIDTH            = 128;
static constexpr uint16_t OLED_HEIGHT           = 64;
static constexpr uint32_t I2C_CLOCK_HZ          = 400000;

// Encoder direction & mechanical scale (1.0 when mounted directly on output shaft)
static constexpr bool  AZ_ENC_INVERT            = false;
static constexpr bool  EL_ENC_INVERT            = false;
static constexpr float AZ_ENC_GEAR_SCALE        = 1.0f;
static constexpr float EL_ENC_GEAR_SCALE        = 1.0f;

// Closed-loop slip detection
static constexpr float    SLIP_THRESHOLD_DEG    = 0.75f;  // Slip error alarm threshold
static constexpr uint32_t SLIP_DEBOUNCE_MS      = 400;    // Sustained error before alarming
static constexpr bool     SLIP_AUTO_SYNC_DEFAULT = false; // Auto-resync stepper when idle

// ============================================================================
// Fail-Safe NC Limit / Home / E-Stop Switch Configuration
// Normally-Closed switches wired to GND with INPUT_PULLUP:
//   LOW  = intact & unpressed (normal)
//   HIGH = pressed OR broken wire (fail-safe triggered!)
// ============================================================================
static constexpr uint8_t  SWITCH_ACTIVE_STATE   = HIGH;
static constexpr uint32_t SWITCH_DEBOUNCE_MS    = 25;
static constexpr bool     ENABLE_LIMIT_SWITCHES = true;

// ============================================================================
// WiFi, Web UI & Tracking Protocol Network Configuration
// ============================================================================
#define WIFI_AP_SSID          "AzEl-HeavyMount"
#define WIFI_AP_PASS          "tracking123"       // Min 8 chars for WPA2
#define WIFI_STA_SSID         ""                  // Set SSID to join home LAN (optional)
#define WIFI_STA_PASS         ""
static constexpr uint32_t WIFI_STA_TIMEOUT_MS   = 10000;
#define MDNS_HOSTNAME         "azel-mount"

static constexpr uint16_t WEB_SERVER_PORT       = 80;
static constexpr uint16_t TCP_ROTCTLD_PORT      = 4533;   // Hamlib rotctld / EasyComm II / GS-232B
static constexpr uint16_t TCP_LX200_PORT        = 4030;   // Meade LX200 (Stellarium)
static constexpr uint32_t SERIAL_BAUD           = 115200;
static constexpr uint8_t  MAX_TCP_CLIENTS       = 4;

// Report Az in 0..360 (true) or -185..+185 (false) for rotctld/EasyComm II
// (GS-232B C/C2 and LX200 :GZ# always format in 0..360 per protocol spec.)
static constexpr bool AZ_REPORT_0_360           = false;

// ============================================================================
// Task Timing & Watchdog
// ============================================================================
static constexpr uint32_t ENCODER_POLL_MS       = 10;     // 100 Hz closed-loop read
static constexpr uint32_t OLED_UPDATE_MS        = 200;    // 5 Hz OLED refresh
static constexpr uint32_t WDT_TIMEOUT_S         = 10;     // Hardware watchdog timeout
