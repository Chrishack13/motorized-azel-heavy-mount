#include "protocols.h"
#include <cctype>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

ProtocolServer::ProtocolServer(MotionController& motion)
    : _motion(motion),
      _rotctldServer(TCP_ROTCTLD_PORT),
      _lx200Server(TCP_LX200_PORT)
{
}

void ProtocolServer::begin() {
    _rotctldServer.begin();
    _rotctldServer.setNoDelay(true);
    _lx200Server.begin();
    _lx200Server.setNoDelay(true);
}

void ProtocolServer::update() {
    acceptNewClients(_rotctldServer, _rotctldClients);
    acceptNewClients(_lx200Server,   _lx200Clients);

    serviceTcpSlots(_rotctldClients, true,  false);
    serviceTcpSlots(_lx200Clients,   false, true);
    serviceSerial();
}

uint8_t ProtocolServer::getRotctldClientCount() const {
    uint8_t count = 0;
    for (uint8_t i = 0; i < MAX_TCP_CLIENTS; ++i) {
        if (_rotctldClients[i].client && _rotctldClients[i].client.connected()) {
            count++;
        }
    }
    return count;
}

uint8_t ProtocolServer::getLx200ClientCount() const {
    uint8_t count = 0;
    for (uint8_t i = 0; i < MAX_TCP_CLIENTS; ++i) {
        if (_lx200Clients[i].client && _lx200Clients[i].client.connected()) {
            count++;
        }
    }
    return count;
}

void ProtocolServer::acceptNewClients(WiFiServer& server, TcpSlot* slots) {
    if (!server.hasClient()) return;

    WiFiClient incoming = server.available();
    if (!incoming) return;
    incoming.setNoDelay(true);

    for (uint8_t i = 0; i < MAX_TCP_CLIENTS; ++i) {
        if (!slots[i].client || !slots[i].client.connected()) {
            if (slots[i].client) slots[i].client.stop();
            slots[i].client = incoming;
            slots[i].sess.reset();
            return;
        }
    }
    // No free slot — reject gracefully
    incoming.stop();
}

void ProtocolServer::serviceTcpSlots(TcpSlot* slots, bool allowLine, bool allowLx) {
    for (uint8_t i = 0; i < MAX_TCP_CLIENTS; ++i) {
        TcpSlot& slot = slots[i];
        if (!slot.client) continue;

        while (slot.client.available() > 0) {
            const char c = static_cast<char>(slot.client.read());
            feedChar(slot.client, slot.sess, c, true, allowLine, allowLx);
            if (slot.sess.closeReq) break;
        }

        if (slot.sess.closeReq || !slot.client.connected()) {
            slot.client.stop();
            slot.sess.reset();
        }
    }
}

void ProtocolServer::serviceSerial() {
    while (Serial.available() > 0) {
        const char c = static_cast<char>(Serial.read());
        feedChar(Serial, _serialSess, c, false, true, true);
    }
}

void ProtocolServer::feedChar(Stream& out, StreamSession& sess, char c,
                              bool isTcp, bool allowLine, bool allowLx) {
    // LX200 alignment mode query byte (0x06 ACK -> 'A' for Alt-Az)
    if (allowLx && !sess.inLx && c == 0x06) {
        out.print('A');
        return;
    }

    // Start of Meade LX200 frame ':'
    if (allowLx && c == ':') {
        sess.inLx  = true;
        sess.lxLen = 0;
        return;
    }

    if (allowLx && sess.inLx) {
        if (c == '#') {
            sess.lxBuf[sess.lxLen] = '\0';
            sess.inLx  = false;
            sess.lxLen = 0;
            handleLx200Command(out, sess.lxBuf);
        } else if (sess.lxLen < (sizeof(sess.lxBuf) - 1)) {
            sess.lxBuf[sess.lxLen++] = c;
        } else {
            // Frame overflow — discard
            sess.inLx  = false;
            sess.lxLen = 0;
        }
        return;
    }

    if (!allowLine) return;

    if (c == '\r' || c == '\n') {
        if (sess.lineLen > 0) {
            sess.lineBuf[sess.lineLen] = '\0';
            sess.lineLen = 0;
            handleLineCommand(out, sess, sess.lineBuf, isTcp);
        }
    } else if (sess.lineLen < (sizeof(sess.lineBuf) - 1)) {
        sess.lineBuf[sess.lineLen++] = c;
    } else {
        sess.lineLen = 0;
    }
}

