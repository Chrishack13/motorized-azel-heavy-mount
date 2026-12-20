# Assembly Guide — Motorized Az/El Heavy Mount

> Step-by-step mechanical build sequence, explicit fastener map, `30205` back-to-back (O-arrangement) preload tuning, dual-stage belt tensioning, zenith clearance check, and counterweight balancing.

**Prerequisite:** Complete print `18_fit_test_bearing_belt_gauge.stl` first and verify bearing/belt fits before printing the main housings (see [PRINTING_GUIDE.md](./PRINTING_GUIDE.md)).

---

## 1. Master Fastener Map (Exact Bolt / Nut / Washer Schedule)

| Joint / Subassembly | Qty | Fastener Spec | Nut / Washer | Notes / Torque Guide |
| :--- | :---: | :--- | :--- | :--- |
| **Universal Flange → Meade `v3.0 Direct-Hub` / Adapter B / C** | `6` | `M8 × 30–35 mm` A2-70 | `6× M8` Nyloc + `12× M8` flat | `Ø136 mm` BCD (`v3.0` mates directly with `5_v3_az_centering_ring` — skip `01_base_adapter_meade_v2`!) |
| **Adapter A (Legacy `v2.1` Y-Fork only)** | `12` | `M5 × 20–25 mm` A2-70 | `12× M5` Nyloc + washers | Matches legacy `128 × 104 mm` Y-fork grid + center `1/4"-20` tripod stud |
| **Adapter B → Heavy Steel Pier / Tripod** | `4` | `M10 × 35–45 mm` A2-70 | `4× M10` Nyloc + washers | `Ø148 mm` BCD + optional `3/8"-16` or `5/8"-11` center stud |
| **Adapter C → `Ø48–50 mm` Steel Mast** | `4` | `M5 × 30 mm` A2-70 | `4× M5` Nyloc + washers | Split clamp bolts — tighten evenly so split gap stays parallel |
| **Azimuth Bearing Preload** | `1` | **`M12 × 135 mm` Gr 8.8** | `1× M12` Nyloc + `2× M12` heavy | Nut seats in **`Ø22.4 × 3.5 mm`** pocket at `Z = 0`! |
| **Elevation Bearing Preload** | `1` | **`M12 × 255 mm` Gr 8.8** | `1× M12` Nyloc + `2× M12` heavy | Spans twin cheeks (`X = ±68 mm`), `Z_el = 276 mm` |
| **Bull Pulley `06` → Turret / Cradle (×2)** | `12` | **`M6 × 30–35 mm` A2-70** | `12× M6` Nyloc + `24× M6` flat | **`6× M6` @ `Ø68 mm` BCD** per axis — primary torque path! |
| **Yoke Cheeks `09`/`10` → Turret Deck `08`** | `6–8` | `M6 × 35–40 mm` A2-70 | Nyloc + wide fender washers | Square cheeks dead vertical (`90.0°` w/ machinist square!) |
| **Rear Drive Brace `11` → Yoke Cheeks** | `4` | `M6 × 35 mm` A2-70 | Nyloc + washers | Locks twin cheeks parallel across `X = ±68 mm` |
| **Payload Saddle `13`/`14` → Cradle `12`** | `4` | `M6 × 25–30 mm` A2-70 | Nyloc + washers | Choose Vixen dovetail OR dish mast clamp |
| **Counterweight Hubs `15` (×2) → Cradle** | `4` | `M6 × 35 mm` A2-70 | Nyloc + washers | Twin opposing hubs or single centered arm |
| **NEMA 17 `17HS4401` (×2) → Pods** | `8` | `M3 × 8–10 mm` A2-70 | `8× M3` washers | **Max `10 mm` length** — longer bolts damage stator coils! |
| **Drive Pod Tension Slots / Misc Brackets** | `8` | `M4 × 16–20 mm` A2-70 | `8× M4` washers / nuts | Tighten after belt tensioning |
| **Enclosure `16` + Lid `17` + Switches + I2C** | `12` | `M3 × 10–16 mm` A2-70 | Nuts or M3 brass heat-set inserts | Mount `AZ_HOME`, `EL_MIN`, `EL_MAX`, `AS5600`, OLED |

---

## 2. Shaft & Bearing Preparation (Before Assembly)

1. **Cut & square main steel tubes (`Ø25 × 3 mm`):**
   - Azimuth shaft: **`L = 104.0 mm`** (±0.2 mm).
   - Elevation shaft: **`L = 234.0 mm`** (±0.2 mm, `v3.0` recessed `1 mm`/end inside `±118` CW hubs).
   - File/chamfer both inner and outer edges lightly (`0.5 mm × 45°`) so they slide smoothly into the `30205` inner cones without galling.
