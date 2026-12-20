# Motorized Az/El Heavy Mount — ESP32-S3 Closed-Loop Firmware

PlatformIO C++17 firmware for a heavy-duty **66.0 : 1** dual-stage belt-driven Azimuth/Elevation antenna and telescope mount using **ESP32-S3 DevKitC-1** (with an **ESP32-WROOM-32** fallback), dual **AS5600** magnetic encoders on separate hardware I2C buses (zero mux), fail-safe **NC** limit/E-Stop switches, an **SSD1306** live OLED dashboard, a dark-mode Web UI with polar skyplot, and simultaneous tracking protocol servers.

---

## 1. Kinematics & Mechanical Summary

| Parameter | Value |
|---|---|
| Stage 1 belt ratio (GT2) | `16T → 96T` (`6.0 : 1`) |
| Stage 2 belt ratio (HTD-3M) | `16T → 176T` (`11.0 : 1`) |
| **Total gear ratio (both axes)** | **`66.0 : 1` exact** |
| Motors | `2× NEMA 17 17HS4401` (`1.8°`, 200 full steps/rev) |
| Microstepping | `1/16` (`3,200 µsteps/rev` motor shaft) |
| Output resolution | `211,200 µsteps/rev` = **`586.6667 µsteps/deg`** = **`6.136 arcsec/µstep`** |
| Speed limits | Theoretical `27.3 °/s`, safe default cap **`12.0 °/s`**, accel `10.0 °/s²` |
| Soft limits | Az `-185.0° .. +185.0°`, El `-2.0° .. +92.0°` |
| Zenith Wind-Stow Park | `Az = 0.0°`, `El = +90.0°` |
| Slip alarm threshold | `0.75°` (debounced `400 ms`) |

**Power Architecture:** `24 V DC 5 A PSU` → Latching **NC E-Stop** → 24 V motor bus + `24 V → 5 V 3 A` buck converter (logic/ESP32-S3/OLED/encoders).

---

## 2. Pinout & Umbilical Wiring (ESP32-S3 DevKitC-1)

| Signal | GPIO | Notes |
|---|---|---|
| `AZ_STEP` / `AZ_DIR` / `AZ_EN` | `4` / `5` / `6` | Azimuth driver (enable active LOW) |
| `EL_STEP` / `EL_DIR` / `EL_EN` | `7` / `15` / `16` | Elevation driver via umbilical |
| `TMC_UART_TX` / `TMC_UART_RX` | `17` / `18` | Half-duplex 115200 baud (`1 kΩ` series resistor on TX!) |
| `I2C0_SDA` / `I2C0_SCL` (`Wire`) | `8` / `9` | Az AS5600 (`0x36`) + SSD1306 128×64 OLED (`0x3C`) |
| `I2C1_SDA` / `I2C1_SCL` (`Wire1`) | `10` / `11` | El AS5600 (`0x36`) — zero I2C multiplexer needed! |
| `AZ_HOME` | `12` | NC switch to GND (`INPUT_PULLUP`, active HIGH) |
| `EL_MIN` / `EL_MAX` | `13` / `14` | NC switches to GND (`INPUT_PULLUP`, active HIGH) |
| `ESTOP_SENSE` | `21` | NC E-Stop auxiliary contact to GND (active HIGH trips latch) |

**Umbilical Connectors:**
- **`GX16-4`** → Elevation stepper motor (`A+`, `A-`, `B+`, `B-`).
- **`GX16-6`** → Elevation AS5600 (`3V3`, `GND`, `SDA`, `SCL`) + Elevation NC limit switches (`EL_MIN`, `EL_MAX`).

---

## 3. Flashing with PlatformIO

Three build environments are included in `platformio.ini`:

```bash
# 1. Primary: ESP32-S3 + TMC2209 UART (1.2 A run / 0.55 A idle hold)
pio run -e esp32s3_tmc2209 -t upload

# 2. External STEP/DIR: ESP32-S3 + DM542T / TB6600 / Festo CMMO-ST
pio run -e esp32s3_external_stepdir -t upload

# 3. Fallback: ESP32-WROOM-32 (MKS DLC32 v2.1 class) + TMC2209 UART
pio run -e esp32_wroom_tmc2209 -t upload
```

Serial monitor:
```bash
pio device monitor -b 115200
```

> **ESP32-S3 USB Port Note:** Plug into the **UART** port by default. If you prefer the native **USB** port, uncomment `-DARDUINO_USB_MODE=1` and `-DARDUINO_USB_CDC_ON_BOOT=1` in `platformio.ini`.

---

## 4. Driver Setup

### Mode A — TMC2209 UART (`esp32s3_tmc2209`)
- Wire `GPIO17 (TX)` through a **`1 kΩ` resistor** to `PDN_UART`, and connect `GPIO18 (RX)` directly to `PDN_UART` on both drivers.
- Set UART slave addresses with the `MS1 / MS2` pins:
  - **Azimuth (`AZ_TMC_ADDR = 0`)**: `MS1 = LOW`, `MS2 = LOW`
  - **Elevation (`EL_TMC_ADDR = 1`)**: `MS1 = HIGH`, `MS2 = LOW`
- No manual `Vref` potentiometer tuning is required (`I_scale_analog(false)`).
- **PETG Thermal Protection:** Firmware automatically runs at **`1200 mA` RMS** while moving and drops to **`550 mA` RMS** after `1.5 s` idle so the NEMA 17 steppers stay **≤ 52 °C** on PETG-printed brackets.
- Check `[TMC] UART Az: OK | El: OK` on the serial boot log and Web UI.

