# Bill of Materials (BOM) — Motorized Az/El Heavy Mount

> Complete itemized hardware, bearings, belts, shafts, fasteners, electronics, wiring, and PETG filament BOM with **EU / Greece sourcing hints** and realistic EUR pricing (2025/2026 retail estimates, incl. VAT where noted).

**Estimated Total Build Cost (Option A — ESP32-S3 + TMC2209):** **`~€175 – €245`** *(excluding optional barbell counterweight plates, PSU mains plug, and dish/pier).*

---

## 1. Bearings, Shafts & Precision Mechanical Hardware

| Qty | Item | Exact Specification | Purpose / Location | EU / Greece Sourcing Hint | Est. EUR |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **4** | Tapered Roller Bearing | **`30205`** (`25 × 52 × 16.25 mm`, `C = 13 mm`) | 2× Azimuth + 2× Elevation (O-arrangement) | SKF / FAG / NSK bearing shop (e.g., Skroutz, e-bearings, Agelakis, local SKF distributor) | `€20–36` |
| **4** | Deep-Groove Ball Bearing | **`608-2RS`** (`8 × 22 × 7 mm`, rubber sealed) | 2× Az + 2× El intermediate shafts | Any skate/3D-printer shop or bearing supplier | `€4–8` |
| **1** | Azimuth Main Shaft Tube | Seamless steel tube **`Ø25 × 3 mm`**, **`L = 112 mm`** (ID `19 mm`, `v2.0` recessed for `30205` preload) | Azimuth spindle (cut square, deburr ends!) | Local steel yard (σίδερα), Leroy Merlin GR, or eBay.de cut-to-length | `€5–8` |
| **1** | Elevation Main Shaft Tube | Seamless steel tube **`Ø25 × 3 mm`**, **`L = 234 mm`** (`v3.0`, cheeks `X = ±70 mm`) | Elevation spindle across symmetric A-frame | Same 1 m steel tube stock (`€10–15` buys enough for both + spare) | `€6–10` |
| **2** | Intermediate Shaft Rod | Smooth steel rod **`Ø8 × 72 mm`** (h6 ground / silver steel) | Supports `96T` GT2 + `16T` HTD-3M pinions | 3D printer 8 mm smooth rod stock (cut to `72 mm`, grind flat for grub screw!) | `€5–8` |
| **2** | Counterweight Arm Rod | `Ø20–25 mm` steel tube or `M16/M20` threaded bar (`~400–500 mm`) | Inserts into `15_counterweight_arm_hub` (×2) | Leroy Merlin / hardware store | `€8–12` |
| **2–3** | Counterweight Plates | Standard `2.5 kg` or `5.0 kg` gym barbell plates (28–30 mm bore) | Static balance of dish payload (`7–10 kg` → `5 kg @ 360 mm`) | Decathlon GR, sports store, or second-hand | `€12–25` |

---

## 2. Belts & Aluminum Pinions (Exact 66.0:1 Drivetrain)

| Qty | Item | Exact Specification | Purpose | Sourcing Hint | Est. EUR |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **2** | Stage 1 GT2 Pinion | **`16T` GT2** Aluminum, `5 mm` bore, `6 mm` belt width | Direct on `17HS4401` D-shaft (`D_p = 10.19 mm`) | 3D printer store (Skroutz / Amazon.de / AliExpress) | `€4–6` |
| **2** | Stage 1 Closed Belt | **`240-2GT-6`** fiberglass-reinforced closed loop (`240 mm`, `120T`) | Motor `16T` → Intermediate `96T` (`C1 = 58.4 mm`) | Order **1 extra spare**! (Powge / Gates / Bando) | `€5–8` |
| **2** | Stage 2 HTD-3M Pinion | **`16T` HTD-3M** Aluminum, **`8 mm` bore**, **`15 mm` belt width** | On `Ø8 × 72 mm` intermediate shaft (`D_p = 15.28 mm`) | CNC/robotics supplier, AliExpress (Powge store), Amazon.de | `€10–16` |
| **2** | Stage 2 Closed Belt | **`600-3M-15`** HTD-3M fiberglass-reinforced (`600 mm`, `200T`, `15 mm` wide) | Intermediate `16T` → Bull `176T` (`C2 = 134.1 mm`) | Industrial belt shop (Optibelt / Continental / Powge / Beltingonline) | `€12–20` |

> **Tip:** Confirm the `16T HTD-3M` pinion has **`8 mm` bore** (NOT `5 mm` or `6.35 mm`!) and flange width **`≥ 16 mm`** to accept the full `15 mm` belt without rubbing.

---

## 3. Fasteners (Stainless A2-70 unless Grade 8.8 specified!)

> Buy in small 10–25 packs locally (e.g., *βίδες* specialist / Praktiker / Leroy Merlin GR / Screwfix EU / Amazon.de). **Always use Grade 8.8 (or 10.9) zinc/black-oxide steel for the M12 preload bolts — NOT stainless A2 (which galls under preload!).**

