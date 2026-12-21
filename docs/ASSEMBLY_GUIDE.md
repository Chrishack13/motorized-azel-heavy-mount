# Assembly Guide — Motorized Az/El Heavy Mount `v4.0` (Zero-Slack Build)

> Step-by-step mechanical build sequence for the **`v4.0` Build123d Straight-Bore Cartridge & Clamped-Shaft Architecture** — zero trapped bearings, zero floating shafts, automatic Belleville preload!

**Prerequisite:** Print `18_fit_test_bearing_belt_gauge` first and verify `30205`, `608-2RS`, `Ø25` tube, `Ø8` D-flat rod, and belt fits before printing the main housings.

---

## 1. Shaft & Rod Prep (5 Minutes, Mandatory for Zero Slack!)

1. **Main Steel Tubes (`Ø25 × 3 mm` seamless hydraulic):**
   - Azimuth shaft: **`L = 105.5 mm`** (±0.2 mm). Chamfer ends lightly (`0.5 × 45°`).
   - Elevation shaft: **`L = 234.0 mm`** (±0.2 mm).
   - **Tangential `M5 × 45` mechanical lock-bolt filing (after dry-fitting!):** Clamp `08`, `12`, and `15` dead centered/aligned at their exact target angles, then mark the **offset (`10.2 mm`) tangential `Ø5.2 mm` lock-bolt bores** against the `Ø25 × 3` steel tube. File a **shallow `2.3 mm`-deep semicircular groove** across the tube wall with a `Ø5 mm` round file (or Dremel) — **never drill straight through the center**, because the `M12` preload rod occupies the bore axis!
     - `08_az_turret_deck` collar (`Y = +10.2, Z = 103`, `1× M5 × 45` + Nyloc)
     - `12_el_saddle_cradle` pinch-clamp bosses (`X = ±29.2, Z = +10.2`, `2× M5 × 45` + Nyloc)
     - `15_counterweight_arm_hub` (`10.2 mm` offset along `-135°` arm, `2× M5 × 45` + Nyloc)
     *(Result: `1.7 mm` clearance from `M12` + `2.3 mm` steel-wall bite = **100% mechanical rotational & axial lock**, even if the PETG clamp relaxes!)*
2. **Intermediate Shafts (`Ø8 × 72 mm` h6 chrome rod, ×2):**
   - File/grind a **`0.8 mm`-deep flat (`7.20 mm` chord)** along `~25 mm` where `07_inter_pulley_96t_gt2` clamps, plus a smaller `10 mm` flat for the `16T HTD-3M` aluminum pinion's grub screws!
   - Apply **blue Loctite 243** to all metal-on-metal grub screws.
3. **Pack `4× 30205` tapered roller bearings** with a light, smooth film of NLGI #2 lithium grease (keep matched cups and cones together!).

---

## 2. Azimuth Straight-Bore `30205` Cartridge (`04` + `04a/04b/04c`)

1. Drop **`04b_az_bottom_centering_cap`** into the bottom recess of `04_az_base_housing` and secure flush at `Z = 0` with **`4× M4×16` countersunk screws**. *(Notice the exact `Ø22.3 × 3.6 mm` centering pocket underneath for Meade `v3.1` `5_v3_az_centering_ring`!)*
2. From the **TOP** straight `Ø52.15 mm` bore, slide in order:
   - Lower `30205` bearing (**large cone face DOWN** toward `04b`!)
   - **`04c_az_outer_cup_spacer`** (`28.50 mm` cylinder)
   - Upper `30205` bearing (**large cone face UP** toward `06` bull pulley!)
3. Drop **`04a_az_top_retainer_ring`** into the top counterbore (`Z = 71.75..75.0`, with **`1.0 mm` downward inner step** matching `NEU 30205` `C = 12 mm`; `04b` sleeve rises to `19.25 mm`!) and secure with **`4× M4×16` screws** — locks the outer cups solid in true O-arrangement with `0.00 mm` axial play! *(Measure actual `C` with calipers before printing `04a`/`04b`.)*
4. Drop the **`M12×140` Grade 8.8** bolt upward from inside `04b` (heavy `DIN 9021` washer seated inside `04b` recess, hex head tucked cleanly inside `Z = 4.5..12.0`!), slide in **`Ø25×3×105.5` steel tube**, **`06_bull_pulley_176t_htd3m`**, and **`08_az_turret_deck`** (bolted together via `6× M6×40` @ `Ø68` BCD).
5. Insert top `DIN 9021` washer + **`4×` `60Si2MnA` `25 × 12.2 × 1.5 mm` Belleville disc springs** (opposing series **`()()`** — **never parallel `(())`**!) + **`M12` Nyloc** inside `08`'s top recess. Tighten gently in small steps (**`~1/7` turn past zero play**) until **zero rocking play** and smooth light drag (`~0.3–0.6 N·m`). Do NOT crush flat — leave plenty of spring travel to automatically absorb PETG settling!
6. Engage the **tangential `M5 × 45` lock bolt + Nyloc** through `08`'s collar (`10.2 mm` offset, `1.7 mm` clear of the `M12 × 140` bolt, biting `2.3 mm` into the filed groove on the Az steel tube!).
7. Bolt `04` Universal Flange (`Z = 0`) to Meade **`v3.1 Direct-Hub`** (or `01`/`02`) with **`6× M8×30`**.

