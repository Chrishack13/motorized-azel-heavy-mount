# Engineering Analysis — Motorized Az/El Heavy Mount `v4.0` (`66.0:1`)

> Quantitative mechanical, aerodynamic, structural, bearing-life, thermal, and zero-slack design analysis for the **`v4.0` Build123d Exact B-Rep Edition**.

---

## 1. System Architecture & Exact Mechanical Contract

| Subsystem | Specification | `v4.0` Value / Upgrade |
| :--- | :--- | :--- |
| **Universal Base Flange (`Z = 0`)** | Outer diameter × thickness | `Ø162 mm × 14 mm`, `6× M8` on `Ø136 mm` BCD |
| **Center Alignment Pocket** | In bolted `04b_az_bottom_centering_cap` | **`Ø22.3 × 3.6 mm`** (exact fit for Meade `v3.1` `5_v3_az_centering_ring`!) |
| **Azimuth Bearing Cartridge** | Straight-bore `Ø52.15` (`Z = 0..75`) + `04a/04b/04c` | `2× NEU 30205` (`C = 12 mm`) O-arr, stepped `04a` + `19.25 mm` `04b` sleeve! |
| **Azimuth Main Shaft** | Seamless steel tube + Belleville preload | `Ø25 × 3 mm`, **`L = 105.5 mm`** (`Z = 15.5..121.0`), `M12×140` Gr 8.8 + `4× ()()` `25×12.2×1.5` Belleville, cross-pinned to `08` |
| **Elevation Main Shaft** | Seamless steel tube + clamped/pinned stack | `Ø25 × 3 mm`, **`L = 234.0 mm`** at `Z_el = 298 mm`, `M12×280–285` Gr 8.8 + `2× ()` per side, split clamps + cross-pins on `12` & `15` |
| **Intermediate Shafts (×2)** | Hardened `Ø8×72 mm` chrome rod **with D-flat** | `7.20 mm` chord flat, **`6× 608-2RS` total** (`2×` Az, `2×` El open-top saddles, `2×` El smooth idler) |
| **Total Reduction (Both Axes)** | Dual-stage synchronous belt | **`66.0:1` exact** (`6.0:1 × 11.0:1`) |

![v4.0 Mechanical Blueprint](../media/diagrams/drivetrain_66to1_mechanical_blueprint.png)

---

## 2. Dual-Stage Belt Kinematics & `v4.0` Tensioning

- **Stage 1 (`GT2`, `p = 2.0 mm`, `6 mm` width, `240-2GT-6`):** `16T → 96T` (`6.00:1`), `C1 = 58.35 mm`, motor `±4 mm` slots. `07` `96T` pulley uses a **split `M4` pinch-clamp D-flat hub + `M3` backup screw** (eliminates slip under `~2.0 N·m` / `~600 N` shear at `r = 4 mm`).
- **Stage 2 (`HTD-3M`, `p = 3.0 mm`, `15 mm` width, `600-3M-15`):** `16T → 176T` (`11.00:1`).
  - **Azimuth:** `C2 = 133.80 mm` (slight pre-strain `+0.33 mm`, adjusted via front `M6` jackscrew sliding dual-pillar `05`+`05b` pod on `±5 mm` vertical `M6` slots).
  - **Elevation:** Fixed rigid box cradle (`C2 = 132.00 mm`) + **`11c` smooth back-idler tensioner** (`2× 608-2RS` stacked, taking up `~2.94 mm` slack and boosting `16T` wrap angle!).
- **Resolution & Speed (`17HS4401`, `1/16` µstep):** `211,200 µsteps/rev` = `586.67 µsteps/deg` (**`6.14 arcsec/µstep`**), firmware-capped `12.0°/s`, `< 0.03°` backlash.

---

## 3. Torque Budget, Wind Loading & Structural Safety

- **Dynamic Torque (`1.20 A` RMS):** **`~17.8 N·m`** (`η ≈ 0.90`).
- **Holding Torque (`0.42 N·m` peak motor):** **`~24.9 N·m`**.
- **1.0 m Dish Wind Torque ($C_d = 1.4, \rho = 1.225\ \text{kg/m}^3, T = F \cdot 0.12D$):**
  - `20 km/h`: `2.49 N·m` | `30 km/h`: `5.61 N·m` | **`40 km/h`: `9.98 N·m` (`56%` dyn)** | `50 km/h`: `15.59 N·m`.
  - **Stow flat (`El = 90°`) above `40 km/h` sustained wind.**
- **Stiffness & Bearing Life:** `Ø25×3` steel tube bends only **`3.0 µm`** under `15 kg`; system torsional stiffness is belt-dominated at **`~78 N·m/deg`** (`~0.13°` @ `10 N·m` gust). `30205` `L10` fatigue life exceeds `55,000 M rev`.
- **Automatic Preload Retention:** `8×` (`4× ()()` opposing series per axis) `60Si2MnA` `DIN 2093` Series A **`25 × 12.2 × 1.5 mm`** Belleville disc springs (`k_eff ≈ 1,900 N/mm`, `~2.2 mm` total travel) maintain constant clamping force across PETG thermal expansion and settling.

![Quantitative Physics & Operating Envelope](../media/diagrams/physics_wind_torque_envelope.png)

---

## 4. Thermal Rule (`1.2 A` Run / `0.55 A` Hold)

TMC2209 UART scales motor current automatically: `0.55 A` hold (`~30–40 °C` case), `1.20 A` run (`~52–63 °C` case) — preserving **`+17 °C` to `+50 °C` margin** below light-colored PETG `T_g = 80 °C`. Never run rated `1.70 A` continuously (`86–99 °C` slumps PETG!).

---

## 5. `v4.0` Automated 5-Gate Verification Summary

Run via `python scripts/verify_v4_complete.py`:
- **Gate 1 (B-Rep & Watertightness):** `26 / 26` valid single solids, watertight `.STL` volumes.
- **Gate 2 (Printability / Ender 3 V2):** Flat `Z = 0`, `≤ 200 × 200 × 200 mm`, support-free overhangs (`06`: `0.51%`, `07`: `0.75%`, `04b`: `0.03%`, `11c`: `0.00%`, `15`: `1.64%`).
- **Gate 3 (Physical Bearing & Dowel Insertion):** `9 / 9 = 0.00 mm³` (zero trapped bearings!).
- **Gate 4 (Exhaustive Boolean Collisions):** **`683 / 683 = 0.00 mm³`** (incl. `04` vs `05`, `04a`/`04b` vs `NEU 30205` `C = 12 mm`, `Az M12×140 + 4× Belleville`, `16T` vs `608`, `11c` idler, Meade `v3.1`, `360° Az`, `0°–90° El`, `Az×El`).
- **Gate 5 (`gemcad_check_step` FDM DFM):** Zero blatant defects across all modified structural `.STEP` parts (`04a`, `04b`, `08`, `09`, `10`, `11`, `11c`, `12`, `15`).
- **Gate 6 (3D Fastener Collisions & Nut-Pocket Access):** **`191 / 191 = 0.00 mm³`** (incl. `5×` tangential `M5×45` lock bolts vs `M12×140`/`M12×282`, `11c` `M5×20` vs NEMA 17, all intra-part bolt crosses, and side-entry `M6`/`M4`/`M5` captive nut insertion sweeps!).

---

*Related Docs:* [BOM.md](./BOM.md) · [ASSEMBLY_GUIDE.md](./ASSEMBLY_GUIDE.md) · [PRINTING_GUIDE.md](./PRINTING_GUIDE.md)