| Qty | Thread & Length | Type / Grade | Exact Location | Est. EUR |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **`M12 × 135 mm`** | Hex / SHCS, **Grade 8.8** | Azimuth main bearing axial preload bolt | `€2–3` |
| **1** | **`M12 × 255 mm`** (or threaded rod + 2 nuts) | **Grade 8.8** | Elevation main bearing axial preload across `X = ±68 mm` | `€3–5` |
| **2** | **`M12`** | Nyloc Locknut (DIN 985), Grade 8 | Preload locking (Az bottom pocket `Ø22.4 × 3.5` + El cheek) | `€1` |
| **4** | **`M12`** | Heavy Flat Washer (DIN 9021 / DIN 125) | Distributes preload across `30205` inner rings & steel tube | `€1` |
| **6** | **`M8 × 30–35 mm`** | SHCS / Hex, A2-70 (+ 6 Nyloc + 12 washers) | Universal Base Flange (`Ø136 mm` BCD) → Adapter A / B / C | `€4` |
| **4** | **`M10 × 35–45 mm`** | Hex, A2-70 (optional for Adapter B) | Heavy pier / surveyor flange (`Ø148 mm` BCD) | `€3` |
| **12** | **`M6 × 30–35 mm`** | SHCS (DIN 912), A2-70 (+ 12 Nyloc + 24 washers) | **`6× M6 @ Ø68 mm` BCD × 2 axes** (Bull pulley torque bolts!) | `€5` |
| **8–12** | **`M6 × 35–45 mm`** | SHCS, A2-70 (+ Nyloc + washers) | Yoke cheeks → Turret deck, rear brace, counterweight hubs, saddle | `€5` |
| **16** | **`M5 × 20–30 mm`** | SHCS, A2-70 (+ Nyloc + washers) | Legacy Meade `v2.1` Adapter A grid (`12× M5`, skip for `v3.0 Direct-Hub`!) + Mast collar clamp bolts | `€4` |
| — | **`M10 × 100 mm`** | Hex `DIN 933`, **Grade 8.8** (+ `DIN 125` + `DIN 9021` + `DIN 934`) | *Meade `v3.0 Direct-Hub` central Triple-Lock tie-rod (only if using Meade tripod!)* | `€2–3` |
| **8** | **`M4 × 16–20 mm`** | SHCS, A2-70 (+ washers) | Drive pod belt-tension slots, electronics box mounting | `€2` |
| **8** | **`M3 × 8–10 mm`** | SHCS (DIN 912), A2-70 | NEMA 17 `17HS4401` faceplate mounting (`4×` per motor) | `€1` |
| **12** | **`M3 × 10–16 mm`** | SHCS + nuts or **M3×5×4 brass heat-set inserts** | Lid `17`, limit switches, AS5600 mounts, OLED, PCB standoffs | `€3` |
| **1** | `1/4"-20` / `3/8"-16` / `5/8"-11` | Camera / surveyor threaded bolt or insert | Center tripod stud for Adapter A (`1/4"-20`) or B (`3/8"` / `5/8"`) | `€3–6` |

---

## 4. Motors, Electronics & Sensors (Option A — Recommended)

| Qty | Item | Exact Specification | Notes / Sourcing Hint | Est. EUR |
| :---: | :--- | :--- | :--- | :---: |
| **2** | Stepper Motor | **`17HS4401` NEMA 17** (`42 × 42 × 40 mm`, `1.7 A`, `0.42 N·m`, `1.8°`) | Must verify coil resistance `~1.5 Ω`! (AliExpress / Amazon.de / Skroutz) | `€18–26` |
| **1** | MCU Dev Board | **`ESP32-S3-DevKitC-1`** (N8R2 or N16R8, USB-C) | Dual hardware I2C (`Wire` + `Wire1`) + UART | `€8–12` |
| **2** | Stepper Driver | **`TMC2209` v1.2 / v2.0** (BigTreeTech / FYSETC) + heatsinks | **Single-wire UART**, `1.2 A` run / `0.55 A` hold | `€12–18` |
| **1** | Power Supply | **`24 V DC / 5 A` (`120 W`)** enclosed metal PSU (Mean Well `LRS-150-24` ideal) | Reliable EU safety compliance! | `€18–28` |
| **1** | Buck Converter | **`24 V → 5 V / 3 A`** DC-DC step-down (e.g., LM2596 / MP1584 / Pololu) | Verify output **`5.0 V`** with DMM before connecting ESP32! | `€3–6` |
| **1** | E-Stop Button | Latching Mushroom Pushbutton, **2× NC contacts**, `≥ 10 A DC` | 1× NC breaks `+24 V` motor bus; 1× NC feeds `GPIO21` sense | `€6–10` |
| **2** | Magnetic Encoder | **`AS5600`** 12-bit I2C breakout (`0x36`) **+ Ø6×2.5 mm diametric N52 magnet** | **MUST be diametrically magnetized** (NOT axial!) | `€5–9` |
| **1** | OLED Display | **`SSD1306` 0.96"** I2C `128 × 64` (`0x3C`, `3.3 V`) | Shares `I2C0` with Az AS5600 | `€3–5` |
| **3** | Limit Switches | Microswitches (`SPDT`, wire **COM + NC**), small lever | `AZ_HOME`, `EL_MIN`, `EL_MAX` | `€3–5` |
| **2** | Bulk Capacitors | **`100 µF / 35 V` low-ESR electrolytic** | Solder directly across `VM–GND` on EACH TMC2209! | `€1` |
| **1** | Resistor | **`1 kΩ` ¼ W** metal-film | Shared UART `TX` (`GPIO17`) → `PDN_UART` bus | `€0.2` |
| **1** | Inline Fuse | **`5 A` fast-blow blade/glass fuse** + holder | On `+24 V` PSU output before E-Stop | `€2` |
| **1** | Cooling Fan | `40 × 40 × 10 mm` `24 V` (or `5 V`) quiet fan | Airflow across TMC2209 heatsinks inside enclosure `16` | `€3–5` |