---

## 3. Dual-Pillar Azimuth Drive Pod (`05` + `05b`)

1. Drop lower **`608-2RS`** straight down into `05_az_drive_pod`'s open-upward pocket (`Z = 34..41`).
2. Assemble `Ø8×72` rod: slide through lower `608-2RS` → **`07_inter_pulley_96t_gt2` (HUB-DOWN! Pinch bolt tight on D-flat + M3 backup screw)** → **`16T HTD-3M` aluminum pinion** (flush with `Z = 86` belt plane, Loctite 243!) → upper **`608-2RS`**.
3. Lower **`05b_az_pod_top_cap`** over the upper `608-2RS` bearing and bolt firmly to BOTH `-X` and `-Y` pillars (`4× M4×20`). Zero cantilever flex!
4. Mount `17HS4401` motor (`4× M3×10` max!) with `16T GT2` pinion aligned to `96T` (`Z = 63.3 mm`), fit **`240-2GT-6`** belt, tension motor gently in `±4 mm` slots.
5. Seat `05` on `04`'s flat rear shelf (`4× M6×25` loose), slip **`600-3M-15`** belt around `16T → 176T`, adjust belt tension cleanly with the **front `M6` jackscrew**, then lock all 4 vertical `M6` clamp bolts!

---

## 4. Rigid Elevation Box Yoke, Open-Top `608` Saddles & Zero-Play El Shaft Stack

1. Slide **`8× M6` hex nuts** straight into the **outer side-entry pockets** of **`09_el_yoke_cheek_left`** & **`10_el_yoke_cheek_right`**, bolt cheeks onto `08_az_turret_deck` (`8× M6 × 35`), and bolt **`11_el_yoke_rear_drive_brace`** solidly between them (`4× M6 × 35` from outer cheek counterbores + Nylocs) and down into the turret deck (`4× M5 × 25` + Nylocs). Check `90.0°` squareness!
2. Slide **`4× M4` hex nuts** into the **side-entry slots** of `11`'s pedestals, drop the **`2× 608-2RS`** Elevation intermediate bearings straight **DOWN** into the open-top semicircular saddles (with `Ø8×72` rod, `16T HTD-3M` at `X = 0`, and `07` `96T GT2` **hub facing `-X`** at `X = +31.3` clamped tight onto the D-flat!), and bolt on **`2× 11b_el_bearing_cap_608`** (`4× M4 × 20`).
3. Mount Elevation `17HS4401`, fit **`240-2GT-6`**, and tension via `±4 mm` Y-slots.
4. Slide in the Elevation main stack (`X = -117..+117`) from left to right:
   - Press `2× 30205` outer cups into `09` and `10` outer pockets (large cone faces **OUTWARD**).
   - Assemble center group: **`06_bull_pulley_176t_htd3m`** + **`12_el_saddle_cradle`** (`6× M6×75` @ `Ø68` BCD) + **`2× 12b_el_shaft_spacer`** (`31.0 mm` each, `X = ±35.2..±66.2`).
   - Slip **`600-3M-15`** belt over `176T` & `16T` before locking shaft.
   - Slide **`Ø25×3×234` steel tube** through the entire stack, add **`2× 15b_el_preload_sleeve`** (`15.0 mm`, `X = ±83..±98`) + **`2× 15_counterweight_arm_hub`** (`X = ±98..±118`) + `DIN 9021` washers + **`4×` `25 × 12.2 × 1.5 mm` Belleville springs (`2× ()` opposing series per end!)** + **`M12×280–285` Gr 8.8 `DIN 975` rod & Nylocs**.
5. Tighten `M12` preload until zero rocking play with light smooth drag. **Now tighten `12` (`2× M5 × 25`) and `15` (`2× M6`) split pinch clamps, file shallow `2.3 mm` grooves, and lock all 4 tangential `M5 × 45` cotter-bolts (+ Nylocs)!**
6. Drop `2× M5` hex nuts into `11`'s `-X` boss pockets, mount **`11c_el_belt_tensioner_arm`** (`2× M5 × 20` — stops `1.0 mm` clear of NEMA 17 motor!) with **`2× 608-2RS` stacked on an `M8 × 45` bolt** pressing gently inward against the back of the `-Y` `600-3M-15` belt span (`~2–3 mm` thumb deflection)!

---

## 5. Payload Balance & Zenith `90°` Check
- **Meade 70 mm Refractor:** Slide the dovetail bar forward so the tube balances slightly front-heavy — **verified `0.00 mm³` collision at `El = 90°` above `05b` cap!**
- **1.0 m Offset Dish:** Balance neutrally at `El = 0°, 45°, 90°` using `1.25–2.5 kg` barbell plates on `15_counterweight_arm_hub`.
- **First-Week Check:** Recheck Belleville `M12` preload, cross-pins, and belt tension after 24 hours outdoors.

---

*Related Docs:* [BOM.md](./BOM.md) · [PRINTING_GUIDE.md](./PRINTING_GUIDE.md) · [WIRING_AND_DRIVERS.md](./WIRING_AND_DRIVERS.md)