2. **Prep intermediate shafts (`Ø8 × 72 mm`, ×2):**
   - Grind/file a **small flat spot (`~10 mm` long)** on each `Ø8` rod where the `16T HTD-3M` aluminum pinion's grub screws land. Apply blue Loctite 243 to those grub screws!
3. **Degrease & pack `30205` tapered roller bearings (×4):**
   - Push NLGI #2 lithium grease lightly into the roller cage gaps (do NOT overpack — thin smooth film is ideal for low-speed tracking).
   - **Keep outer cups matched to their original cones!** Never mix cups/cones across bearing boxes.

---

## 3. Step-by-Step Mechanical Assembly

### Step 1 — Choose & Bolt Your Base Adapter (`Z = 0` Datum)
- Select **Adapter A** (`01_base_adapter_meade_v2`, `≤ 5 kg`), **Adapter B** (`02_base_adapter_heavy_pier`, `1.0 m` dish), or **Adapter C** (`03_mast_clamp_50mm_collar`, `Ø48–50 mm` mast).
- **Important:** Do **NOT** bolt the Universal Flange to the adapter until the Azimuth **`M12 × 135`** Nyloc nut is seated inside the `Ø22.4 × 3.5 mm` pocket (Step 2) — otherwise you won't have wrench access to hold the nut!

### Step 2 — Azimuth Bearing Stack (`30205` O-Arrangement Preload)
Refer to Panel B of [drivetrain_66to1_mechanical_blueprint.png](../media/diagrams/drivetrain_66to1_mechanical_blueprint.png).

1. Press the **two `30205` outer cups** squarely into `04_az_base_housing` against the internal shoulder in **O-arrangement (back-to-back)**:
   - Lower bearing cup's **thin edge** faces **UP** (wide/thick back faces down toward the shoulder/flange? Wait — verify visually: in O-arrangement back-to-back, the **large inner cone faces** point **OUTWARD** away from each other, and the **outer cup thick backs** face **INWARD** toward the center shoulder!).
   - Double-check: as you tighten the `M12` bolt, the two cones are pulled **TOWARD** each other, squeezing the rollers firmly against the slanted cups. If backward, they would fall apart — immediately obvious before tightening!
2. Insert the **`Ø25 × 3 × 112 mm`** steel tube (`v2.0` recessed `1.0 mm` at each end inside the clamped stack) through both inner cones.
3. Slide `06_bull_pulley_176t_htd3m` and `08_az_turret_deck` onto the upper stack, and bolt the bull pulley to the turret deck with **`6× M6 × 30–35 mm` on `Ø68 mm` BCD** (+ Nylocs & washers).
4. Drop the **`M12 × 135` Grade 8.8** bolt down the center with heavy washers at top and bottom, seating the **M12 Nyloc nut** in the bottom `Ø22.4 × 3.5 mm` relief pocket.
5. **Preload Tuning Procedure (Critical!):**
   - Tighten the M12 bolt gradually in **⅛-turn increments** while rotating the turret by hand.
   - Stop when **zero axial or rocking play** is felt (push hard horizontally on the outer rim — zero clunk!), yet the turret still turns smoothly with a gentle two-finger drag (**`~0.3–0.6 N·m`** rolling resistance).
   - **NEVER over-torque** like a car wheel hub — PETG seats will creep and flatten over weeks! Recheck preload after the first 24 hours of settling.
6. Now bolt the Universal Flange (`Z = 0`) to your chosen Base Adapter (`6× M8 @ Ø136 mm` BCD).

### Step 3 — Azimuth Drive Pod & Intermediate Shaft
1. Press **`2× 608-2RS`** bearings into `05_az_drive_pod`.
2. Slide the `Ø8 × 72 mm` rod through: lower `608-2RS` → **`16T` HTD-3M aluminum pinion** (align flat with belt groove!) → `07_inter_pulley_96t_gt2` (PETG) → upper `608-2RS`.
   - Confirm **`0.5–1.0 mm`** axial clearance so flanges do not scrape PETG housings.
   - Tighten `16T` HTD-3M grub screws onto the ground flat with Loctite 243.
3. Mount `17HS4401` motor (`4× M3 × 8–10 mm`) with stock **`16T` GT2 aluminum pinion** (`5 mm` bore, `6 mm` width). Align pinion height **flush** with `96T` GT2 pulley teeth!
4. Slip the **`240-2GT-6`** closed belt over `16T → 96T` (`C1 = 58.4 mm`) **while the motor bolts are loose** in the tension slots.
5. Slip the **`600-3M-15`** closed belt over `16T → 176T` (`C2 = 134.1 mm`) **while the pod mounting bolts are loose**.