### Optional Option B — External Drivers Upgrade
| Qty | Item | Notes | Est. EUR |
| :---: | :--- | :--- | :---: |
| **2** | **`DM542T`** (StepperOnline) **or `TB6600`** | Best upgrade if using `36 V` PSU or NEMA 23 swap | `€40–60` (`DM542T`) / `€18–28` (`TB6600`) |
| **1** | **`74AHCT125`** DIP-14 (or 6-ch 5V buffer) | Converts ESP32 `3.3 V` → solid `5.0 V` opto LED drive | `€1–2` |
| *(opt)* | **`Festo CMMO-ST-C5-1-LKP`** | **Only** if already owned as free lab surplus! | `~€400–800+` new |

---

## 5. Connectors, Cable & Consumables

| Qty | Item | Specification | Purpose | Est. EUR |
| :---: | :--- | :--- | :--- | :---: |
| **1 set** | **`GX16-4`** aviation plug + panel socket | 4-pin, `5 A` rated | Elevation motor umbilical | `€3–5` |
| **1 set** | **`GX16-6`** aviation plug + panel socket | 6-pin, `5 A` rated | Elevation `AS5600` (`I2C1`) + `EL_MIN/MAX` umbilical | `€4–6` |
| **3 m** | Power wire | **`16 AWG`** silicone red/black | PSU → E-Stop → Buck / TMC2209 `VM` | `€4` |
| **3 m** | Motor cable | **`20 AWG` 4-core shielded** | Az motor + El `GX16-4` umbilical | `€5–8` |
| **2 m** | Sensor cable | **`24 AWG` 6-core shielded** | El `AS5600` + limits (`GX16-6`) | `€4–6` |
| **2–3 m** | Signal hookup | `22–24 AWG` flexible | Internal enclosure `16` wiring | `€2–3` |
| **1 pack** | Zip ties, heat-shrink, ferrules | Assorted + cable glands (`PG7`/`PG9`) | Strain relief & clean weatherproofing | `€6` |
| **1 tube** | Medium Threadlocker | **Loctite 243 (blue)** | All metal-to-metal bolts (`M3` grub screws, `M12`, `M6`, `M8`) | `€8` |
| **1 tub** | Bearing Grease | NLGI #2 lithium complex | Lightly pack `30205` rollers before preload | `€5` |
| **1** | **Cyanoacrylate + 2-part Epoxy** | Gel CA / Araldite | Glue diametric magnets concentric to shaft ends | `€5` |

---

## 6. 3D Printing Filament (PETG — NO PLA!)

| Qty | Material | Color Recommendation | Est. Usage (all 18 parts) | Est. EUR |
| :---: | :--- | :--- | :---: | :---: |
| **2–3 spools** | **`1.75 mm` PETG** (`1 kg` spools) | **Light Gray / White / Silver** (reflects sun in Greece/EU summer!) | **`~1.85 – 2.25 kg`** (incl. gauge & ~10% supports/brim) | `€36–55` |

> **Why Light-Colored PETG:** Outdoor black PETG in direct `35°C` Mediterranean sun reaches `55–60°C` before the motor even turns on! Light gray or white PETG keeps solar heating minimal and protects the `T_g = 80°C` thermal margin.

---

*Related Docs:* [ENGINEERING_ANALYSIS.md](./ENGINEERING_ANALYSIS.md) · [ASSEMBLY_GUIDE.md](./ASSEMBLY_GUIDE.md) · [WIRING_AND_DRIVERS.md](./WIRING_AND_DRIVERS.md) · [PRINTING_GUIDE.md](./PRINTING_GUIDE.md)
