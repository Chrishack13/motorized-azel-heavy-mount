#!/usr/bin/env python3
"""
Parallel OpenSCAD build pipeline for Heavy-Duty Motorized Az/El Mount.
Generates:
  - 18 validated printable PETG STLs in stl/printed_parts/
  - 27 modular PBR STLs in docs/models/
  - 3 merged showcase STLs in stl/showcase/
  - 8 high-res PNG renders (OpenCSG, NO --render!) + showcase_banner.png in media/renders/
"""

import math
import os
import struct
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OPENSCAD = r"C:\Program Files (x86)\OpenSCAD\openscad.com"
ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = ROOT / "cad"
STL_PRINT_DIR = ROOT / "stl" / "printed_parts"
STL_SHOW_DIR = ROOT / "stl" / "showcase"
MODELS_DIR = ROOT / "docs" / "models"
RENDERS_DIR = ROOT / "media" / "renders"

PRINTED_PARTS = [
    "01_base_adapter_meade_v2",
    "02_base_adapter_heavy_pier",
    "03_mast_clamp_50mm_collar",
    "04_az_base_housing",
    "05_az_drive_pod",
    "06_bull_pulley_176t_htd3m",
    "07_inter_pulley_96t_gt2",
    "08_az_turret_deck",
    "09_el_yoke_cheek_left",
    "10_el_yoke_cheek_right",
    "11_el_yoke_rear_drive_brace",
    "12_el_saddle_cradle",
    "13_payload_vixen_saddle",
    "14_payload_dish_mast_bracket",
    "15_counterweight_arm_hub",
    "16_electronics_enclosure_body",
    "17_electronics_enclosure_lid",
    "18_fit_test_bearing_belt_gauge",
]

MODULAR_PBR_PARTS = [
    "base_meade_tripod_alu",
    "base_meade_tripod_black",
    "base_meade_v2_adapter",
    "base_adapter_meade_sub",
    "base_heavy_pier_steel",
    "base_adapter_pier_sub",
    "az_housing_petg",
    "az_drive_pod_petg",
    "az_hardware_steel",
    "az_motor_nema17",
    "az_belts_rubber",
    "electronics_box_petg",
    "az_bull_pulley_petg",
    "az_turret_deck_petg",
    "el_yoke_cheeks_petg",
    "el_rear_brace_petg",
    "el_drive_hardware_steel",
    "el_motor_nema17",
    "el_belts_rubber",
    "el_bull_pulley_local",
    "el_cradle_petg_local",
    "el_shaft_steel_local",
    "el_counterweights_local",
    "payload_dish_1m_local",
    "payload_dish_bracket_local",
    "payload_telescope_meade70_local",
    "payload_vixen_saddle_local",
]

# OpenCSG preview renders (NO --render flag! Keeps color() vivid!)
# camera format: tx,ty,tz,rx,ry,rz,dist  (or None + --autocenter --viewall)
RENDERS = [
    {
        "name": "hero_dish_1m_pier_iso.png",
        "part": "scene_dish_pier",
        "defs": ["demo_az=-28", "demo_el=32"],
        "camera": "0,60,120,72,0,38,2400",
        "autocenter": True,
        "viewall": True,
    },
    {
        "name": "hero_meade70_tripod_iso.png",
        "part": "scene_meade70_tripod",
        "defs": ["demo_az=-28", "demo_el=26"],
        "camera": "0,0,-120,72,0,38,2000",
        "autocenter": True,
        "viewall": True,
    },
    {
        "name": "hero_exploded_assembly.png",
        "part": "scene_exploded",
        "defs": [],
        "camera": "0,0,260,68,0,36,1600",
        "autocenter": True,
        "viewall": True,
    },
    {
        "name": "detail_az_tapered_bearings.png",
        "part": "scene_detail_az_bearings",
        "defs": [],
        "camera": "0,0,60,72,0,32,360",
        "autocenter": True,
        "viewall": True,
    },
    {
        "name": "detail_dual_stage_66to1_belts.png",
        "part": "scene_detail_belts",
        "defs": [],
        "camera": "10,-80,68,54,0,22,420",
        "autocenter": True,
        "viewall": True,
    },
    {
        "name": "detail_el_yoke_counterweights.png",
        "part": "scene_detail_el_yoke",
        "defs": [],
        "camera": "0,-20,210,72,0,140,680",
        "autocenter": True,
        "viewall": True,
    },
    {
        "name": "detail_universal_base_meade_adapter.png",
        "part": "scene_detail_base_adapter",
        "defs": [],
        "camera": "0,0,-10,74,0,36,420",
        "autocenter": True,
        "viewall": True,
    },
    {
        "name": "overview_zenith_90deg_clearance.png",
        "part": "scene_zenith_90",
        "defs": [],
        "camera": "0,0,260,78,0,90,2200",
        "autocenter": True,
        "viewall": True,
    },
]


