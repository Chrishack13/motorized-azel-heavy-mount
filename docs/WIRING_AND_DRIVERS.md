# Wiring & Drivers Manual — Option A (TMC2209) & Option B (External)

> Exact ESP32-S3 pinout, `17HS4401` coil identification, single-wire UART setup, dual-I2C `AS5600` calibration, `GX16-4`/`GX16-6` umbilical pinouts, grounding/shielding rules, and an honest engineering comparison of `TMC2209` vs `DM542T` / `TB6600` / `Festo CMMO-ST`.

---

## 1. Complete ESP32-S3 Pinout (Locked Contract)

| Function | ESP32-S3 GPIO | Direction / Mode | Connected To | Notes |
| :--- | :---: | :---: | :--- | :--- |
| **Azimuth STEP** | **`GPIO4`** | Output | TMC2209 #1 / Driver `STEP` | Active rising edge |
| **Azimuth DIR** | **`GPIO5`** | Output | TMC2209 #1 / Driver `DIR` | Invert in firmware if CW/CCW reversed |
| **Azimuth EN** | **`GPIO6`** | Output | TMC2209 #1 / Driver `EN` | Active **LOW** (LOW = energized) |
| **Elevation STEP** | **`GPIO7`** | Output | TMC2209 #2 / Driver `STEP` | Active rising edge |
| **Elevation DIR** | **`GPIO15`** | Output | TMC2209 #2 / Driver `DIR` | Invert in firmware if UP/DOWN reversed |
| **Elevation EN** | **`GPIO16`** | Output | TMC2209 #2 / Driver `EN` | Active **LOW** |
| **TMC UART TX** | **`GPIO17`** | Output (115200 bps) | **`1 kΩ` resistor** → shared `PDN_UART` | Az addr `0`, El addr `1` *(Option A only)* |
| **TMC UART RX** | **`GPIO18`** | Input (115200 bps) | Direct to shared `PDN_UART` | Reads driver status/thermal flags |
| **I2C0 SDA (`Wire`)** | **`GPIO8`** | I2C Bidir | Az `AS5600` (`0x36`) + `SSD1306` (`0x3C`) | Fixed base bus (`3.3 V`) |
| **I2C0 SCL (`Wire`)** | **`GPIO9`** | I2C Clock | Az `AS5600` (`0x36`) + `SSD1306` (`0x3C`) | `400 kHz` max (`100 kHz` if noisy) |
| **I2C1 SDA (`Wire1`)** | **`GPIO10`** | I2C Bidir | El `AS5600` (`0x36`) via `GX16-6` Pin 3 | Separate bus — **no I2C mux needed!** |
| **I2C1 SCL (`Wire1`)** | **`GPIO11`** | I2C Clock | El `AS5600` (`0x36`) via `GX16-6` Pin 4 | Keep cable `≤ 0.8 m`, shielded! |
| **Azimuth Home** | **`GPIO12`** | Input (`PULLUP`) | `AZ_HOME` **NC** switch → GND | Fail-safe: broken wire = triggered! |
| **Elevation Min** | **`GPIO13`** | Input (`PULLUP`) | `EL_MIN` **NC** switch → GND | Via `GX16-6` Pin 5 |
| **Elevation Max** | **`GPIO14`** | Input (`PULLUP`) | `EL_MAX` **NC** switch → GND | Via `GX16-6` Pin 6 |
| **E-Stop Sense** | **`GPIO21`** | Input (`PULLUP`) | E-Stop Aux **NC** contact → GND | Signals firmware to halt & reset homing |

---

## 2. Option A — ESP32-S3 + Dual TMC2209 UART (Recommended!)

![Option A Wiring Schematic — ESP32-S3 + Dual TMC2209](../media/diagrams/wiring_schematic_esp32_tmc2209.png)

### Power Bus Setup
1. **AC Mains (`230 V` EU):** Connect `L`, `N`, and **`PE` (protective earth)** to the `24 V / 5 A` PSU (`LRS-150-24`). Strain-relieve mains cable thoroughly.
2. **Inline Fuse + NC E-Stop:** Route PSU `+24 V` through a **`5 A` fast-blow fuse** → **NC E-Stop latching mushroom switch** (`≥ 10 A DC`) → TMC2209 `VM` bus (`16 AWG`).
3. **Buck Converter (`24 V → 5 V / 3 A`):** **Adjust the trimpot with a multimeter to `5.00 V` BEFORE plugging into the ESP32-S3!** Connect to ESP32 `5V` pin and star `GND`.
4. **Decoupling Caps (Mandatory!):** Solder **`100 µF / 35 V` low-ESR electrolytic capacitors** DIRECTLY across `VM` and `GND` pins at **each** TMC2209 module to suppress inductive back-EMF spikes.

