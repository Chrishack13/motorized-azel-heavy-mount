#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <ESPmDNS.h>
#include <WebServer.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <esp_task_wdt.h>
#include <esp_idf_version.h>

#include "config.h"
#include "encoders_as5600.h"
#include "motion_controller.h"
#include "protocols.h"
#include "web_ui.h"

// ============================================================================
// Global Subsystems
// ============================================================================
static DualAS5600        g_encoders;
static MotionController  g_motion(g_encoders);
static ProtocolServer    g_protocols(g_motion);
static WebServer         g_web(WEB_SERVER_PORT);
static Adafruit_SSD1306  g_oled(OLED_WIDTH, OLED_HEIGHT, &Wire, -1);

static bool     g_oledOk      = false;
static uint32_t g_lastOledMs  = 0;
static String   g_activeIp    = "0.0.0.0";

// ============================================================================
// Lightweight Request Parameter Helper (supports query/form AND JSON bodies)
// ============================================================================
static bool getParamString(const char* name, String& out) {
    if (g_web.hasArg(name)) {
        out = g_web.arg(name);
        return true;
    }
    if (g_web.hasArg("plain")) {
        const String& body = g_web.arg("plain");
        const String key = String("\"") + name + "\"";
        int idx = body.indexOf(key);
        if (idx < 0) return false;
        idx = body.indexOf(':', idx + key.length());
        if (idx < 0) return false;
        idx++;
        while (idx < static_cast<int>(body.length()) &&
               (body[idx] == ' ' || body[idx] == '\t' || body[idx] == '\r' || body[idx] == '\n')) {
            idx++;
        }
        if (idx >= static_cast<int>(body.length())) return false;
        if (body[idx] == '"') {
            const int end = body.indexOf('"', idx + 1);
            if (end < 0) return false;
            out = body.substring(idx + 1, end);
            return true;
        }
        int end = idx;
        while (end < static_cast<int>(body.length()) &&
               body[end] != ',' && body[end] != '}' && body[end] != ' ' &&
               body[end] != '\r' && body[end] != '\n') {
            end++;
        }
        out = body.substring(idx, end);
        return out.length() > 0;
    }
    return false;
}

static bool getParamFloat(const char* name, float& out) {
    String s;
    if (!getParamString(name, s)) return false;
    out = s.toFloat();
    return true;
}

static bool getParamBool(const char* name, bool& out) {
    String s;
    if (!getParamString(name, s)) return false;
    s.toLowerCase();
    out = (s == "1" || s == "true" || s == "yes" || s == "on");
    return true;
}

static void sendJsonOk(bool ok, const char* extra = nullptr) {
    String json = String("{\"ok\":") + (ok ? "true" : "false");
    if (extra != nullptr && extra[0] != '\0') {
        json += ",";
        json += extra;
    }
    json += "}";
    g_web.send(200, "application/json", json);
}