// ============================================================================
// Hamlib rotctld + Yaesu GS-232B + EasyComm II Handler
// ============================================================================
void ProtocolServer::handleLineCommand(Stream& out, StreamSession& sess,
                                       const char* rawLine, bool isTcp) {
    char line[128];
    strncpy(line, rawLine, sizeof(line) - 1);
    line[sizeof(line) - 1] = '\0';
    trimWhitespace(line);
    if (line[0] == '\0') return;

    // ------------------------------------------------------------------------
    // 1. Hamlib rotctld single-char & backslash-long commands (case-sensitive)
    // ------------------------------------------------------------------------
    if (strcmp(line, "p") == 0 || strcmp(line, "\\get_pos") == 0) {
        const float az = formatReportAz(_motion.getActualAzDeg(), false);
        const float el = _motion.getActualElDeg();
        out.printf("%.2f\n%.2f\n", az, el);
        return;
    }

    if ((line[0] == 'P' && (line[1] == ' ' || line[1] == '\t')) ||
        strncmp(line, "\\set_pos ", 9) == 0) {
        const char* args = (line[0] == 'P') ? (line + 1) : (line + 9);
        float az = 0.0f, el = 0.0f;
        if (sscanf(args, "%f %f", &az, &el) == 2) {
            const float normAz = MotionController::normalizeAzInput(az);
            const bool ok = _motion.gotoAngles(normAz, el);
            out.printf("RPRT %d\n", ok ? 0 : -1);
        } else {
            out.print("RPRT -1\n");
        }
        return;
    }

    if (strcmp(line, "q") == 0 || strcmp(line, "\\quit") == 0) {
        if (isTcp) sess.closeReq = true;
        return;
    }

    if (strcmp(line, "K") == 0 || strcmp(line, "\\park") == 0) {
        const bool ok = _motion.parkZenith();
        out.printf("RPRT %d\n", ok ? 0 : -1);
        return;
    }

    if (strcmp(line, "_") == 0 || strcmp(line, "\\get_info") == 0) {
        out.printf("%s v%s (%s, %s)\n",
                   FW_NAME, FW_VERSION, FW_HW_REV, _motion.getDriverModeName());
        return;
    }

    if (strcmp(line, "\\stop") == 0) {
        _motion.stopAll(false);
        out.print("RPRT 0\n");
        return;
    }

    if (strcmp(line, "\\reset") == 0 || strcmp(line, "R") == 0) {
        const bool ok = _motion.resetFaults();
        out.printf("RPRT %d\n", ok ? 0 : -1);
        return;
    }

    if (strcmp(line, "S") == 0) {
        // Shared Stop command between Hamlib rotctld and Yaesu GS-232B
        _motion.stopAll(false);
        out.print("RPRT 0\n");
        return;
    }

    // Build uppercase copy for GS-232B & EasyComm II matching
    char upper[128];
    size_t i = 0;
    for (; line[i] != '\0' && i < sizeof(upper) - 1; ++i) {
        upper[i] = static_cast<char>(toupper(static_cast<unsigned char>(line[i])));
    }
    upper[i] = '\0';

    // ------------------------------------------------------------------------
    // 2. Yaesu GS-232B commands
    // ------------------------------------------------------------------------
    if (strcmp(upper, "C2") == 0) {
        const int az = static_cast<int>(lroundf(wrap0360(_motion.getActualAzDeg()))) % 360;
        int el = static_cast<int>(lroundf(_motion.getActualElDeg()));
        if (el < 0) el = 0;
        if (el > 99) el = 99;
        out.printf("AZ=%03dEL=%03d\r\n", az, el);
        return;
    }

    if (strcmp(upper, "C") == 0) {
        const int az = static_cast<int>(lroundf(wrap0360(_motion.getActualAzDeg()))) % 360;
        out.printf("AZ=%03d\r\n", az);
        return;
    }

    if (upper[0] == 'W' && (isdigit(static_cast<unsigned char>(upper[1])) || upper[1] == ' ' || upper[1] == '-')) {
        float az = 0.0f, el = 0.0f;
        if (sscanf(upper + 1, "%f %f", &az, &el) == 2) {
            _motion.gotoAngles(MotionController::normalizeAzInput(az), el);
            out.print("\r\n");
        }
        return;
    }

    if (upper[0] == 'M' && (isdigit(static_cast<unsigned char>(upper[1])) || upper[1] == ' ' || upper[1] == '-')) {
        float az = 0.0f;
        if (sscanf(upper + 1, "%f", &az) == 1) {
            _motion.gotoAz(MotionController::normalizeAzInput(az));
            out.print("\r\n");
        }
        return;
    }

    if (strcmp(upper, "A") == 0) {
        _motion.stopAz(false);
        out.print("\r\n");
        return;
    }

    if (strcmp(upper, "E") == 0) {
        _motion.stopEl(false);
        out.print("\r\n");
        return;
    }

    // ------------------------------------------------------------------------
    // 3. EasyComm II commands (multi-token safe: AZ, EL, SA, SE, VE, RESET,
    //    PARK, STOP)
    // ------------------------------------------------------------------------
    if (handleEasyCommLine(out, upper)) {
        return;
    }

    // Unknown command
    out.print("RPRT -1\n");
}