### Single-Wire UART Address Strapping (`115200 bps`)
- Connect **`GPIO17` (TX) → `1 kΩ` ¼ W resistor → junction node**.
- Connect **`GPIO18` (RX) → same junction node**.
- Branch the junction node directly to `PDN_UART` on **both** TMC2209 modules:
  - **TMC2209 #1 (Azimuth, Address `0`):** `MS1 = GND`, `MS2 = GND`
  - **TMC2209 #2 (Elevation, Address `1`):** `MS1 = 3.3 V`, `MS2 = GND`
- Firmware thermal-guard settings:
  - **`I_run = 1200 mA` RMS** (`1.20 A`) → motor case **`≤ 52°C`** @ `25°C` ambient!
  - **`I_hold = 550 mA` RMS** (`0.55 A`) after `500 ms` idle → motor case **`~30°C`**.
  - **Microstepping:** `1/16` (`211,200 µsteps/rev`, `6.14 arcsec/µstep`), StealthChop enabled for silent operation (or SpreadCycle for maximum torque at high wind).

> **Safety Warning:** **Never unplug a motor or `GX16-4` plug while `24 V` is ON!** Inductive flyback instantly destroys TMC2209 output MOSFETs.

---

## 3. Option B — External Industrial Drivers (`DM542T` / `TB6600` / `Festo CMMO-ST`)

![Option B Wiring Schematic — External Drivers](../media/diagrams/wiring_schematic_external_drivers.png)

Because ESP32-S3 outputs `3.3 V` CMOS and industrial driver optocouplers expect **`5.0 V` at `7–16 mA`**, add a **`74AHCT125`** (5V unidirectional CMOS buffer) or NPN open-collector stage between `GPIO4/5/6/7/15/16` and the driver `PUL / DIR / ENA` inputs. **Do not** drive industrial optos directly with `3.3 V` GPIO — missed steps and random direction flips will result!

### DIP Switch Reference (`DM542T` — Recommended Upgrade)
- **Peak/RMS Current (`SW1–SW3`):** Select **`1.0–1.5 A` RMS** (do **NOT** exceed `1.2 A` RMS continuous on `17HS4401` mounted on PETG!).
- **Auto Idle Current (`SW4`):** **`ON`** (reduces idle holding current to 50% automatically — huge thermal win!).
- **Microstepping (`SW5–SW8`):** **`3200 pulses/rev`** (`1/16` microstepping) to match exact `211,200 µsteps/rev` calibration.

### `TB6600` Notes (Fallback Only)
- If you already own `TB6600` modules, wire `PUL+/DIR+/ENA+` to `+5 V` and sink `PUL-/DIR-/ENA-` via `74AHCT125`/NPN. Set `1/16` (`3200 ppr`), `1.0–1.5 A`. Expect louder motor whine and more low-speed resonance than `TMC2209` or `DM542T`.

### Honest Note on `Festo CMMO-ST-C5-1-LKP`
| Criterion | `TMC2209 UART` (×2) | `DM542T` (×2) | `TB6600` (×2) | `Festo CMMO-ST` (×2) |
| :--- | :---: | :---: | :---: | :---: |
| **Approx. Cost (Pair)** | **`€12–18`** | `€40–60` | `€18–28` | **`€400–800+`** *(new)* |
| **Fits Box `16`** | **YES** | No (external DIN) | No (external) | No (external DIN cabinet) |
| **Software Thermal Guard** | **YES (UART `1.2 / 0.55 A`)** | SW4 50% auto | Manual only | FCT closed-loop config |
| **Setup Complexity** | **Low** | Low–Med | Low | **High** (PC **FCT** tool + `24 V` HTL or `5 V` RS422 check!) |
| **Verdict** | **BEST CHOICE for this mount** | Best upgrade (`36 V` / NEMA 23) | Only if free/owned | **OVERKILL** — use ONLY if free lab surplus with matching Festo closed-loop motors! |

---

## 4. `17HS4401` Stepper Coil Identification (NEVER Trust Wire Colors!)

Manufacturers routinely swap red/blue/green/black/yellow wire ordering! Before connecting ANY motor to a driver:

1. Disconnect the motor from everything and set your multimeter to **Ω (200 Ω range)**.
2. Probe pairs of the 4 leads:
   - **Same coil (`1A–1B`):** **`~1.5 Ω` (±15%)** (continuity beep!)
   - **Different coils:** **`∞` / OL** (open circuit!)
3. **Label Pair 1 = `Coil A (A+/A-)`** and **Pair 2 = `Coil B (B+/B-)`** with tape immediately.
4. *Backup hand test:* Short two wires together and spin the shaft — strong cogging resistance confirms a matched coil pair.
5. **Reversing axis direction:** Swap **either** `A+ ↔ A-` (power OFF!) **or** toggle `invert_dir` in firmware — never swap across coils!

