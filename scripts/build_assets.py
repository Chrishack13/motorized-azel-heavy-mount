#!/usr/bin/env python3
"""Build123d v4.0 Asset Pipeline for Motorized Az/El Heavy Mount.

Replaces OpenSCAD with exact OpenCASCADE B-Rep modeling:
  1. Exports 26 printable PETG parts as BOTH exact .STEP (step/printed_parts/)
     and high-res binary .STL (stl/printed_parts/, tolerance=0.05 mm).
  2. Exports full color-tagged assembly .STEP (step/azel_mount_v4_assembly.step).
  3. Exports 23 updated modular PBR .STLs (docs/models/, preserving the 4 Meade
     Infinity 70 v3.1 tripod STLs already verified in docs/models/).
  4. Merges 3 showcase binary .STLs (stl/showcase/).
  5. Renders 8 studio PBR PNGs (1600x1200) via PyVista offscreen + showcase_banner.png.
"""

from __future__ import annotations

import math
import os
import struct
import sys
import time
from pathlib import Path

import build123d as bd
import numpy as np
import pyvista as pv
import trimesh
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cad import assembly_models as AM  # noqa: E402
from cad import params as P  # noqa: E402
from cad import printed_parts as PP  # noqa: E402

STEP_PRINT_DIR = ROOT / "step" / "printed_parts"
STEP_ROOT_DIR = ROOT / "step"
STL_PRINT_DIR = ROOT / "stl" / "printed_parts"
STL_SHOW_DIR = ROOT / "stl" / "showcase"
MODELS_DIR = ROOT / "docs" / "models"
RENDERS_DIR = ROOT / "media" / "renders"

# Exact tolerances for smooth circular bores & pulley teeth in STL exports
STL_LIN_TOL = 0.05
STL_ANG_TOL = 0.10


def _clean_old_stls(dir_path: Path, keep_names: set[str]) -> None:
    if not dir_path.exists():
        return
    for p in dir_path.glob("*.stl"):
        if p.name not in keep_names:
            p.unlink()


def export_printable_parts() -> tuple[int, list[str]]:
    STEP_PRINT_DIR.mkdir(parents=True, exist_ok=True)
    STL_PRINT_DIR.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []
    valid_names = {f"{n}.stl" for n in PP.PRINTED_PART_BUILDERS}
    _clean_old_stls(STL_PRINT_DIR, valid_names)

    print(f"=== Step 1/5: Exporting {len(PP.PRINTED_PART_BUILDERS)} printable parts (.STEP + .STL) ===")
    for name, builder in PP.PRINTED_PART_BUILDERS.items():
        t0 = time.perf_counter()
        try:
            part = builder()
            step_path = STEP_PRINT_DIR / f"{name}.step"
            stl_path = STL_PRINT_DIR / f"{name}.stl"
            bd.export_step(part, str(step_path))
            bd.export_stl(
                part,
                str(stl_path),
                tolerance=STL_LIN_TOL,
                angular_tolerance=STL_ANG_TOL,
            )
            bb = part.bounding_box()
            dt = time.perf_counter() - t0
            print(
                f"  [OK] {name:<34s} {dt:5.2f}s  "
                f"sz=({bb.size.X:5.1f}x{bb.size.Y:5.1f}x{bb.size.Z:5.1f})  "
                f"stl={stl_path.stat().st_size/1e3:6.0f}KB  step={step_path.stat().st_size/1e3:6.0f}KB"
            )
        except Exception as exc:
            errors.append(f"print:{name}: {exc}")
            print(f"  [FAIL] {name}: {exc}")
    return len(PP.PRINTED_PART_BUILDERS) - len(errors), errors


