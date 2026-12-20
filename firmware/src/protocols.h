#pragma once

#include <Arduino.h>
#include <WiFi.h>
#include "config.h"
#include "motion_controller.h"

// ============================================================================
// Multi-Protocol Tracking Server
//   - TCP 4533 : Hamlib rotctld (p/P/S/K/R/q/_), EasyComm II (AZ/EL/SA/SE/VE/
//                RESET/PARK/STOP), Yaesu GS-232B (C/C2/W/M/S/A/E)
//   - TCP 4030 : Meade LX200 (Stellarium Alt-Az slew, jog, rate & telemetry)
//   - USB Serial : Auto-detects LX200 (:...#) + rotctld/EasyComm II/GS-232B
// ============================================================================

class ProtocolServer {
public:
    explicit ProtocolServer(MotionController& motion);

    // Start TCP servers on ports 4533 and 4030
    void begin();

    // Poll TCP accept/read + USB Serial (non-blocking)
    void update();

    uint8_t getRotctldClientCount() const;
    uint8_t getLx200ClientCount() const;

private:
    struct StreamSession {
        char   lineBuf[128] = {0};
        size_t lineLen      = 0;
        char   lxBuf[64]    = {0};
        size_t lxLen        = 0;
        bool   inLx         = false;
        bool   closeReq     = false;

        void reset() {
            lineLen  = 0;
            lxLen    = 0;
            inLx     = false;
            closeReq = false;
        }
    };

    struct TcpSlot {
        WiFiClient    client;
        StreamSession sess;
    };

    MotionController& _motion;
    WiFiServer        _rotctldServer;
    WiFiServer        _lx200Server;

    TcpSlot           _rotctldClients[MAX_TCP_CLIENTS];
    TcpSlot           _lx200Clients[MAX_TCP_CLIENTS];
    StreamSession     _serialSess;

    // Staged LX200 target coordinates (for :Sz# / :Sa# -> :MA#)
    float             _lxTargetAzDeg  = 0.0f;
    float             _lxTargetElDeg  = 0.0f;
    bool              _lxHasTargetAz  = false;
    bool              _lxHasTargetEl  = false;
    float             _lxSlewRateDegS = DEFAULT_MAX_SPEED_DEG_S;

    // Connection management
    void acceptNewClients(WiFiServer& server, TcpSlot* slots);
    void serviceTcpSlots(TcpSlot* slots, bool allowLine, bool allowLx);
    void serviceSerial();

    // Framing dispatcher
    void feedChar(Stream& out, StreamSession& sess, char c,
                  bool isTcp, bool allowLine, bool allowLx);

    // Line-oriented protocols: Hamlib rotctld + EasyComm II + Yaesu GS-232B
    void handleLineCommand(Stream& out, StreamSession& sess,
                           const char* rawLine, bool isTcp);
    bool handleEasyCommLine(Stream& out, const char* upperLine);

    // Meade LX200 protocol (framed between ':' and '#')
    void handleLx200Command(Stream& out, const char* cmd);

    // Formatting & parsing helpers
    float formatReportAz(float azDeg, bool force0360) const;
    static float wrap0360(float azDeg);
    static bool  parseLx200Angle(const char* s, float& outDeg);
    static void  formatLx200Az(float azDeg, char* buf, size_t len);
    static void  formatLx200Alt(float elDeg, char* buf, size_t len);
    static void  trimWhitespace(char* s);
};
