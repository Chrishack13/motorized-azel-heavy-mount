"""Build123d v4.0 Hardware, Payloads, and Modular PBR Assembly Builders.

Exports exact matching PBR STL buckets for docs/index.html (27 total files —
4 Meade Infinity 70 v3.1 tripod STLs are preserved untouched in docs/models/)
plus full color-tagged STEP assembly (step/azel_mount_v4_assembly.step).
"""

from __future__ import annotations

import math
from typing import Callable

import build123d as bd

from . import params as P
from . import printed_parts as PP
from .pulleys import (
    belt_loop_3d,
    bull_pulley_176t_htd3m,
    inter_pulley_96t_gt2,
    pinion_16t_gt2,
    pinion_16t_htd3m,
)


def _cyl(d: float, h: float, z0: float = 0.0, x: float = 0.0, y: float = 0.0) -> bd.Part:
    return bd.Cylinder(
        radius=d * 0.5,
        height=h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).translate((x, y, z0))


def _hex(af: float, h: float, z0: float = 0.0) -> bd.Part:
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        bd.RegularPolygon(radius=af / math.sqrt(3.0), side_count=6)
    return bd.extrude(sk.sketch, amount=h)


def _rrect(w: float, d: float, h: float, r: float = 4.0, z0: float = 0.0) -> bd.Part:
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        bd.RectangleRounded(w, d, r)
    return bd.extrude(sk.sketch, amount=h)


def _compound(shapes: list[bd.Shape]) -> bd.Compound:
    return bd.Compound(children=[s for s in shapes if s is not None])


# ============================================================================
# Standard Hardware Helpers (for Visuals & Collision Checks)
# ============================================================================
def bearing_30205() -> bd.Part:
    """30205 Tapered roller bearing: outer cup C=P.B30205_C (12 mm for NEU 30205, back at Z=16.25), inner cone B=15 (back at Z=0)."""
    # Cone back at Z=0 (wide face facing -Z for O-arrangement), cup back at Z=16.25 (facing +Z)
    cup = _cyl(P.B30205_OD, P.B30205_C, z0=P.B30205_T - P.B30205_C)
    cone = _cyl(38.0, P.B30205_B, z0=0.0)
    bore = _cyl(P.B30205_ID, P.B30205_T + 2.0, z0=-1.0)
    return (cup + cone) - bore


def bearing_608() -> bd.Part:
    return _cyl(P.B608_OD, P.B608_W, z0=0.0) - _cyl(P.B608_ID, P.B608_W + 2.0, z0=-1.0)


def nema17_body() -> bd.Compound:
    """42x42x40 mm NEMA 17 body Z=0..40, boss Z=40..42, shaft Z=40..62."""
    body = _rrect(P.NEMA_W, P.NEMA_W, P.NEMA_H, r=3.8, z0=0.0)
    boss = _cyl(P.NEMA_BOSS_D, 2.1, z0=P.NEMA_H - 0.1)
    shaft = _cyl(P.NEMA_SHAFT_D, P.NEMA_SHAFT_LEN + 0.1, z0=P.NEMA_H - 0.1)
    return _compound([body + boss + shaft])


def hex_bolt(d: float = 8.0, length: float = 25.0) -> bd.Part:
    head = _hex(d * 1.5, d * 0.65, z0=0.0)
    shank = _cyl(d, length + 0.1, z0=-length)
    return head + shank


# ============================================================================
# Azimuth Stationary Assemblies & Hardware
# ============================================================================
def base_heavy_pier_steel() -> bd.Compound:
    pier_h = 840.0
    pier_d = 114.3
    top_z = -P.PIER_FLANGE_H
    bot_z = top_z - pier_h

    shapes: list[bd.Shape] = [
        _cyl(178.0, 12.0, z0=top_z - 12.0),
        _cyl(pier_d, pier_h - 12.0, z0=bot_z),
    ]
    for ang in (30.0, 150.0, 270.0):
        leg = bd.Box(315.0, 44.0, 38.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
            (45.0, 0.0, bot_z + 18.0)
        )
        # Angled leg strut (Plane.XZ normal = -Y -> offset(22.0) is world Y=-22, amount=-44 sweeps -22..+22)
        with bd.BuildSketch(bd.Plane.XZ.offset(22.0)) as sk:
            bd.Polygon((45.0, bot_z + 140.0), (65.0, bot_z + 185.0), (405.0, bot_z + 54.0), (360.0, bot_z + 18.0), align=None)
        leg_s = bd.extrude(sk.sketch, amount=-44.0)
        foot = _cyl(76.0, 34.0, z0=bot_z - 14.0, x=382.0, y=0.0)
        rod = _cyl(16.0, 56.0, z0=bot_z + 16.0, x=382.0, y=0.0)
        shapes.append((leg_s + foot + rod).rotate(bd.Axis.Z, ang))
    return _compound(shapes)


def base_adapter_pier_sub() -> bd.Compound:
    return _compound([PP.p02_base_adapter_pier_assembled()])


def az_housing_petg() -> bd.Compound:
    return _compound([
        PP.p04_az_base_housing_assembled(),
        PP.p04a_az_top_retainer_ring_assembled(),
        PP.p04b_az_bottom_centering_cap_assembled(),
        PP.p04c_az_outer_cup_spacer_assembled(),
    ])


def az_drive_pod_petg() -> bd.Compound:
    return _compound([
        PP.p05_az_drive_pod_assembled(),
        PP.p05b_az_pod_top_cap_assembled(),
    ])