def run_openscad(args, desc):
    t0 = time.perf_counter()
    cmd = [OPENSCAD] + args
    proc = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.perf_counter() - t0
    if proc.returncode != 0:
        return (False, desc, dt, f"rc={proc.returncode}\n{proc.stderr.strip()}")
    return (True, desc, dt, proc.stderr.strip())


def export_printed_part(name):
    scad = str(CAD_DIR / "printed_parts.scad")
    out = str(STL_PRINT_DIR / f"{name}.stl")
    return run_openscad(
        [
            "-o", out,
            "--export-format", "binstl",
            "-D", f'part="{name}"',
            scad,
        ],
        f"print:{name}",
    )


def export_modular_part(name):
    scad = str(CAD_DIR / "mount_showcase.scad")
    out = str(MODELS_DIR / f"{name}.stl")
    return run_openscad(
        [
            "-o", out,
            "--export-format", "binstl",
            "-D", f'export_part="{name}"',
            scad,
        ],
        f"model:{name}",
    )


def render_png(cfg):
    scad = str(CAD_DIR / "mount_showcase.scad")
    out = str(RENDERS_DIR / cfg["name"])
    args = [
        "-o", out,
        "--imgsize=1600,1200",
        "--colorscheme=Tomorrow",
        "--projection=p",
        f"--camera={cfg['camera']}",
    ]
    if cfg.get("autocenter"):
        args.append("--autocenter")
    if cfg.get("viewall"):
        args.append("--viewall")
    args += ["-D", f'export_part="{cfg["part"]}"']
    for d in cfg.get("defs", []):
        args += ["-D", d]
    args.append(scad)
    return run_openscad(args, f"render:{cfg['name']}")


def inspect_binstl(path: Path):
    if not path.exists():
        return None
    data = path.read_bytes()
    if len(data) < 84:
        return {"error": "file too small", "tris": 0}
    tris = struct.unpack_from("<I", data, 80)[0]
    expected = 84 + tris * 50
    if len(data) != expected:
        return {"error": f"size mismatch {len(data)} != {expected}", "tris": tris}
    if tris == 0:
        return {"error": "zero triangles", "tris": 0}
    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")
    mv = memoryview(data)
    unpack = struct.Struct("<12fH").unpack_from
    for i in range(tris):
        rec = unpack(mv, 84 + i * 50)
        for v in ((rec[3], rec[4], rec[5]), (rec[6], rec[7], rec[8]), (rec[9], rec[10], rec[11])):
            x, y, z = v
            if x < xmin: xmin = x
            if x > xmax: xmax = x
            if y < ymin: ymin = y
            if y > ymax: ymax = y
            if z < zmin: zmin = z
            if z > zmax: zmax = z
    return {
        "tris": tris,
        "bytes": len(data),
        "xmin": xmin, "xmax": xmax,
        "ymin": ymin, "ymax": ymax,
        "zmin": zmin, "zmax": zmax,
        "sx": xmax - xmin, "sy": ymax - ymin, "sz": zmax - zmin,
        "error": None,
    }


