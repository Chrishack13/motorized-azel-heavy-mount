# 3D Printing Guide — All 18 PETG Parts (Ender 3 V2)

> Complete slicer settings, orientation, support rules, filament/time estimates, dimensional calibration, and print-order checklist for an **`Ender 3 V2` (`220 × 220 × 250 mm`)** running **`0.4 mm` nozzle** and **`1.75 mm` PETG**.

---

## 1. Mandatory Print Rules (Read Before Slicing!)

1. **PRINT `18_fit_test_bearing_belt_gauge.stl` FIRST!** Do **not** commit 40+ hours to main housings until you confirm your printer's exact tolerances for:
   - `30205` outer cup (`Ø52 mm` light press fit)
   - `608-2RS` outer race (`Ø22 mm` snug slip/press fit)
   - `Ø25 mm` tube & `Ø8 mm` rod bores
   - `GT2` & `HTD-3M` tooth pitch fit on real belts!
2. **PETG ONLY — NO PLA!** Outdoor sun + motor case heat (`52–63°C`) softens PLA (`T_g = 60°C`) within an afternoon. Light gray/white **PETG** (`T_g = 80°C`) gives full outdoor UV/thermal durability. *(ASA is an even better premium option if you have an enclosure!)*
3. **Global Ender 3 V2 PETG Profile (`0.4 mm` brass/hardened nozzle):**
   - **Nozzle / Bed Temp:** `235–245 °C` / `75–80 °C` (first layer `80 °C`, PEI textured sheet or glass + thin glue stick release layer — **PETG rips bare glass!**).
   - **Layer Height:** `0.20 mm` structural parts (**`0.16 mm` for pulley teeth `06` & `07`!**).
   - **Line Width:** `0.44 mm` (stronger inter-wall fusion!).
   - **Part Cooling Fan:** **`20–40%`** max (off layers 1–3). Too much fan ruins PETG layer bonding!
   - **Speed:** `40–50 mm/s` outer walls, `50–60 mm/s` infill (`25 mm/s` first layer).
   - **Retraction (Bowden Ender 3 V2):** `5.0 mm @ 40 mm/s` (dry filament stops stringing!).
   - **Brim:** `6–8 mm` outer brim on large flat parts (`04`, `08`, `09`, `10`, `06`) to kill PETG corner warping.

---

## 2. Complete 18-Part PETG Print Checklist

| # | STL File | Qty | Orient Flat On Bed | Walls | Infill (Gyroid) | Supports | Est. Grams | Est. Hours |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **18** | **`18_fit_test_bearing_belt_gauge`** *(PRINT 1st!)* | `1` | Flat bottom | `4` | `25%` | None | `~35 g` | `~1.5 h` |
| **01** | `01_base_adapter_meade_v2` | `1` | Flat `Z=0` face | `5` | `40%` | Minimal (pocket) | `~115 g` | `~4.5 h` |
| **02** | `02_base_adapter_heavy_pier` | `1` | Flat `Z=0` face | `6` | `50%` | Minimal | `~155 g` | `~6.0 h` |
| **03** | `03_mast_clamp_50mm_collar` | `1` | Split face flat | `5` | `45%` | None / Tree | `~110 g` | `~4.5 h` |
| **04** | **`04_az_base_housing`** | `1` | Universal flange `Z=0` down | `6` | `45%` | Tree (bearing lip) | `~210 g` | `~8.5 h` |
| **05** | `05_az_drive_pod` | `1` | Mounting flange down | `5` | `40%` | Minimal / Tree | `~95 g` | `~4.0 h` |
| **06** | **`06_bull_pulley_176t_htd3m`** *(0.16 mm!)* | **`2`** | Bottom flange flat | **`5`** | **`35%`** | None / Rim only | `~190 g` ea (`380 g`) | `~8.0 h` ea (`16 h`) |
| **07** | **`07_inter_pulley_96t_gt2`** *(0.16 mm!)* | **`2`** | Flat flange down | **`5`** | **`40%`** | None | `~45 g` ea (`90 g`) | `~2.2 h` ea (`4.4 h`) |
| **08** | **`08_az_turret_deck`** | `1` | Bottom flat | `6` | `45%` | None | `~175 g` | `~7.0 h` |
| **09** | **`09_el_yoke_cheek_left`** | `1` | Outer flat face down | `6` | `45%` | Tree (bearing step) | `~155 g` | `~6.5 h` |
| **10** | **`10_el_yoke_cheek_right`** | `1` | Outer flat face down | `6` | `45%` | Tree (bearing step) | `~155 g` | `~6.5 h` |
| **11** | `11_el_yoke_rear_drive_brace` | `1` | Flat rear face down | `5` | `40%` | None | `~95 g` | `~4.0 h` |
| **12** | `12_el_saddle_cradle` | `1` | Bottom flat | `6` | `45%` | Minimal | `~130 g` | `~5.5 h` |
| **13** | `13_payload_vixen_saddle` | `1` | Base flat | `5` | `45%` | None | `~80 g` | `~3.2 h` |
| **14** | `14_payload_dish_mast_bracket` | `1` | Base flat | `6` | `50%` | None | `~115 g` | `~4.5 h` |
| **15** | `15_counterweight_arm_hub` | **`2`** | Flange flat | `5` | `45%` | None | `~55 g` ea (`110 g`) | `~2.3 h` ea (`4.6 h`) |
| **16** | `16_electronics_enclosure_body` | `1` | Bottom flat | `4` | `25%` | None | `~120 g` | `~5.0 h` |
| **17** | `17_electronics_enclosure_lid` | `1` | Outer flat face down | `4` | `25%` | None | `~55 g` | `~2.3 h` |
| — | **Total (if printing ALL 3 adapters)** | **`21 pcs`** | — | — | — | — | **`~2,375 g`*** | **`~98.5 h`*** |