def export_modular_pbr_models() -> tuple[dict[str, bd.Shape], list[str]]:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    built: dict[str, bd.Shape] = {}
    errors: list[str] = []
    print(f"\n=== Step 2/5: Exporting {len(AM.MODULAR_PBR_BUILDERS)} modular PBR STLs (preserving 4 Meade v3.1 STLs) ===")
    for name, builder in AM.MODULAR_PBR_BUILDERS.items():
        t0 = time.perf_counter()
        try:
            comp = builder()
            built[name] = comp
            out_path = MODELS_DIR / f"{name}.stl"
            bd.export_stl(comp, str(out_path), tolerance=0.10, angular_tolerance=0.18)
            dt = time.perf_counter() - t0
            print(f"  [OK] model:{name:<32s} {dt:5.2f}s  {out_path.stat().st_size/1e3:7.0f} KB")
        except Exception as exc:
            errors.append(f"model:{name}: {exc}")
            print(f"  [FAIL] model:{name}: {exc}")
    return built, errors


def export_full_assembly_step(built: dict[str, bd.Shape]) -> None:
    STEP_ROOT_DIR.mkdir(parents=True, exist_ok=True)
    out = STEP_ROOT_DIR / "azel_mount_v4_assembly.step"
    print("\n=== Step 3/5: Exporting color-tagged v4.0 assembly STEP ===")
    t0 = time.perf_counter()
    # Colored assembly in neutral assembled pose (Az = -28°, El = 32°, dish omitted or kept compact?
    # Include complete mount + payload bracket + Meade/pier? Keep compact mechanical core + dish bracket
    # so file stays fast & crisp in CAD Viewport!)
    az_deg = -28.0
    el_deg = 32.0
    palette = {
        "az_housing_petg": bd.Color(0.22, 0.30, 0.42),
        "az_drive_pod_petg": bd.Color(0.08, 0.50, 0.82),
        "az_hardware_steel": bd.Color(0.78, 0.81, 0.85),
        "az_motor_nema17": bd.Color(0.16, 0.19, 0.23),
        "az_belts_rubber": bd.Color(0.10, 0.11, 0.13),
        "az_bull_pulley_petg": bd.Color(0.95, 0.46, 0.10),
        "az_turret_deck_petg": bd.Color(0.24, 0.32, 0.44),
        "el_yoke_cheeks_petg": bd.Color(0.90, 0.36, 0.08),
        "el_rear_brace_petg": bd.Color(0.24, 0.32, 0.44),
        "el_drive_hardware_steel": bd.Color(0.78, 0.81, 0.85),
        "el_motor_nema17": bd.Color(0.16, 0.19, 0.23),
        "el_belts_rubber": bd.Color(0.10, 0.11, 0.13),
        "el_bull_pulley_local": bd.Color(0.95, 0.46, 0.10),
        "el_cradle_petg_local": bd.Color(0.08, 0.65, 0.88),
        "el_shaft_steel_local": bd.Color(0.84, 0.87, 0.91),
        "el_counterweights_local": bd.Color(0.18, 0.21, 0.26),
        "payload_dish_bracket_local": bd.Color(0.55, 0.62, 0.70),
    }

    az_rot = {"az_bull_pulley_petg", "az_turret_deck_petg", "el_yoke_cheeks_petg", "el_rear_brace_petg",
              "el_drive_hardware_steel", "el_motor_nema17", "el_belts_rubber"}
    el_rot = {"el_bull_pulley_local", "el_cradle_petg_local", "el_shaft_steel_local",
              "el_counterweights_local", "payload_dish_bracket_local"}

    children: list[bd.Shape] = []
    for k, col in palette.items():
        if k not in built:
            continue
        shp = built[k]
        if k in az_rot:
            shp = shp.rotate(bd.Axis.Z, az_deg)
        elif k in el_rot:
            shp = shp.rotate(bd.Axis.X, el_deg).translate((0.0, 0.0, P.EL_Z)).rotate(bd.Axis.Z, az_deg)
        shp = bd.Compound(children=list(shp.solids()))
        shp.label = k
        shp.color = col
        children.append(shp)

    asm = bd.Compound(label="azel_mount_v4", children=children)
    bd.export_step(asm, str(out))
    print(f"  [OK] {out.name} ({time.perf_counter()-t0:.2f}s, {out.stat().st_size/1e6:.2f} MB)")