def az_hardware_steel() -> bd.Compound:
    """Az Ø25x3 tube, M12 preload rod + Belleville + washers, 2x 30205 O-arr,
    Ø8x72 rod, 2x 608-2RS, 96T GT2 pulley (hub-down!), 16T GT2 & 16T HTD-3M pinions,
    and 6x M8 universal flange bolts.
    """
    tube = _cyl(P.SHAFT_MAIN_OD, P.SHAFT_AZ_LEN, z0=P.SHAFT_AZ_Z0) - _cyl(
        P.SHAFT_MAIN_ID, P.SHAFT_AZ_LEN + 2.0, z0=P.SHAFT_AZ_Z0 - 1.0
    )
    # Lower M12 bolt head inside 04b recess (Z=4.5..12.0), DIN 9021 washer (Z=12..15.0)
    m12_head = _hex(19.0, 7.5, z0=4.5)
    m12_wash_lo = _cyl(37.0, 3.0, z0=12.0)
    m12_rod = _cyl(12.0, P.M12_AZ_BOLT_LEN, z0=12.0)
    # Upper DIN 9021 washer + 4x ()() DIN 2093 Belleville (25x12.2x1.5) + M12 Nyloc (Z=121..143.7)
    m12_wash_hi = _cyl(37.0, 3.0, z0=121.0)
    belleville = _cyl(P.BELLEVILLE_OD, P.BELLEVILLE_STACK_AZ_H, z0=124.0)
    m12_nut_hi = _hex(19.0, 12.0, z0=124.0 + P.BELLEVILLE_STACK_AZ_H)

    # 2x 30205 in O-arrangement: lower cone DOWN (Z=15.0), cup UP (Z=31.25);
    # upper cup DOWN (Z=59.75), cone UP (Z=76.00)
    b_lo = bearing_30205().translate((0.0, 0.0, P.AZ_CUP_LOW_Z0))
    b_hi = bearing_30205().rotate(bd.Axis.X, 180.0).translate((0.0, 0.0, P.AZ_CUP_HIGH_Z1))

    # Intermediate Ø8x72 steel rod (Z = 33..105) + 2x 608-2RS
    ix, iy = P.AZ_INTER_X, P.AZ_INTER_Y
    inter_rod = _cyl(P.SHAFT_INTER_D, P.SHAFT_INTER_LEN, z0=P.AZ_INTER_Z0, x=ix, y=iy)
    b608_lo = bearing_608().translate((ix, iy, P.AZ_INTER_LOW_608_Z0))
    b608_hi = bearing_608().translate((ix, iy, P.AZ_INTER_HIGH_608_Z0))

    # 96T GT2 mounted HUB-DOWN so teeth sit centered at AZ_GT2_BELT_Z = 63.30!
    # In print frame: teeth center = 1.6 + 3.7 = 5.3; flip X=180 -> teeth center = -5.3
    p96 = inter_pulley_96t_gt2().rotate(bd.Axis.X, 180.0).translate((ix, iy, P.AZ_GT2_BELT_Z + 5.3))

    # 16T GT2 aluminum pinion on motor shaft (teeth centered at 63.30)
    p16_gt2 = pinion_16t_gt2(centered=True).translate((P.AZ_MOTOR_X, P.AZ_MOTOR_Y, P.AZ_GT2_BELT_Z))

    # 16T HTD-3M aluminum pinion on intermediate shaft (teeth centered at 86.00)
    p16_htd = pinion_16t_htd3m(centered=True).translate((ix, iy, P.AZ_HTD_BELT_Z))

    shapes: list[bd.Shape] = [
        tube, m12_head, m12_wash_lo, m12_rod, m12_wash_hi, belleville, m12_nut_hi,
        b_lo, b_hi, inter_rod, b608_lo, b608_hi, p96, p16_gt2, p16_htd,
    ]
    for ang in P.UNIV_BOLT_ANGLES:
        rad = math.radians(ang)
        bx, by = P.UNIV_BOLT_R * math.cos(rad), P.UNIV_BOLT_R * math.sin(rad)
        shapes.append(hex_bolt(8.0, 28.0).translate((bx, by, P.UNIV_FLANGE_H)))

    # Stage 2 M6 jackscrew pushing 05 rearward
    shapes.append(hex_bolt(6.0, 20.0).rotate(bd.Axis.X, -90.0).translate((0.0, -70.0, 22.0)))

    return _compound(shapes)


def az_motor_nema17() -> bd.Compound:
    return nema17_body().translate((P.AZ_MOTOR_X, P.AZ_MOTOR_Y, P.AZ_MOTOR_Z0))


def az_belts_rubber() -> bd.Compound:
    b_gt2 = belt_loop_3d(
        P.GT2_DP_LARGE * 0.5, P.C1_DIST, 0.0, P.GT2_DP_SMALL * 0.5, P.GT2_BELT_W, P.GT2_BELT_H
    ).translate((P.AZ_INTER_X, P.AZ_INTER_Y, P.AZ_GT2_BELT_Z))
    b_htd = belt_loop_3d(
        P.HTD_DP_LARGE * 0.5, 0.0, -P.C2_DIST_AZ, P.HTD_DP_SMALL * 0.5, P.HTD_BELT_W, P.HTD_BELT_H
    ).translate((0.0, 0.0, P.AZ_HTD_BELT_Z))
    return _compound([b_gt2, b_htd])


def electronics_box_petg() -> bd.Compound:
    bracket = (
        bd.Box(104.0, 48.0, 64.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).translate((0.0, -98.0, -145.0))
        + _cyl(122.0, 72.0, z0=-181.0)
    )
    body = PP.p16_elec_body_local().rotate(bd.Axis.X, 90.0).translate((0.0, -118.0, -145.0))
    lid = PP.p17_elec_lid_local().rotate(bd.Axis.X, 180.0).translate((0.0, 0.0, P.ELEC_BODY_H + P.ELEC_LID_H - 4.0))
    lid = lid.rotate(bd.Axis.X, 90.0).translate((0.0, -118.0, -145.0))
    return _compound([bracket, body, lid])


# ============================================================================
# Azimuth Rotating Turret & Elevation Drive
# ============================================================================
def az_bull_pulley_petg() -> bd.Compound:
    return _compound([bull_pulley_176t_htd3m().translate((0.0, 0.0, P.AZ_BULL_Z0))])


def az_turret_deck_petg() -> bd.Compound:
    return _compound([PP.p08_az_turret_deck_assembled()])


def el_yoke_cheeks_petg() -> bd.Compound:
    return _compound([
        PP.p09_el_yoke_cheek_left_assembled(),
        PP.p10_el_yoke_cheek_right_assembled(),
    ])


def el_rear_brace_petg() -> bd.Compound:
    return _compound([
        PP.p11_el_rear_brace_assembled(),
        PP.p11b_el_bearing_cap_608_assembled_pair(),
        PP.p11c_el_belt_tensioner_arm_assembled(),
    ])


