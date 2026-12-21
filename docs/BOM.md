# Bill of Materials (BOM) — Motorized Az/El Heavy Mount `v4.0`

> Complete itemized hardware, bearings, Belleville preload springs, cross-pins, belts, shafts, fasteners, electronics, wiring, and PETG filament BOM with **EU / Greece sourcing hints** and realistic EUR pricing.
>
> 🛒 **Verified Shopping Links (One-Click Order List):** See **[`ORDER_LIST.md`](./ORDER_LIST.md)** for the finalized CAD-verified AliExpress, `autopapa.gr` (`NEU 30205`), `RS UK`, and Greek local fastener/steel order list!

**Estimated Total Build Cost (Option A — ESP32-S3 + TMC2209):** **`~€185 – €260`** *(excluding optional barbell counterweight plates, PSU mains plug, and dish/pier).*

---

## 1. Bearings, Shafts, Springs & Precision Mechanical Hardware

| Qty | Item | Exact Specification | Purpose / Location | EU / Greece Sourcing Hint | Est. EUR |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **4** | Tapered Roller Bearing | **`NEU 30205`** (`25 × 52 × 16.25 mm`, **`C = 12 mm`**) | 2× Azimuth + 2× Elevation (O-arrangement); measure actual `C` with calipers before printing `04a`/`04b`! *(ISO `C = 13 mm` alt: [Koyo 30205 JR](https://krikellas.gr/%CF%80%CF%81%CE%BF%CF%8A%CF%8C%CE%BD%CF%84%CE%B1/%CF%81%CE%BF%CF%85%CE%BB%CE%B5%CE%BC%CE%AC%CE%BD/%CE%BA%CF%89%CE%BD%CE%B9%CE%BA%CE%AC-%CF%81%CE%BF%CF%85%CE%BB%CE%B5%CE%BC%CE%AC%CE%BD/%CF%81%CE%BF%CF%85%CE%BB%CE%B5%CE%BC%CE%AC%CE%BD-koyo-30205-jr/))* | [autopapa.gr (`NEU 30205`)](https://autopapa.gr/99930205-neu-royleman-30205-neu-25x52x16-25-15-12) | `€19–36` |
| **6** *(buy `10 pcs`)* | Deep-Groove Ball Bearing | **`608-2RS`** (`8 × 22 × 7 mm`, rubber sealed) | 2× Az inter + 2× El inter + **2× stacked on `11c` El smooth idler!** (`4` spare) | [AliExpress (`10 pcs`)](https://www.aliexpress.com/item/1005005083414639.html) | `€6–12` |
| **8** *(buy `10 pcs`)* | Belleville Disc Springs | **`DIN 2093` Series A** (`60Si2MnA`, **`25 × 12.2 × 1.5 mm`**) | **`4× ()()` opposing series per axis** (`4× ()()` Az top recess `08` + `2× ()` each El end; **never parallel!**) | [AliExpress (`10 pcs`)](https://www.aliexpress.com/item/1005007632580481.html) | `€4–8` |
| **1** | Azimuth Main Shaft Tube | Seamless steel tube **`Ø25 × 3 mm`**, **`L = 105.5 mm`** (ID `19 mm`) | Azimuth spindle (`Z = 15.5..121.0`, recessed for M12 + Belleville) | Local steel yard *(backup: [AliExpress 304 250 mm](https://www.aliexpress.com/item/1005008762206553.html))* | `€5–8` |
| **1** | Elevation Main Shaft Tube | Seamless steel tube **`Ø25 × 3 mm`**, **`L = 234.0 mm`** | Elevation spindle (`X = -117..+117`, cross-pinned & clamped!) | Same steel tube stock | `€6–10` |
| **2** | Intermediate Shaft Rod | Hardened chrome rod **`Ø8 × 72 mm`** (h6) | **Grind `0.8 mm` D-flat (`7.2 mm` chord)** for `07` split D-hub! *(cut from `100 mm`)* | [AliExpress (`Ø8×100 mm`, 2 pcs)](https://www.aliexpress.com/item/1005001628031225.html) | `€5–8` |
| **2–3** | Counterweight Plates | Standard `1.25 kg` or `2.5 kg` gym plates (`Ø28–30 mm` bore) | Fits directly onto `15_counterweight_arm_hub` stubs | Decathlon GR / sports shop | `€10–25` |

> **Zero-Creep Upgrade (Optional):** Replace printed `15b_el_preload_sleeve` (`15 mm` long ×2) with cut `Ø32 × 3 mm` (ID `26 mm`) steel or aluminum tube spacers so the entire Elevation preload loop is metal-on-metal!

---

## 2. Belts & Aluminum Pinions (Exact `66.0:1` Drivetrain)

| Qty | Item | Exact Specification | Purpose | Est. EUR |
| :---: | :--- | :--- | :--- | :---: |
| **2** | Stage 1 GT2 Pinion | **`16T` GT2** Aluminum, `5 mm` bore, `6 mm` belt width | Direct on `17HS4401` shaft (`D_p = 10.19 mm`) — [AliExpress](https://www.aliexpress.com/item/1005008534249669.html) | `€4–6` |
| **2** | Stage 1 Closed Belt | **`240-2GT-6`** fiberglass-reinforced closed loop (`240 mm`) | Motor `16T` → `96T` (`C1 = 58.35 mm`) — [AliExpress](https://www.aliexpress.com/item/32866199015.html) | `€5–8` |
| **2** | Stage 2 HTD-3M Pinion | **`16T` HTD-3M** Aluminum BF, **`8 mm` bore**, **`15 mm` belt** *(check total H `≤ 25 mm`!)* | On `Ø8 × 72 mm` rod (`D_p = 15.28 mm`) — [AliExpress](https://www.aliexpress.com/item/1005006478636325.html) | `€10–16` |
| **2** | Stage 2 Closed Belt | **`600-3M-15`** HTD-3M fiberglass-reinforced (`600 mm`, `15 mm`) | `16T` → `176T` — [AliExpress](https://www.aliexpress.com/item/1005009656170585.html) / [RS UK OPTIBELT](https://uk.rs-online.com/web/p/timing-belts/0176478) | `€12–20` |

---

## 3. Fasteners (`v4.0` — Stainless A2-70 unless Grade 8.8 specified!)

| Qty | Thread & Length | Type / Grade | Exact Location | Est. EUR |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **`M12 × 140 mm`** | Hex `DIN 933`, **Grade 8.8** | Azimuth main bearing axial preload (`04b` → `08`, sized for `4× ()()` Belleville!) | `€2–3` |
| **1** | **`M12 × 280–285 mm`** | Threaded rod `DIN 975`, **Grade 8.8** *(cut from `1 m` bar)* | Elevation main bearing axial preload across `X = ±118` + `DIN 9021` + `2× ()` per side | `€3–5` |
| **2** | **`M12 × 80 mm`** | Hex `DIN 933`, Grade 8.8 | Retains barbell plates onto `15` CW arm tips | `€2` |
| **4** | **`M12`** | Nyloc `DIN 985` + **`6× DIN 9021`** heavy washers | Preload locking (with `8×` — `4× ()()` per axis — `DIN 2093` Belleville!) | `€2` |
| **6** | **`M8 × 30–35 mm`** | SHCS `DIN 912`, A2-70 (+ 6 Nyloc + 12 washers) | Universal Flange (`04`) → Meade `v3.1` / `01` / `02` | `€4` |
| **1** | **`M8 × 45 mm`** | SHCS / Hex, A2-70 (+ Nyloc + 2 washers) | **`11c` smooth idler axle (`2× 608-2RS` stacked!)** | `€1` |
| **4** | **`M10 × 35–45 mm`** | Hex, A2-70 | Optional Adapter `02` heavy pier (`Ø148 mm` BCD) | `€3` |
| **12** | **`M6 × 40 mm`** (Az) / **`× 75 mm`** (El) | SHCS `DIN 912`, A2-70 (+ 12 Nyloc + 24 washers) | **`6× M6 @ Ø68 mm` BCD × 2 axes** (`06` bull pulleys — deep `11 mm` `08` counterbores!) | `€6` |
| **12** | **`M6 × 35 mm`** | SHCS `DIN 912`, A2-70 (+ 12 Nyloc) | **`8× 08→09/10`** (outer side-entry captive nuts!) + **`4× 09/10→11`** (`7 mm` outer counterbore) | `€5` |
| **7** | **`M6 × 25–30 mm`** | SHCS `DIN 912`, A2-70 (+ 7 Nyloc) | `4× 05→04` (`12 mm` flange), `2× 15` CW clamps, `1× 04` jackscrew | `€3` |
| **5** | **`M5 × 45 mm`** | SHCS / Hex `DIN 912`/`933`, A2-70 (+ 5 Nyloc) | **Tangential mechanical lock-bolts (`10.2 mm` offset, `1.7 mm` clear of `M12`):** `1× 08`, `2× 12`, `2× 15`! | `€3` |
| **8** | **`M5 × 20–25 mm`** | SHCS `DIN 912`, A2-70 (+ 8 Nyloc) | `4× M5×25` (`08→11`), `2× M5×25` (`12` split clamps), **`2× M5×20` (`11c→11`, `1 mm` clear of motor!)** | `€3` |
| **18** | **`M4 × 16–20 mm`** | SHCS / CSK, A2-70 (+ 6 Nyloc/hex) | `4× M4×16` (`04a`), `4× M4×16` CSK (`04b`), `4× M4×16–20` (`05b`), **`4× M4×20` (`11b→11` side-entry slots)**, `2× 07` | `€4` |
| **4** | **`M4 × 14 mm`** | SHCS `DIN 912`, A2-70 | Electronics enclosure lid `17` → `16` | `€1` |
| **14** | **`M3 × 8–10 mm`** | SHCS / Set screw, A2-70 (+ 2 nuts) | `8×` NEMA 17, `4×` fan `40 mm`, **`2× 07` backup D-flat set screws** | `€2` |

---

## 4. Motors, Electronics & Sensors (Option A — Recommended)

Unchanged from `v3.0`: `2× 17HS4401` NEMA 17, `ESP32-S3-DevKitC-1`, `2× TMC2209` UART (+ `1 kΩ` resistor + `2× 100 µF/35 V`), `24 V / 5 A` PSU (`Mean Well LRS-150-24`), `24 V → 5 V / 3 A` buck, `2× AS5600` + diametric `N52` magnets, `3× KW12-3` NC limits, `2× NC` E-Stop, `0.96"` `SSD1306` OLED, `40×40×10` fan, `GX16-4` + `GX16-6`. Est. **`€65–85`** (excluding already-owned motors).

---

## 5. Filament

- **2–3 spools `1.75 mm` PETG** (light gray/white for Mediterranean sun reflection; **`~2.0–2.3 kg`** total if printing all options). **NO PLA** on outdoor load-bearing mounts!

---

*Related Docs:* [ORDER_LIST.md](./ORDER_LIST.md) · [PARTS_AND_SHOPPING_GUIDE.md](./PARTS_AND_SHOPPING_GUIDE.md) · [ASSEMBLY_GUIDE.md](./ASSEMBLY_GUIDE.md) · [PRINTING_GUIDE.md](./PRINTING_GUIDE.md) · [ENGINEERING_ANALYSIS.md](./ENGINEERING_ANALYSIS.md)
