# Heavy-Duty 2-Axis Motorized Az/El GoTo Mount — `66.0:1` Dual-Stage Belt Drive

[![Interactive 3D Simulator](https://img.shields.io/badge/3D%20Simulator-Live%20GitHub%20Pages-38bdf8?style=for-the-badge&logo=three.js&logoColor=white)](https://chrishack13.github.io/motorized-azel-heavy-mount/)
[![OpenSCAD](https://img.shields.io/badge/CAD-OpenSCAD%20Parametric-f97316?style=for-the-badge)](cad/mount_showcase.scad)
[![3D Printable](https://img.shields.io/badge/3D%20Print-18%20Ender%203%20V2%20PETG%20STLs-22c55e?style=for-the-badge)](stl/printed_parts)
[![Firmware](https://img.shields.io/badge/Firmware-ESP32--S3%20%7C%20TMC2209%20%7C%20AS5600-a855f7?style=for-the-badge)](firmware)
[![Upstream Tripod](https://img.shields.io/badge/Meade%20Tripod-v3.0%20Direct--Hub-0ea5e9?style=for-the-badge)](https://github.com/Chrishack13/meade-infinity70-modular-mount)
[![License: MIT](https://img.shields.io/badge/License-MIT-94a3b8?style=for-the-badge)](LICENSE)

![Heavy-Duty Motorized Az/El Mount Showcase Banner](media/renders/showcase_banner.png)

> **Launch the interactive 3D kinematics simulator:** **[chrishack13.github.io/motorized-azel-heavy-mount](https://chrishack13.github.io/motorized-azel-heavy-mount/)** — orbit the full assembly in Three.js, switch live between **Heavy Steel Pier (`1.0 m` dish)** and **Meade Infinity 70 Tripod (`v3.0 Direct-Hub`, no Y-fork!)**, swap payloads (**`1.0 m` offset parabolic dish** vs **Meade 70 mm refractor** vs **bare saddle**), drag the **Exploded Assembly slider (`0–100%`)**, simulate wind torque up to `50 km/h`, and replay a live `85°` **METEOR-M2-4** orbital pass!

*(Built as a dedicated heavy-duty motorized companion repository integrating natively with [`Chrishack13/meade-infinity70-modular-mount`](https://github.com/Chrishack13/meade-infinity70-modular-mount) — the **`v3.0 Direct-Hub Triple-Lock`** base bolts straight onto `04_az_base_housing` via `6× M8×30` with **no extra adapter and no Y-fork!** — plus [`Chrishack13/MeteorTrack`](https://github.com/Chrishack13/MeteorTrack), **Gpredict**, **SatDump**, and **Stellarium**.)*

---

## Live `METEOR-M2-4` `85°` Pass Tracking Telemetry

![Live Az/El Tracking Simulation GIF](media/azel_live_tracking.gif)

---

## Why This Design Is Built for Real Printing — Not Just Concept Renders

Every mechanical, thermal, and structural choice in this repository solves a real failure mode seen on typical 3D-printed satellite/telescope mounts:

| Engineering Choice | Typical Hobbyist Failure | This Mount's Solution (`motorized-azel-heavy-mount`) |
| :--- | :--- | :--- |
| **`v2.0` 3D Boolean Collision Audit** | Untested `v1` renders can hide subtle clashes | **`32/32 = 0.00 mm³` EXACT (`trimesh` + `manifold3d`)** across all belt corridors, `360°` Az sweep & 16 `Az×El` poses |
| **Power Transmission** | Printed PETG gears (`0.5–1.5°` backlash, stripped teeth in wind), chains (polygon vibration), or plastic worms (stick-slip & wear) | **Exact `66.0:1` Dual-Stage Zero-Backlash Belt Drive** (`16T→96T` GT2 `6 mm` + `16T→176T` HTD-3M `15 mm`) — `< 0.03°` backlash, **`~78 N·m/deg`** stiffness, shared spare parts across both axes |
| **Main Pivot Bearings** | `608` skate bearings or printed BB races (creep, radial play, chatter in telescope eyepieces) | **`4× 30205` Tapered Roller Bearings (`25×52×16.25 mm`)** in **back-to-back O-arrangement** on `Ø25×3 mm` steel tube with **`M12` Grade 8.8 preload** — zero axial/radial play |
| **Base Mounting & `1.0 m` Dish Wind Load** | Bolting a `1.0 m` dish (~8–10 kg + counterweights) directly onto a lightweight camera/Meade tripod | **Universal `Ø162 mm` (`6× M8`) bottom flange** — bolts **directly** onto **Meade `v3.0 Direct-Hub`** (**`≤ 5 kg`**, no extra adapter!), **Adapter B** (Heavy Steel Pier, **`1.0 m` dish rated**), **Adapter C** (`Ø48–50 mm` steel mast), or legacy **Adapter A** (`v2.1` Y-fork) |
| **Motor Thermal Survival on PETG** | Running `17HS4401` at full rated `1.7 A` RMS (`~86°C` case temp > PETG `T_g = 80°C` → frame slump!) | **Thermal-guarded `TMC2209` UART (`1.2 A` run / `0.55 A` hold)** keeping motor case **`≤ 52°C`**, plus optional external `DM542T`/`TB6600`/`Festo CMMO-ST` wiring schematic |
| **Zenith `90°` Counterweight Clearance** | Rear counterweight slams into azimuth deck at high elevation | **Twin outboard `X = ±100 mm` counterweight hubs** on `Ø25 mm` El shaft ends — **100% collision-free `360° Az × 0°–90° El`** (including birdbath wind-stow at `+90°`) |
| **Step-Loss & Closed-Loop Confidence** | Blind open-loop counting during wind gusts | **Dual independent hardware I2C buses** (`Wire` + `Wire1`, zero mux!) reading **`2× AS5600` 12-bit magnetic encoders** directly on output shafts with **`0.75°` slip detection** |

---

## System Architecture

```mermaid
flowchart TB
    subgraph BASE["Universal Ø162 mm / 6×M8 Base Interface (Z = 0)"]
        A1["Meade Infinity 70 v3.0 Direct-Hub<br/>(Direct 6×M8 · No Y-Fork! · ≤5 kg)"]
        A2["Adapter B: Heavy Steel Pier / Surveyor<br/>(3/8-16 & 5/8-11 & 4×M10 · 1.0 m Dish!)"]
        A3["Adapter C: Ø48–50 mm Steel Mast Clamp<br/>(Rooftop / Balcony Pipe)"]
    end

    BASE --> AZ["Azimuth Stage: 2× 30205 O-Arrangement<br/>Ø25×3 Steel Tube + M12×135 Preload"]
    AZ --> D1["Dual-Stage 66.0:1 Belt Drive (Az)<br/>17HS4401 → 16T:96T GT2 → 16T:176T HTD-3M"]
    D1 --> YOKE["Twin-Cheek Torsion-Box Elevation Yoke<br/>2× 30205 @ X=±68 mm · Z_el=276 mm"]
    YOKE --> D2["Dual-Stage 66.0:1 Belt Drive (El)<br/>17HS4401 → 16T:96T GT2 → 16T:176T HTD-3M"]
    D2 --> PAY["Universal Payload Deck + Twin Outboard CW Hubs<br/>1.0 m Offset Dish | Meade 70 OTA | Vixen Dovetail"]

    CTRL["ESP32-S3 + 2× TMC2209 UART (or External STEP/DIR)<br/>2× AS5600 Encoders · NC Limits · E-Stop · OLED"] --> D1
    CTRL --> D2
    SW["MeteorTrack · Gpredict · SatDump (TCP 4533)<br/>Stellarium LX200 (TCP 4030) · Web Skyplot UI"] <--> CTRL
```

---

## 3D CAD Renders, Cutaways & Exploded Views

All 3D assemblies were built parametrically in OpenSCAD ([`cad/params.scad`](cad/params.scad), [`cad/belt_pulleys.scad`](cad/belt_pulleys.scad), [`cad/printed_parts.scad`](cad/printed_parts.scad), [`cad/mount_showcase.scad`](cad/mount_showcase.scad)).

| `1.0 m` Offset Dish on Heavy Steel Pier | Meade Infinity 70 + `v3.0 Direct-Hub` (No Y-Fork!) |
| :---: | :---: |
| ![1.0m Dish on Heavy Pier](media/renders/hero_dish_1m_pier_iso.png) | ![Meade Infinity 70 Tripod Setup](media/renders/hero_meade70_tripod_iso.png) |

| Full Exploded Assembly (`66:1` Dual-Stage Stack) | Dual-Stage `66.0:1` Belt Drive Close-Up |
| :---: | :---: |
| ![Exploded Assembly](media/renders/hero_exploded_assembly.png) | ![Dual-Stage Belt Drive Close-Up](media/renders/detail_dual_stage_66to1_belts.png) |

| `30205` O-Arrangement Tapered Roller Cutaway | Twin Yoke Cheeks & Outboard Counterweights |
| :---: | :---: |
| ![30205 Bearing Stack Cutaway](media/renders/detail_az_tapered_bearings.png) | ![El Yoke and Counterweights](media/renders/detail_el_yoke_counterweights.png) |

| Meade `v3.0 Direct-Hub` → `04_az_base_housing` Direct Stack | Zenith `90°` Birdbath Wind-Stow Clearance |
| :---: | :---: |
| ![Universal Base Meade v3.0 Direct-Hub](media/renders/detail_universal_base_meade_adapter.png) | ![Zenith 90deg Clearance](media/renders/overview_zenith_90deg_clearance.png) |

### Interactive GitHub 3D Previews (`.stl`)
Inspect full binary assemblies directly in GitHub's native 3D STL viewer (or launch the full **[Interactive Three.js Simulator](https://chrishack13.github.io/motorized-azel-heavy-mount/)**):
- [`stl/showcase/azel_mount_1m_dish_pier.stl`](stl/showcase/azel_mount_1m_dish_pier.stl) — Complete **`1.0 m` Dish + Heavy Pier + Electronics Box** (`81k` tris)
- [`stl/showcase/azel_mount_meade70_tripod.stl`](stl/showcase/azel_mount_meade70_tripod.stl) — Complete **Meade Infinity 70 Tripod + `v2.1` Adapter + Refractor** (`89k` tris)
- [`stl/showcase/azel_mount_exploded.stl`](stl/showcase/azel_mount_exploded.stl) — Full **Exploded Dual-Stage `66:1` Assembly** (`75k` tris)

---

## Key Performance Specifications

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| **Exact Reduction Ratio** | **`66.0 : 1`** (both axes) | Stage 1: `16T→96T` GT2 (`6.0:1`) × Stage 2: `16T→176T` HTD-3M (`11.0:1`) |
| **Motors (User-Owned)** | **`2× NEMA 17 17HS4401`** | `1.8°`, `42×42×40 mm`, `0.42 N·m` holding; run **`1.2 A` RMS**, hold **`0.55 A` RMS** |
| **Angular Resolution (`1/16`)** | **`6.136 arcsec / μstep`** | `211,200` microsteps/rev (`586.67` μsteps/deg) |
| **Output Dynamic Torque** | **`~17.8 N·m`** (`1.2 A` RMS) | `90%` assumed dual-stage belt efficiency |
| **Output Holding Torque** | **`~24.9 N·m`** peak | Static wind resistance / balanced hold |
| **System Torsional Stiffness** | **`~78 N·m / deg`** | `~0.13°` elastic deflection at `10 N·m` wind gust |
| **Backlash** | **`< 0.03°`** | Properly tensioned closed-loop `240-2GT-6` & `600-3M-15` belts |
| **Max Slew Speed** | **`27.3 °/s`** (capped **`12.0 °/s`**) | Plenty fast for `85°` overhead LEO passes |
| **Main Bearing Life (`L10`)** | **`> 55,000 M rev`** | `4× 30205` (`C_r = 31.9 kN`, `C_0r = 32.5 kN`) |
| **Wind Stow Advisory (`1.0 m`)** | **`> 40 km/h`** → `El = +90°` | `9.98 N·m` @ `40 km/h` (`56%` of dynamic torque limit) |
| **Safe Travel (Soft Limits)** | **`Az: -185°..+185°` · `El: -2°..+92°`** | `10°` azimuth overlap, no slip ring required |

---

## Mechanical Blueprints, Wiring Schematics & Quantitative Physics

| Dual-Stage `66.0:1` Mechanical Blueprint & `30205` Section | Quantitative Physics & Operating Envelope (`2×2`) |
| :---: | :---: |
| ![66:1 Mechanical Blueprint](media/diagrams/drivetrain_66to1_mechanical_blueprint.png) | ![Physics Wind Torque Envelope](media/diagrams/physics_wind_torque_envelope.png) |

| Option A: ESP32-S3 + Dual `TMC2209` UART *(Recommended)* | Option B: External `DM542T` / `TB6600` / `Festo CMMO-ST` |
| :---: | :---: |
| ![Option A Wiring Schematic](media/diagrams/wiring_schematic_esp32_tmc2209.png) | ![Option B External Drivers Schematic](media/diagrams/wiring_schematic_external_drivers.png) |

> **Festo Driver Question Answered Honestly:** Industrial `Festo CMMO-ST` drives are awesome if you already own a matched surplus pair plus the FCT software cable — otherwise they're bulky, need 24V HTL/RS422 verification, and cost far more than a second driver. **Option A (`ESP32-S3 + 2× TMC2209 UART`, ~€15–20 total)** gives silent 256× interpolated microstepping, automatic thermal hold-current reduction, and fits cleanly inside `16_electronics_enclosure_body.stl`. Both options are fully wired and supported in firmware!

---

## All 18 Printable PETG Parts (Ender 3 V2 Ready — `≤ 186 × 176 × 138 mm`)

Every file in [`stl/printed_parts/`](stl/printed_parts) is oriented **flat on `Z = 0`** and validated programmatically (`18/18 PASS`). **Always print `18_fit_test_bearing_belt_gauge.stl` first** (~25 min) to dial in `30205`, `608-2RS`, `Ø25 mm` tube, and belt tooth clearances on your exact PETG spool!

| # | File | Dimensions (`mm`) | Qty | Notes |
| :---: | :--- | :---: | :---: | :--- |
| `01` | [`01_base_adapter_meade_v2.stl`](stl/printed_parts/01_base_adapter_meade_v2.stl) | `162 × 162 × 17` | 1 | **Legacy `v2.1` Y-Fork only!** *(Skip if using `v3.0 Direct-Hub`!)* |
| `02` | [`02_base_adapter_heavy_pier.stl`](stl/printed_parts/02_base_adapter_heavy_pier.stl) | `162 × 162 × 27` | 1 | Heavy pier / surveyor tripod (`1.0 m` dish) |
| `03` | [`03_mast_clamp_50mm_collar.stl`](stl/printed_parts/03_mast_clamp_50mm_collar.stl) | `122 × 39 × 54` | 2 | Split clamp for `Ø48–50 mm` steel mast |
| `04` | [`04_az_base_housing.stl`](stl/printed_parts/04_az_base_housing.stl) | `162 × 163 × 73` | 1 | Twin `30205` O-arrangement bearing tower |
| `05` | [`05_az_drive_pod.stl`](stl/printed_parts/05_az_drive_pod.stl) | `128 × 83 × 90` | 1 | Slotted `17HS4401` + `608-2RS` intermediate pod |
| `06` | [`06_bull_pulley_176t_htd3m.stl`](stl/printed_parts/06_bull_pulley_176t_htd3m.stl) | `174 × 174 × 22` | **2** | Az & El Stage 2 bull pulleys (`6× M6 @ Ø68`) |
| `07` | [`07_inter_pulley_96t_gt2.stl`](stl/printed_parts/07_inter_pulley_96t_gt2.stl) | `65 × 65 × 16` | **2** | Az & El Stage 1 driven pulleys (`Ø8` shaft) |
| `08` | [`08_az_turret_deck.stl`](stl/printed_parts/08_az_turret_deck.stl) | `184 × 164 × 20` | 1 | Structural rotating deck linking Az to yoke |
| `09` | [`09_el_yoke_cheek_left.stl`](stl/printed_parts/09_el_yoke_cheek_left.stl) | `186 × 176 × 24` | 1 | Left gusseted cheek (`30205` seat @ `Z=276`) |
| `10` | [`10_el_yoke_cheek_right.stl`](stl/printed_parts/10_el_yoke_cheek_right.stl) | `186 × 176 × 30` | 1 | Right cheek + `AS5600` encoder tab |
| `11` | [`11_el_yoke_rear_drive_brace.stl`](stl/printed_parts/11_el_yoke_rear_drive_brace.stl) | `112 × 50 × 105` | 1 | Box brace holding El `17HS4401` & `608-2RS` |
| `12` | [`12_el_saddle_cradle.stl`](stl/printed_parts/12_el_saddle_cradle.stl) | `120 × 110 × 138` | 1 | Straddles `176T` El pulley → `80×80` M6 deck |
| `13` | [`13_payload_vixen_saddle.stl`](stl/printed_parts/13_payload_vixen_saddle.stl) | `104 × 128 × 28` | 1 | Vixen dovetail saddle for optical telescopes |
| `14` | [`14_payload_dish_mast_bracket.stl`](stl/printed_parts/14_payload_dish_mast_bracket.stl) | `116 × 129 × 102` | 1 | Heavy offset dish mast bracket |
| `15` | [`15_counterweight_arm_hub.stl`](stl/printed_parts/15_counterweight_arm_hub.stl) | `154 × 46 × 50` | **2** | Outboard `Ø25` shaft clamp hubs (`M12` rods) |
| `16` | [`16_electronics_enclosure_body.stl`](stl/printed_parts/16_electronics_enclosure_body.stl) | `164 × 96 × 46` | 1 | ESP32-S3, `TMC2209`, Buck, `GX16` & `40 mm` fan |
| `17` | [`17_electronics_enclosure_lid.stl`](stl/printed_parts/17_electronics_enclosure_lid.stl) | `130 × 96 × 12` | 1 | Ventilated lid with `SSD1306` OLED cutout |
| `18` | [`18_fit_test_bearing_belt_gauge.stl`](stl/printed_parts/18_fit_test_bearing_belt_gauge.stl) | `132 × 80 × 14` | 1 | **PRINT FIRST!** Bearing, tube & tooth test coupon |

---

## `v3.0` Under-Axis Symmetric A-Frame Yoke & `412/412` Zero-Collision Audit

Following real-world user testing in the 3D simulator (`El = 70°–90°`), **`v3.0` relocated the entire Elevation `66:1` drive underneath the Elevation pivot inside a symmetric A-frame yoke** (`Z_el = 298 mm`, inner cheek span `116 mm` vs `108 mm` cradle deck → **`4.0 mm`/side clearance**, yoke rear ends at `Y = -72 mm` → **`18.0 mm` clear** behind the `El = 90°` deck!). The same `600-3M-15` & `240-2GT-6` belts, `30205` bearings, and `66.0:1` ratio are preserved!

![v3.0 Exhaustive All-Part 0°–90° Boolean Audit & Structural FoS](media/diagrams/structural_collision_verification.png)

> *Verified via `trimesh 5.1.1` + `manifold3d`:* **`412 / 412` exact boolean checks = `0.00 mm³`** across ALL moving parts (`12` cradle, `13` Vixen, Meade 70mm, `14` dish bracket, `1.0 m` dish, `15` counterweights, pulleys, belts, motors, hardware, turret, Az pod, pier, electronics box, **AND Meade `v3.0 Direct-Hub` tripod base + hub + hardware**) at `El = 0°, 15°, 30°, 45°, 60°, 75°, 82°, 90°` and `Az 360°`. Structural FoS values are conservative closed-form anisotropic PETG bounds (`45 MPa` XY / `28 MPa` Z interlayer / `18 MPa` shear; CalculiX `ccx`/`gmsh` FEA can be added once installed). *(Tip for long refractors: slide the dovetail forward or set firmware `El_max = 82°` for extra eyepiece margin above the stationary Az pod during `360°` zenith slews.)*

---

## Documentation, Firmware & Build Manuals

- **[`docs/PARTS_AND_SHOPPING_GUIDE.md`](docs/PARTS_AND_SHOPPING_GUIDE.md)** — **Ελληνικός & Αγγλικός Οδηγός Αγορών ανά Κατάστημα!** Τι εκτυπώνεις vs τι αγοράζεις (ρουλεμανάδικο, σιδεράδικο, βιδάδικο DIN, ιμάντες/τροχαλίες, ηλεκτρονικά, Decathlon) & **ακριβώς πώς να το ζητήσεις στον πάγκο!**

- **[`docs/ENGINEERING_ANALYSIS.md`](docs/ENGINEERING_ANALYSIS.md)** — Full belt kinematics, wind torque, deflection, `30205` `L10` life, counterweight math & thermal analysis
- **[`docs/BOM.md`](docs/BOM.md)** — Complete itemized Bill of Materials (`~€175–245` Option A est.) with EU/Greece sourcing hints & exact bolt/nut/washer counts
- **[`docs/ASSEMBLY_GUIDE.md`](docs/ASSEMBLY_GUIDE.md)** — Explicit bolt-by-bolt fastener map, `30205` O-arrangement preload procedure, belt tensioning & Zenith clearance check
- **[`docs/WIRING_AND_DRIVERS.md`](docs/WIRING_AND_DRIVERS.md)** — `17HS4401` coil testing, `TMC2209` UART vs `DM542T`/`TB6600`/`Festo CMMO-ST`, dual-I2C `AS5600` setup & `GX16` pinouts
- **[`docs/PRINTING_GUIDE.md`](docs/PRINTING_GUIDE.md)** — Ender 3 V2 PETG print checklist, slicer profiles, pulley dimensional calibration & moisture/warping fixes
- **[`firmware/`](firmware/README.md)** — Ready-to-flash **PlatformIO C++17 ESP32-S3 firmware** (`TMC2209 UART` + external `STEP/DIR`, dual `AS5600` slip detection, **Hamlib `rotctld` / EasyComm II / GS-232B** TCP `4533`, **Meade `LX200`** TCP `4030`, OLED dashboard, and built-in **Web Skyplot Control Panel**)

---

## Rebuilding CAD, Diagrams & Local 3D Viewer

```powershell
python scripts/build_assets.py       # Rebuilds 18 STLs + 27 PBR meshes + 3 showcase STLs + 9 PNGs
python scripts/generate_diagrams.py  # Rebuilds 4 engineering schematics & physics dashboard
python scripts/generate_live_gif.py  # Rebuilds live METEOR-M2-4 pass telemetry GIF
python scripts/serve_viewer.py       # Serves interactive Three.js simulator on http://127.0.0.1:8088
```

*(On Windows, double-click [`launch_3d_viewer.bat`](launch_3d_viewer.bat) to start the 3D simulator offline in your browser.)*

---

## Upstream References & Ecosystem

- **[`Chrishack13/meade-infinity70-modular-mount`](https://github.com/Chrishack13/meade-infinity70-modular-mount)** — **`v3.0 Direct-Hub Triple-Lock`** (`Ø162 mm`, Y-fork removed, `14/14 = 0.000 mm³`) that mates **directly** onto `04_az_base_housing` via `6× M8×30` (plus legacy `v2.1` Y-fork support via `01_base_adapter_meade_v2.stl`)
- **[`Chrishack13/MeteorTrack`](https://github.com/Chrishack13/MeteorTrack)** — Unified METEOR-M orbital/Doppler tracking & SatDump station connecting natively to this mount over **Hamlib `rotctld` TCP `4533`**
- **[`Chrishack13/modular-xy-tool-machine`](https://github.com/Chrishack13/modular-xy-tool-machine)** — Sister CoreXY 3D-printable PETG motion platform

---

## License

Released under the [MIT License](LICENSE) — Copyright (c) 2026 Christos (`Chrishack13`).