def el_drive_hardware_steel() -> bd.Compound:
    iy, iz = P.EL_INTER_Y, P.EL_INTER_Z
    # 2x 30205 in O-arrangement (cones OUTWARD at X=±83.0, cups INWARD at X=±66.75!)
    b_l = bearing_30205().rotate(bd.Axis.Y, -90.0).translate((-P.EL_CUP_INNER_X, 0.0, P.EL_Z))
    b_r = bearing_30205().rotate(bd.Axis.Y, 90.0).translate((P.EL_CUP_INNER_X, 0.0, P.EL_Z))

    # Intermediate Ø8x72 rod (X = -24 .. +48)
    rod = _cyl(P.SHAFT_INTER_D, P.SHAFT_INTER_LEN, z0=P.EL_INTER_X0).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))
    b608_l = bearing_608().rotate(bd.Axis.Y, 90.0).translate((P.EL_BRG_L_X0, iy, iz))
    b608_r = bearing_608().rotate(bd.Axis.Y, 90.0).translate((P.EL_BRG_R_X0, iy, iz))

    # 16T HTD-3M pinion centered at X = 0 (teeth X=-8..+8, boss X=-15..-8, flange X=+8..+9.5)
    p16_htd = pinion_16t_htd3m(centered=True).rotate(bd.Axis.Y, 90.0).translate((P.EL_HTD_X, iy, iz))

    # 96T GT2 intermediate pulley: hub faces -X (X = +15..+25), teeth centered at X = EL_GT2_X = +31.30!
    # Print frame: teeth center = 5.3; rotate +90 about Y maps +Z -> +X!
    p96 = inter_pulley_96t_gt2().rotate(bd.Axis.Y, -90.0).translate((P.EL_GT2_X + 5.3, iy, iz))

    # 16T GT2 pinion on El motor shaft (teeth centered at X = +31.30)
    p16_gt2 = pinion_16t_gt2(centered=True).rotate(bd.Axis.Y, 90.0).translate((P.EL_GT2_X, P.EL_MOTOR_Y, P.EL_MOTOR_Z))

    # Smooth Stage-2 idler roller: 2x 608-2RS stacked back-to-back at X = -7..+7 on 11c!
    id_y, id_z = PP.EL_IDLER_POS_Y, PP.EL_IDLER_POS_Z
    idler_1 = bearing_608().rotate(bd.Axis.Y, 90.0).translate((-7.0, id_y, id_z))
    idler_2 = bearing_608().rotate(bd.Axis.Y, 90.0).translate((0.0, id_y, id_z))
    idler_bolt = _cyl(8.0, 48.0, z0=-40.0).rotate(bd.Axis.Y, 90.0).translate((0.0, id_y, id_z))

    shapes: list[bd.Shape] = [b_l, b_r, rod, b608_l, b608_r, p16_htd, p96, p16_gt2, idler_1, idler_2, idler_bolt]
    for ang in P.HTD_BOLT_ANGLES:
        rad = math.radians(ang)
        bx, by = P.HTD_BOLT_R * math.cos(rad), P.HTD_BOLT_R * math.sin(rad)
        shapes.append(hex_bolt(6.0, 40.0).translate((bx, by, P.TURRET_Z1 - 11.0)))
    return _compound(shapes)


def el_motor_nema17() -> bd.Compound:
    return nema17_body().rotate(bd.Axis.Y, 90.0).translate((-20.0, P.EL_MOTOR_Y, P.EL_MOTOR_Z))


def el_belts_rubber() -> bd.Compound:
    # Stage 1 GT2 in YZ plane at X = EL_GT2_X
    b_gt2 = (
        belt_loop_3d(
            P.GT2_DP_LARGE * 0.5,
            P.EL_MOTOR_Z - P.EL_INTER_Z,
            P.EL_MOTOR_Y - P.EL_INTER_Y,
            P.GT2_DP_SMALL * 0.5,
            P.GT2_BELT_W,
            P.GT2_BELT_H,
        )
        .rotate(bd.Axis.Y, -90.0)
        .translate((P.EL_GT2_X, P.EL_INTER_Y, P.EL_INTER_Z))
    )
    # Stage 2 HTD-3M in YZ plane at X = EL_HTD_X
    b_htd = (
        belt_loop_3d(
            P.HTD_DP_LARGE * 0.5,
            P.EL_INTER_Z - P.EL_Z,
            P.EL_INTER_Y,
            P.HTD_DP_SMALL * 0.5,
            P.HTD_BELT_W,
            P.HTD_BELT_H,
        )
        .rotate(bd.Axis.Y, -90.0)
        .translate((P.EL_HTD_X, 0.0, P.EL_Z))
    )
    return _compound([b_gt2, b_htd])


# ============================================================================
# Elevation Rotating Group (local origin = (0, 0, EL_Z = 298.0))
# ============================================================================
def el_bull_pulley_local() -> bd.Compound:
    return _compound([bull_pulley_176t_htd3m().translate((0.0, 0.0, -P.HTD_BULL_H * 0.5)).rotate(bd.Axis.Y, 90.0)])


def el_cradle_petg_local() -> bd.Compound:
    return _compound([
        PP.p12_el_saddle_cradle_local(),
        PP.p12b_el_shaft_spacer_local(side=-1),
        PP.p12b_el_shaft_spacer_local(side=1),
    ])


def el_shaft_steel_local() -> bd.Compound:
    tube = (_cyl(P.SHAFT_MAIN_OD, P.SHAFT_EL_LEN, z0=-P.SHAFT_EL_LEN * 0.5)
            - _cyl(P.SHAFT_MAIN_ID, P.SHAFT_EL_LEN + 2.0, z0=-P.SHAFT_EL_LEN * 0.5 - 1.0)).rotate(bd.Axis.Y, 90.0)
    rod = _cyl(12.0, P.M12_EL_ROD_LEN, z0=-P.M12_EL_ROD_LEN * 0.5).rotate(bd.Axis.Y, 90.0)
    bh = P.BELLEVILLE_STACK_EL_SIDE_H
    shapes: list[bd.Shape] = [tube, rod]
    for sx in (-1.0, 1.0):
        shapes.append(_cyl(37.0, 3.0, z0=118.0 if sx > 0 else -121.0).rotate(bd.Axis.Y, 90.0))
        shapes.append(_cyl(P.BELLEVILLE_OD, bh, z0=121.0 if sx > 0 else -(121.0 + bh)).rotate(bd.Axis.Y, 90.0))
        shapes.append(_hex(19.0, 12.0, z0=(121.0 + bh) if sx > 0 else -(121.0 + bh + 12.0)).rotate(bd.Axis.Y, 90.0))
    return _compound(shapes)


