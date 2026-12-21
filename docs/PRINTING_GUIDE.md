# 3D Printing Guide — All 26 `v4.0` PETG Parts (`.STEP` + `.STL`, Ender 3 V2)

> **`v4.0` Build123d Zero-Slack Edition** — All **26** printable parts are oriented **flat on `Z = 0`**, designed **100% support-free**, and exported as **exact B-Rep `.STEP` (`step/printed_parts/`)** *and* high-resolution binary **`.STL` (`stl/printed_parts/`, `0.05 mm` chord tolerance)**.

---

## 1. Use `.STEP` Directly in OrcaSlicer / PrusaSlicer (Huge Accuracy Boost!)

Instead of slicing polygonal OpenSCAD `.STL` meshes, **drag the `.step` files from `step/printed_parts/` straight into OrcaSlicer or PrusaSlicer** and enable **Arc Fitting (`G2/G3`)**:
- True mathematical circles on **`30205` (`Ø52.15 mm`)** and **`608-2RS` (`Ø22.20 mm`)** bearing bores — zero chord shrinkage!
- Crisp curvilinear tooth flanks on **`06_bull_pulley_176t_htd3m.step`** and **`07_inter_pulley_96t_gt2.step`**!
- Set **Wall Order = Inner/Outer/Inner** and **Random Z-Seam** on pulleys `06` & `07` for concentric zero-bump belt tracking.

---

## 2. Mandatory Ender 3 V2 PETG Profile (`0.4 mm` Nozzle)

1. **PRINT `18_fit_test_bearing_belt_gauge.step` FIRST!** Test `30205` stepped bores (`52.05 / 52.15 / 52.25`), `608` stepped bores (`22.10 / 22.20`), `Ø25` tube bores (`25.05 / 25.15`), **`Ø8.06` D-flat bore**, and exact `GT2` / `HTD-3M` belt-wrap teeth before printing large housings. *(Also measure your `NEU 30205` outer ring width `C` with calipers on arrival before printing `04a`/`04b` — they are tuned for `C = 12.0 mm`.)*
2. **PETG ONLY — NO PLA!** Light gray/white **PETG** (`T_g = 80 °C`) survives Greek summer sun + `52 °C` motor case temps. Dry spools at `60–65 °C` for `4–6 h` before printing pulleys.
3. **Temperatures & Cooling:** `235–245 °C` nozzle, `80 °C` bed layer 1 → `75 °C`, fan **`0%` layers 1–3, `20–35%` max**.
4. **Layer Height & Line Width:** `0.20 mm` structural parts (**`0.16 mm` on pulleys `06` & `07`!**), `0.44 mm` line width, **`6–8 mm` outer brim** on large flat parts (`04`, `06`, `08`, `09`, `10`), **`-0.15 mm` elephant-foot compensation**.

---

## 3. Complete 26-Part Support-Free Print Checklist

