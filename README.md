# Heavy-Duty 2-Axis Motorized Az/El GoTo Mount — `v4.0` (`66.0:1` Build123d Zero-Slack Edition)

[![Interactive 3D Simulator](https://img.shields.io/badge/3D%20Simulator-Live%20GitHub%20Pages-38bdf8?style=for-the-badge&logo=three.js&logoColor=white)](https://chrishack13.github.io/motorized-azel-heavy-mount/)
[![Build123d B-Rep](https://img.shields.io/badge/CAD-Build123d%20%2B%20OpenCASCADE-0ea5e9?style=for-the-badge)](cad/printed_parts.py)
[![3D Printable](https://img.shields.io/badge/3D%20Print-26%20STEP%20%2B%20STL%20PETG-22c55e?style=for-the-badge)](stl/printed_parts)
[![Zero-Clash Verified](https://img.shields.io/badge/Verified-683%2F683%20%2B%20191%2F191%20Fasteners-10b981?style=for-the-badge)](media/diagrams/structural_collision_verification.png)
[![Firmware](https://img.shields.io/badge/Firmware-ESP32--S3%20%7C%20TMC2209%20%7C%20AS5600-a855f7?style=for-the-badge)](firmware)
[![Upstream Tripod](https://img.shields.io/badge/Meade%20Tripod-v3.1%20Direct--Hub-f97316?style=for-the-badge)](https://github.com/Chrishack13/meade-infinity70-modular-mount)
[![License: MIT](https://img.shields.io/badge/License-MIT-94a3b8?style=for-the-badge)](LICENSE)

![Heavy-Duty Motorized Az/El Mount v4.0 Showcase Banner](media/renders/showcase_banner.png)

> **Launch the interactive 3D kinematics simulator:** **[chrishack13.github.io/motorized-azel-heavy-mount](https://chrishack13.github.io/motorized-azel-heavy-mount/)** — orbit the full assembly in Three.js, **click any 3D part or use the clickable `Parts & BOM` panel (X-Ray Isolate + direct shopping & `.STEP` links!)**, switch live between **Heavy Steel Pier (`1.0 m` dish)** and **Meade Infinity 70 Tripod (`v3.1 Direct-Hub`, no Y-fork!)**, swap payloads (**`1.0 m` offset parabolic dish** vs **Meade 70 mm refractor** vs **bare saddle**), drag the **Exploded Assembly slider (`0–100%`)**, simulate wind torque up to `50 km/h`, and replay a live `85°` **METEOR-M2-4** orbital pass!

*(Integrates natively with [`Chrishack13/meade-infinity70-modular-mount`](https://github.com/Chrishack13/meade-infinity70-modular-mount) — the **`v3.1 Direct-Hub Triple-Lock`** base bolts straight onto `04_az_base_housing` via `6× M8×30` with **no extra adapter and no Y-fork!** — plus [`Chrishack13/MeteorTrack`](https://github.com/Chrishack13/MeteorTrack), **Gpredict**, **SatDump**, and **Stellarium**.)*

---

## What Changed in `v4.0` — Rebuilt from Scratch in Build123d (Zero-Slack & Zero-Blocker)

A full B-Rep geometry, bore-slice, manifold collision, and printability audit of the legacy OpenSCAD `v3.0` design *(archived in [`cad/legacy_v3_openscad/`](cad/legacy_v3_openscad/))* uncovered **4 hard build/print blockers** and **5 physical slack/backlash sources**. **`v4.0` rebuilds every single part from scratch in Build123d + OpenCASCADE (`OCP 7.9.3`)** with exact `.STEP` exports for native `G2/G3` arc slicing in **OrcaSlicer / PrusaSlicer**:

| Problem Found in Legacy `v3.0` (OpenSCAD) | Exact `v4.0` Engineering Fix (Build123d B-Rep) |
| :--- | :--- |
| **`04_az_base_housing` trapped lower `30205` bearing** behind a `Ø32 mm` bore & destroyed the `Ø22.4` centering pocket | **Straight-bore `Ø52.15 mm` cartridge** (`Z = 0..75`) + bolted `04a` top retainer ring + `04b` flush bottom centering cap (exact **`Ø22.3 × 3.6 mm`** pocket for Meade `v3.1`!) + `04c` outer cup spacer — **drop-in serviceable from both ends!** |
| **`04` vs `05` collided by `4,228.56 mm³`** (jackscrew lug hit pod flange) | Jackscrew reaction lug relocated cleanly **in front** of `05` (`Y = -68..-58` vs `05` starting at `Y = -70`, **`2.0 mm` air gap** → **`0.00 mm³`!**) |
| **`11_el_yoke_rear_drive_brace` trapped left `608-2RS` bearing** behind a `Ø12 mm` wall & tension slots fought fixed deck bolts | **Rigid bolted box frame** with **open-top semicircular `608-2RS` pillow saddles + bolt-on `11b` caps** (≥ `2.4 mm` walls) + **`11c` smooth back-idler tensioner** (`2× 608-2RS` stacked!) |
| **`15`, `06`, `07`, `05` had huge mid-air flat print ceilings** (up to `15.2%` overhang / `4,904 mm²`) | **`15` prints dead-flat on its inner face** (`4,930 mm²` bed, `1.64%` oh45); **`06` & `07` use `43–44°` conical upper flanges** (`0.51%` & `0.75%` oh45!); **`05b` prints flat as a bolted cap** |
| **Elevation cradle (`12`) & bull pulley (`06`) floated loose** with `42.55 mm` empty gaps on `Ø25` shaft | Integrated **split `M5` pinch-clamp bosses + `Ø5.2 mm` steel cross-pins** + `12b` centering spacers + `15` split `M6` clamps + `15b` preload sleeves tie the entire El stack into one zero-play unit |
| **Stage-1 `07` `96T` slipped on smooth `Ø8` rod** (3× M3 holes missed `Ø22` pinion flange) | **Split `M4` pinch-clamp hub + `Ø8.06` D-flat bore (`7.20 mm` chord) + backup `M3` set screw** bearing directly on the ground shaft flat |
| **`05_az_drive_pod` single-sided cantilever twisted** under `150–300 N` HTD-3M tension | **Dual rigid vertical pillars (`-X` and `-Y`)** directly opposing belt pull, bridged by bolted **`05b` top bearing cap** |
| **PETG cold-flow creep relaxed `M12` bearing preload** | **`8×` `DIN 2093` `25 × 12.2 × 1.5 mm` Belleville disc springs** (`4× ()()` opposing series per axis; buy `10 pcs` pack) maintain automatic constant zero-play preload (`M12×140` Az, `M12×280–285` El) |
| **Polygonal OpenSCAD bores shrank bearing seats & flattened teeth** | **Exact OpenCASCADE B-Rep `.STEP` exports** (`step/printed_parts/*.step`) + high-density `0.05 mm` `.STL`s for true `G2/G3` arc slicing |

---

## Live `METEOR-M2-4` `85°` Pass Tracking Telemetry

![Live Az/El Tracking Simulation GIF](media/azel_live_tracking.gif)

---

## 3D CAD Renders, Cutaways & Exploded Views (`v4.0` PyVista PBR)

All 3D assemblies are generated parametrically from exact Build123d B-Rep solids ([`cad/params.py`](cad/params.py), [`cad/pulleys.py`](cad/pulleys.py), [`cad/printed_parts.py`](cad/printed_parts.py), [`cad/assembly_models.py`](cad/assembly_models.py)).

| `1.0 m` Offset Dish on Heavy Steel Pier | Meade Infinity 70 + `v3.1 Direct-Hub` (No Y-Fork!) |
| :---: | :---: |
| ![1.0m Dish on Heavy Pier](media/renders/hero_dish_1m_pier_iso.png) | ![Meade Infinity 70 Tripod Setup](media/renders/hero_meade70_tripod_iso.png) |

| Full Exploded `v4.0` Zero-Slack Assembly | Dual-Stage `66.0:1` Drive & Dual-Pillar Az Pod (`05`+`05b`) |
| :---: | :---: |
| ![Exploded Assembly](media/renders/hero_exploded_assembly.png) | ![Dual-Stage Belt Drive Close-Up](media/renders/detail_dual_stage_66to1_belts.png) |

| Straight-Bore `30205` Cartridge Cutaway (`04`+`04a`+`04b`+`04c`) | Rigid A-Frame Yoke, Open-Top `608` Caps, `11c` Idler & Clamped El Stack |
| :---: | :---: |
| ![30205 Straight-Bore Cutaway](media/renders/detail_az_tapered_bearings.png) | ![El Yoke and Counterweights](media/renders/detail_el_yoke_counterweights.png) |

| Meade `v3.1 Direct-Hub` → `04`+`04b` Exact Mate | Zenith `90°` Birdbath Wind-Stow Clearance |
| :---: | :---: |
| ![Universal Base Meade v3.1 Direct-Hub](media/renders/detail_universal_base_meade_adapter.png) | ![Zenith 90deg Clearance](media/renders/overview_zenith_90deg_clearance.png) |

### Exact Full-Assembly `.STEP` & Interactive Showcase `.STL`s
- **[`step/azel_mount_v4_assembly.step`](step/azel_mount_v4_assembly.step)** — Color-tagged complete Build123d B-Rep assembly (**`40.21 MB`**, **`93` individually named parts incl. `5×` tangential `M5×45` lock bolts across `6` sub-assemblies — zero unnamed `"SOLID"`s!**)
- [`stl/showcase/azel_mount_1m_dish_pier.stl`](stl/showcase/azel_mount_1m_dish_pier.stl) — `1.0 m` Dish + Heavy Pier + Electronics Box
- [`stl/showcase/azel_mount_meade70_tripod.stl`](stl/showcase/azel_mount_meade70_tripod.stl) — Meade Infinity 70 Tripod + `v3.1 Direct-Hub` + Refractor
- [`stl/showcase/azel_mount_exploded.stl`](stl/showcase/azel_mount_exploded.stl) — Full Exploded `v4.0` Assembly

---

## Key Performance Specifications

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| **Exact Reduction Ratio** | **`66.0 : 1`** (both axes) | Stage 1: `16T→96T` GT2 (`6.0:1`) × Stage 2: `16T→176T` HTD-3M (`11.0:1`) |
| **Motors** | **`2× NEMA 17 17HS4401`** | `1.8°`, `42×42×40 mm`, `0.42 N·m`; run **`1.2 A` RMS**, hold **`0.55 A` RMS** |
| **Angular Resolution (`1/16`)** | **`6.136 arcsec / μstep`** | `211,200` μsteps/rev (`586.67` μsteps/deg) |
| **Output Dynamic / Holding Torque** | **`~17.8 N·m` / `~24.9 N·m`** | `90%` dual-stage belt efficiency |
| **Backlash** | **`< 0.03°`** | Preloaded `240-2GT-6` & `600-3M-15` + D-flat clamp + cross-pinned shafts |
| **Bearings** | **`4× 30205` + `6× 608-2RS`** | `30205` O-arr + Belleville preload; `2×` extra `608-2RS` for `11c` El idler |
| **Wind Stow Advisory (`1.0 m`)** | **`> 40 km/h`** → `El = +90°` | `9.98 N·m` @ `40 km/h` (`56%` of dynamic torque limit) |
| **Safe Travel (Soft Limits)** | **`Az: -185°..+185°` · `El: -2°..+92°`** | `0.00 mm³` clash across `360° Az × 0°–90° El` |

---

## Mechanical Blueprints, Wiring Schematics & Verification Dashboard

| `v4.0` Mechanical Blueprint & Straight-Bore Stack | Quantitative Physics & Operating Envelope (`2×2`) |
| :---: | :---: |
| ![66:1 Mechanical Blueprint](media/diagrams/drivetrain_66to1_mechanical_blueprint.png) | ![Physics Wind Torque Envelope](media/diagrams/physics_wind_torque_envelope.png) |

| Option A: ESP32-S3 + Dual `TMC2209` UART *(Recommended)* | Option B: External `DM542T` / `TB6600` / `Festo CMMO-ST` |
| :---: | :---: |
| ![Option A Wiring Schematic](media/diagrams/wiring_schematic_esp32_tmc2209.png) | ![Option B External Drivers Schematic](media/diagrams/wiring_schematic_external_drivers.png) |

![v4.0 Exhaustive 5-Gate Verification Dashboard](media/diagrams/structural_collision_verification.png)

---

## All 26 Printable PETG Parts (`.STEP` + `.STL` — Ender 3 V2 Ready)

Every part in [`step/printed_parts/`](step/printed_parts) and [`stl/printed_parts/`](stl/printed_parts) is oriented **flat on `Z = 0`**, **support-free**, and validated across all 5 automated gates. **Always print `18_fit_test_bearing_belt_gauge` FIRST** and slice **`.STEP` files directly in OrcaSlicer / PrusaSlicer** for exact `G2/G3` arc fitting!

| # | Part Name | Qty | Key `v4.0` Feature / Role |
| :---: | :--- | :---: | :--- |
| `01` | `01_base_adapter_meade_v2` | 1 | Legacy Meade `v2.1` Y-fork only *(skip with `v3.1 Direct-Hub`!)* |
| `02` | `02_base_adapter_heavy_pier` | 1 | Heavy pier / surveyor tripod (`1.0 m` dish rated) |
| `03` | `03_mast_clamp_50mm_collar` | 2 | Split clamp for `Ø48–50 mm` steel mast (chamfered ribs + teardrop M8) |
| `04` | **`04_az_base_housing`** | 1 | **Straight-bore `Ø52.15` cartridge**, clear front jackscrew lug |
| `04a` | `04a_az_top_retainer_ring` | 1 | Bolts into `04` top counterbore (`4× M4`), `1.0 mm` step for `NEU 30205` `C = 12 mm` |
| `04b` | `04b_az_bottom_centering_cap` | 1 | Bolts flush at `Z=0` (`4× M4`), `19.25 mm` sleeve (`C = 12 mm`) + `Ø22.3×3.6` Meade `v3.1` pocket |
| `04c` | `04c_az_outer_cup_spacer` | 1 | Rigid `28.50 mm` spacer between `30205` outer cups in O-arr |
| `05` | **`05_az_drive_pod`** | 1 | **Dual rigid `-X`/`-Y` pillars**, `0.00 mm³` clear of `04` |
| `05b` | `05b_az_pod_top_cap` | 1 | Flat bolted top `608-2RS` cap (`4× M4`), bridges both pillars |
| `06` | **`06_bull_pulley_176t_htd3m`** | **2** | Exact B-Rep `176T` HTD-3M, **`44°` conical top flange** (`0.51%` oh45) |
| `07` | **`07_inter_pulley_96t_gt2`** | **2** | Exact B-Rep `96T` GT2, **`43°` ramp + split `M4` D-flat clamp hub** |
| `08` | **`08_az_turret_deck`** | 1 | Radial `Ø5.2` cross-pin + top Belleville preload recess |
| `09` | **`09_el_yoke_cheek_left`** | 1 | Fixed `M6` holes, prints flat on inner face (`0.78%` oh45) |
| `10` | **`10_el_yoke_cheek_right`** | 1 | Fixed `M6` holes + `AS5600` tab cleared past `30205` |
| `11` | **`11_el_yoke_rear_drive_brace`** | 1 | Rigid box frame, **open-top `608-2RS` saddles**, `11c` idler boss |
| `11b` | `11b_el_bearing_cap_608` | **2** | Matching bolt-on pillow-block caps (`2× M4` each) |
| `11c` | `11c_el_belt_tensioner_arm` | 1 | Stage-2 smooth idler arm (`2× 608-2RS` stacked, `0.00%` oh45!) |
| `12` | **`12_el_saddle_cradle`** | 1 | **Split `M5` pinch clamps + `Ø5.2` cross-pins** on `Ø25` shaft |
| `12b` | `12b_el_shaft_spacer` | **2** | `31.0 mm` centering spacer sleeves spanning cradle to `30205` |
| `13` | `13_payload_vixen_saddle` | 1 | `75°` Vixen dovetail saddle (`80×80` M6 grid, outer M6 hex pockets) |
| `14` | `14_payload_dish_mast_bracket` | 1 | `42°` gusseted dish mast bracket + teardrop bores (support-free!) |
| `15` | **`15_counterweight_arm_hub`** | **2** | **Dead-flat inner face on `Z=0` (`1.64%` oh45!)**, `M6` clamp + pin |
| `15b` | `15b_el_preload_sleeve` | **2** | `15.0 mm` sleeves bridging `30205` cones to CW hubs |
| `16` | `16_electronics_enclosure_body` | 1 | ESP32-S3, `TMC2209`, Buck, `3× GX16`, `40 mm` fan |
| `17` | `17_electronics_enclosure_lid` | 1 | Ventilated lid with `0.96"` `SSD1306` OLED cutout |
| `18` | **`18_fit_test_bearing_belt_gauge`** | 1 | **PRINT FIRST!** Stepped `30205`/`608`/`Ø25`/`Ø8 D-flat` + belt arcs |

---

## Documentation, Firmware & Build Manuals

- **[`docs/ORDER_LIST.md`](docs/ORDER_LIST.md)** — **Τελική Λίστα Παραγγελίας & Αγορών με επαληθευμένα links (AliExpress, `autopapa.gr` `NEU 30205`, `RS UK`, Βιδάδικο & Σιδεράδικο)!**
- **[`docs/PARTS_AND_SHOPPING_GUIDE.md`](docs/PARTS_AND_SHOPPING_GUIDE.md)** — **Ελληνικός & Αγγλικός Οδηγός Αγορών ανά Κατάστημα (`v4.0`)!**
- **[`docs/ENGINEERING_ANALYSIS.md`](docs/ENGINEERING_ANALYSIS.md)** — Belt kinematics, wind torque, deflection, `30205` `L10` life, counterweight math & thermal analysis
- **[`docs/BOM.md`](docs/BOM.md)** — Complete itemized Bill of Materials (`v4.0` incl. Belleville springs, cross-pins, `6× 608-2RS`, `M4` cap bolts)
- **[`docs/ASSEMBLY_GUIDE.md`](docs/ASSEMBLY_GUIDE.md)** — Bolt-by-bolt fastener map, straight-bore `30205` assembly, Belleville preload & D-flat clamping
- **[`docs/WIRING_AND_DRIVERS.md`](docs/WIRING_AND_DRIVERS.md)** — `17HS4401` coil testing, `TMC2209` UART vs `DM542T`/`TB6600`/`Festo CMMO-ST`, dual-I2C `AS5600` & `GX16` pinouts
- **[`docs/PRINTING_GUIDE.md`](docs/PRINTING_GUIDE.md)** — Ender 3 V2 PETG print checklist, **`.STEP` + OrcaSlicer `G2/G3` arc slicing**, calibration coupon guide
- **[`firmware/`](firmware/README.md)** — Ready-to-flash **PlatformIO C++17 ESP32-S3 firmware** (`rotctld` TCP `4533`, `LX200` TCP `4030`, Web Skyplot UI)

---

## Rebuilding & Verifying `v4.0` (Build123d + PyVista)

```powershell
# Using Python with build123d 0.12+, cadquery-ocp 7.9.3, trimesh, manifold3d, pyvista:
python scripts/build_assets.py        # Rebuilds 26 STEP+STL parts, assembly STEP, 23 PBR, 3 showcase, 9 PNGs
python scripts/verify_v4_complete.py  # Runs all 6 verification gates (B-Rep, printability, insertion, 683 boolean, 191 fastener/nut)
python scripts/generate_diagrams.py   # Rebuilds 4 engineering schematics & physics dashboard
python scripts/serve_viewer.py        # Serves interactive Three.js simulator on http://127.0.0.1:8088
```

*(Legacy OpenSCAD `v3.0` sources are preserved in [`cad/legacy_v3_openscad/`](cad/legacy_v3_openscad/) for reference.)*

---

## License

Released under the [MIT License](LICENSE) — Copyright (c) 2026 Christos (`Chrishack13`).