def el_counterweights_local() -> bd.Compound:
    ang = math.radians(P.CW_ARM_ANGLE_DEG)
    tip_y = P.CW_ARM_R * math.cos(ang)
    tip_z = P.CW_ARM_R * math.sin(ang)
    shapes: list[bd.Shape] = []
    for sx in (-1, 1):
        shapes.append(PP.p15_counterweight_arm_hub_local(side=sx))
        shapes.append(PP.p15b_el_preload_sleeve_local(side=sx))
        # Cast iron 1.25 kg Decathlon plate seated outside CW hub (X=±118..±136)
        px0 = P.CW_HUB_X1 if sx > 0 else -(P.CW_HUB_X1 + P.CW_PLATE_T)
        plate = (_cyl(P.CW_PLATE_D, P.CW_PLATE_T, z0=px0) - _cyl(29.0, P.CW_PLATE_T + 2.0, z0=px0 - 1.0)).rotate(
            bd.Axis.Y, 90.0
        ).translate((0.0, tip_y, tip_z))
        shapes.append(plate)
        wx0 = (P.CW_HUB_X1 + P.CW_PLATE_T) if sx > 0 else -(P.CW_HUB_X1 + P.CW_PLATE_T + 6.0)
        shapes.append(_cyl(38.0, 6.0, z0=wx0).rotate(bd.Axis.Y, 90.0).translate((0.0, tip_y, tip_z)))
    return _compound(shapes)


# ============================================================================
# Payloads (mounted on Universal Deck Z_local = +104.0)
# ============================================================================
def payload_dish_bracket_local() -> bd.Compound:
    brkt = PP.p14_payload_dish_mast_bracket_local().translate((0.0, 0.0, P.DECK_TOP_Z_LOCAL))
    mast = _cyl(48.0, 98.0, z0=62.0).rotate(bd.Axis.X, -90.0).translate((0.0, 0.0, P.DECK_TOP_Z_LOCAL + 56.0))
    return _compound([brkt, mast])


def payload_dish_1m_local() -> bd.Compound:
    dish_y = 215.0
    dish_z = P.DECK_TOP_Z_LOCAL + 78.0
    dish_r = 500.0
    focal = 620.0

    # Use clean horizontal extrusion for the 1.0 m dish backing / boom too
    # Check dish rotation: +Z -> +Y via rotate(X, -90)!
    # Check el_shaft_steel_local X rotation for hex nuts — already good.
    leg_noop = None
    pts_outer: list[tuple[float, float]] = [(0.0, 0.0)]
    steps = 16
    for i in range(1, steps + 1):
        r = dish_r * i / steps
        z = (r * r) / (4.0 * focal)
        pts_outer.append((r, z))
    for i in range(steps, -1, -1):
        r = dish_r * i / steps
        z = (r * r) / (4.0 * focal) + 8.0
        pts_outer.append((r, z))
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        bd.Polygon(*pts_outer, align=None)
    dish = bd.revolve(sk.sketch, axis=bd.Axis.Z, revolution_arc=360.0).rotate(bd.Axis.X, -90.0)
    dish = dish.translate((0.0, dish_y, dish_z))

    backing = (
        bd.Box(110.0, 88.0, 128.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).translate(
            (0.0, dish_y - 56.0, dish_z)
        )
        + _cyl(160.0, 34.0, z0=-28.0).rotate(bd.Axis.X, -90.0).translate((0.0, dish_y, dish_z))
    )

    feed_y = dish_y + focal * 0.90
    feed_z = dish_z - 245.0
    boom_vec = (0.0, feed_y - 35.0 - dish_y - 62.0, feed_z - (dish_z - dish_r * 0.92))
    boom_len = math.hypot(boom_vec[1], boom_vec[2])
    boom_ang = math.degrees(math.atan2(boom_vec[2], boom_vec[1]))
    boom = bd.Box(22.0, boom_len, 22.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)).rotate(
        bd.Axis.X, boom_ang
    ).translate((0.0, dish_y + 62.0, dish_z - dish_r * 0.92))
    lnb = _cyl(56.0, 85.0, z0=0.0).rotate(bd.Axis.X, -108.0).translate((0.0, feed_y - 10.0, feed_z))
    return _compound([dish, backing, boom, lnb])


def payload_vixen_saddle_local() -> bd.Compound:
    saddle = PP.p13_payload_vixen_saddle_local().translate((0.0, 0.0, P.DECK_TOP_Z_LOCAL))
    k1 = _cyl(16.0, 16.0, z0=50.0).rotate(bd.Axis.Y, 90.0).translate((0.0, -34.0, P.DECK_TOP_Z_LOCAL + 20.5))
    k2 = _cyl(16.0, 16.0, z0=50.0).rotate(bd.Axis.Y, 90.0).translate((0.0, 34.0, P.DECK_TOP_Z_LOCAL + 20.5))
    return _compound([saddle, k1, k2])