// ============================================================================
// HTTP REST API Routes
// ============================================================================
static void setupWebRoutes() {
    g_web.on("/", HTTP_GET, []() {
        g_web.send_P(200, "text/html", WEB_UI_HTML);
    });

    g_web.on("/api/status", HTTP_GET, []() {
        const EncoderState& eAz = g_encoders.az();
        const EncoderState& eEl = g_encoders.el();
        const SwitchStates& sw  = g_motion.getSwitches();

        char buf[896];
        snprintf(buf, sizeof(buf),
            "{"
            "\"fw\":\"%s v%s\","
            "\"board\":\"%s\","
            "\"driver\":\"%s\","
            "\"external\":%s,"
            "\"state\":\"%s\","
            "\"homing\":\"%s\","
            "\"moving\":%s,"
            "\"parked\":%s,"
            "\"estop\":%s,"
            "\"az\":%.2f,\"el\":%.2f,"
            "\"cmdAz\":%.2f,\"cmdEl\":%.2f,"
            "\"tgtAz\":%.2f,\"tgtEl\":%.2f,"
            "\"encAz\":%.2f,\"encEl\":%.2f,"
            "\"encAzStatus\":\"%s\",\"encElStatus\":\"%s\","
            "\"encAzAgc\":%u,\"encElAgc\":%u,"
            "\"slipAz\":%.2f,\"slipEl\":%.2f,"
            "\"slipAlarm\":%s,\"slipTh\":%.2f,"
            "\"curAzMa\":%u,\"curElMa\":%u,"
            "\"tmcAzOk\":%s,\"tmcElOk\":%s,"
            "\"swHome\":%s,\"swElMin\":%s,\"swElMax\":%s,\"swEstop\":%s,"
            "\"speed\":%.1f,"
            "\"backlash\":%s,"
            "\"autoSync\":%s,"
            "\"rotClients\":%u,\"lxClients\":%u,"
            "\"ip\":\"%s\",\"rssi\":%d,\"uptime\":%lu"
            "}",
            FW_NAME, FW_VERSION,
            BOARD_NAME,
            g_motion.getDriverModeName(),
            g_motion.isExternalDriver() ? "true" : "false",
            g_motion.getStateText(),
            g_motion.getHomingStateText(),
            g_motion.isMoving() ? "true" : "false",
            g_motion.isParked() ? "true" : "false",
            g_motion.isEstopLatched() ? "true" : "false",
            g_motion.getActualAzDeg(), g_motion.getActualElDeg(),
            g_motion.getCmdAzDeg(), g_motion.getCmdElDeg(),
            g_motion.getTargetAzDeg(), g_motion.getTargetElDeg(),
            eAz.angleDeg, eEl.angleDeg,
            DualAS5600::statusText(eAz), DualAS5600::statusText(eEl),
            static_cast<unsigned>(eAz.agc), static_cast<unsigned>(eEl.agc),
            eAz.slipErrorDeg, eEl.slipErrorDeg,
            g_encoders.hasAnySlip() ? "true" : "false", g_encoders.getSlipThreshold(),
            static_cast<unsigned>(g_motion.getAzCurrentMa()),
            static_cast<unsigned>(g_motion.getElCurrentMa()),
            g_motion.isTmcAzOk() ? "true" : "false",
            g_motion.isTmcElOk() ? "true" : "false",
            sw.azHome ? "true" : "false",
            sw.elMin  ? "true" : "false",
            sw.elMax  ? "true" : "false",
            sw.estop  ? "true" : "false",
            g_motion.getMaxSpeed(),
            g_motion.isBacklashEnabled() ? "true" : "false",
            g_motion.isAutoSyncEnabled() ? "true" : "false",
            static_cast<unsigned>(g_protocols.getRotctldClientCount()),
            static_cast<unsigned>(g_protocols.getLx200ClientCount()),
            g_activeIp.c_str(),
            (WiFi.status() == WL_CONNECTED) ? WiFi.RSSI() : 0,
            static_cast<unsigned long>(millis() / 1000UL)
        );
        g_web.send(200, "application/json", buf);
    });

    g_web.on("/api/goto", HTTP_POST, []() {
        float az = g_motion.getTargetAzDeg();
        float el = g_motion.getTargetElDeg();
        float sp = -1.0f;
        const bool hasAz = getParamFloat("az", az);
        const bool hasEl = getParamFloat("el", el);
        getParamFloat("speed", sp);
        bool ok = false;
        if (hasAz || hasEl) {
            ok = g_motion.gotoAngles(MotionController::normalizeAzInput(az), el, sp);
        }
        char extra[64];
        snprintf(extra, sizeof(extra), "\"az\":%.2f,\"el\":%.2f",
                 g_motion.getTargetAzDeg(), g_motion.getTargetElDeg());
        sendJsonOk(ok, extra);
    });

    g_web.on("/api/park", HTTP_POST, []() {
        sendJsonOk(g_motion.parkZenith());
    });

    g_web.on("/api/stop", HTTP_POST, []() {
        bool hard = false;
        getParamBool("hard", hard);
        g_motion.stopAll(hard);
        sendJsonOk(true);
    });

    g_web.on("/api/home", HTTP_POST, []() {
        String axis = "both";
        getParamString("axis", axis);
        axis.toLowerCase();
        const bool doAz = (axis == "both" || axis == "az");
        const bool doEl = (axis == "both" || axis == "el");
        sendJsonOk(g_motion.startHoming(doAz, doEl));
    });

    g_web.on("/api/zero", HTTP_POST, []() {
        String axis = "both";
        float refAz = 0.0f;
        float refEl = 0.0f;
        getParamString("axis", axis);
        getParamFloat("ref", refAz);
        refEl = refAz;
        getParamFloat("azRef", refAz);
        getParamFloat("elRef", refEl);
        axis.toLowerCase();
        const bool doAz = (axis == "both" || axis == "az");
        const bool doEl = (axis == "both" || axis == "el");
        sendJsonOk(g_motion.zeroEncoders(doAz, doEl, refAz, refEl));
    });

    g_web.on("/api/jog", HTTP_POST, []() {
        String axis = "az";
        float dirF  = 0.0f;
        float speed = -1.0f;
        getParamString("axis", axis);
        getParamFloat("dir", dirF);
        getParamFloat("speed", speed);
        const int8_t dir = (dirF > 0.1f) ? 1 : ((dirF < -0.1f) ? -1 : 0);
        axis.toLowerCase();
        bool ok = false;
        if (axis == "az") ok = g_motion.jogAz(dir, speed);
        else if (axis == "el") ok = g_motion.jogEl(dir, speed);
        sendJsonOk(ok);
    });

    g_web.on("/api/reset", HTTP_POST, []() {
        sendJsonOk(g_motion.resetFaults());
    });

    g_web.on("/api/config", HTTP_POST, []() {
        bool flag = false;
        float val = 0.0f;
        if (getParamBool("backlash", flag)) g_motion.setBacklashEnabled(flag);
        if (getParamBool("autoSync", flag)) g_motion.setAutoSyncEnabled(flag);
        if (getParamFloat("speed", val))    g_motion.setMaxSpeed(val);
        if (getParamFloat("slipTh", val))   g_encoders.setSlipThreshold(val, true);
        sendJsonOk(true);
    });

    g_web.onNotFound([]() {
        g_web.send(404, "application/json", "{\"ok\":false,\"err\":\"not_found\"}");
    });

    g_web.begin();
}