*\*Note: Most builders only print **one** of Adapters `01` / `02` / `03` and **one** of Payload saddles `13` / `14` → typical real-world print is **`~2.0 kg` PETG / `~83 hours`** (easily fits in **2–3 spools**!).*

> **Bed-Size Check (`Ender 3 V2` = `220 × 220 mm`):** The largest part is **`06_bull_pulley_176t_htd3m`** (`Ø174 mm` flange OD) — fits comfortably on the `220 × 220 mm` bed with `23 mm` margin per side! Disable skirt or use a `5 mm` brim centered at `(110, 110)`.

---

## 3. Pulley Dimensional Calibration (`06` & `07`)

Printed pulley accuracy directly determines belt tracking, backlash, and zero binding!

1. **Test-wrap first:** Print `18_fit_test_bearing_belt_gauge.stl` (and optionally a `10 mm`-tall test slice of `06`). Wrap the real **`600-3M-15`** belt around the teeth — **every tooth must seat completely flush** with zero creeping up the ridges after 20+ teeth!
2. **If belt climbs/crowds teeth:** Your pulley OD is too large → apply **`Horizontal Expansion = -0.05` to `-0.10 mm`** (Cura) or **`X-Y Contour Compensation = -0.05 mm`** (OrcaSlicer/PrusaSlicer).
3. **If bearing bore is too tight:** Use **`X-Y Hole Compensation = +0.05` to `+0.10 mm`** (do NOT scale the whole STL — scaling shifts the `Ø68 mm` and `Ø136 mm` bolt circles!).
4. **Seam Placement:** Set **Z-Seam = Random** (or **Rear / Smart Hiding**) on pulleys `06` & `07` so the seam blob never creates a periodic bump once per revolution!
5. **Post-print cleanup:** Lightly run a brass wire brush or fine triangle file across any stray PETG string inside tooth valleys before mounting the belt.

---

## 4. PETG Moisture & Warping Troubleshooting

- **Stringing / popping noises:** PETG absorbs moisture from Greek/coastal air in **24–48 hours**! Dry spools at **`60–65 °C` for `4–6 hours`** in a filament dryer or food dehydrator before printing pulleys `06`/`07` and structural housings.
- **Corner lift / warping on `04`, `08`, `09`, `10`:**
  - Block AC drafts around the Ender 3 V2 (even a cardboard draft shield works wonders!).
  - Clean bed thoroughly with **dish soap + warm water** (IPA alone leaves finger oil!).
  - Use **`8 mm` brim**, `0%` fan for layers `1–4`, `80 °C` bed first layer → `75 °C` remaining.
- **Elephant's foot:** Enable **`Initial Layer Horizontal Expansion = -0.15 mm`** so the `Ø52 mm` bearing seats and `Ø162 mm` Universal Flange face sit dead flat without trimming.

---

*Related Docs:* [ENGINEERING_ANALYSIS.md](./ENGINEERING_ANALYSIS.md) · [BOM.md](./BOM.md) · [ASSEMBLY_GUIDE.md](./ASSEMBLY_GUIDE.md) · [WIRING_AND_DRIVERS.md](./WIRING_AND_DRIVERS.md)