def _rot_x(p, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (p[0], c * p[1] - s * p[2], s * p[1] + c * p[2])


def _rot_z(p, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (c * p[0] - s * p[1], s * p[0] + c * p[1], p[2])


def merge_binstl(out_path: Path, items):
    """
    items: list of (Path, transform_fn) where transform_fn(xyz) -> xyz
    """
    all_tris = []
    unpack = struct.Struct("<12fH").unpack_from
    pack = struct.Struct("<12fH").pack
    for stl_path, fn in items:
        data = stl_path.read_bytes()
        tris = struct.unpack_from("<I", data, 80)[0]
        mv = memoryview(data)
        for i in range(tris):
            rec = unpack(mv, 84 + i * 50)
            v0 = fn((rec[3], rec[4], rec[5]))
            v1 = fn((rec[6], rec[7], rec[8]))
            v2 = fn((rec[9], rec[10], rec[11]))
            # Recompute normal from transformed vertices
            ux, uy, uz = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
            vx, vy, vz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln > 1e-12:
                nx /= ln; ny /= ln; nz /= ln
            all_tris.append(pack(nx, ny, nz, v0[0], v0[1], v0[2], v1[0], v1[1], v1[2], v2[0], v2[1], v2[2], 0))
    header = b"Heavy-Duty Motorized Az/El Mount Showcase Binary STL".ljust(80, b"\x00")
    with out_path.open("wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(all_tris)))
        f.writelines(all_tris)
    return len(all_tris), out_path.stat().st_size


def build_showcase_stls():
    def id_fn(p): return p
    def make_az_fn(az, dz=0.0, dx=0.0, dy=0.0):
        def fn(p):
            q = (p[0] + dx, p[1] + dy, p[2] + dz)
            return _rot_z(q, az)
        return fn
    def make_el_fn(az, el, local_dx=0.0, local_dy=0.0, local_dz=0.0, turret_dz=0.0, el_z=298.0):
        def fn(p):
            q = _rot_x((p[0] + local_dx, p[1] + local_dy, p[2] + local_dz), el)
            q = (q[0], q[1], q[2] + el_z + turret_dz)
            return _rot_z(q, az)
        return fn

    def m(name): return MODELS_DIR / f"{name}.stl"

    # 1. azel_mount_1m_dish_pier.stl (Az=-28, El=32)
    az, el = -28.0, 32.0
    items_dish = [
        (m("base_heavy_pier_steel"), id_fn),
        (m("base_adapter_pier_sub"), id_fn),
        (m("electronics_box_petg"), id_fn),
        (m("az_housing_petg"), id_fn),
        (m("az_drive_pod_petg"), id_fn),
        (m("az_hardware_steel"), id_fn),
        (m("az_motor_nema17"), id_fn),
        (m("az_belts_rubber"), id_fn),
        (m("az_bull_pulley_petg"), make_az_fn(az)),
        (m("az_turret_deck_petg"), make_az_fn(az)),
        (m("el_yoke_cheeks_petg"), make_az_fn(az)),
        (m("el_rear_brace_petg"), make_az_fn(az)),
        (m("el_drive_hardware_steel"), make_az_fn(az)),
        (m("el_motor_nema17"), make_az_fn(az)),
        (m("el_belts_rubber"), make_az_fn(az)),
        (m("el_bull_pulley_local"), make_el_fn(az, el)),
        (m("el_cradle_petg_local"), make_el_fn(az, el)),
        (m("el_shaft_steel_local"), make_el_fn(az, el)),
        (m("el_counterweights_local"), make_el_fn(az, el)),
        (m("payload_dish_bracket_local"), make_el_fn(az, el)),
        (m("payload_dish_1m_local"), make_el_fn(az, el)),
    ]

    # 2. azel_mount_meade70_tripod.stl (Az=-28, El=26)
    az2, el2 = -28.0, 26.0
    items_meade = [
        (m("base_meade_tripod_alu"), id_fn),
        (m("base_meade_tripod_black"), id_fn),
        (m("base_meade_v2_adapter"), id_fn),
        (m("base_adapter_meade_sub"), id_fn),
        (m("az_housing_petg"), id_fn),
        (m("az_drive_pod_petg"), id_fn),
        (m("az_hardware_steel"), id_fn),
        (m("az_motor_nema17"), id_fn),
        (m("az_belts_rubber"), id_fn),
        (m("az_bull_pulley_petg"), make_az_fn(az2)),
        (m("az_turret_deck_petg"), make_az_fn(az2)),
        (m("el_yoke_cheeks_petg"), make_az_fn(az2)),
        (m("el_rear_brace_petg"), make_az_fn(az2)),
        (m("el_drive_hardware_steel"), make_az_fn(az2)),
        (m("el_motor_nema17"), make_az_fn(az2)),
        (m("el_belts_rubber"), make_az_fn(az2)),
        (m("el_bull_pulley_local"), make_el_fn(az2, el2)),
        (m("el_cradle_petg_local"), make_el_fn(az2, el2)),
        (m("el_shaft_steel_local"), make_el_fn(az2, el2)),
        (m("el_counterweights_local"), make_el_fn(az2, el2)),
        (m("payload_vixen_saddle_local"), make_el_fn(az2, el2)),
        (m("payload_telescope_meade70_local"), make_el_fn(az2, el2)),
    ]

    # 3. azel_mount_exploded.stl
    az3, el3 = -25.0, 20.0
    items_exp = [
        (m("base_adapter_meade_sub"), lambda p: (p[0], p[1], p[2] - 90)),
        (m("az_housing_petg"), id_fn),
        (m("az_drive_pod_petg"), lambda p: (p[0], p[1] - 65, p[2])),
        (m("az_hardware_steel"), id_fn),
        (m("az_motor_nema17"), lambda p: (p[0], p[1] - 65, p[2])),
        (m("az_belts_rubber"), lambda p: (p[0], p[1] - 65, p[2])),
        (m("az_bull_pulley_petg"), make_az_fn(az3, dz=55)),
        (m("az_turret_deck_petg"), make_az_fn(az3, dz=115)),
        (m("el_yoke_cheeks_petg"), make_az_fn(az3, dz=115)),
        (m("el_rear_brace_petg"), make_az_fn(az3, dy=-60, dz=115)),
        (m("el_drive_hardware_steel"), make_az_fn(az3, dz=115)),
        (m("el_motor_nema17"), make_az_fn(az3, dy=-60, dz=115)),
        (m("el_belts_rubber"), make_az_fn(az3, dy=-60, dz=115)),
        (m("el_bull_pulley_local"), make_el_fn(az3, el3, turret_dz=205)),
        (m("el_cradle_petg_local"), make_el_fn(az3, el3, local_dz=55, turret_dz=205)),
        (m("el_shaft_steel_local"), make_el_fn(az3, el3, turret_dz=205)),
        (m("el_counterweights_local"), make_el_fn(az3, el3, local_dx=65, turret_dz=205)),
        (m("payload_vixen_saddle_local"), make_el_fn(az3, el3, local_dz=110, turret_dz=205)),
        (m("payload_telescope_meade70_local"), make_el_fn(az3, el3, local_dz=170, turret_dz=205)),
    ]

    results = []
    for fname, items in [
        ("azel_mount_1m_dish_pier.stl", items_dish),
        ("azel_mount_meade70_tripod.stl", items_meade),
        ("azel_mount_exploded.stl", items_exp),
    ]:
        out = STL_SHOW_DIR / fname
        tris, nbytes = merge_binstl(out, items)
        results.append((fname, tris, nbytes))
        print(f"  [MERGED] {fname}: {tris:,} tris ({nbytes / 1e6:.2f} MB)")
    return results


def load_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def build_banner():
    w, h = 2400, 960
    canvas = Image.new("RGB", (w, h), (13, 17, 23))
    draw = ImageDraw.Draw(canvas)

    # Subtle accent bar across top
    draw.rectangle([0, 0, w, 6], fill=(41, 128, 235))

    f_title = load_font(52, bold=True)
    f_sub = load_font(24, bold=False)
    f_label = load_font(24, bold=True)
    f_badge = load_font(20, bold=True)

    draw.text((54, 34), "HEAVY-DUTY MOTORIZED AZ/EL MOUNT", fill=(240, 246, 252), font=f_title)
    draw.text(
        (56, 100),
        "66.0:1 Dual-Stage Zero-Backlash Belt Drive  •  4x 30205 Tapered Roller Bearings  •  18 Ender 3 V2 PETG Parts",
        fill=(148, 163, 184),
        font=f_sub,
    )

    # Pill badge on top right
    badge_text = "1.0m DISH & MEADE 70mm READY"
    draw.rounded_rectangle([w - 430, 48, w - 54, 98], radius=10, fill=(22, 54, 96), outline=(56, 139, 253), width=2)
    draw.text((w - 404, 60), badge_text, fill=(195, 224, 255), font=f_badge)

    panels = [
        ("hero_dish_1m_pier_iso.png", "1.0 m Offset Dish + Heavy Steel Pier"),
        ("hero_meade70_tripod_iso.png", "Meade Infinity 70 + v3.0 Direct-Hub"),
        ("hero_exploded_assembly.png", "Exploded Dual-Stage 66:1 Assembly"),
    ]
    pw, ph = 740, 555
    gap = 36
    x0 = (w - (3 * pw + 2 * gap)) // 2
    y0 = 175

    for idx, (fname, caption) in enumerate(panels):
        px = x0 + idx * (pw + gap)
        draw.rounded_rectangle([px - 4, y0 - 4, px + pw + 4, y0 + ph + 4], radius=14, fill=(30, 38, 50), outline=(52, 65, 84), width=2)
        img_path = RENDERS_DIR / fname
        if img_path.exists():
            im = Image.open(img_path).convert("RGB")
            im = im.resize((pw, ph), Image.Resampling.LANCZOS)
            canvas.paste(im, (px, y0))
        draw.text((px + 12, y0 + ph + 22), caption, fill=(226, 232, 240), font=f_label)

    # Footer spec strip
    draw.line([(54, h - 78), (w - 54, h - 78)], fill=(38, 48, 62), width=2)
    specs = "STAGE 1: 16T→96T GT2 (240-2GT-6, 6.0:1)   |   STAGE 2: 16T→176T HTD-3M (600-3M-15, 11.0:1)   |   TOTAL: 66.0:1 EXACT   |   UNIVERSAL Ø162 mm 6xM8 FLANGE"
    draw.text((54, h - 54), specs, fill=(116, 140, 168), font=load_font(20, bold=False))

    out = RENDERS_DIR / "showcase_banner.png"
    canvas.save(out, "PNG")
    print(f"  [BANNER] showcase_banner.png ({w}x{h}, {out.stat().st_size / 1e6:.2f} MB)")


def main():
    for d in (STL_PRINT_DIR, STL_SHOW_DIR, MODELS_DIR, RENDERS_DIR):
        d.mkdir(parents=True, exist_ok=True)

    t_start = time.perf_counter()
    errors = []

    print(f"=== Step 1/5: Exporting {len(PRINTED_PARTS)} printable PETG STLs (4 workers) ===")
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(export_printed_part, name) for name in PRINTED_PARTS]
        for fut in as_completed(futs):
            ok, desc, dt, msg = fut.result()
            status = "OK" if ok else "FAIL"
            print(f"  [{status}] {desc} ({dt:.2f}s)")
            if not ok:
                errors.append((desc, msg))

    print("\n=== Step 2/5: Validating printable STLs ===")
    print(f"{'Part':<35} {'Tris':>8} {'X (mm)':>8} {'Y (mm)':>8} {'Z (mm)':>8} {'Zmin':>7} {'Check'}")
    print("-" * 92)
    val_fail = 0
    for name in PRINTED_PARTS:
        info = inspect_binstl(STL_PRINT_DIR / f"{name}.stl")
        if info is None or info["error"]:
            print(f"{name:<35} {'ERR':>8} {str(info)}")
            val_fail += 1
            continue
        ok_tris = info["tris"] > 100
        ok_xy = info["sx"] <= 200.0 and info["sy"] <= 200.0
        ok_z = info["sz"] <= 200.0
        ok_zmin = abs(info["zmin"]) < 0.5
        ok_all = ok_tris and ok_xy and ok_z and ok_zmin
        flag = "PASS" if ok_all else "FAIL(" + ",".join(
            k for k, v in [("tris", ok_tris), ("XY", ok_xy), ("Z", ok_z), ("zmin", ok_zmin)] if not v
        ) + ")"
        if not ok_all:
            val_fail += 1
        print(f"{name:<35} {info['tris']:>8,} {info['sx']:>8.2f} {info['sy']:>8.2f} {info['sz']:>8.2f} {info['zmin']:>7.2f} {flag}")

    print(f"\n=== Step 3/5: Exporting {len(MODULAR_PBR_PARTS)} modular PBR STLs (4 workers) ===")
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(export_modular_part, name) for name in MODULAR_PBR_PARTS]
        for fut in as_completed(futs):
            ok, desc, dt, msg = fut.result()
            status = "OK" if ok else "FAIL"
            print(f"  [{status}] {desc} ({dt:.2f}s)")
            if not ok:
                errors.append((desc, msg))

    print("\n=== Step 4/5: Merging 3 showcase binary STLs ===")
    if not any(d.startswith("model:") for d, _ in errors):
        build_showcase_stls()
    else:
        print("  [SKIP] Skipping showcase merge due to modular STL errors.")

    print(f"\n=== Step 5/5: Rendering {len(RENDERS)} PNGs (OpenCSG, NO --render) + banner ===")
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(render_png, cfg) for cfg in RENDERS]
        for fut in as_completed(futs):
            ok, desc, dt, msg = fut.result()
            status = "OK" if ok else "FAIL"
            print(f"  [{status}] {desc} ({dt:.2f}s)")
            if not ok:
                errors.append((desc, msg))

    build_banner()

    total_dt = time.perf_counter() - t_start
    print(f"\n=== DONE in {total_dt:.1f}s | OpenSCAD errors: {len(errors)} | STL validation fails: {val_fail} ===")
    if errors:
        for d, m in errors:
            print(f"ERROR [{d}]:\n{m}\n")
        sys.exit(1)
    if val_fail:
        sys.exit(2)


if __name__ == "__main__":
    main()