### Mode B — External Industrial STEP/DIR (`esp32s3_external_stepdir`)
Works directly with **DM542T**, **TB6600**, or **Festo CMMO-ST** (Pulse/Dir mode):
- No `TMCStepper` library or UART wiring is needed.
- Pulse width is automatically widened to **`10 µs`** (meets DM542T ≥2.5 µs, TB6600 ≥2.2–5 µs, and CMMO-ST ≥5 µs).
- **DIP switches / driver config:**
  - Set microstepping to **`1/16`** (`3200 pulses/rev`) to keep the exact `586.6667 µsteps/deg` calibration.
  - Set run current to **`1.2 A RMS`** (approx. `1.5–1.7 A` peak on TB6600/DM542T) and enable auto half-current hold if supported by your driver.
  - For Festo CMMO-ST / 24 V industrial opto inputs, use an appropriate NPN/level-shifter transistor stage (do **not** feed 24 V back into ESP32-S3 GPIOs!).

---

## 5. AS5600 Magnetic Encoder Alignment & Calibration

1. Use **diametrically magnetized** magnets (e.g., `6 × 2.5 mm` N35/N52 diametric disc) centered on the output Az/El shaft within **±0.5 mm** radially and **`0.5 – 2.5 mm`** axial gap from the AS5600 IC.
2. Check status on the OLED / Web UI (`ENC: OK / OK`):
   - `OK` — magnet healthy (`MD=1, ML=0, MH=0`).
   - `NO_DEV` — I2C wiring / pull-ups / GX16-6 contact issue.
   - `NO_MAG` — magnet missing or too far (>3 mm).
   - `WEAK` — move magnet slightly closer (check `AGC` value; ideal is ~`80–160`).
   - `STRONG` — move magnet slightly farther away.
3. **Zero Calibration:**
   - Manually align the mount to true **North (`Az = 0°`)** and **Horizon (`El = 0°`)**.
   - Click **`Zero Both`** in the Web UI (or `POST /api/zero?axis=both`).
   - Offsets are saved permanently in ESP32 NVS (`Preferences`).
4. **Closed-Loop Slip Detection:**
   - If mechanical slip exceeds **`0.75°`** for `>400 ms`, the controller raises a **SLIP ALARM** on the OLED, Web UI, and polar skyplot.
   - Enable **`Auto-Sync Slip (Idle)`** in the Web UI if you want the mount to auto-resync stepper steps to the AS5600 when idle after a bump or wind gust.

---

## 6. Connecting Tracking Software

By default the controller starts a WiFi Access Point:
- **SSID:** `AzEl-HeavyMount` | **Password:** `tracking123`
- **Web UI:** `http://192.168.4.1` (or `http://azel-mount.local`)
- *(Optional)* Set `WIFI_STA_SSID` / `WIFI_STA_PASS` in `include/config.h` to join your home router with automatic AP fallback.

### A) Gpredict / SatDump / MeteorTrack — Hamlib `rotctld` (`TCP 4533`)
- Protocol: **Hamlib `rotctld`** (or EasyComm II / Yaesu GS-232B — all accepted on port `4533`!)
- Host: `<mount-ip>` (e.g., `192.168.4.1`)
- Port: **`4533`**
- Supported commands:
  - **rotctld:** `p`, `P <az> <el>`, `S`, `K`, `R`, `q`, `_` (plus `\get_pos`, `\set_pos`, `\stop`, `\park`, `\reset`, `\get_info`)
  - **EasyComm II:** `AZ`, `EL`, `SA`, `SE`, `VE`, `RESET`, `PARK`, `STOP`
  - **Yaesu GS-232B:** `C`, `C2`, `Wxxx yyy`, `Mxxx`, `S`, `A`, `E`

### B) Stellarium — Meade `LX200` (`TCP 4030`)
1. Enable plugin **Telescope Control** in Stellarium (`F2` → Plugins).
2. Add a new telescope:
   - **Controlled by:** `Stellarium, directly through a serial port` → or **External / TCP** using a virtual TCP bridge (or **Meade LX200 (compatible)** over TCP `<mount-ip>:4030`).
   - Host: `<mount-ip>`, Port: **`4030`**
   - Coordinate system: **Alt-Az** (`:GA#`, `:GZ#`, `:Sa#`, `:Sz#`, `:MA#`, `:Q#`, `:RS#/:RM#/:RC#/:RG#`, `:Mw#/:Me#/:Mn#/:Ms#`, `:Qw#/:Qe#/:Qn#/:Qs#`).

### C) USB Serial (`115200 baud`)
Auto-detects **LX200** (`:...#`), **Hamlib `rotctld`**, **EasyComm II**, and **Yaesu GS-232B** directly over USB.

---

## 7. REST API Reference

| Endpoint | Method | Parameters | Description |
|---|---|---|---|
| `/api/status` | `GET` | — | Full JSON telemetry (angles, encoders, slip, currents, switches, IP) |
| `/api/goto` | `POST` | `az`, `el`, `speed` (opt) | Slew to target Az/El |
| `/api/park` | `POST` | — | Wind-stow park to Zenith (`Az=0°, El=90°`) |
| `/api/stop` | `POST` | `hard=0\|1` (opt) | Soft decelerate or immediate hard stop |
| `/api/home` | `POST` | `axis=both\|az\|el` | Run non-blocking NC switch homing |
| `/api/zero` | `POST` | `axis=both\|az\|el`, `azRef`, `elRef` | Save AS5600 zero offsets to NVS |
| `/api/jog` | `POST` | `axis=az\|el`, `dir=-1\|0\|1`, `speed` | Hold-to-jog control |
| `/api/reset` | `POST` | — | Clear slip alarms & latched E-Stop (if released) |
| `/api/config` | `POST` | `backlash`, `autoSync`, `speed`, `slipTh` | Runtime settings |