### Step 4 — Symmetric A-Frame Yoke Cheeks & Elevation Axis (`Z_el = 298 mm`, `v3.0`)
1. Bolt `09_el_yoke_cheek_left` and `10_el_yoke_cheek_right` onto `08_az_turret_deck` at **`X = ±68 mm`**, plus `11_el_yoke_rear_drive_brace` across the rear.
   - Check with a carpenter's/machinist square that both cheeks are **`90.0° ± 0.2°`** perpendicular to the deck and parallel to each other.
2. Press the remaining **`2× 30205`** bearings into the cheeks in **O-arrangement**, insert the **`Ø25 × 3 × 230 mm`** steel tube, mount the second **`06_bull_pulley_176t_htd3m`**, bolt **`12_el_saddle_cradle`** via **`6× M6 @ Ø68 mm` BCD**, and preload with the **`M12 × 255 mm` Grade 8.8** rod + heavy washers + Nyloc nut using the exact same smooth-drag procedure!
3. Assemble the Elevation intermediate shaft (`Ø8 × 72 mm`, `2× 608-2RS`, `07_inter_pulley_96t_gt2`, `16T` HTD-3M), mount Elevation `17HS4401` on `11_el_yoke_rear_drive_brace`, and install both **`240-2GT-6`** and **`600-3M-15`** belts.

---

## 4. Belt Tension Tuning (No Tension Gauge Required!)

> **Rule:** Tension **firmly enough for zero tooth skipping and `< 0.03°` backlash**, NOT guitar-string tight (over-tension bends PETG pods and wears `608-2RS` bearings!).

| Stage | Belt | Span Length | Target Pluck / Deflection Check |
| :--- | :--- | :---: | :--- |
| **Stage 1 (Motor → Inter)** | `240-2GT-6` (`6 mm`) | `~52 mm` | `~1.5–2.0 mm` deflection under light finger press (`~2 N`); low dull thump (~`140–170 Hz`) |
| **Stage 2 (Inter → Bull)** | `600-3M-15` (`15 mm`) | `~109 mm` | `~2.0–3.0 mm` deflection under firm thumb press (`~6–8 N`); clean bass twang (~`95–125 Hz`) |

**Backlash Smoke Test:** With motors energized (`HOLD`), gently twist the turret rim clockwise and counter-clockwise with your hands — you should feel **zero free deadband click**, only crisp springy resistance (`~0.13°` at `10 N·m`).

---

## 5. Payload Mounting, Zenith Clearance & Counterweight Balancing

1. Mount **`13_payload_vixen_saddle`** (telescopes/Meade 70/cameras) or **`14_payload_dish_mast_bracket`** (satellite dishes/Yagis) onto `12_el_saddle_cradle`.
2. **MANDATORY Zenith Clearance Check (Before Powering Motors!):**
   - With `EN` disabled (or belts unpowered), manually tilt the payload from **`El = -5°` (horizon)** through **`El = +90°` (zenith)** and rotate **full `±180°` azimuth**!
   - Confirm dish rear rim, LNB feed arm, and **`GX16-4` / `GX16-6`** cables have **`≥ 15 mm` clearance** from the yoke rear brace `11`, motor pod, and electronics enclosure `16`.
   - Set physical microswitch trip cams for `EL_MIN` (`0°`) and `EL_MAX` (`90°–92°`).
3. **Counterweight Balancing Procedure (`15_counterweight_arm_hub` ×2):**
   - Disable Elevation motor (`EN = HIGH` / E-Stop pressed).
   - Point dish **horizontally (`El = 0°`)**. It will try to nose-dive!
   - Slide counterweight rod & barbell plate (`2.5 kg` / `5.0 kg`, e.g., **`5.0 kg @ 360 mm`** for a `10 kg` dish at `e = 180 mm`) outward until the dish **hovers neutrally at `El = 0°`, `El = 45°`, and `El = 90°`** without drifting in either direction!
   - Lock the plate collars tightly with blue Loctite 243 / locking pins so wind vibrations cannot slide plates off.

---

## 6. Post-Build First-Week Maintenance Checklist

- **After 24 hours under payload:** Recheck `M12` preload for slight PETG seat relaxation (add ≤ ⅛ turn if any rocking play appeared).
- **After 1 week outdoor:** Retorque `6× M6` bull pulley bolts and `6× M8` base flange bolts; re-check belt deflection.
- **Monthly / Pre-Storm:** Inspect `AS5600` magnet gap (`0.5–2.0 mm`), check `GX16` strain relief, and verify E-Stop instantly cuts motor torque.

---

*Related Docs:* [ENGINEERING_ANALYSIS.md](./ENGINEERING_ANALYSIS.md) · [BOM.md](./BOM.md) · [WIRING_AND_DRIVERS.md](./WIRING_AND_DRIVERS.md) · [PRINTING_GUIDE.md](./PRINTING_GUIDE.md)