bool ProtocolServer::handleEasyCommLine(Stream& out, const char* upperLine) {
    char buf[128];
    strncpy(buf, upperLine, sizeof(buf) - 1);
    buf[sizeof(buf) - 1] = '\0';

    bool recognized = false;
    bool queryPos   = false;
    bool setAz      = false;
    bool setEl      = false;
    float newAz     = _motion.getTargetAzDeg();
    float newEl     = _motion.getTargetElDeg();

    char* savePtr = nullptr;
    char* tok = strtok_r(buf, " \t", &savePtr);
    while (tok != nullptr) {
        if (strcmp(tok, "SA") == 0) {
            _motion.stopAz(false);
            recognized = true;
        } else if (strcmp(tok, "SE") == 0) {
            _motion.stopEl(false);
            recognized = true;
        } else if (strcmp(tok, "STOP") == 0) {
            _motion.stopAll(false);
            recognized = true;
        } else if (strcmp(tok, "PARK") == 0) {
            _motion.parkZenith();
            recognized = true;
        } else if (strcmp(tok, "RESET") == 0) {
            const bool ok = _motion.resetFaults();
            out.printf("%s\n", ok ? "OK" : "ERR ESTOP");
            recognized = true;
        } else if (strcmp(tok, "VE") == 0) {
            out.printf("VE %s %s\n", FW_NAME, FW_VERSION);
            recognized = true;
        } else if (strcmp(tok, "AZ") == 0) {
            queryPos   = true;
            recognized = true;
        } else if (strcmp(tok, "EL") == 0) {
            queryPos   = true;
            recognized = true;
        } else if (strncmp(tok, "AZ", 2) == 0 &&
                   (isdigit(static_cast<unsigned char>(tok[2])) || tok[2] == '-' || tok[2] == '+' || tok[2] == '.')) {
            char* endp = nullptr;
            const float val = strtof(tok + 2, &endp);
            if (endp != tok + 2) {
                newAz      = MotionController::normalizeAzInput(val);
                setAz      = true;
                recognized = true;
            }
        } else if (strncmp(tok, "EL", 2) == 0 &&
                   (isdigit(static_cast<unsigned char>(tok[2])) || tok[2] == '-' || tok[2] == '+' || tok[2] == '.')) {
            char* endp = nullptr;
            const float val = strtof(tok + 2, &endp);
            if (endp != tok + 2) {
                newEl      = val;
                setEl      = true;
                recognized = true;
            }
        }
        tok = strtok_r(nullptr, " \t", &savePtr);
    }

    if (setAz && setEl) {
        _motion.gotoAngles(newAz, newEl);
    } else if (setAz) {
        _motion.gotoAz(newAz);
    } else if (setEl) {
        _motion.gotoEl(newEl);
    }

    if (queryPos) {
        const float az = formatReportAz(_motion.getActualAzDeg(), false);
        const float el = _motion.getActualElDeg();
        out.printf("AZ%.1f EL%.1f\n", az, el);
    }

    return recognized;
}