def _rot_x(p, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (p[0], c * p[1] - s * p[2], s * p[1] + c * p[2])


def _rot_z(p, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (c * p[0] - s * p[1], s * p[0] + c * p[1], p[2])


def merge_binstl(out_path: Path, items):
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
            ux, uy, uz = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
            vx, vy, vz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln > 1e-12:
                nx /= ln; ny /= ln; nz /= ln
            all_tris.append(pack(nx, ny, nz, v0[0], v0[1], v0[2], v1[0], v1[1], v1[2], v2[0], v2[1], v2[2], 0))
    header = b"Motorized Az/El Heavy Mount v4.0 Build123d Binary STL".ljust(80, b"\x00")
    with out_path.open("wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(all_tris)))
        f.writelines(all_tris)
    return len(all_tris), out_path.stat().st_size


def build_showcase_stls() -> None:
    STL_SHOW_DIR.mkdir(parents=True, exist_ok=True)
    print("\n=== Step 4/5: Merging 3 showcase binary STLs ===")

    def id_fn(p): return p
    def make_az_fn(az, dz=0.0, dx=0.0, dy=0.0):
        return lambda p: _rot_z((p[0] + dx, p[1] + dy, p[2] + dz), az)
    def make_el_fn(az, el, local_dx=0.0, local_dy=0.0, local_dz=0.0, turret_dz=0.0, el_z=P.EL_Z):
        def fn(p):
            q = _rot_x((p[0] + local_dx, p[1] + local_dy, p[2] + local_dz), el)
            q = (q[0], q[1], q[2] + el_z + turret_dz)
            return _rot_z(q, az)
        return fn
    def m(name): return MODELS_DIR / f"{name}.stl"

    az, el = -28.0, 32.0
    items_dish = [
        (m("base_heavy_pier_steel"), id_fn), (m("base_adapter_pier_sub"), id_fn),
        (m("electronics_box_petg"), id_fn), (m("az_housing_petg"), id_fn),
        (m("az_drive_pod_petg"), id_fn), (m("az_hardware_steel"), id_fn),
        (m("az_motor_nema17"), id_fn), (m("az_belts_rubber"), id_fn),
        (m("az_bull_pulley_petg"), make_az_fn(az)), (m("az_turret_deck_petg"), make_az_fn(az)),
        (m("el_yoke_cheeks_petg"), make_az_fn(az)), (m("el_rear_brace_petg"), make_az_fn(az)),
        (m("el_drive_hardware_steel"), make_az_fn(az)), (m("el_motor_nema17"), make_az_fn(az)),
        (m("el_belts_rubber"), make_az_fn(az)),
        (m("el_bull_pulley_local"), make_el_fn(az, el)), (m("el_cradle_petg_local"), make_el_fn(az, el)),
        (m("el_shaft_steel_local"), make_el_fn(az, el)), (m("el_counterweights_local"), make_el_fn(az, el)),
        (m("payload_dish_bracket_local"), make_el_fn(az, el)), (m("payload_dish_1m_local"), make_el_fn(az, el)),
    ]

    az2, el2 = -28.0, 26.0
    items_meade = [
        (m("base_meade_tripod_alu"), id_fn), (m("base_meade_tripod_black"), id_fn),
        (m("base_meade_v2_adapter"), id_fn), (m("base_adapter_meade_sub"), id_fn),
        (m("az_housing_petg"), id_fn), (m("az_drive_pod_petg"), id_fn),
        (m("az_hardware_steel"), id_fn), (m("az_motor_nema17"), id_fn),
        (m("az_belts_rubber"), id_fn),
        (m("az_bull_pulley_petg"), make_az_fn(az2)), (m("az_turret_deck_petg"), make_az_fn(az2)),
        (m("el_yoke_cheeks_petg"), make_az_fn(az2)), (m("el_rear_brace_petg"), make_az_fn(az2)),
        (m("el_drive_hardware_steel"), make_az_fn(az2)), (m("el_motor_nema17"), make_az_fn(az2)),
        (m("el_belts_rubber"), make_az_fn(az2)),
        (m("el_bull_pulley_local"), make_el_fn(az2, el2)), (m("el_cradle_petg_local"), make_el_fn(az2, el2)),
        (m("el_shaft_steel_local"), make_el_fn(az2, el2)), (m("el_counterweights_local"), make_el_fn(az2, el2)),
        (m("payload_vixen_saddle_local"), make_el_fn(az2, el2)), (m("payload_telescope_meade70_local"), make_el_fn(az2, el2)),
    ]

    az3, el3 = -25.0, 20.0
    items_exp = [
        (m("base_adapter_meade_sub"), lambda p: (p[0], p[1], p[2] - 90)),
        (m("az_housing_petg"), id_fn),
        (m("az_drive_pod_petg"), lambda p: (p[0], p[1] - 75, p[2])),
        (m("az_hardware_steel"), id_fn),
        (m("az_motor_nema17"), lambda p: (p[0], p[1] - 75, p[2])),
        (m("az_belts_rubber"), lambda p: (p[0], p[1] - 75, p[2])),
        (m("az_bull_pulley_petg"), make_az_fn(az3, dz=55)),
        (m("az_turret_deck_petg"), make_az_fn(az3, dz=120)),
        (m("el_yoke_cheeks_petg"), make_az_fn(az3, dz=120)),
        (m("el_rear_brace_petg"), make_az_fn(az3, dy=-65, dz=120)),
        (m("el_drive_hardware_steel"), make_az_fn(az3, dz=120)),
        (m("el_motor_nema17"), make_az_fn(az3, dy=-65, dz=120)),
        (m("el_belts_rubber"), make_az_fn(az3, dy=-65, dz=120)),
        (m("el_bull_pulley_local"), make_el_fn(az3, el3, turret_dz=210)),
        (m("el_cradle_petg_local"), make_el_fn(az3, el3, local_dz=55, turret_dz=210)),
        (m("el_shaft_steel_local"), make_el_fn(az3, el3, turret_dz=210)),
        (m("el_counterweights_local"), make_el_fn(az3, el3, local_dx=50, turret_dz=210)),
        (m("payload_vixen_saddle_local"), make_el_fn(az3, el3, local_dz=115, turret_dz=210)),
        (m("payload_telescope_meade70_local"), make_el_fn(az3, el3, local_dz=175, turret_dz=210)),
    ]

    for fname, items in [
        ("azel_mount_1m_dish_pier.stl", items_dish),
        ("azel_mount_meade70_tripod.stl", items_meade),
        ("azel_mount_exploded.stl", items_exp),
    ]:
        tris, nbytes = merge_binstl(STL_SHOW_DIR / fname, items)
        print(f"  [MERGED] {fname}: {tris:,} tris ({nbytes / 1e6:.2f} MB)")


# ============================================================================
# Step 5: PyVista Offscreen Studio PBR Renders (1600x1200) + Banner
# ============================================================================
COLOR_MAP = {
    "base_heavy_pier_steel": ("#2b3340", 0.72, 0.45),
    "base_adapter_pier_sub": ("#cbd5e1", 0.85, 0.25),
    "base_meade_tripod_alu": ("#bcc7d4", 0.82, 0.28),
    "base_meade_tripod_black": ("#1e242c", 0.25, 0.55),
    "base_meade_v2_adapter": ("#f97316", 0.08, 0.36),
    "base_adapter_meade_sub": ("#cbd5e1", 0.85, 0.25),
    "az_housing_petg": ("#334155", 0.12, 0.42),
    "az_drive_pod_petg": ("#0284c7", 0.08, 0.38),
    "az_hardware_steel": ("#e2e8f0", 0.90, 0.22),
    "az_motor_nema17": ("#161b22", 0.65, 0.42),
    "az_belts_rubber": ("#14181e", 0.05, 0.85),
    "electronics_box_petg": ("#1f2937", 0.15, 0.48),
    "az_bull_pulley_petg": ("#f97316", 0.08, 0.36),
    "az_turret_deck_petg": ("#3b4b63", 0.12, 0.42),
    "el_yoke_cheeks_petg": ("#ea580c", 0.10, 0.38),
    "el_rear_brace_petg": ("#334155", 0.12, 0.42),
    "el_drive_hardware_steel": ("#e2e8f0", 0.90, 0.22),
    "el_motor_nema17": ("#161b22", 0.65, 0.42),
    "el_belts_rubber": ("#14181e", 0.05, 0.85),
    "el_bull_pulley_local": ("#f97316", 0.08, 0.36),
    "el_cradle_petg_local": ("#0ea5e9", 0.08, 0.36),
    "el_shaft_steel_local": ("#dbe2ea", 0.90, 0.22),
    "el_counterweights_local": ("#262c36", 0.72, 0.52),
    "payload_dish_bracket_local": ("#94a3b8", 0.75, 0.35),
    "payload_dish_1m_local": ("#edf2f7", 0.15, 0.35),
    "payload_vixen_saddle_local": ("#0f766e", 0.12, 0.38),
    "payload_telescope_meade70_local": ("#1d4ed8", 0.55, 0.28),
}


def _load_pv_mesh(name: str, mat4: np.ndarray | None = None, clip_x_positive: bool = False) -> pv.PolyData:
    mesh = pv.read(str(MODELS_DIR / f"{name}.stl"))
    if mat4 is not None:
        mesh.transform(mat4, inplace=True)
    if clip_x_positive:
        mesh = mesh.clip(normal="x", origin=(0, 0, 0), invert=False)
    if mesh.n_points > 0 and mesh.n_cells > 0:
        mesh = mesh.compute_normals(
            cell_normals=False,
            point_normals=True,
            split_vertices=True,
            feature_angle=35.0,
        )
    return mesh


def _tf_az(deg: float, dx=0.0, dy=0.0, dz=0.0) -> np.ndarray:
    m = trimesh.transformations.rotation_matrix(math.radians(deg), [0, 0, 1])
    t = trimesh.transformations.translation_matrix([dx, dy, dz])
    return m @ t


def _tf_el(az: float, el: float, ldx=0.0, ldy=0.0, ldz=0.0, tdz=0.0) -> np.ndarray:
    rz = trimesh.transformations.rotation_matrix(math.radians(az), [0, 0, 1])
    tz = trimesh.transformations.translation_matrix([0, 0, P.EL_Z + tdz])
    rx = trimesh.transformations.rotation_matrix(math.radians(el), [1, 0, 0])
    tl = trimesh.transformations.translation_matrix([ldx, ldy, ldz])
    return rz @ tz @ rx @ tl


def _make_plotter(title: str = "") -> pv.Plotter:
    pv.OFF_SCREEN = True
    p = pv.Plotter(off_screen=True, window_size=[1600, 1200])
    p.set_background("#111827", top="#0b101b")
    p.enable_anti_aliasing("msaa")
    p.add_light(pv.Light(position=(1200, 1400, 1800), color="#ffffff", intensity=1.15))
    p.add_light(pv.Light(position=(-1200, -800, 900), color="#bae6fd", intensity=0.65))
    p.add_light(pv.Light(position=(200, -1400, 400), color="#fde68a", intensity=0.35))
    return p


def _add_item(p: pv.Plotter, name: str, mat4=None, clip_x=False, color_override=None):
    col, met, rough = COLOR_MAP[name]
    if color_override:
        col = color_override
    mesh = _load_pv_mesh(name, mat4=mat4, clip_x_positive=clip_x)
    if mesh.n_points == 0:
        return
    p.add_mesh(mesh, color=col, metallic=met, roughness=rough, smooth_shading=True, specular=0.45)


def _render_scene(fname: str, items: list, cam_dir: tuple[float, float, float], zoom: float = 1.0, clip_x=False) -> None:
    p = _make_plotter()
    for entry in items:
        if len(entry) == 2:
            name, tf = entry
            cx = clip_x
            cov = None
        else:
            name, tf, cx, cov = entry
        _add_item(p, name, mat4=tf, clip_x=cx, color_override=cov)
    p.reset_camera()
    # Set intuitive camera angle relative to scene center
    fp = np.array(p.camera.focal_point)
    pos = np.array(p.camera.position)
    dist = np.linalg.norm(pos - fp) * zoom
    dvec = np.array(cam_dir, dtype=float)
    dvec /= np.linalg.norm(dvec)
    p.camera.position = tuple(fp + dvec * dist)
    p.camera.up = (0, 0, 1)
    p.camera.focal_point = tuple(fp)
    out = RENDERS_DIR / fname
    p.screenshot(str(out))
    p.close()
    print(f"  [PNG] {fname} ({out.stat().st_size / 1e3:.0f} KB)")


def render_all_pngs() -> None:
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    print("\n=== Step 5/5: Rendering 8 PyVista studio PNGs (1600x1200) + showcase_banner.png ===")

    az, el = -28.0, 32.0
    dish_scene = [
        ("base_heavy_pier_steel", None), ("base_adapter_pier_sub", None),
        ("electronics_box_petg", None), ("az_housing_petg", None),
        ("az_drive_pod_petg", None), ("az_hardware_steel", None),
        ("az_motor_nema17", None), ("az_belts_rubber", None),
        ("az_bull_pulley_petg", _tf_az(az)), ("az_turret_deck_petg", _tf_az(az)),
        ("el_yoke_cheeks_petg", _tf_az(az)), ("el_rear_brace_petg", _tf_az(az)),
        ("el_drive_hardware_steel", _tf_az(az)), ("el_motor_nema17", _tf_az(az)),
        ("el_belts_rubber", _tf_az(az)),
        ("el_bull_pulley_local", _tf_el(az, el)), ("el_cradle_petg_local", _tf_el(az, el)),
        ("el_shaft_steel_local", _tf_el(az, el)), ("el_counterweights_local", _tf_el(az, el)),
        ("payload_dish_bracket_local", _tf_el(az, el)), ("payload_dish_1m_local", _tf_el(az, el)),
    ]
    _render_scene("hero_dish_1m_pier_iso.png", dish_scene, (1.55, -0.85, 0.45), zoom=1.08)

    az2, el2 = -28.0, 26.0
    meade_scene = [
        ("base_meade_tripod_alu", None), ("base_meade_tripod_black", None),
        ("base_meade_v2_adapter", None), ("base_adapter_meade_sub", None),
        ("az_housing_petg", None), ("az_drive_pod_petg", None),
        ("az_hardware_steel", None), ("az_motor_nema17", None),
        ("az_belts_rubber", None),
        ("az_bull_pulley_petg", _tf_az(az2)), ("az_turret_deck_petg", _tf_az(az2)),
        ("el_yoke_cheeks_petg", _tf_az(az2)), ("el_rear_brace_petg", _tf_az(az2)),
        ("el_drive_hardware_steel", _tf_az(az2)), ("el_motor_nema17", _tf_az(az2)),
        ("el_belts_rubber", _tf_az(az2)),
        ("el_bull_pulley_local", _tf_el(az2, el2)), ("el_cradle_petg_local", _tf_el(az2, el2)),
        ("el_shaft_steel_local", _tf_el(az2, el2)), ("el_counterweights_local", _tf_el(az2, el2)),
        ("payload_vixen_saddle_local", _tf_el(az2, el2)), ("payload_telescope_meade70_local", _tf_el(az2, el2)),
    ]
    _render_scene("hero_meade70_tripod_iso.png", meade_scene, (1.1, 1.25, 0.58), zoom=1.08)

    az3, el3 = -25.0, 20.0
    exp_scene = [
        ("base_adapter_meade_sub", _tf_az(0, dz=-95)),
        ("az_housing_petg", None),
        ("az_drive_pod_petg", _tf_az(0, dy=-80)),
        ("az_hardware_steel", None),
        ("az_motor_nema17", _tf_az(0, dy=-80)),
        ("az_belts_rubber", _tf_az(0, dy=-80)),
        ("az_bull_pulley_petg", _tf_az(az3, dz=60)),
        ("az_turret_deck_petg", _tf_az(az3, dz=125)),
        ("el_yoke_cheeks_petg", _tf_az(az3, dz=125)),
        ("el_rear_brace_petg", _tf_az(az3, dy=-70, dz=125)),
        ("el_drive_hardware_steel", _tf_az(az3, dz=125)),
        ("el_motor_nema17", _tf_az(az3, dy=-70, dz=125)),
        ("el_belts_rubber", _tf_az(az3, dy=-70, dz=125)),
        ("el_bull_pulley_local", _tf_el(az3, el3, tdz=215)),
        ("el_cradle_petg_local", _tf_el(az3, el3, ldz=60, tdz=215)),
        ("el_shaft_steel_local", _tf_el(az3, el3, tdz=215)),
        ("el_counterweights_local", _tf_el(az3, el3, ldx=55, tdz=215)),
        ("payload_vixen_saddle_local", _tf_el(az3, el3, ldz=120, tdz=215)),
        ("payload_telescope_meade70_local", _tf_el(az3, el3, ldz=180, tdz=215)),
    ]
    _render_scene("hero_exploded_assembly.png", exp_scene, (1.2, -1.0, 0.52), zoom=1.10)

    # Real cross-section cutaway of 04 straight-bore 30205 cartridge + 04b cap + Belleville preload!
    cutaway_az = [
        ("az_housing_petg", None, True, None),
        ("az_bull_pulley_petg", None, True, None),
        ("az_turret_deck_petg", None, True, None),
        ("az_hardware_steel", None, False, None),
    ]
    _render_scene("detail_az_tapered_bearings.png", cutaway_az, (-1.6, -0.55, 0.35), zoom=1.12)

    # Dual-stage 66:1 belt drive close-up showing dual-pillar Az pod + 05b bolted top cap
    belts_scene = [
        ("az_housing_petg", None), ("az_drive_pod_petg", None),
        ("az_hardware_steel", None), ("az_motor_nema17", None),
        ("az_belts_rubber", None), ("az_bull_pulley_petg", None),
    ]
    _render_scene("detail_dual_stage_66to1_belts.png", belts_scene, (1.0, -1.25, 0.85), zoom=1.10)

    # Elevation yoke, rigid under-axis cradle, open-top 608 pillow caps, 11c idler, clamped cradle & flat CW arms
    el_detail = [
        ("az_turret_deck_petg", None), ("el_yoke_cheeks_petg", None),
        ("el_rear_brace_petg", None), ("el_drive_hardware_steel", None),
        ("el_motor_nema17", None), ("el_belts_rubber", None),
        ("el_bull_pulley_local", _tf_el(0, 18)), ("el_cradle_petg_local", _tf_el(0, 18)),
        ("el_shaft_steel_local", _tf_el(0, 18)), ("el_counterweights_local", _tf_el(0, 18)),
    ]
    _render_scene("detail_el_yoke_counterweights.png", el_detail, (-1.2, -1.0, 0.48), zoom=1.08)

    # Universal base + Meade v3.1 Direct-Hub mate
    base_detail = [
        ("base_meade_tripod_alu", None), ("base_meade_tripod_black", None),
        ("base_meade_v2_adapter", None), ("base_adapter_meade_sub", None),
        ("az_housing_petg", None), ("az_drive_pod_petg", None),
    ]
    _render_scene("detail_universal_base_meade_adapter.png", base_detail, (1.15, -1.1, 0.42), zoom=1.08)

    # Zenith 90° wind-stow clearance check
    zenith_scene = [
        ("base_heavy_pier_steel", None), ("base_adapter_pier_sub", None),
        ("electronics_box_petg", None), ("az_housing_petg", None),
        ("az_drive_pod_petg", None), ("az_hardware_steel", None),
        ("az_motor_nema17", None), ("az_belts_rubber", None),
        ("az_bull_pulley_petg", None), ("az_turret_deck_petg", None),
        ("el_yoke_cheeks_petg", None), ("el_rear_brace_petg", None),
        ("el_drive_hardware_steel", None), ("el_motor_nema17", None),
        ("el_belts_rubber", None),
        ("el_bull_pulley_local", _tf_el(0, 90)), ("el_cradle_petg_local", _tf_el(0, 90)),
        ("el_shaft_steel_local", _tf_el(0, 90)), ("el_counterweights_local", _tf_el(0, 90)),
        ("payload_dish_bracket_local", _tf_el(0, 90)), ("payload_dish_1m_local", _tf_el(0, 90)),
    ]
    _render_scene("overview_zenith_90deg_clearance.png", zenith_scene, (1.8, -0.3, 0.25), zoom=1.10)

    build_banner()


def _load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def build_banner() -> None:
    w, h = 2400, 960
    canvas = Image.new("RGB", (w, h), (13, 17, 23))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, w, 6], fill=(56, 189, 248))

    draw.text((54, 34), "HEAVY-DUTY MOTORIZED AZ/EL MOUNT  —  v4.0", fill=(240, 246, 252), font=_load_font(50, True))
    draw.text(
        (56, 98),
        "Exact B-Rep Build123d Zero-Slack Edition  •  66.0:1 Dual-Stage Belt Drive  •  26 Support-Free PETG Parts (.STEP + .STL)",
        fill=(148, 163, 184),
        font=_load_font(23, False),
    )
    draw.rounded_rectangle([w - 455, 46, w - 54, 98], radius=10, fill=(14, 52, 92), outline=(56, 189, 248), width=2)
    draw.text((w - 428, 60), "ZERO-SLACK • STEP + ARC G2/G3", fill=(195, 224, 255), font=_load_font(19, True))

    panels = [
        ("hero_dish_1m_pier_iso.png", "1.0 m Offset Dish + Heavy Steel Pier"),
        ("hero_meade70_tripod_iso.png", "Meade Infinity 70 + v3.1 Direct-Hub"),
        ("hero_exploded_assembly.png", "Exploded v4.0 Zero-Slack Assembly"),
    ]
    pw, ph, gap = 740, 555, 36
    x0 = (w - (3 * pw + 2 * gap)) // 2
    y0 = 175
    for idx, (fname, caption) in enumerate(panels):
        px = x0 + idx * (pw + gap)
        draw.rounded_rectangle([px - 4, y0 - 4, px + pw + 4, y0 + ph + 4], radius=14, fill=(30, 38, 50), outline=(52, 65, 84), width=2)
        ip = RENDERS_DIR / fname
        if ip.exists():
            im = Image.open(ip).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
            canvas.paste(im, (px, y0))
        draw.text((px + 12, y0 + ph + 22), caption, fill=(226, 232, 240), font=_load_font(23, True))

    draw.line([(54, h - 78), (w - 54, h - 78)], fill=(38, 48, 62), width=2)
    draw.text(
        (54, h - 54),
        "STRAIGHT-BORE 30205 CARTRIDGE   |   BELLEVILLE PRELOAD   |   CLAMPED + CROSS-PINNED SHAFTS   |   OPEN-TOP 608 SADDLES + IDLER   |   DUAL-PILLAR AZ POD",
        fill=(116, 140, 168),
        font=_load_font(18, False),
    )
    out = RENDERS_DIR / "showcase_banner.png"
    canvas.save(out, "PNG")
    print(f"  [BANNER] showcase_banner.png ({out.stat().st_size / 1e6:.2f} MB)")


def main() -> None:
    t0 = time.perf_counter()
    _, err_p = export_printable_parts()
    built, err_m = export_modular_pbr_models()
    if err_p or err_m:
        print("ERRORS:", err_p + err_m)
        sys.exit(1)
    export_full_assembly_step(built)
    build_showcase_stls()
    render_all_pngs()
    print(f"\n=== ALL v4.0 ASSETS BUILT IN {time.perf_counter() - t0:.1f}s ===")


if __name__ == "__main__":
    main()