// ============================================================================
// WiFi Setup (STA with Automatic AP Fallback)
// ============================================================================
static void setupWiFi() {
    WiFi.persistent(false);
    const bool hasSta = (strlen(WIFI_STA_SSID) > 0);

    if (hasSta) {
        WiFi.mode(WIFI_AP_STA);
        WiFi.begin(WIFI_STA_SSID, WIFI_STA_PASS);
        Serial.printf("[WiFi] Connecting to STA '%s' ", WIFI_STA_SSID);
        const uint32_t t0 = millis();
        while (WiFi.status() != WL_CONNECTED && (millis() - t0) < WIFI_STA_TIMEOUT_MS) {
            delay(250);
            Serial.print('.');
        }
        Serial.println();
    } else {
        WiFi.mode(WIFI_AP);
    }

    // Always bring up fallback AP so mount is reachable in the field
    WiFi.softAP(WIFI_AP_SSID, WIFI_AP_PASS);

    if (WiFi.status() == WL_CONNECTED) {
        g_activeIp = WiFi.localIP().toString();
        Serial.printf("[WiFi] STA connected: http://%s\n", g_activeIp.c_str());
    } else {
        g_activeIp = WiFi.softAPIP().toString();
    }
    Serial.printf("[WiFi] AP  active: '%s' -> http://%s\n",
                  WIFI_AP_SSID, WiFi.softAPIP().toString().c_str());

    if (MDNS.begin(MDNS_HOSTNAME)) {
        MDNS.addService("http", "tcp", WEB_SERVER_PORT);
        Serial.printf("[mDNS] http://%s.local\n", MDNS_HOSTNAME);
    }
}