// ============================================================================
// Meade LX200 Handler (Stellarium & Astronomy Clients on TCP 4030 / Serial)
// ============================================================================
void ProtocolServer::handleLx200Command(Stream& out, const char* cmd) {
    if (cmd == nullptr || cmd[0] == '\0') return;
    char buf[32];

    // Telemetry: Altitude / Elevation & Azimuth
    if (strcmp(cmd, "GA") == 0) {
        formatLx200Alt(_motion.getActualElDeg(), buf, sizeof(buf));
        out.print(buf);
        return;
    }
    if (strcmp(cmd, "GZ") == 0) {
        formatLx200Az(_motion.getActualAzDeg(), buf, sizeof(buf));
        out.print(buf);
        return;
    }

    // RA / Dec compatibility placeholders (prevents Stellarium timeouts)
    if (strcmp(cmd, "GR") == 0) {
        out.print("00:00:00#");
        return;
    }
    if (strcmp(cmd, "GD") == 0) {
        out.print("+00*00:00#");
        return;
    }

    // Set target Altitude (:Sa...#)
    if (strncmp(cmd, "Sa", 2) == 0) {
        float alt = 0.0f;
        if (parseLx200Angle(cmd + 2, alt) && alt >= EL_MIN_DEG && alt <= EL_MAX_DEG) {
            _lxTargetElDeg = alt;
            _lxHasTargetEl = true;
            out.print('1');
        } else {
            out.print('0');
        }
        return;
    }

    // Set target Azimuth (:Sz...#)
    if (strncmp(cmd, "Sz", 2) == 0) {
        float az = 0.0f;
        if (parseLx200Angle(cmd + 2, az) && az >= -360.0f && az <= 360.0f) {
            _lxTargetAzDeg = MotionController::normalizeAzInput(az);
            _lxHasTargetAz = true;
            out.print('1');
        } else {
            out.print('0');
        }
        return;
    }

    // Accept equatorial target setters gracefully if client sends them
    if (strncmp(cmd, "Sr", 2) == 0 || strncmp(cmd, "Sd", 2) == 0) {
        out.print('1');
        return;
    }

    // Slew to Alt-Az target (:MA#)
    if (strcmp(cmd, "MA") == 0 || strcmp(cmd, "MS") == 0) {
        if (_motion.isEstopLatched()) {
            out.print("1ESTOP#");
            return;
        }
        const float az = _lxHasTargetAz ? _lxTargetAzDeg : _motion.getTargetAzDeg();
        const float el = _lxHasTargetEl ? _lxTargetElDeg : _motion.getTargetElDeg();
        if (_motion.gotoAngles(az, el, _lxSlewRateDegS)) {
            out.print('0');  // LX200: '0' means slew started with no error
        } else {
            out.print("1LIMIT#");
        }
        return;
    }

    // Stop all motion (:Q#)
    if (strcmp(cmd, "Q") == 0) {
        _motion.stopAll(false);
        return;
    }

    // Slew rate presets (:RS#, :RM#, :RC#, :RG#)
    if (strcmp(cmd, "RS") == 0) { _lxSlewRateDegS = DEFAULT_MAX_SPEED_DEG_S; return; }
    if (strcmp(cmd, "RM") == 0) { _lxSlewRateDegS = 6.0f; return; }
    if (strcmp(cmd, "RC") == 0) { _lxSlewRateDegS = 2.0f; return; }
    if (strcmp(cmd, "RG") == 0) { _lxSlewRateDegS = 0.5f; return; }

    // Manual directional jogs (:Mw#, :Me#, :Mn#, :Ms#)
    if (strcmp(cmd, "Mw") == 0) { _motion.jogAz(-1, _lxSlewRateDegS); return; }
    if (strcmp(cmd, "Me") == 0) { _motion.jogAz( 1, _lxSlewRateDegS); return; }
    if (strcmp(cmd, "Mn") == 0) { _motion.jogEl( 1, _lxSlewRateDegS); return; }
    if (strcmp(cmd, "Ms") == 0) { _motion.jogEl(-1, _lxSlewRateDegS); return; }

    // Stop directional jogs (:Qw#, :Qe#, :Qn#, :Qs#)
    if (strcmp(cmd, "Qw") == 0 || strcmp(cmd, "Qe") == 0) { _motion.stopAz(false); return; }
    if (strcmp(cmd, "Qn") == 0 || strcmp(cmd, "Qs") == 0) { _motion.stopEl(false); return; }

    // Identification helpers for Stellarium / ASCOM
    if (strcmp(cmd, "GVP") == 0) { out.printf("%s#", FW_NAME); return; }
    if (strcmp(cmd, "GVN") == 0) { out.printf("%s#", FW_VERSION); return; }
    if (strcmp(cmd, "U") == 0)   { return; }
}