def payload_telescope_meade70_local() -> bd.Compound:
    z0 = P.DECK_TOP_Z_LOCAL + 12.0
    ota_z = z0 + 68.0
    bar = bd.Box(42.0, 160.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate((0.0, 0.0, z0))
    # Shifted forward +45 mm along rail for balance & El=90° zenith clearance above 05b cap
    # (standard telescope balance shift — focuser stops cleanly at Z = 118 mm > 103.5 mm!)
    rings = [
        _cyl(88.0, 18.0, z0=-9.0).rotate(bd.Axis.X, -90.0).translate((0.0, 45.0 + ry, ota_z))
        + bd.Box(30.0, 18.0, ota_z - (z0 + 12.0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate(
            (0.0, 45.0 + ry, z0 + 12.0)
        )
        for ry in (-50.0, 50.0)
    ]
    ota = _cyl(76.0, 560.0, z0=-160.0).rotate(bd.Axis.X, -90.0).translate((0.0, 45.0, ota_z))
    dew = _cyl(92.0, 100.0, z0=380.0).rotate(bd.Axis.X, -90.0).translate((0.0, 45.0, ota_z))
    foc = _cyl(46.0, 80.0, z0=-225.0).rotate(bd.Axis.X, -90.0).translate((0.0, 45.0, ota_z))
    return _compound([bar, *rings, ota, dew, foc])


# ============================================================================
# Individually Named & Color-Coded STEP Assembly Builder (6 Sub-Assemblies)
# ============================================================================
def _named_part(shape: bd.Shape, label: str, color: bd.Color) -> list[bd.Shape]:
    """Attach STEP label & XCAF color AFTER transforms (transforms drop labels)."""
    sols = list(shape.solids())
    if not sols:
        return []
    out: list[bd.Shape] = []
    if len(sols) == 1:
        s = sols[0]
        s.label = label
        s.color = color
        out.append(s)
    else:
        for i, s in enumerate(sols):
            s.label = f"{label}_{i + 1}"
            s.color = color
            out.append(s)
    return out


def build_named_assembly_step(az_deg: float = -28.0, el_deg: float = 32.0) -> bd.Compound:
    """Build complete v4.0 STEP assembly with every printed & purchased part named."""
    c_petg_slate = bd.Color(0.22, 0.30, 0.42)
    c_petg_dark = bd.Color(0.16, 0.21, 0.28)
    c_petg_blue = bd.Color(0.08, 0.50, 0.82)
    c_petg_cyan = bd.Color(0.08, 0.65, 0.88)
    c_petg_orange = bd.Color(0.95, 0.46, 0.10)
    c_petg_yoke = bd.Color(0.90, 0.36, 0.08)
    c_steel = bd.Color(0.78, 0.81, 0.85)
    c_bearing = bd.Color(0.68, 0.74, 0.82)
    c_alu = bd.Color(0.86, 0.89, 0.93)
    c_spring = bd.Color(0.88, 0.68, 0.22)
    c_bolt = bd.Color(0.58, 0.63, 0.70)
    c_motor = bd.Color(0.16, 0.19, 0.23)
    c_belt = bd.Color(0.10, 0.11, 0.13)
    c_iron = bd.Color(0.20, 0.23, 0.28)
    c_bracket = bd.Color(0.55, 0.62, 0.70)

    def tf_az(s: bd.Shape) -> bd.Shape:
        return s.rotate(bd.Axis.Z, az_deg)

    def tf_el(s: bd.Shape) -> bd.Shape:
        return s.rotate(bd.Axis.X, el_deg).translate((0.0, 0.0, P.EL_Z)).rotate(bd.Axis.Z, az_deg)

    # 1. Azimuth Base & Bearings (static)
    sub_01: list[bd.Shape] = []
    sub_01 += _named_part(PP.p04_az_base_housing_assembled(), "04_az_base_housing [PETG]", c_petg_slate)
    sub_01 += _named_part(PP.p04a_az_top_retainer_ring_assembled(), "04a_az_top_retainer_ring_C12 [PETG]", c_petg_cyan)
    sub_01 += _named_part(PP.p04b_az_bottom_centering_cap_assembled(), "04b_az_bottom_centering_cap_C12 [PETG]", c_petg_cyan)
    sub_01 += _named_part(PP.p04c_az_outer_cup_spacer_assembled(), "04c_az_outer_cup_spacer [PETG]", c_petg_blue)
    sub_01 += _named_part(
        bearing_30205().translate((0.0, 0.0, P.AZ_CUP_LOW_Z0)),
        "NEU_30205_Bearing_Az_Lower_25x52x16.25_C12", c_bearing,
    )
    sub_01 += _named_part(
        bearing_30205().rotate(bd.Axis.X, 180.0).translate((0.0, 0.0, P.AZ_CUP_HIGH_Z1)),
        "NEU_30205_Bearing_Az_Upper_25x52x16.25_C12", c_bearing,
    )
    az_tube = _cyl(P.SHAFT_MAIN_OD, P.SHAFT_AZ_LEN, z0=P.SHAFT_AZ_Z0) - _cyl(
        P.SHAFT_MAIN_ID, P.SHAFT_AZ_LEN + 2.0, z0=P.SHAFT_AZ_Z0 - 1.0
    )
    sub_01 += _named_part(az_tube, "Steel_Tube_25x3_L105.5mm_Az_Shaft", c_steel)
    az_bolt = _hex(19.0, 7.6, z0=4.5) + _cyl(12.0, P.M12_AZ_BOLT_LEN, z0=12.0)
    sub_01 += _named_part(az_bolt, "M12x140_Gr8.8_Bolt_DIN933_Az_Preload", c_bolt)
    sub_01 += _named_part(
        _cyl(37.0, 3.0, z0=12.0) - _cyl(12.6, 5.0, z0=11.0),
        "M12_DIN9021_Washer_Az_Lower", c_steel,
    )
    sub_01 += _named_part(
        _cyl(37.0, 3.0, z0=121.0) - _cyl(12.6, 5.0, z0=120.0),
        "M12_DIN9021_Washer_Az_Upper", c_steel,
    )
    sub_01 += _named_part(
        _cyl(P.BELLEVILLE_OD, P.BELLEVILLE_STACK_AZ_H, z0=124.0)
        - _cyl(P.BELLEVILLE_ID, P.BELLEVILLE_STACK_AZ_H + 2.0, z0=123.0),
        "Belleville_4x_25x12.2x1.5_Opposing_Az", c_spring,
    )
    sub_01 += _named_part(
        _hex(19.0, 12.0, z0=124.0 + P.BELLEVILLE_STACK_AZ_H)
        - _cyl(11.0, 14.0, z0=123.0 + P.BELLEVILLE_STACK_AZ_H),
        "M12_DIN985_Nyloc_Az_Top", c_bolt,
    )
    for idx, ang in enumerate(P.UNIV_BOLT_ANGLES, start=1):
        rad = math.radians(ang)
        bx, by = P.UNIV_BOLT_R * math.cos(rad), P.UNIV_BOLT_R * math.sin(rad)
        sub_01 += _named_part(
            hex_bolt(8.0, 28.0).translate((bx, by, P.UNIV_FLANGE_H)),
            f"M8x30_Universal_Flange_Bolt_{idx}", c_bolt,
        )
    sub_01 += _named_part(
        hex_bolt(6.0, 20.0).rotate(bd.Axis.X, -90.0).translate((0.0, -70.0, 22.0)),
        "M6_Jackscrew_Az_Belt_Tensioner", c_bolt,
    )

    # 2. Azimuth Drive Pod 66:1 (static)
    ix, iy = P.AZ_INTER_X, P.AZ_INTER_Y
    sub_02: list[bd.Shape] = []
    sub_02 += _named_part(PP.p05_az_drive_pod_assembled(), "05_az_drive_pod [PETG]", c_petg_blue)
    sub_02 += _named_part(PP.p05b_az_pod_top_cap_assembled(), "05b_az_pod_top_cap [PETG]", c_petg_cyan)
    sub_02 += _named_part(
        inter_pulley_96t_gt2().rotate(bd.Axis.X, 180.0).translate((ix, iy, P.AZ_GT2_BELT_Z + 5.3)),
        "07_inter_pulley_96t_gt2_Az [PETG]", c_petg_orange,
    )
    sub_02 += _named_part(
        _cyl(P.SHAFT_INTER_D, P.SHAFT_INTER_LEN, z0=P.AZ_INTER_Z0, x=ix, y=iy),
        "Chrome_Rod_8x72mm_Dflat_Az_Inter", c_steel,
    )
    sub_02 += _named_part(
        bearing_608().translate((ix, iy, P.AZ_INTER_LOW_608_Z0)),
        "608-2RS_Bearing_Az_Lower_8x22x7", c_bearing,
    )
    sub_02 += _named_part(
        bearing_608().translate((ix, iy, P.AZ_INTER_HIGH_608_Z0)),
        "608-2RS_Bearing_Az_Upper_8x22x7", c_bearing,
    )
    sub_02 += _named_part(
        pinion_16t_gt2(centered=True).translate((P.AZ_MOTOR_X, P.AZ_MOTOR_Y, P.AZ_GT2_BELT_Z)),
        "16T_GT2_Alu_Pinion_5mm_6mm_Az", c_alu,
    )
    sub_02 += _named_part(
        pinion_16t_htd3m(centered=True).translate((ix, iy, P.AZ_HTD_BELT_Z)),
        "16T_HTD3M_Alu_Pinion_8mm_15mm_Az", c_alu,
    )
    sub_02 += _named_part(
        nema17_body().translate((P.AZ_MOTOR_X, P.AZ_MOTOR_Y, P.AZ_MOTOR_Z0)),
        "NEMA17_17HS4401_Motor_Az", c_motor,
    )
    sub_02 += _named_part(
        belt_loop_3d(
            P.GT2_DP_LARGE * 0.5, P.C1_DIST, 0.0, P.GT2_DP_SMALL * 0.5, P.GT2_BELT_W, P.GT2_BELT_H
        ).translate((ix, iy, P.AZ_GT2_BELT_Z)),
        "240-2GT-6_Belt_Az_Stage1", c_belt,
    )
    sub_02 += _named_part(
        belt_loop_3d(
            P.HTD_DP_LARGE * 0.5, 0.0, -P.C2_DIST_AZ, P.HTD_DP_SMALL * 0.5, P.HTD_BELT_W, P.HTD_BELT_H
        ).translate((0.0, 0.0, P.AZ_HTD_BELT_Z)),
        "600-3M-15_Belt_Az_Stage2", c_belt,
    )

    # 3. Azimuth Turret & Yoke (rotates by Az)
    sub_03: list[bd.Shape] = []
    sub_03 += _named_part(tf_az(bull_pulley_176t_htd3m().translate((0.0, 0.0, P.AZ_BULL_Z0))), "06_bull_pulley_176t_htd3m_Az [PETG]", c_petg_orange)
    sub_03 += _named_part(tf_az(PP.p08_az_turret_deck_assembled()), "08_az_turret_deck [PETG]", c_petg_slate)
    sub_03 += _named_part(tf_az(PP.p09_el_yoke_cheek_left_assembled()), "09_el_yoke_cheek_left [PETG]", c_petg_yoke)
    sub_03 += _named_part(tf_az(PP.p10_el_yoke_cheek_right_assembled()), "10_el_yoke_cheek_right [PETG]", c_petg_yoke)
    sub_03 += _named_part(tf_az(PP.p11_el_rear_brace_assembled()), "11_el_yoke_rear_drive_brace [PETG]", c_petg_slate)
    sub_03 += _named_part(tf_az(PP._p11b_cap_at(-26.5, 11.5)), "11b_el_bearing_cap_608_Left [PETG]", c_petg_cyan)
    sub_03 += _named_part(tf_az(PP._p11b_cap_at(38.0, 9.0)), "11b_el_bearing_cap_608_Right [PETG]", c_petg_cyan)
    sub_03 += _named_part(tf_az(PP.p11c_el_belt_tensioner_arm_assembled()), "11c_el_belt_tensioner_arm [PETG]", c_petg_blue)
    for idx, ang in enumerate(P.HTD_BOLT_ANGLES, start=1):
        rad = math.radians(ang)
        bx, by = P.HTD_BOLT_R * math.cos(rad), P.HTD_BOLT_R * math.sin(rad)
        sub_03 += _named_part(
            tf_az(hex_bolt(6.0, 40.0).translate((bx, by, P.TURRET_Z1 - 11.0))),
            f"M6x40_Az_Bull_Pulley_Bolt_{idx}", c_bolt,
        )
    # Tangential M5x45 lock bolt clamping 08 turret collar to Ø25x3 Az tube (1.7 mm clear of M12!)
    sub_03 += _named_part(
        tf_az(_cyl(5.0, 45.0, z0=-22.5).rotate(bd.Axis.Y, 90.0).translate((0.0, P.CROSS_PIN_OFFSET, P.TURRET_Z0 - P.TURRET_COLLAR_H * 0.5))),
        "M5x45_Tangential_Lock_Bolt_08_Az", c_spring,
    )

    # 4. Elevation Drive & Bearings (rotates by Az)
    eiy, eiz = P.EL_INTER_Y, P.EL_INTER_Z
    id_y, id_z = PP.EL_IDLER_POS_Y, PP.EL_IDLER_POS_Z
    sub_04: list[bd.Shape] = []
    sub_04 += _named_part(
        tf_az(bearing_30205().rotate(bd.Axis.Y, -90.0).translate((-P.EL_CUP_INNER_X, 0.0, P.EL_Z))),
        "NEU_30205_Bearing_El_Left_25x52x16.25_C12", c_bearing,
    )
    sub_04 += _named_part(
        tf_az(bearing_30205().rotate(bd.Axis.Y, 90.0).translate((P.EL_CUP_INNER_X, 0.0, P.EL_Z))),
        "NEU_30205_Bearing_El_Right_25x52x16.25_C12", c_bearing,
    )
    sub_04 += _named_part(
        tf_az(_cyl(P.SHAFT_INTER_D, P.SHAFT_INTER_LEN, z0=P.EL_INTER_X0).rotate(bd.Axis.Y, 90.0).translate((0.0, eiy, eiz))),
        "Chrome_Rod_8x72mm_Dflat_El_Inter", c_steel,
    )
    sub_04 += _named_part(
        tf_az(bearing_608().rotate(bd.Axis.Y, 90.0).translate((P.EL_BRG_L_X0, eiy, eiz))),
        "608-2RS_Bearing_El_Left_8x22x7", c_bearing,
    )
    sub_04 += _named_part(
        tf_az(bearing_608().rotate(bd.Axis.Y, 90.0).translate((P.EL_BRG_R_X0, eiy, eiz))),
        "608-2RS_Bearing_El_Right_8x22x7", c_bearing,
    )
    sub_04 += _named_part(
        tf_az(bearing_608().rotate(bd.Axis.Y, 90.0).translate((-7.0, id_y, id_z))),
        "608-2RS_Bearing_El_Idler_1_8x22x7", c_bearing,
    )
    sub_04 += _named_part(
        tf_az(bearing_608().rotate(bd.Axis.Y, 90.0).translate((0.0, id_y, id_z))),
        "608-2RS_Bearing_El_Idler_2_8x22x7", c_bearing,
    )
    sub_04 += _named_part(
        tf_az(_cyl(8.0, 48.0, z0=-40.0).rotate(bd.Axis.Y, 90.0).translate((0.0, id_y, id_z))),
        "M8x45_Idler_Axle_Bolt_11c", c_bolt,
    )
    sub_04 += _named_part(
        tf_az(inter_pulley_96t_gt2().rotate(bd.Axis.Y, -90.0).translate((P.EL_GT2_X + 5.3, eiy, eiz))),
        "07_inter_pulley_96t_gt2_El [PETG]", c_petg_orange,
    )
    sub_04 += _named_part(
        tf_az(pinion_16t_gt2(centered=True).rotate(bd.Axis.Y, 90.0).translate((P.EL_GT2_X, P.EL_MOTOR_Y, P.EL_MOTOR_Z))),
        "16T_GT2_Alu_Pinion_5mm_6mm_El", c_alu,
    )
    sub_04 += _named_part(
        tf_az(pinion_16t_htd3m(centered=True).rotate(bd.Axis.Y, 90.0).translate((P.EL_HTD_X, eiy, eiz))),
        "16T_HTD3M_Alu_Pinion_8mm_15mm_El", c_alu,
    )
    sub_04 += _named_part(
        tf_az(nema17_body().rotate(bd.Axis.Y, 90.0).translate((-20.0, P.EL_MOTOR_Y, P.EL_MOTOR_Z))),
        "NEMA17_17HS4401_Motor_El", c_motor,
    )
    sub_04 += _named_part(
        tf_az(
            belt_loop_3d(
                P.GT2_DP_LARGE * 0.5, P.EL_MOTOR_Z - P.EL_INTER_Z, P.EL_MOTOR_Y - P.EL_INTER_Y,
                P.GT2_DP_SMALL * 0.5, P.GT2_BELT_W, P.GT2_BELT_H,
            ).rotate(bd.Axis.Y, -90.0).translate((P.EL_GT2_X, eiy, eiz))
        ),
        "240-2GT-6_Belt_El_Stage1", c_belt,
    )
    sub_04 += _named_part(
        tf_az(
            belt_loop_3d(
                P.HTD_DP_LARGE * 0.5, P.EL_INTER_Z - P.EL_Z, P.EL_INTER_Y,
                P.HTD_DP_SMALL * 0.5, P.HTD_BELT_W, P.HTD_BELT_H,
            ).rotate(bd.Axis.Y, -90.0).translate((P.EL_HTD_X, 0.0, P.EL_Z))
        ),
        "600-3M-15_Belt_El_Stage2", c_belt,
    )

    # 5. Elevation Cradle, Shaft & Counterweights (rotates by El then Az)
    ang = math.radians(P.CW_ARM_ANGLE_DEG)
    tip_y = P.CW_ARM_R * math.cos(ang)
    tip_z = P.CW_ARM_R * math.sin(ang)
    bh = P.BELLEVILLE_STACK_EL_SIDE_H
    sub_05: list[bd.Shape] = []
    sub_05 += _named_part(
        tf_el(bull_pulley_176t_htd3m().translate((0.0, 0.0, -P.HTD_BULL_H * 0.5)).rotate(bd.Axis.Y, 90.0)),
        "06_bull_pulley_176t_htd3m_El [PETG]", c_petg_orange,
    )
    sub_05 += _named_part(tf_el(PP.p12_el_saddle_cradle_local()), "12_el_saddle_cradle [PETG]", c_petg_cyan)
    sub_05 += _named_part(tf_el(PP.p12b_el_shaft_spacer_local(side=-1)), "12b_el_shaft_spacer_Left [PETG]", c_petg_blue)
    sub_05 += _named_part(tf_el(PP.p12b_el_shaft_spacer_local(side=1)), "12b_el_shaft_spacer_Right [PETG]", c_petg_blue)
    el_tube = (
        _cyl(P.SHAFT_MAIN_OD, P.SHAFT_EL_LEN, z0=-P.SHAFT_EL_LEN * 0.5)
        - _cyl(P.SHAFT_MAIN_ID, P.SHAFT_EL_LEN + 2.0, z0=-P.SHAFT_EL_LEN * 0.5 - 1.0)
    ).rotate(bd.Axis.Y, 90.0)
    sub_05 += _named_part(tf_el(el_tube), "Steel_Tube_25x3_L234.0mm_El_Shaft", c_steel)
    sub_05 += _named_part(
        tf_el(_cyl(12.0, P.M12_EL_ROD_LEN, z0=-P.M12_EL_ROD_LEN * 0.5).rotate(bd.Axis.Y, 90.0)),
        "M12x282_Gr8.8_Threaded_Rod_DIN975_El", c_bolt,
    )
    # Tangential M5x45 lock bolts on 12 El saddle cradle (clear M12 by 1.7 mm, bite 2.3 mm into Ø25x3 tube!)
    for side_i, side_lbl in ((-1, "Left"), (1, "Right")):
        xc_lock = side_i * (P.CRADLE_ARM_X0 + P.CRADLE_ARM_T + P.CRADLE_CLAMP_T * 0.5)
        sub_05 += _named_part(
            tf_el(_cyl(5.0, 45.0, z0=-22.5).rotate(bd.Axis.X, -90.0).translate((xc_lock, 0.0, P.CROSS_PIN_OFFSET))),
            f"M5x45_Tangential_Lock_Bolt_12_{side_lbl}", c_spring,
        )
    pin15_dy = P.CROSS_PIN_OFFSET * math.cos(ang)
    pin15_dz = P.CROSS_PIN_OFFSET * math.sin(ang)
    for side_i, side_lbl in ((-1, "Left"), (1, "Right")):
        x15_mid = side_i * (P.CW_HUB_X0 + P.CW_ARM_W * 0.5)
        p15_bolt = (
            _cyl(5.0, 45.0, z0=-22.5)
            .translate((x15_mid, 0.0, 0.0))
            .rotate(bd.Axis.X, P.CW_ARM_ANGLE_DEG)
            .translate((0.0, pin15_dy, pin15_dz))
        )
        sub_05 += _named_part(tf_el(p15_bolt), f"M5x45_Tangential_Lock_Bolt_15_{side_lbl}", c_spring)
    for side_i, side_lbl in ((-1, "Left"), (1, "Right")):
        sub_05 += _named_part(
            tf_el(PP.p15b_el_preload_sleeve_local(side=side_i)),
            f"15b_el_preload_sleeve_{side_lbl} [PETG_or_Steel_32x3]", c_petg_blue,
        )
        sub_05 += _named_part(
            tf_el(PP.p15_counterweight_arm_hub_local(side=side_i)),
            f"15_counterweight_arm_hub_{side_lbl} [PETG]", c_petg_slate,
        )
        wz0 = 118.0 if side_i > 0 else -121.0
        sub_05 += _named_part(
            tf_el((_cyl(37.0, 3.0, z0=wz0) - _cyl(12.6, 5.0, z0=wz0 - 1.0)).rotate(bd.Axis.Y, 90.0)),
            f"M12_DIN9021_Washer_El_{side_lbl}", c_steel,
        )
        bz0 = 121.0 if side_i > 0 else -(121.0 + bh)
        sub_05 += _named_part(
            tf_el((_cyl(P.BELLEVILLE_OD, bh, z0=bz0) - _cyl(P.BELLEVILLE_ID, bh + 2.0, z0=bz0 - 1.0)).rotate(bd.Axis.Y, 90.0)),
            f"Belleville_2x_25x12.2x1.5_Opposing_El_{side_lbl}", c_spring,
        )
        nz0 = (121.0 + bh) if side_i > 0 else -(121.0 + bh + 12.0)
        sub_05 += _named_part(
            tf_el((_hex(19.0, 12.0, z0=nz0) - _cyl(11.0, 14.0, z0=nz0 - 1.0)).rotate(bd.Axis.Y, 90.0)),
            f"M12_DIN985_Nyloc_El_{side_lbl}", c_bolt,
        )
        px0 = P.CW_HUB_X1 if side_i > 0 else -(P.CW_HUB_X1 + P.CW_PLATE_T)
        plate = (
            _cyl(P.CW_PLATE_D, P.CW_PLATE_T, z0=px0) - _cyl(29.0, P.CW_PLATE_T + 2.0, z0=px0 - 1.0)
        ).rotate(bd.Axis.Y, 90.0).translate((0.0, tip_y, tip_z))
        sub_05 += _named_part(tf_el(plate), f"Decathlon_1.25kg_CW_Plate_{side_lbl}", c_iron)
        cw_bolt = (
            hex_bolt(12.0, 44.0).translate((0.0, 0.0, 142.0)).rotate(bd.Axis.Y, 90.0 if side_i > 0 else -90.0)
            + _cyl(38.0, 6.0, z0=(P.CW_HUB_X1 + P.CW_PLATE_T) if side_i > 0 else -(P.CW_HUB_X1 + P.CW_PLATE_T + 6.0)).rotate(bd.Axis.Y, 90.0)
        ).translate((0.0, tip_y, tip_z))
        sub_05 += _named_part(tf_el(cw_bolt), f"M12x80_Gr8.8_CW_Retainer_{side_lbl}", c_bolt)

    # 6. Payload Bracket & Electronics Enclosure (clear beside mount)
    sub_06: list[bd.Shape] = []
    sub_06 += _named_part(
        tf_el(PP.p14_payload_dish_mast_bracket_local().translate((0.0, 0.0, P.DECK_TOP_Z_LOCAL))),
        "14_payload_dish_mast_bracket [PETG]", c_bracket,
    )
    sub_06 += _named_part(
        PP.p16_elec_body_local().translate((195.0, 0.0, 0.0)),
        "16_electronics_enclosure_body [PETG]", c_petg_dark,
    )
    sub_06 += _named_part(
        PP.p17_elec_lid_local().rotate(bd.Axis.X, 180.0).translate((195.0, 0.0, P.ELEC_BODY_H + P.ELEC_LID_H - 4.0)),
        "17_electronics_enclosure_lid [PETG]", c_petg_slate,
    )

    groups = [
        bd.Compound(label="01_Azimuth_Base_and_Bearings", children=sub_01),
        bd.Compound(label="02_Azimuth_Drive_Pod_66to1", children=sub_02),
        bd.Compound(label="03_Azimuth_Turret_and_Yoke", children=sub_03),
        bd.Compound(label="04_Elevation_Drive_and_Bearings", children=sub_04),
        bd.Compound(label="05_Elevation_Cradle_Shaft_and_CW", children=sub_05),
        bd.Compound(label="06_Payload_and_Electronics", children=sub_06),
    ]
    return bd.Compound(label="azel_mount_v4", children=groups)


# ============================================================================
# Modular PBR Bucket Registry (23 rebuilt + 4 preserved Meade v3.1 STLs = 27)
# ============================================================================
MODULAR_PBR_BUILDERS: dict[str, Callable[[], bd.Compound]] = {
    "base_heavy_pier_steel": base_heavy_pier_steel,
    "base_adapter_pier_sub": base_adapter_pier_sub,
    "az_housing_petg": az_housing_petg,
    "az_drive_pod_petg": az_drive_pod_petg,
    "az_hardware_steel": az_hardware_steel,
    "az_motor_nema17": az_motor_nema17,
    "az_belts_rubber": az_belts_rubber,
    "electronics_box_petg": electronics_box_petg,
    "az_bull_pulley_petg": az_bull_pulley_petg,
    "az_turret_deck_petg": az_turret_deck_petg,
    "el_yoke_cheeks_petg": el_yoke_cheeks_petg,
    "el_rear_brace_petg": el_rear_brace_petg,
    "el_drive_hardware_steel": el_drive_hardware_steel,
    "el_motor_nema17": el_motor_nema17,
    "el_belts_rubber": el_belts_rubber,
    "el_bull_pulley_local": el_bull_pulley_local,
    "el_cradle_petg_local": el_cradle_petg_local,
    "el_shaft_steel_local": el_shaft_steel_local,
    "el_counterweights_local": el_counterweights_local,
    "payload_dish_bracket_local": payload_dish_bracket_local,
    "payload_dish_1m_local": payload_dish_1m_local,
    "payload_vixen_saddle_local": payload_vixen_saddle_local,
    "payload_telescope_meade70_local": payload_telescope_meade70_local,
}