// ============================================================================
// SSD1306 128x64 Live Dashboard (Wire I2C0 @ 0x3C)
// ============================================================================
static void updateOledDashboard() {
    if (!g_oledOk) return;
    const uint32_t nowMs = millis();
    if ((nowMs - g_lastOledMs) < OLED_UPDATE_MS) return;
    g_lastOledMs = nowMs;

    g_oled.clearDisplay();
    g_oled.setTextSize(1);
    g_oled.setTextColor(SSD1306_WHITE);

    // Header: State + Driver mode
    g_oled.setCursor(0, 0);
    g_oled.printf("%-8s %s", g_motion.getStateText(), g_motion.getDriverModeName());
    g_oled.drawLine(0, 9, 127, 9, SSD1306_WHITE);

    // Actual & Target Az/El
    g_oled.setCursor(0, 13);
    g_oled.printf("AZ:%7.2f T:%6.1f", g_motion.getActualAzDeg(), g_motion.getTargetAzDeg());
    g_oled.setCursor(0, 23);
    g_oled.printf("EL:%7.2f T:%6.1f", g_motion.getActualElDeg(), g_motion.getTargetElDeg());

    // Encoders & Slip diagnostic
    g_oled.setCursor(0, 34);
    g_oled.printf("ENC:%-5s / %-5s",
                  DualAS5600::statusText(g_encoders.az()),
                  DualAS5600::statusText(g_encoders.el()));

    g_oled.setCursor(0, 44);
    if (g_motion.isEstopLatched()) {
        g_oled.print("!! E-STOP LATCHED !!");
    } else if (g_encoders.hasAnySlip()) {
        g_oled.printf("SLIP! %+.1f / %+.1f",
                      g_encoders.az().slipErrorDeg, g_encoders.el().slipErrorDeg);
    } else if (g_motion.isExternalDriver()) {
        g_oled.print("DRV: EXT PULSE/DIR");
    } else {
        g_oled.printf("CUR: %u / %u mA",
                      static_cast<unsigned>(g_motion.getAzCurrentMa()),
                      static_cast<unsigned>(g_motion.getElCurrentMa()));
    }

    // Bottom bar: Active IP address
    g_oled.setCursor(0, 55);
    g_oled.printf("IP:%s", g_activeIp.c_str());

    g_oled.display();
}

// ============================================================================
// Watchdog Initialization (Compatible with Arduino-ESP32 2.x & 3.x)
// ============================================================================
static void initWatchdog() {
#if ESP_IDF_VERSION_MAJOR >= 5
    esp_task_wdt_config_t wdtCfg = {};
    wdtCfg.timeout_ms     = WDT_TIMEOUT_S * 1000;
    wdtCfg.idle_core_mask = 0;
    wdtCfg.trigger_panic  = true;
    if (esp_task_wdt_reconfigure(&wdtCfg) != ESP_OK) {
        esp_task_wdt_init(&wdtCfg);
    }
#else
    esp_task_wdt_init(WDT_TIMEOUT_S, true);
#endif
    esp_task_wdt_add(nullptr);
}