// ============================================================================
// Formatting & Angle Parsing Helpers
// ============================================================================
float ProtocolServer::wrap0360(float azDeg) {
    float v = fmodf(azDeg, 360.0f);
    if (v < 0.0f) v += 360.0f;
    return v;
}

float ProtocolServer::formatReportAz(float azDeg, bool force0360) const {
    if (force0360 || AZ_REPORT_0_360) {
        return wrap0360(azDeg);
    }
    return azDeg;
}

bool ProtocolServer::parseLx200Angle(const char* s, float& outDeg) {
    if (s == nullptr || s[0] == '\0') return false;
    while (*s == ' ') s++;

    float sign = 1.0f;
    if (*s == '-') { sign = -1.0f; s++; }
    else if (*s == '+') { s++; }

    // Support decimal degrees (e.g. 45.25) OR sexagesimal (DD*MM:SS / DD\xDFMM:SS)
    char* endp = nullptr;
    const float deg = strtof(s, &endp);
    if (endp == s) return false;

    float min = 0.0f;
    float sec = 0.0f;

    if (*endp == '*' || static_cast<unsigned char>(*endp) == 0xDF || *endp == ':') {
        const char* pMin = endp + 1;
        char* endMin = nullptr;
        min = strtof(pMin, &endMin);
        if (endMin != pMin && (*endMin == ':' || *endMin == '\'')) {
            const char* pSec = endMin + 1;
            char* endSec = nullptr;
            sec = strtof(pSec, &endSec);
            if (endSec == pSec) sec = 0.0f;
        }
    }

    outDeg = sign * (fabsf(deg) + min / 60.0f + sec / 3600.0f);
    return true;
}

void ProtocolServer::formatLx200Az(float azDeg, char* buf, size_t len) {
    const float az = wrap0360(azDeg);
    const long totalSec = lroundf(az * 3600.0f) % (360L * 3600L);
    const int d = static_cast<int>(totalSec / 3600L);
    const int m = static_cast<int>((totalSec % 3600L) / 60L);
    const int s = static_cast<int>(totalSec % 60L);
    snprintf(buf, len, "%03d*%02d:%02d#", d, m, s);
}

void ProtocolServer::formatLx200Alt(float elDeg, char* buf, size_t len) {
    const char sign = (elDeg < 0.0f) ? '-' : '+';
    const long totalSec = lroundf(fabsf(elDeg) * 3600.0f);
    const int d = static_cast<int>(totalSec / 3600L);
    const int m = static_cast<int>((totalSec % 3600L) / 60L);
    const int s = static_cast<int>(totalSec % 60L);
    snprintf(buf, len, "%c%02d*%02d:%02d#", sign, d, m, s);
}

void ProtocolServer::trimWhitespace(char* s) {
    if (s == nullptr) return;
    size_t len = strlen(s);
    while (len > 0 && isspace(static_cast<unsigned char>(s[len - 1]))) {
        s[--len] = '\0';
    }
    char* start = s;
    while (*start != '\0' && isspace(static_cast<unsigned char>(*start))) {
        start++;
    }
    if (start != s) {
        memmove(s, start, strlen(start) + 1);
    }
}
