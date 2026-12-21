#!/usr/bin/env python3
"""v4.0 EXHAUSTIVE Zero-Blind-Spot Verification Suite (Build123d + trimesh + manifold3d).

Gates (exits non-zero if ANY gate fails):
  1. B-Rep & Watertightness Gate   : All 26 .STEP valid single solids, all .STL watertight volumes.
  2. Printability & Overhang Gate  : <= 200x200x200 mm, z_min ~ 0, bed >= 150 mm2, >45° overhang <= 3.5%.
  3. Bearing & Dowel Insertion Gate: Physical sweep of Ø51.9 (30205), Ø21.9 (608-2RS), Meade v3.1 ring.
  4. All-Pairs & Sweep Collision   : Every individual static/mating pair (incl. 04 vs 05!), 16T vs 608,
                                     Az 360°, El 0-90° (incl. 11c idler!), and Az x El corners.
  5. Dashboard PNG                 : Regenerates media/diagrams/structural_collision_verification.png.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import build123d as bd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cad import assembly_models as AM  # noqa: E402
from cad import params as P  # noqa: E402
from cad import printed_parts as PP  # noqa: E402
from cad.pulleys import pinion_16t_gt2, pinion_16t_htd3m  # noqa: E402

STEP_PRINT_DIR = ROOT / "step" / "printed_parts"
STL_PRINT_DIR = ROOT / "stl" / "printed_parts"
MODELS_DIR = ROOT / "docs" / "models"
OUT_PNG = ROOT / "media" / "diagrams" / "structural_collision_verification.png"

EL_Z = P.EL_Z


def _shape_to_trimesh(shape: bd.Shape, tol: float = 0.08, ang_tol: float = 0.15) -> trimesh.Trimesh:
    verts, faces = shape.tessellate(tolerance=tol, angular_tolerance=ang_tol)
    v = np.array([(pt.X, pt.Y, pt.Z) for pt in verts], dtype=np.float64)
    f = np.array(faces, dtype=np.int64)
    m = trimesh.Trimesh(vertices=v, faces=f, process=True)
    return m


def _load_mesh(path: Path) -> trimesh.Trimesh:
    m = trimesh.load_mesh(path, force="mesh")
    m.process(validate=True)
    return m


def _rot_z(deg: float) -> np.ndarray:
    return trimesh.transformations.rotation_matrix(math.radians(deg), [0, 0, 1])


def _rot_x(deg: float) -> np.ndarray:
    return trimesh.transformations.rotation_matrix(math.radians(deg), [1, 0, 0])


def _trans(x: float, y: float, z: float) -> np.ndarray:
    return trimesh.transformations.translation_matrix([x, y, z])


def _aabb_overlap(a: trimesh.Trimesh, b: trimesh.Trimesh, margin: float = 0.05) -> bool:
    return bool(
        a.bounds[0][0] <= b.bounds[1][0] + margin and a.bounds[1][0] >= b.bounds[0][0] - margin
        and a.bounds[0][1] <= b.bounds[1][1] + margin and a.bounds[1][1] >= b.bounds[0][1] - margin
        and a.bounds[0][2] <= b.bounds[1][2] + margin and a.bounds[1][2] >= b.bounds[0][2] - margin
    )


def _vol_inter(a: trimesh.Trimesh, b: trimesh.Trimesh) -> tuple[float, list | None]:
    if not _aabb_overlap(a, b):
        return 0.0, None
    if not (a.is_volume and b.is_volume):
        # Attempt cleanup via convex? No, fail loudly so non-watertightness is never hidden!
        return -1.0, None
    inter = trimesh.boolean.intersection([a, b], engine="manifold")
    if inter is None or len(inter.faces) == 0:
        return 0.0, None
    v = max(0.0, float(abs(inter.volume)))
    bb = inter.bounds.round(2).tolist() if v > 0.1 else None
    return v, bb


def main() -> None:
    print("=========================================================================")
    print("  MOTORIZED AZ/EL HEAVY MOUNT v4.0 — EXHAUSTIVE 5-GATE VERIFICATION")
    print("=========================================================================")
    all_ok = True

    # ------------------------------------------------------------------
    # GATE 1: B-Rep & Watertightness (all 26 printable parts)
    # ------------------------------------------------------------------
    print("\n=== GATE 1: B-REP VALIDITY, SINGLE SOLID & STL WATERTIGHTNESS ===")
    g1_fail = 0
    for name in PP.PRINTED_PART_BUILDERS:
        sp = STEP_PRINT_DIR / f"{name}.step"
        tp = STL_PRINT_DIR / f"{name}.stl"
        if not sp.exists() or not tp.exists():
            print(f"  [FAIL] {name}: missing file")
            g1_fail += 1
            continue
        shp = bd.import_step(str(sp))
        ns = len(shp.solids())
        valid = shp.is_valid
        m = _load_mesh(tp)
        ok = valid and ns == 1 and m.is_watertight and m.is_volume
        if not ok:
            g1_fail += 1
            print(f"  [FAIL] {name:34s} valid={valid} solids={ns} wt={m.is_watertight} vol={m.is_volume}")
        else:
            print(f"  [PASS] {name:34s} valid=True solids=1 wt=True vol={m.volume/1e3:6.1f} cm3")
    if g1_fail:
        all_ok = False

    # ------------------------------------------------------------------
    # GATE 2: Printability & Support-Free Overhang Audit (Ender 3 V2)
    # ------------------------------------------------------------------
    print("\n=== GATE 2: PRINTABILITY & OVERHANG AUDIT (<=200 mm, bed>=150 mm2, oh45<=3.5%) ===")
    g2_fail = 0
    print_stats = []
    for name in PP.PRINTED_PART_BUILDERS:
        m = _load_mesh(STL_PRINT_DIR / f"{name}.stl")
        bb = m.bounds
        sz = bb[1] - bb[0]
        z0 = bb[0][2]
        fn = m.face_normals
        fa = m.area_faces
        fc = m.triangles_center
        bed = float(fa[(fn[:, 2] < -0.98) & (fc[:, 2] <= z0 + 0.35)].sum())
        oh45 = float(fa[(fn[:, 2] < -0.7071) & (fc[:, 2] > z0 + 0.35)].sum())
        ceil = float(fa[(fn[:, 2] < -0.98) & (fc[:, 2] > z0 + 0.35)].sum())
        oh_pct = 100.0 * oh45 / max(float(m.area), 1.0)
        fit_ok = (sz[0] <= 200.0 and sz[1] <= 200.0 and sz[2] <= 200.0)
        z_ok = abs(z0) <= 0.05
        bed_ok = bed >= 150.0
        oh_ok = oh_pct <= 3.5
        ok = fit_ok and z_ok and bed_ok and oh_ok
        if not ok:
            g2_fail += 1
        status = "PASS" if ok else "WARN"
        print(
            f"  [{status}] {name:34s} sz=({sz[0]:5.1f},{sz[1]:5.1f},{sz[2]:5.1f}) "
            f"z0={z0:5.2f} bed={bed:6.0f}mm2 oh45={oh_pct:4.2f}% ceil={ceil:5.0f}mm2"
        )
        print_stats.append((name, oh_pct, ceil, ok))
    if g2_fail:
        all_ok = False

    # ------------------------------------------------------------------
    # Build individual assembled Build123d meshes for Gates 3 & 4
    # ------------------------------------------------------------------
    m04 = _shape_to_trimesh(PP.p04_az_base_housing_assembled())
    m04a = _shape_to_trimesh(PP.p04a_az_top_retainer_ring_assembled())
    m04b = _shape_to_trimesh(PP.p04b_az_bottom_centering_cap_assembled())
    m04c = _shape_to_trimesh(PP.p04c_az_outer_cup_spacer_assembled())
    m05 = _shape_to_trimesh(PP.p05_az_drive_pod_assembled())
    m05b = _shape_to_trimesh(PP.p05b_az_pod_top_cap_assembled())
    m08 = _shape_to_trimesh(PP.p08_az_turret_deck_assembled())
    m09 = _shape_to_trimesh(PP.p09_el_yoke_cheek_left_assembled())
    m10 = _shape_to_trimesh(PP.p10_el_yoke_cheek_right_assembled())
    m11 = _shape_to_trimesh(PP.p11_el_rear_brace_assembled())
    m11b_l = _shape_to_trimesh(PP._p11b_cap_at(-26.5, 11.5))
    m11b_r = _shape_to_trimesh(PP._p11b_cap_at(38.0, 9.0))
    m11c = _shape_to_trimesh(PP.p11c_el_belt_tensioner_arm_assembled())
    m12 = _shape_to_trimesh(PP.p12_el_saddle_cradle_local())
    m12b_l = _shape_to_trimesh(PP.p12b_el_shaft_spacer_local(-1))
    m12b_r = _shape_to_trimesh(PP.p12b_el_shaft_spacer_local(1))
    m15_l = _shape_to_trimesh(PP.p15_counterweight_arm_hub_local(-1))
    m15_r = _shape_to_trimesh(PP.p15_counterweight_arm_hub_local(1))
    m15b_l = _shape_to_trimesh(PP.p15b_el_preload_sleeve_local(-1))
    m15b_r = _shape_to_trimesh(PP.p15b_el_preload_sleeve_local(1))

    # Bearing & pinion meshes (exact watertight volumes!)
    m_az_b608_lo = _shape_to_trimesh(AM.bearing_608().translate((P.AZ_INTER_X, P.AZ_INTER_Y, P.AZ_INTER_LOW_608_Z0)))
    m_az_b608_hi = _shape_to_trimesh(AM.bearing_608().translate((P.AZ_INTER_X, P.AZ_INTER_Y, P.AZ_INTER_HIGH_608_Z0)))
    m_az_p96 = _shape_to_trimesh(
        PP.inter_pulley_96t_gt2().rotate(bd.Axis.X, 180.0).translate((P.AZ_INTER_X, P.AZ_INTER_Y, P.AZ_GT2_BELT_Z + 5.3))
    )
    m_az_p16_htd = _shape_to_trimesh(
        pinion_16t_htd3m(centered=True).translate((P.AZ_INTER_X, P.AZ_INTER_Y, P.AZ_HTD_BELT_Z))
    )
    m_az_p16_gt2 = _shape_to_trimesh(
        pinion_16t_gt2(centered=True).translate((P.AZ_MOTOR_X, P.AZ_MOTOR_Y, P.AZ_GT2_BELT_Z))
    )
    m_el_b608_l = _shape_to_trimesh(AM.bearing_608().rotate(bd.Axis.Y, 90.0).translate((P.EL_BRG_L_X0, P.EL_INTER_Y, P.EL_INTER_Z)))
    m_el_b608_r = _shape_to_trimesh(AM.bearing_608().rotate(bd.Axis.Y, 90.0).translate((P.EL_BRG_R_X0, P.EL_INTER_Y, P.EL_INTER_Z)))
    m_el_p16_htd = _shape_to_trimesh(pinion_16t_htd3m(centered=True).rotate(bd.Axis.Y, 90.0).translate((P.EL_HTD_X, P.EL_INTER_Y, P.EL_INTER_Z)))
    m_el_p96 = _shape_to_trimesh(PP.inter_pulley_96t_gt2().rotate(bd.Axis.Y, -90.0).translate((P.EL_GT2_X + 5.3, P.EL_INTER_Y, P.EL_INTER_Z)))
    m_el_idler = _shape_to_trimesh(
        AM._cyl(P.B608_OD, 14.0, z0=-7.0).rotate(bd.Axis.Y, 90.0).translate((0.0, PP.EL_IDLER_POS_Y, PP.EL_IDLER_POS_Z))
    )
    # Azimuth 30205 bearings (C=12.0 mm NEU 30205) & M12x140 + 4x ()() Belleville stack
    m_az_b30205_lo = _shape_to_trimesh(AM.bearing_30205().translate((0.0, 0.0, P.AZ_CUP_LOW_Z0)))
    m_az_b30205_hi = _shape_to_trimesh(AM.bearing_30205().rotate(bd.Axis.X, 180.0).translate((0.0, 0.0, P.AZ_CUP_HIGH_Z1)))
    m_az_m12_top = _shape_to_trimesh(
        AM._cyl(12.0, P.M12_AZ_BOLT_LEN, z0=12.0)
        + AM._cyl(P.BELLEVILLE_OD, P.BELLEVILLE_STACK_AZ_H, z0=124.0)
        + AM._hex(19.0, 12.0, z0=124.0 + P.BELLEVILLE_STACK_AZ_H)
    )

    print("\n=== GATE 3b: AZIMUTH C=12.0 CARTRIDGE EXACT Z-STACK ===")
    bb_04b = m04b.bounds
    bb_lo_cup = (AM.bearing_30205().translate((0.0, 0.0, P.AZ_CUP_LOW_Z0))).bounding_box()
    bb_04a = m04a.bounds
    print(f"  04b sleeve top Z = {bb_04b[1][2]:.2f} mm  |  Lower cup open face Z = {P.AZ_CUP_LOW_Z1 - P.B30205_C:.2f} mm  (gap = {(P.AZ_CUP_LOW_Z1 - P.B30205_C) - bb_04b[1][2]:+.2f} mm)")
    print(f"  Upper cup open Z = {P.AZ_CUP_HIGH_Z0 + P.B30205_C:.2f} mm  |  04a step bottom Z    = {bb_04a[0][2]:.2f} mm  (gap = {bb_04a[0][2] - (P.AZ_CUP_HIGH_Z0 + P.B30205_C):+.2f} mm)")
    print(f"  04c spacer Z     = {P.AZ_SPACER_Z0:.2f}..{P.AZ_SPACER_Z1:.2f} mm  (len = {P.AZ_SPACER_LEN:.2f} mm)")
    print(f"  Lower cone Z0    = {bb_lo_cup.min.Z:.2f} mm  |  Upper cone Z1        = {P.AZ_CUP_HIGH_Z1:.2f} mm")

    # ------------------------------------------------------------------
    # GATE 3: Bearing & Dowel Physical Insertion Sweeps (Zero Trapped Bearings!)
    # ------------------------------------------------------------------
    print("\n=== GATE 3: PHYSICAL BEARING & DOWEL INSERTION SWEEP ===")
    g3_fail = 0
    sweeps = [
        ("30205 (Ø51.9) bottom->04 Z=-20..31.25", _shape_to_trimesh(AM._cyl(51.9, 51.25, z0=-20.0)), m04),
        ("30205 (Ø51.9) top->04 Z=59.75..100", _shape_to_trimesh(AM._cyl(51.9, 40.25, z0=59.75)), m04),
        ("30205 (Ø51.9) outer->09 X=-100..-66.8", _shape_to_trimesh(AM._cyl(51.9, 33.2, z0=-100.0).rotate(bd.Axis.Y, 90.0).translate((0, 0, EL_Z))), m09),
        ("30205 (Ø51.9) outer->10 X=+66.8..+100", _shape_to_trimesh(AM._cyl(51.9, 33.2, z0=66.8).rotate(bd.Axis.Y, 90.0).translate((0, 0, EL_Z))), m10),
        ("608 (Ø21.9) +Z->05 lower pocket Z=34..80", _shape_to_trimesh(AM._cyl(21.9, 46.0, z0=34.0, x=P.AZ_INTER_X, y=P.AZ_INTER_Y)), m05),
        ("608 (Ø21.9) +Z->05b upper pocket Z=96..115", _shape_to_trimesh(AM._cyl(21.9, 19.0, z0=96.0, x=P.AZ_INTER_X, y=P.AZ_INTER_Y)), m05b),
        ("608 (Ø21.9) +Z->11 LEFT open saddle", _shape_to_trimesh(bd.Box(6.8, 21.9, 50.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate((P.EL_BRG_L_X0 + 0.1, P.EL_INTER_Y, P.EL_INTER_Z))), m11),
        ("608 (Ø21.9) +Z->11 RIGHT open saddle", _shape_to_trimesh(bd.Box(6.8, 21.9, 50.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate((P.EL_BRG_R_X0 + 0.1, P.EL_INTER_Y, P.EL_INTER_Z))), m11),
        ("Meade v3.1 dowel (Ø22.0x3.5)->04b pocket", _shape_to_trimesh(AM._cyl(22.0, 3.5, z0=0.0)), m04b),
    ]
    for lbl, cyl, tgt in sweeps:
        v, bb = _vol_inter(cyl, tgt)
        st = "PASS" if (0.0 <= v <= 0.5) else "FAIL"
        if st == "FAIL":
            g3_fail += 1
        print(f"  [{st}] {lbl:46s} vol={v:7.2f} mm3  bb={bb}")
    if g3_fail:
        all_ok = False

    # ------------------------------------------------------------------
    # GATE 4: Exhaustive All-Pairs Static, Mating & Dynamic Collision Audit
    # ------------------------------------------------------------------
    M = {n: _load_mesh(MODELS_DIR / f"{n}.stl") for n in [
        "az_motor_nema17", "az_belts_rubber", "az_bull_pulley_petg",
        "el_motor_nema17", "el_belts_rubber", "el_bull_pulley_local",
        "el_shaft_steel_local", "el_counterweights_local",
        "payload_vixen_saddle_local", "payload_telescope_meade70_local",
        "payload_dish_bracket_local", "payload_dish_1m_local",
        "base_heavy_pier_steel", "base_meade_tripod_black",
        "base_meade_v2_adapter", "base_adapter_meade_sub",
        "electronics_box_petg",
    ]}

    checks: list[dict] = []

    def chk(lbl: str, grp: str, a: trimesh.Trimesh, b: trimesh.Trimesh, allow: float = 0.5) -> float:
        v, bb = _vol_inter(a, b)
        st = "PASS" if (0.0 <= v <= allow) else "FAIL"
        checks.append({"label": lbl, "group": grp, "vol": v, "status": st, "bb": bb})
        if st == "FAIL":
            print(f"  [FAIL] {lbl:56s} vol={v:8.2f} mm3  bb={bb}")
        return v

    print("\n=== GATE 4a: ALL INDIVIDUAL STATIC & MATING PAIRS (INCL. 04 vs 05!) ===")
    static_pairs = [
        ("04 Housing vs 05 Drive Pod (WAS 4228 mm3!)", m04, m05),
        ("04 Housing vs 05b Top Cap", m04, m05b),
        ("04 Housing vs 04a Top Retainer Ring", m04, m04a),
        ("04 Housing vs 04b Bottom Centering Cap", m04, m04b),
        ("04 Housing vs 04c Outer Cup Spacer", m04, m04c),
        ("05 Drive Pod vs 05b Top Cap", m05, m05b),
        ("05 Drive Pod vs Az Motor NEMA 17", m05, M["az_motor_nema17"]),
        ("04 Housing vs Az Belts", m04, M["az_belts_rubber"]),
        ("05 Drive Pod vs Az Belts", m05, M["az_belts_rubber"]),
        ("05b Top Cap vs Az Belts", m05b, M["az_belts_rubber"]),
        ("05 Drive Pod vs Az 96T GT2 Pulley", m05, m_az_p96),
        ("05 Drive Pod vs Az 16T HTD-3M Pinion", m05, m_az_p16_htd),
        ("Az 16T HTD-3M vs Az Upper 608-2RS", m_az_p16_htd, m_az_b608_hi),
        ("Az 16T HTD-3M vs Az 96T GT2", m_az_p16_htd, m_az_p96),
        ("Az 96T GT2 vs Az Lower 608-2RS", m_az_p96, m_az_b608_lo),
        ("Az 16T GT2 Pinion vs 05 Drive Pod", m_az_p16_gt2, m05),
        ("04 Housing vs Az Bull Pulley", m04, M["az_bull_pulley_petg"]),
        ("08 Turret vs 09 Left Cheek", m08, m09),
        ("08 Turret vs 10 Right Cheek", m08, m10),
        ("08 Turret vs 11 El Cradle", m08, m11),
        ("09 Left Cheek vs 11 El Cradle", m09, m11),
        ("10 Right Cheek vs 11 El Cradle", m10, m11),
        ("11 El Cradle vs 11b Left Cap", m11, m11b_l),
        ("11 El Cradle vs 11b Right Cap", m11, m11b_r),
        ("11 El Cradle vs 11c Idler Arm", m11, m11c),
        ("11c Idler Arm vs El Motor NEMA 17", m11c, M["el_motor_nema17"]),
        ("El Idler Roller vs El Motor NEMA 17", m_el_idler, M["el_motor_nema17"]),
        ("11 El Cradle vs El Motor NEMA 17", m11, M["el_motor_nema17"]),
        ("11 El Cradle vs El Belts", m11, M["el_belts_rubber"]),
        ("09/10 Cheeks vs El Belts", m09, M["el_belts_rubber"]),
        ("11 El Cradle vs El 96T GT2 Pulley", m11, m_el_p96),
        ("11 El Cradle vs El 16T HTD-3M Pinion", m11, m_el_p16_htd),
        ("El 16T HTD-3M vs El Left 608-2RS", m_el_p16_htd, m_el_b608_l),
        ("El 16T HTD-3M vs El 96T GT2", m_el_p16_htd, m_el_p96),
        ("El 96T GT2 vs El Right 608-2RS", m_el_p96, m_el_b608_r),
        ("12 Cradle vs El Bull Pulley (local)", m12, M["el_bull_pulley_local"]),
        ("12 Cradle vs 12b Spacer L", m12, m12b_l),
        ("12 Cradle vs 12b Spacer R", m12, m12b_r),
        ("12b Spacer L vs 09 Cheek (local->world)", m12b_l.copy().apply_transform(_trans(0, 0, EL_Z)), m09),
        ("12b Spacer R vs 10 Cheek (local->world)", m12b_r.copy().apply_transform(_trans(0, 0, EL_Z)), m10),
        ("15 CW Hub L vs 15b Preload Sleeve L", m15_l, m15b_l),
        ("15 CW Hub R vs 15b Preload Sleeve R", m15_r, m15b_r),
        ("Meade v3.1 Base vs 04 Housing", M["base_meade_v2_adapter"], m04),
        ("Meade v3.1 Base vs 04b Centering Cap", M["base_meade_v2_adapter"], m04b),
        ("Meade v3.1 Base vs 05 Drive Pod", M["base_meade_v2_adapter"], m05),
        ("Meade v3.1 HW vs 04 Housing", M["base_adapter_meade_sub"], m04),
        ("Meade v3.1 HW vs 04b Centering Cap", M["base_adapter_meade_sub"], m04b),
        ("04a Top Retainer Ring vs Az Upper 30205 (C=12)", m04a, m_az_b30205_hi),
        ("04b Bottom Cap vs Az Lower 30205 (C=12)", m04b, m_az_b30205_lo),
        ("Az M12x140 + 4x Belleville vs 11 El Cradle", m_az_m12_top, m11),
        ("Az M12x140 + 4x Belleville vs El Motor NEMA 17", m_az_m12_top, M["el_motor_nema17"]),
        ("Az M12x140 + 4x Belleville vs El Belts", m_az_m12_top, M["el_belts_rubber"]),
    ]
    for lbl, a, b in static_pairs:
        v = chk(lbl, "Static/Mating", a, b)
        if 0.0 <= v <= 0.5:
            print(f"  [PASS] {lbl:56s} vol={v:5.2f} mm3")

    print("\n=== GATE 4b: FULL 360° AZIMUTH SWEEP ===")
    for az in (0, 30, 60, 90, 135, 180, 225, 270, 315):
        td = m08.copy().apply_transform(_rot_z(az))
        v1 = chk(f"08 Turret vs 05 Pod (Az={az}°)", "Az 360°", td, m05)
        v2 = chk(f"08 Turret vs 05b Cap (Az={az}°)", "Az 360°", td, m05b)
        v3 = chk(f"08 Turret vs Meade v3.1 (Az={az}°)", "Az 360°", td, M["base_meade_v2_adapter"])
        if max(v1, v2, v3) <= 0.5:
            print(f"  [PASS] Az={az:3d}°  08 vs 05={v1:.2f}  05b={v2:.2f}  Meade={v3:.2f} mm3")

    print("\n=== GATE 4c: EXHAUSTIVE 0°–90° ELEVATION SWEEP (INCL. 11c IDLER!) ===")
    els = [0, 15, 30, 45, 60, 75, 82, 90]
    row_names = ["12 Cradle + Spacers", "13 Vixen + Meade 70", "14 Dish Brkt + 1.0m", "15 CW Hubs + Sleeves"]
    mat = np.zeros((len(row_names), len(els)))

    turret_targets = [
        ("09_cheek_L", m09), ("10_cheek_R", m10), ("11_cradle", m11),
        ("11b_cap_L", m11b_l), ("11b_cap_R", m11b_r), ("11c_idler", m11c),
        ("el_idler_r", m_el_idler), ("el_belts", M["el_belts_rubber"]),
        ("el_motor", M["el_motor_nema17"]), ("08_turret", m08),
        ("05_pod", m05), ("05b_cap", m05b),
    ]
    extra_dish = [("pier", M["base_heavy_pier_steel"]), ("elec_box", M["electronics_box_petg"])]

    for j, el in enumerate(els):
        tf = _trans(0, 0, EL_Z) @ _rot_x(el)
        cradle = m12.copy().apply_transform(tf)
        vixen = M["payload_vixen_saddle_local"].copy().apply_transform(tf)
        tele = M["payload_telescope_meade70_local"].copy().apply_transform(tf)
        dbrkt = M["payload_dish_bracket_local"].copy().apply_transform(tf)
        dish = M["payload_dish_1m_local"].copy().apply_transform(tf)
        cw = M["el_counterweights_local"].copy().apply_transform(tf)

        v0 = max(chk(f"12 Cradle vs {tn} @ El={el}°", "El Sweep", cradle, tb) for tn, tb in turret_targets)
        v1 = max(chk(f"{pn} vs {tn} @ El={el}°", "El Sweep", pm, tb)
                 for pn, pm in (("Vixen", vixen), ("Meade70", tele)) for tn, tb in turret_targets)
        v2 = max(chk(f"{pn} vs {tn} @ El={el}°", "El Sweep", pm, tb)
                 for pn, pm in (("DishBrkt", dbrkt), ("Dish1m", dish)) for tn, tb in turret_targets + extra_dish)
        v3 = max(chk(f"CW vs {tn} @ El={el}°", "El Sweep", cw, tb)
                 for tn, tb in (("09_L", m09), ("10_R", m10), ("08", m08), ("05", m05), ("05b", m05b),
                                ("Meade", M["base_meade_v2_adapter"]), ("pier", M["base_heavy_pier_steel"])))
        mat[0, j], mat[1, j], mat[2, j], mat[3, j] = v0, v1, v2, v3
        print(f"  El={el:2d}°  cradle={v0:6.2f}  vixen+tele={v1:6.2f}  dish={v2:6.2f}  cw={v3:6.2f} mm3")

    print("\n=== GATE 4d: AZ x EL CORNERS ===")
    for az in (45, 90, 180):
        t_az = _rot_z(az)
        for el in (0, 90):
            tf = t_az @ _trans(0, 0, EL_Z) @ _rot_x(el)
            cw = M["el_counterweights_local"].copy().apply_transform(tf)
            dish = M["payload_dish_1m_local"].copy().apply_transform(tf)
            vc = max(chk(f"CW vs 05 Az={az} El={el}", "Az×El", cw, m05),
                     chk(f"CW vs 05b Az={az} El={el}", "Az×El", cw, m05b),
                     chk(f"CW vs pier Az={az} El={el}", "Az×El", cw, M["base_heavy_pier_steel"]))
            vd = max(chk(f"Dish vs 05 Az={az} El={el}", "Az×El", dish, m05),
                     chk(f"Dish vs pier Az={az} El={el}", "Az×El", dish, M["base_heavy_pier_steel"]),
                     chk(f"Dish vs elec Az={az} El={el}", "Az×El", dish, M["electronics_box_petg"]))
            print(f"  Az={az:3d}° El={el:2d}°  cw={vc:6.2f}  dish={vd:6.2f} mm3")

    n_pass = sum(1 for c in checks if c["status"] == "PASS")
    n_tot = len(checks)
    if n_pass != n_tot:
        all_ok = False

    # ------------------------------------------------------------------
    # GATE 6: 3D Fastener-vs-Fastener, M12/Motor & Nut-Pocket Access Audit
    # ------------------------------------------------------------------
    print("\n=== GATE 6: 3D FASTENER COLLISIONS, M12/MOTOR CLEARANCE & NUT ACCESS ===")
    g6_checks: list[tuple[str, float]] = []

    def g6_chk(lbl: str, a: trimesh.Trimesh, b: trimesh.Trimesh, allow: float = 0.05) -> None:
        v, bb = _vol_inter(a, b)
        ok = (0.0 <= v <= allow)
        g6_checks.append((lbl, v if ok else -max(1.0, abs(v))))
        st = "PASS" if ok else "FAIL"
        if not ok:
            print(f"  [FAIL] {lbl:56s} vol={v:8.2f} mm3  bb={bb}")
        else:
            print(f"  [PASS] {lbl:56s} vol={v:5.2f} mm3")

    # M12 preload bolt (Az) & threaded rod (El local)
    m_az_m12 = _shape_to_trimesh(AM._cyl(12.0, P.M12_AZ_BOLT_LEN, z0=12.0))
    m_el_m12 = _shape_to_trimesh(AM._cyl(12.0, P.M12_EL_ROD_LEN, z0=-P.M12_EL_ROD_LEN * 0.5).rotate(bd.Axis.Y, 90.0))

    # 5x Tangential M5x45 lock bolts
    m_lock08 = _shape_to_trimesh(AM._cyl(5.0, 45.0, z0=-22.5).rotate(bd.Axis.Y, 90.0).translate((0.0, P.CROSS_PIN_OFFSET, P.TURRET_Z0 - P.TURRET_COLLAR_H * 0.5)))
    g6_chk("Tangential M5x45 (08) vs Az M12x140 bolt", m_lock08, m_az_m12)

    for side_i, lbl in ((-1, "L"), (1, "R")):
        xc_lock = side_i * (P.CRADLE_ARM_X0 + P.CRADLE_ARM_T + P.CRADLE_CLAMP_T * 0.5)
        ml12 = _shape_to_trimesh(AM._cyl(5.0, 45.0, z0=-22.5).rotate(bd.Axis.X, -90.0).translate((xc_lock, 0.0, P.CROSS_PIN_OFFSET)))
        g6_chk(f"Tangential M5x45 (12-{lbl}) vs El M12x282 rod", ml12, m_el_m12)

    ang_cw = math.radians(P.CW_ARM_ANGLE_DEG)
    p15_dy, p15_dz = P.CROSS_PIN_OFFSET * math.cos(ang_cw), P.CROSS_PIN_OFFSET * math.sin(ang_cw)
    for side_i, lbl in ((-1, "L"), (1, "R")):
        x15 = side_i * (P.CW_HUB_X0 + P.CW_ARM_W * 0.5)
        ml15 = _shape_to_trimesh(
            AM._cyl(5.0, 45.0, z0=-22.5).translate((x15, 0.0, 0.0)).rotate(bd.Axis.X, P.CW_ARM_ANGLE_DEG).translate((0.0, p15_dy, p15_dz))
        )
        g6_chk(f"Tangential M5x45 (15-{lbl}) vs El M12x282 rod", ml15, m_el_m12)

    # 11c M5x20 idler bolts vs El NEMA 17 motor
    m_11c_bolts = []
    for sz in (164.0, 180.0):
        mb = _shape_to_trimesh(AM._cyl(5.0, 20.0, z0=-41.0).rotate(bd.Axis.Y, 90.0).translate((0.0, -44.0, sz)))
        m_11c_bolts.append((f"M5x20_11c_z{int(sz)}", mb))
        g6_chk(f"11c Idler M5x20 (Z={int(sz)}) vs El Motor NEMA 17", mb, M["el_motor_nema17"])

    # Fastener clusters in 08 (6x M6 bull, 4x M5 deck, 8x M6 cheek, lock08)
    f08_bull = [(f"08_M6bull_{int(a)}", _shape_to_trimesh(AM._cyl(6.0, 40.0, z0=P.TURRET_Z1 - 51.0, x=P.HTD_BOLT_R * math.cos(math.radians(a)), y=P.HTD_BOLT_R * math.sin(math.radians(a))))) for a in P.HTD_BOLT_ANGLES]
    f08_deck = [(f"08_M5deck_{sx}_{sy}", _shape_to_trimesh(AM._cyl(5.0, 25.0, z0=P.TURRET_Z0 + 8.0, x=sx, y=sy))) for sx, sy in ((-39.0, -44.0), (39.0, -44.0), (-6.0, 50.0), (14.0, 50.0))]
    f08_cheek = [(f"08_M6cheek_{sx}_{sy}", _shape_to_trimesh(AM._cyl(6.0, 35.0, z0=P.TURRET_Z0 + 6.6, x=sx, y=sy))) for sx in (-P.YOKE_X_CENTER, P.YOKE_X_CENTER) for sy in (-58.0, -20.0, 20.0, 58.0)]
    for bname, bm in f08_bull:
        g6_chk(f"Tangential M5x45 (08) vs {bname}", m_lock08, bm)
    for bname, bm in f08_deck:
        g6_chk(f"Tangential M5x45 (08) vs {bname}", m_lock08, bm)
        for bn2, bm2 in f08_cheek:
            g6_chk(f"{bname} vs {bn2}", bm, bm2)
        for bn2, bm2 in f08_bull:
            g6_chk(f"{bname} vs {bn2}", bm, bm2)

    # Fastener clusters in 11 (4x M4 cap, 4x M6 side cheek, 4x M5 deck, 2x M5 idler)
    f11_m4 = [(f"11_M4cap_{i}", _shape_to_trimesh(AM._cyl(4.0, 20.0, z0=161.0, x=sx_c, y=P.EL_INTER_Y + sy_o))) for i, (sx_c, sy_o) in enumerate(((-20.75, -16.5), (-20.75, 16.5), (42.5, -16.5), (42.5, 16.5)))]
    f11_m6s = [(f"11_M6side_{side}_{int(sy)}", _shape_to_trimesh(AM._cyl(6.0, 35.0, z0=40.0 if side > 0 else -75.0).rotate(bd.Axis.Y, 90.0).translate((0.0, sy, 155.0)))) for side in (-1, 1) for sy in (-44.0, 54.0)]
    for n1, b1 in f11_m4:
        for n2, b2 in f11_m6s + f08_deck + m_11c_bolts:
            g6_chk(f"{n1} vs {n2}", b1, b2)
    for n1, b1 in f11_m6s:
        for n2, b2 in f08_deck + m_11c_bolts:
            g6_chk(f"{n1} vs {n2}", b1, b2)
        # 09/10 bottom M6 cheek bolts vs side M6 cheek bolts
        for n2, b2 in f08_cheek:
            g6_chk(f"{n1} vs {n2}", b1, b2)
    for n1, b1 in m_11c_bolts:
        for n2, b2 in f08_deck:
            g6_chk(f"{n1} vs {n2}", b1, b2)

    # Captive Nut Insertion Sweeps (zero blocked/sealed pockets!)
    for sy in (-58.0, -20.0, 20.0, 58.0):
        # Right cheek outer face is +82.0 (local +12.0), slide M6 nut (10.0x5.0) straight in along -X!
        s_r = _shape_to_trimesh(bd.Box(15.0, 10.0, 5.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate((P.YOKE_X_CENTER - 3.5, sy, 141.3)))
        s_l = _shape_to_trimesh(bd.Box(15.0, 10.0, 5.0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.MIN)).translate((-P.YOKE_X_CENTER + 3.5, sy, 141.3)))
        g6_chk(f"Nut sweep M6 -> 10 Right Cheek (Y={int(sy)})", s_r, m10)
        g6_chk(f"Nut sweep M6 -> 09 Left Cheek (Y={int(sy)})", s_l, m09)
    for sx_c, sy_o in ((-20.75, -16.5), (-20.75, 16.5), (42.5, -16.5), (42.5, 16.5)):
        by_c = P.EL_INTER_Y + sy_o
        y0_sw = (P.EL_INTER_Y - 25.0) if sy_o < 0 else by_c
        ylen_sw = (by_c - y0_sw) if sy_o < 0 else ((P.EL_INTER_Y + 25.0) - by_c)
        sw = _shape_to_trimesh(bd.Box(7.0, ylen_sw, 3.6, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate((sx_c, y0_sw, 160.8)))
        g6_chk(f"Nut sweep M4 -> 11 Pedestal ({sx_c:.1f},{by_c:.1f})", sw, m11)
    for sz in (164.0, 180.0):
        sw5 = _shape_to_trimesh(AM._cyl(8.0, 6.0, z0=-26.0).rotate(bd.Axis.Y, 90.0).translate((0.0, -44.0, sz)))
        g6_chk(f"Nut sweep M5 -> 11 Idler Boss (Z={int(sz)})", sw5, m11)

    g6_pass = sum(1 for _, v in g6_checks if v >= 0.0)
    g6_tot = len(g6_checks)
    if g6_pass != g6_tot:
        all_ok = False

    # Render Dashboard PNG
    _render_dashboard(mat, row_names, els, checks, g1_fail, g2_fail, g3_fail)

    print("\n=========================================================================")
    print(f"  FINAL VERDICT: G1_fail={g1_fail}  G2_warn={g2_fail}  G3_fail={g3_fail}  G4={n_pass}/{n_tot}  G6={g6_pass}/{g6_tot}")
    print(f"  STATUS: {'ALL GATES PASSED!' if all_ok else 'ISSUES FOUND — SEE ABOVE'}")
    print("=========================================================================")
    sys.exit(0 if all_ok else 1)


def _render_dashboard(mat, row_names, els, checks, g1_fail, g2_fail, g3_fail) -> None:
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "figure.facecolor": "#0d1117", "axes.facecolor": "#161b22",
        "axes.edgecolor": "#30363d", "axes.labelcolor": "#e6edf3",
        "text.color": "#e6edf3", "xtick.color": "#9da7b3", "ytick.color": "#9da7b3",
        "grid.color": "#262c36", "font.family": "DejaVu Sans",
    })
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 9.2), dpi=100, gridspec_kw={"width_ratios": [1.18, 1.05]})
    fig.subplots_adjust(left=0.12, right=0.96, top=0.73, bottom=0.13, wspace=0.40)

    n_pass = sum(1 for c in checks if c["status"] == "PASS")
    n_tot = len(checks)
    ok_all = (g1_fail == 0 and g3_fail == 0 and n_pass == n_tot)
    badge_col = "#22c55e" if ok_all else "#ef4444"

    fig.text(0.035, 0.935, "v4.0 Build123d Zero-Slack Verification & PETG Structural FoS",
             fontsize=19.5, fontweight="bold", color="#f0f6fc")
    fig.text(0.035, 0.892,
             f"26 Exact B-Rep Parts | G1={26-g1_fail}/26 Valid | G3={9-g3_fail}/9 Insertion Sweeps | G4={n_pass}/{n_tot} Boolean Checks",
             fontsize=11.3, color="#8b949e")
    fig.text(0.805, 0.912, f"{n_pass}/{n_tot} ZERO-CLASH" if ok_all else f"{n_tot - n_pass} ISSUES!",
             fontsize=11.5, fontweight="bold", color=badge_col,
             bbox=dict(boxstyle="round,pad=0.45", facecolor="#0d1117", edgecolor=badge_col, linewidth=1.8))

    vmax_plot = max(5.0, float(mat.max()))
    im = ax1.imshow(mat, cmap="RdYlGn_r", vmin=0.0, vmax=vmax_plot, aspect="auto")
    ax1.set_xticks(range(len(els)))
    ax1.set_xticklabels([f"{e}°" for e in els], fontsize=9.8)
    ax1.set_yticks(range(len(row_names)))
    ax1.set_yticklabels(row_names, fontsize=10.2)
    ax1.set_xlabel("Elevation Angle (El = 0° Horizon → 90° Zenith Stow)", fontsize=10.5)
    ax1.set_title("(a) All-Part Boolean Interference Matrix (mm³)\nIncl. 11c Idler, 05b Cap, Meade v3.1, Belts, Pier & Elec Box",
                  fontsize=11.6, fontweight="bold", pad=14, color="#f0f6fc")
    for i in range(len(row_names)):
        for j in range(len(els)):
            v = mat[i, j]
            ax1.text(j, i, "0.0\nOK" if v <= 0.5 else f"{v:.0f}\nHIT", ha="center", va="center",
                     fontsize=8.8, fontweight="bold", color="#0d1117" if v <= 0.5 else "#ffffff")
    cbar = fig.colorbar(im, ax=ax1, fraction=0.04, pad=0.03)
    cbar.set_label("Max Intersection Vol (mm³)", color="#c9d1d9")

    # Closed-form anisotropic PETG structural FoS bounds
    def wind_f(v_kmh: float) -> float:
        return 0.5 * 1.225 * (v_kmh / 3.6) ** 2 * (math.pi * 0.5 ** 2) * 1.4

    F40, F50 = wind_f(40.0), wind_f(50.0)
    M40, M50 = F40 * 0.12, F50 * 0.14
    fos_data = [
        {"part": "09/10 A-Frame Cheeks\n(XY Bending)", "fos40": 45.0 / ((F40 * 170.0 + 14.0 * 9.81 * 50.0) / 51200.0), "fos50": 45.0 / ((F50 * 170.0 + 14.0 * 9.81 * 50.0) / 51200.0)},
        {"part": "12 Clamped Cradle\n(14 mm PETG)", "fos40": 45.0 / ((M40 * 1000.0 * 0.35 + 10.0 * 9.81 * 20.0) / (104.0 * 14.0 ** 2 / 6.0)), "fos50": 45.0 / ((M50 * 1000.0 * 0.35 + 10.0 * 9.81 * 20.0) / (104.0 * 14.0 ** 2 / 6.0))},
        {"part": "06 176T HTD-3M\n(Tooth Shear)", "fos40": 18.0 / ((M40 / 0.08403) / (30.0 * 15.0 * 1.5)), "fos50": 18.0 / ((M50 / 0.08403) / (30.0 * 15.0 * 1.5))},
        {"part": "15 Flat CW Arm Hub\n(20×38 mm XY)", "fos40": 45.0 / ((2.5 * 9.81 * 112.0 * 1.2) / (20.0 * 38.0 ** 2 / 6.0)), "fos50": 45.0 / ((2.5 * 9.81 * 112.0 * 1.8) / (20.0 * 38.0 ** 2 / 6.0))},
        {"part": "14 Dish Bracket\n(45° Gusset Z)", "fos40": 28.0 / ((M40 * 1000.0 * 0.5) / (60.0 * 12.0 ** 2 / 6.0 * 2.5)), "fos50": 28.0 / ((M50 * 1000.0 * 0.5) / (60.0 * 12.0 ** 2 / 6.0 * 2.5))},
        {"part": "04 Straight-Bore\n(Ø80 Barrel Comp.)", "fos40": 50.0 / ((2500.0 + F40 * 2.5) / (math.pi * (80.0 ** 2 - 52.15 ** 2) / 4.0)), "fos50": 50.0 / ((2500.0 + F50 * 3.0) / (math.pi * (80.0 ** 2 - 52.15 ** 2) / 4.0))},
    ]
    y = np.arange(len(fos_data))
    h = 0.34
    bars40 = ax2.barh(y + h / 2, [min(d["fos40"], 40.0) for d in fos_data], height=h, color="#38bdf8", edgecolor="#0d1117", label="Operating 40 km/h Wind (9.98 N·m)")
    bars50 = ax2.barh(y - h / 2, [min(d["fos50"], 40.0) for d in fos_data], height=h, color="#f59e0b", edgecolor="#0d1117", label="Peak Gust 50 km/h Survival (18.18 N·m)")
    ax2.axvline(2.5, color="#22c55e", linestyle="--", linewidth=1.6, label="Target FoS ≥ 2.5× (PETG)")
    ax2.axvline(1.0, color="#ef4444", linestyle=":", linewidth=1.6, label="Yield Limit (1.0×)")
    ax2.set_yticks(y)
    ax2.set_yticklabels([d["part"] for d in fos_data], fontsize=9.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 48)
    ax2.set_xlabel("Analytical Factor of Safety (× Yield, display capped @ 40×)", fontsize=10.2)
    ax2.set_title("(b) Anisotropic PETG Safety Factors (Closed-Form)\n4–6 Walls, 40–50% Gyroid | Print Orientation Accounted",
                  fontsize=11.6, fontweight="bold", pad=48, color="#f0f6fc")
    ax2.grid(axis="x", alpha=0.35)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), ncol=2, facecolor="#0d1117", edgecolor="#30363d", fontsize=8.3)
    for b, d in zip(bars40, fos_data):
        raw = d["fos40"]
        ax2.text(min(raw, 40.0) + 0.5, b.get_y() + b.get_height() / 2,
                 f"{raw:.1f}×" if raw < 40 else f"{raw:.0f}× (>40)", va="center", fontsize=8.5, color="#7dd3fc", fontweight="bold")
    for b, d in zip(bars50, fos_data):
        raw = d["fos50"]
        ax2.text(min(raw, 40.0) + 0.5, b.get_y() + b.get_height() / 2,
                 f"{raw:.1f}×" if raw < 40 else f"{raw:.0f}× (>40)", va="center", fontsize=8.5, color="#fcd34d", fontweight="bold")

    fig.text(0.035, 0.035,
             "v4.0 Build123d Exact B-Rep  |  Straight-Bore 30205 Cartridge  |  Dual-Pillar Az Pod  |  "
             "Clamped + Cross-Pinned Shafts  |  Open-Top 608 Saddles + Idler  |  Belleville Preload",
             fontsize=9.1, color="#8b949e")
    fig.savefig(OUT_PNG, facecolor="#0d1117")
    plt.close(fig)
    print(f"\nSaved dashboard -> {OUT_PNG}")


if __name__ == "__main__":
    main()