---

## 5. `GX16-4` & `GX16-6` Umbilical Connector Pinouts

### `GX16-4` — Elevation Motor (`20 AWG` Shielded, `≤ 5 A`)
| Pin | Signal | Wire Spec | Notes |
| :---: | :--- | :---: | :--- |
| **`1`** | El Motor **Coil A+ (`1A`)** | `20 AWG` | Verified `~1.5 Ω` with Pin 2 |
| **`2`** | El Motor **Coil A- (`1B`)** | `20 AWG` | Twist tightly with Pin 1 |
| **`3`** | El Motor **Coil B+ (`2A`)** | `20 AWG` | Verified `~1.5 Ω` with Pin 4 |
| **`4`** | El Motor **Coil B- (`2B`)** | `20 AWG` | Twist tightly with Pin 3 |
| **Shell** | Cable Drain Shield | — | Connect at **enclosure end ONLY** (prevents ground loops!) |

### `GX16-6` — Elevation Sensors & Limits (`24 AWG` Shielded)
| Pin | Signal | ESP32-S3 GPIO | Notes |
| :---: | :--- | :---: | :--- |
| **`1`** | **`+3.3 V`** | `3V3` rail | Powers El `AS5600` (check voltage drop `< 0.1 V`!) |
| **`2`** | **`GND`** | Star `GND` | Common return for `AS5600` + both limit switches |
| **`3`** | **`I2C1 SDA`** | **`GPIO10`** (`Wire1`) | Twist w/ GND or keep shield drain grounded |
| **`4`** | **`I2C1 SCL`** | **`GPIO11`** (`Wire1`) | Add `4.7 kΩ` pull-ups to `3.3 V` if run `> 0.6 m` |
| **`5`** | **`EL_MIN` (NC)** | **`GPIO13`** | Normally Closed switch to Pin 2 (`GND`) |
| **`6`** | **`EL_MAX` (NC)** | **`GPIO14`** | Normally Closed switch to Pin 2 (`GND`) |

> **Routing Tip:** Route `GX16-4` (PWM motor power) and `GX16-6` (I2C sensor bus) **on opposite sides of the yoke cheek** or separated by **`≥ 30 mm`**! Never zip-tie motor phase leads parallel to I2C `SDA/SCL` — stepper chopper PWM (`20–40 kHz`) causes I2C NACKs and encoder glitches.

---

## 6. Dual-I2C `AS5600` Magnet Air-Gap & Diagnostics

1. **Use DIAMETRICALLY magnetized `Ø6 × 2.5 mm` N52 magnets ONLY!** (Axial magnets look identical, spin forever, and report constant stuck angles — test by laying two magnets on a table: diametric magnets align **side-by-side**, NOT end-to-end!).
2. Glue magnet **dead concentric** (`< 0.3 mm` eccentricity) on the rear/end of the main `Az` and `El` shaft axes.
3. **Target Axial Air Gap: `0.5 – 2.0 mm`** (sweet spot **`1.0 – 1.2 mm`**) between magnet face and top of the `AS5600` IC package.
4. Read the `AS5600` **`STATUS` register (`0x0B`)** and **`AGC` register (`0x1A`)** over I2C during commissioning:
   - `MD = 1` (bit 5): Magnet **Detected**!
   - `ML = 0` (bit 4): Magnet NOT too weak (if `1`, move magnet closer).
   - `MH = 0` (bit 3): Magnet NOT too strong (if `1`, increase gap slightly).
   - `AGC` (0–255 at 3.3 V → actually 0–128): Target **`40–90`** right in the middle of the linear range!

---

## 7. Grounding, Shielding & Outdoor Protection

- **Single-Point Star Ground:** Tie PSU `0V`, Buck `GND`, ESP32 `GND`, Driver `GND`, and limit-switch returns at **one** terminal block inside `16_electronics_enclosure_body`.
- **Shield Drain Rule:** Connect braided cable shields to Star `GND`/PE at the **enclosure end ONLY** — leave the motor/sensor end floating & insulated with heat-shrink.
- **Outdoor Condensation:** Use a tiny silica-gel desiccant packet inside enclosure `16`, orient cable glands **facing DOWN** (drip loop!), and add a small breathable membrane vent if mounted permanently outdoors.

---

*Related Docs:* [ENGINEERING_ANALYSIS.md](./ENGINEERING_ANALYSIS.md) · [BOM.md](./BOM.md) · [ASSEMBLY_GUIDE.md](./ASSEMBLY_GUIDE.md) · [PRINTING_GUIDE.md](./PRINTING_GUIDE.md)