// ============================================================================
// Arduino Entry Points
// ============================================================================
void setup() {
    Serial.begin(SERIAL_BAUD);
    delay(150);

    Serial.println();
    Serial.println("====================================================");
    Serial.printf(" %s v%s (%s)\n", FW_NAME, FW_VERSION, FW_HW_REV);
    Serial.printf(" Board  : %s | Driver: %s\n", BOARD_NAME, DRIVER_MODE_NAME);
    Serial.printf(" Ratio  : %.1f:1 | %.4f usteps/deg (%.3f\"/ustep)\n",
                  GEAR_RATIO, STEPS_PER_DEG, ARCSEC_PER_STEP);
#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
    Serial.printf(" Current: %u mA RUN / %u mA HOLD (PETG Safe)\n",
                  static_cast<unsigned>(RUN_CURRENT_MA),
                  static_cast<unsigned>(HOLD_CURRENT_MA));
#endif
    Serial.println("====================================================");

    // Initialize dual independent hardware I2C buses (zero mux!)
    Wire.begin(I2C0_SDA_PIN, I2C0_SCL_PIN, I2C_CLOCK_HZ);
    Wire1.begin(I2C1_SDA_PIN, I2C1_SCL_PIN, I2C_CLOCK_HZ);

    // Optional SSD1306 128x64 OLED dashboard on Wire (0x3C)
    if (g_oled.begin(SSD1306_SWITCHCAPVCC, OLED_I2C_ADDR, true, false)) {
        g_oledOk = true;
        g_oled.clearDisplay();
        g_oled.setTextSize(1);
        g_oled.setTextColor(SSD1306_WHITE);
        g_oled.setCursor(10, 14);
        g_oled.println(FW_NAME);
        g_oled.setCursor(10, 28);
        g_oled.printf("v%s  66.0:1", FW_VERSION);
        g_oled.setCursor(10, 42);
        g_oled.println(DRIVER_MODE_NAME);
        g_oled.display();
    } else {
        Serial.println("[OLED] SSD1306 not found at 0x3C (continuing headless)");
    }

    // Initialize dual AS5600 magnetic encoders
    const bool encOk = g_encoders.begin(Wire, Wire1);
    Serial.printf("[ENC] Az(Wire): %s (AGC=%u) | El(Wire1): %s (AGC=%u)%s\n",
                  DualAS5600::statusText(g_encoders.az()), g_encoders.az().agc,
                  DualAS5600::statusText(g_encoders.el()), g_encoders.el().agc,
                  encOk ? "" : " [WARN: check wiring]");

    // Initialize closed-loop motion controller & safety interlocks
    g_motion.begin();
#if DRIVER_MODE == DRIVER_MODE_TMC2209_UART
    Serial.printf("[TMC] UART Az: %s | El: %s\n",
                  g_motion.isTmcAzOk() ? "OK" : "FAIL",
                  g_motion.isTmcElOk() ? "OK" : "FAIL");
#else
    Serial.printf("[DRV] External STEP/DIR active (pulse width = %d us)\n", STEP_PULSE_US);
#endif
    if (g_motion.isEstopLatched()) {
        Serial.println("[SAFETY] E-STOP ACTIVE AT BOOT — drivers disabled!");
    }

    // Network, Web UI, and Tracking Protocol Servers
    setupWiFi();
    setupWebRoutes();
    g_protocols.begin();
    Serial.printf("[NET] Web: :%u | rotctld/EasyComm/GS-232B: :%u | LX200: :%u\n",
                  WEB_SERVER_PORT, TCP_ROTCTLD_PORT, TCP_LX200_PORT);

    // Enable hardware watchdog last
    initWatchdog();
    Serial.println("[SYS] Ready.");
}

void loop() {
    // Non-blocking motion stepping, safety interlocks & 100 Hz encoder poll
    g_motion.update();

    // Non-blocking TCP (4533 / 4030) + USB Serial protocol servers
    g_protocols.update();

    // Non-blocking Web UI & REST API server
    g_web.handleClient();

    // Keep active IP updated if STA connects/disconnects later
    if (WiFi.status() == WL_CONNECTED) {
        g_activeIp = WiFi.localIP().toString();
    } else {
        g_activeIp = WiFi.softAPIP().toString();
    }

    // 5 Hz OLED status refresh
    updateOledDashboard();

    // Feed hardware watchdog
    esp_task_wdt_reset();
}