| # | Part File (`step/printed_parts/` & `stl/printed_parts/`) | Qty | Walls | Infill (Gyroid) | Supports | Layer | Notes |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **18** | **`18_fit_test_bearing_belt_gauge`** *(PRINT 1st!)* | `1` | `4` | `25%` | **None** | `0.20` | Stepped bores + `Ø8` D-flat + belt wrap arcs |
| **04** | **`04_az_base_housing`** | `1` | `6` | `45%` | **None** | `0.20` | Straight-bore `Ø52.15` cartridge |
| **04a** | `04a_az_top_retainer_ring` | `1` | `5` | `100%` | **None** | `0.20` | Pre-flipped flange-down on `Z=0`, `1.0 mm` inner step for `C=12 mm` (`0.00%` oh45!) |
| **04b** | `04b_az_bottom_centering_cap` | `1` | `5` | `100%` | **None** | `0.20` | `19.25 mm` sleeve for `C=12 mm`, `45°` CSK + chamfered bridge (`0.03%` oh45!) |
| **04c** | `04c_az_outer_cup_spacer` | `1` | `5` | `100%` | **None** | `0.20` | Rigid `28.50 mm` cylinder (`0.00%` oh45!) |
| **05** | **`05_az_drive_pod`** | `1` | `5` | `45%` | **None** | `0.20` | Dual-pillar rigid frame |
| **05b** | `05b_az_pod_top_cap` | `1` | `5` | `100%` | **None** | `0.20` | Flat bolted cap (`0.00%` oh45!) |
| **06** | **`06_bull_pulley_176t_htd3m`** | **`2`** | **`5`** | **`35%`** | **None** | **`0.16`** | `44°` conical upper flange (`0.51%` oh45!) |
| **07** | **`07_inter_pulley_96t_gt2`** | **`2`** | **`5`** | **`100%`** | **None** | **`0.16`** | `43°` ramp + split `M4` D-flat clamp (`0.75%` oh45!) |
| **08** | **`08_az_turret_deck`** | `1` | `6` | `45%` | **None** | `0.20` | Pre-flipped upside-down on `Z=0` |
| **09** | **`09_el_yoke_cheek_left`** | `1` | `6` | `45%` | **None** | `0.20` | Pre-flipped inner face down (`0.78%` oh45!) |
| **10** | **`10_el_yoke_cheek_right`** | `1` | `6` | `45%` | **None** | `0.20` | Pre-flipped inner face down (`AS5600` tab UP!) |
| **11** | **`11_el_yoke_rear_drive_brace`** | `1` | `5` | `45%` | **None** | `0.20` | Open-top `608-2RS` saddles (`1.54%` oh45!) |
| **11b** | `11b_el_bearing_cap_608` | **`2`** | `5` | `100%` | **None** | `0.20` | Matching top saddle caps |
| **11c** | `11c_el_belt_tensioner_arm` | `1` | `5` | `100%` | **None** | `0.20` | Flat on bed (`0.00%` oh45!) |
| **12** | **`12_el_saddle_cradle`** | `1` | `6` | `45%` | **None** | `0.20` | Pre-flipped deck down + split `M5` clamps |
| **12b** | `12b_el_shaft_spacer` | **`2`** | `5` | `100%` | **None** | `0.20` | `31.0 mm` centering sleeves (`0.00%` oh45!) |
| **15** | **`15_counterweight_arm_hub`** | **`2`** | `5` | `45%` | **None** | `0.20` | Dead-flat inner face down (`1.64%` oh45!) |
| **15b** | `15b_el_preload_sleeve` | **`2`** | `5` | `100%` | **None** | `0.20` | `15.0 mm` preload sleeves (or steel tube!) |
| **01** | `01_base_adapter_meade_v2` *(optional)* | `1` | `5` | `40%` | **None** | `0.20` | Legacy Meade `v2.1` Y-fork only |
| **02** | `02_base_adapter_heavy_pier` *(optional)* | `1` | `6` | `50%` | **None** | `0.20` | Heavy steel pier / surveyor tripod |
| **03** | `03_mast_clamp_50mm_collar` *(optional)* | `2` | `5` | `45%` | **None** | `0.20` | `Ø48–50 mm` steel mast clamp |
| **13** | `13_payload_vixen_saddle` *(optional)* | `1` | `5` | `45%` | **None** | `0.20` | Telescopes / Meade 70 OTA |
| **14** | `14_payload_dish_mast_bracket` *(optional)* | `1` | `6` | `50%` | **None** | `0.20` | `1.0 m` offset parabolic dish |
| **16** | `16_electronics_enclosure_body` | `1` | `4` | `25%` | **None** | `0.20` | Controller & drivers box |
| **17** | `17_electronics_enclosure_lid` | `1` | `4` | `25%` | **None** | `0.20` | OLED & vent lid |

---

## 4. Pulley & Bearing Calibration Rules
- Do **NOT** scale the whole STL/STEP to tweak bearing fit — scaling alters `Ø68` and `Ø136` bolt circles!
- Adjust **`X-Y Hole Compensation`** (`+0.05` / `-0.05 mm`) for bearing bores (`30205`, `608-2RS`, `Ø25`).
- Adjust **`X-Y Contour Compensation`** (`-0.05 mm` if belt climbs ridges) for `06` & `07` pulley teeth.

---

*Related Docs:* [BOM.md](./BOM.md) · [ASSEMBLY_GUIDE.md](./ASSEMBLY_GUIDE.md) · [ENGINEERING_ANALYSIS.md](./ENGINEERING_ANALYSIS.md)
