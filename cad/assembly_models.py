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
def export_named_viewer_glbs(models_dir) -> dict[str, int]:
    """Export 3 individually named PBR GLBs + v4_parts_manifest.json for docs/index.html.

    Every printed PETG part, bearing, belt, pinion, steel tube/rod, Belleville stack,
    washer, nut, bolt, and NEMA 17 motor is its own clean-ID glTF node in zero-pose
    kinematic frames (azStatic / azRotating / elPivot) so live Az/El kinematics,
    exploded assembly, single-part click-to-inspect, X-Ray, and Solo isolation work
    1-for-1 with the CAD Viewport.
    """
    import json
    from pathlib import Path
    import numpy as np
    import trimesh

    models_dir = Path(models_dir)
    models_dir.mkdir(parents=True, exist_ok=True)

    GH_STEP = "https://github.com/Chrishack13/motorized-azel-heavy-mount/blob/main/step/printed_parts/"
    GH_ORDER = "https://github.com/Chrishack13/motorized-azel-heavy-mount/blob/main/docs/ORDER_LIST.md"
    GH_BOM = "https://github.com/Chrishack13/motorized-azel-heavy-mount/blob/main/docs/BOM.md"

    URL_30205 = "https://autopapa.gr/99930205-neu-royleman-30205-neu-25x52x16-25-15-12"
    URL_KOYO = "https://krikellas.gr/%CF%80%CF%81%CE%BF%CF%8A%CF%8C%CE%BD%CF%84%CE%B1/%CF%81%CE%BF%CF%85%CE%BB%CE%B5%CE%BC%CE%AC%CE%BD/%CE%BA%CF%89%CE%BD%CE%B9%CE%BA%CE%AC-%CF%81%CE%BF%CF%85%CE%BB%CE%B5%CE%BC%CE%AC%CE%BD/%CF%81%CE%BF%CF%85%CE%BB%CE%B5%CE%BC%CE%AC%CE%BD-koyo-30205-jr/"
    URL_608 = "https://www.aliexpress.com/item/1005005083414639.html"
    URL_BELL = "https://www.aliexpress.com/item/1005007632580481.html"
    URL_240GT2 = "https://www.aliexpress.com/item/32866199015.html"
    URL_16GT2 = "https://www.aliexpress.com/item/1005008534249669.html"
    URL_600HTD = "https://www.aliexpress.com/item/1005009656170585.html"
    URL_600RS = "https://uk.rs-online.com/web/p/timing-belts/0176478"
    URL_16HTD = "https://www.aliexpress.com/item/1005006478636325.html"
    URL_ROD8 = "https://www.aliexpress.com/item/1005001628031225.html"
    URL_TUBE_BK = "https://www.aliexpress.com/item/1005008762206553.html"

    # (RGBA 0..1, metallic, roughness)
    MAT_PETG_SLATE = ([0.22, 0.30, 0.42, 1.0], 0.12, 0.42)
    MAT_PETG_DARK = ([0.14, 0.18, 0.25, 1.0], 0.15, 0.48)
    MAT_PETG_BLUE = ([0.04, 0.52, 0.82, 1.0], 0.08, 0.38)
    MAT_PETG_CYAN = ([0.06, 0.65, 0.90, 1.0], 0.08, 0.36)
    MAT_PETG_ORANGE = ([0.96, 0.45, 0.09, 1.0], 0.08, 0.36)
    MAT_PETG_YOKE = ([0.91, 0.35, 0.05, 1.0], 0.10, 0.38)
    MAT_STEEL = ([0.82, 0.85, 0.90, 1.0], 0.90, 0.22)
    MAT_BEARING = ([0.70, 0.76, 0.84, 1.0], 0.92, 0.18)
    MAT_ALU = ([0.88, 0.91, 0.95, 1.0], 0.88, 0.24)
    MAT_SPRING = ([0.90, 0.68, 0.16, 1.0], 0.78, 0.26)
    MAT_BOLT = ([0.62, 0.67, 0.74, 1.0], 0.88, 0.28)
    MAT_MOTOR = ([0.12, 0.15, 0.19, 1.0], 0.68, 0.42)
    MAT_BELT = ([0.08, 0.09, 0.11, 1.0], 0.05, 0.86)
    MAT_IRON = ([0.18, 0.21, 0.26, 1.0], 0.72, 0.54)

    def _to_trimesh(shape: bd.Shape, mat_spec: tuple[list[float], float, float]) -> trimesh.Trimesh:
        rgba, met, rough = mat_spec
        verts, faces = shape.tessellate(tolerance=0.12, angular_tolerance=0.20)
        v = np.array([(pt.X, pt.Y, pt.Z) for pt in verts], dtype=np.float64)
        f = np.array(faces, dtype=np.int64)
        # process=False keeps OpenCASCADE's exact sharp-edge/smooth-cylinder vertex splits!
        tm = trimesh.Trimesh(vertices=v, faces=f, process=False)
        mat = trimesh.visual.material.PBRMaterial(
            baseColorFactor=rgba,
            metallicFactor=met,
            roughnessFactor=rough,
        )
        tm.visual = trimesh.visual.TextureVisuals(material=mat)
        return tm

    def _step_link(fname: str) -> dict:
        return {"label": fname.replace("_", " ").split(" ")[0] + " .STEP", "url": GH_STEP + fname, "buy": False}

    def _step_lnk(label: str, fname: str) -> dict:
        return {"label": label, "url": GH_STEP + fname, "buy": False}

    def _buy_lnk(label: str, url: str) -> dict:
        return {"label": label, "url": url, "buy": True}

    groups = [
        {"id": "01_az_base", "label": "01 Azimuth Base & Bearings"},
        {"id": "02_az_drive", "label": "02 Azimuth Drive Pod (66:1)"},
        {"id": "03_turret_yoke", "label": "03 Azimuth Turret & Yoke"},
        {"id": "04_el_drive", "label": "04 Elevation Drive & Bearings"},
        {"id": "05_el_cradle_cw", "label": "05 El Cradle, Shaft & CW"},
        {"id": "06_base_payload_elec", "label": "06 Base, Payloads & Electronics"},
    ]

    scenes: dict[str, trimesh.Scene] = {
        "v4_az_static": trimesh.Scene(),
        "v4_az_rotating": trimesh.Scene(),
        "v4_el_rotating": trimesh.Scene(),
    }
    manifest_parts: list[dict] = []

    def add_glb_part(
        glb_key: str,
        pid: str,
        shape: bd.Shape,
        mat_spec: tuple,
        title: str,
        group: str,
        kind: str,
        type_key: str,
        qty: str,
        spec: str,
        note: str,
        explode: list[float],
        links: list[dict],
        **extra,
    ) -> None:
        tm = _to_trimesh(shape, mat_spec)
        scenes[glb_key].add_geometry(tm, node_name=pid, geom_name=pid)
        rec = {
            "id": pid,
            "title": title,
            "group": group,
            "kind": kind,
            "typeKey": type_key,
            "qty": qty,
            "spec": spec,
            "note": note,
            "source": "glb",
            "file": f"{glb_key}.glb",
            "explode": explode,
            "links": links,
        }
        rec.update(extra)
        manifest_parts.append(rec)

    # --- GROUP 01: Azimuth Base & Bearings (v4_az_static.glb) ---
    add_glb_part(
        "v4_az_static", "p04_az_base_housing", PP.p04_az_base_housing_assembled(), MAT_PETG_SLATE,
        "04 Az Base Housing", "01_az_base", "print", "p04", "1 pc",
        "PETG · 6 walls · Ø52.15 straight bore",
        "Drop-in serviceable straight-bore 30205 cartridge with clear front jackscrew lug & M4 pilot bores.",
        [0, 0, 0], [_step_lnk("04.step", "04_az_base_housing.step")],
    )
    add_glb_part(
        "v4_az_static", "p04a_top_retainer_ring", PP.p04a_az_top_retainer_ring_assembled(), MAT_PETG_CYAN,
        "04a Top Retainer Ring (C=12)", "01_az_base", "print", "p04a", "1 pc",
        "PETG · 100% infill · 1.0 mm inner step",
        "Locks upper NEU 30205 outer cup at Z=71.75 mm (0.00 mm axial gap). Pre-flipped flange-down for printing (0.00% oh45).",
        [0, 0, 72], [_step_lnk("04a.step", "04a_az_top_retainer_ring.step")],
    )
    add_glb_part(
        "v4_az_static", "p04b_bottom_centering_cap", PP.p04b_az_bottom_centering_cap_assembled(), MAT_PETG_CYAN,
        "04b Bottom Centering Cap (C=12)", "01_az_base", "print", "p04b", "1 pc",
        "PETG · 100% infill · 19.25 mm sleeve",
        "Supports lower NEU 30205 outer cup at Z=19.25 mm (0.00 mm gap) & keeps Ø22.3×3.6 Meade v3.1 dowel pocket.",
        [0, 0, -58], [_step_lnk("04b.step", "04b_az_bottom_centering_cap.step")],
    )
    add_glb_part(
        "v4_az_static", "p04c_outer_cup_spacer", PP.p04c_az_outer_cup_spacer_assembled(), MAT_PETG_BLUE,
        "04c Outer Cup Spacer", "01_az_base", "print", "p04c", "1 pc",
        "PETG · 100% infill · L = 28.50 mm",
        "Rigid spacer separating lower & upper 30205 outer cups in O-arrangement (Z=31.25..59.75).",
        [0, 0, 32], [_step_lnk("04c.step", "04c_az_outer_cup_spacer.step")],
    )
    lnk_30205 = [_buy_lnk("autopapa.gr (€4.79)", URL_30205), _buy_lnk("Koyo C=13 alt", URL_KOYO)]
    add_glb_part(
        "v4_az_static", "hw_30205_az_lower", bearing_30205().translate((0.0, 0.0, P.AZ_CUP_LOW_Z0)), MAT_BEARING,
        "NEU 30205 — Az Lower (C=12)", "01_az_base", "buy", "30205", "1 of 4",
        "25 × 52 × 16.25 mm (C = 12 mm)",
        "Large cone face DOWN toward 04b washer. Measure actual C with calipers before printing 04a/04b!",
        [0, 0, -24], lnk_30205,
    )
    add_glb_part(
        "v4_az_static", "hw_30205_az_upper", bearing_30205().rotate(bd.Axis.X, 180.0).translate((0.0, 0.0, P.AZ_CUP_HIGH_Z1)), MAT_BEARING,
        "NEU 30205 — Az Upper (C=12)", "01_az_base", "buy", "30205", "1 of 4",
        "25 × 52 × 16.25 mm (C = 12 mm)",
        "Large cone face UP toward 06 Az bull pulley (O-arrangement back-to-back).",
        [0, 0, 56], lnk_30205,
    )
    az_tube = _cyl(P.SHAFT_MAIN_OD, P.SHAFT_AZ_LEN, z0=P.SHAFT_AZ_Z0) - _cyl(
        P.SHAFT_MAIN_ID, P.SHAFT_AZ_LEN + 2.0, z0=P.SHAFT_AZ_Z0 - 1.0
    )
    add_glb_part(
        "v4_az_static", "hw_tube_az_105_5", az_tube, MAT_STEEL,
        "Steel Tube Ø25×3 — Az Shaft", "01_az_base", "buy", "tube25", "L = 105.5 mm",
        "Seamless steel Ø25 × 3 mm (ID 19 mm)",
        "Cut locally from steel yard (~45 cm yields both Az & El tubes). File 2.3 mm groove for 08 tangential M5×45 lock!",
        [0, 0, 96], [_buy_lnk("Order List", GH_ORDER), _buy_lnk("304 Backup (250mm)", URL_TUBE_BK)],
    )
    az_bolt = _hex(19.0, 7.6, z0=4.5) + _cyl(12.0, P.M12_AZ_BOLT_LEN, z0=12.0)
    add_glb_part(
        "v4_az_static", "hw_m12x140_bolt_az", az_bolt, MAT_BOLT,
        "M12 × 140 Bolt Gr 8.8 (Az)", "01_az_base", "buy", "m12_az", "1 pc",
        "Hex DIN 933, Grade 8.8",
        "Upgraded from 135 mm to fit 4× ()() Belleville stack in 08 top recess. Clears El motor/belts (0.00 mm³).",
        [0, 0, -96], [_buy_lnk("Order List", GH_ORDER)],
    )
    add_glb_part(
        "v4_az_static", "hw_m12_washer_az_lower", _cyl(37.0, 3.0, z0=12.0) - _cyl(12.6, 5.0, z0=11.0), MAT_STEEL,
        "DIN 9021 Washer — Az Lower", "01_az_base", "buy", "din9021", "1 of 6",
        "M12 heavy flat washer (Ø37 × 3 mm)",
        "Seats inside 04b recess under lower 30205 cone.",
        [0, 0, -76], [_buy_lnk("Order List", GH_ORDER)],
    )
    add_glb_part(
        "v4_az_static", "hw_m12_washer_az_upper", _cyl(37.0, 3.0, z0=121.0) - _cyl(12.6, 5.0, z0=120.0), MAT_STEEL,
        "DIN 9021 Washer — Az Upper", "01_az_base", "buy", "din9021", "1 of 6",
        "M12 heavy flat washer (Ø37 × 3 mm)",
        "Spreads Belleville load across Ø37 mm inside 08 recess — never put disc springs directly on PETG!",
        [0, 0, 128], [_buy_lnk("Order List", GH_ORDER)],
    )
    add_glb_part(
        "v4_az_static", "hw_belleville_4x_az",
        _cyl(P.BELLEVILLE_OD, P.BELLEVILLE_STACK_AZ_H, z0=124.0) - _cyl(P.BELLEVILLE_ID, P.BELLEVILLE_STACK_AZ_H + 2.0, z0=123.0),
        MAT_SPRING,
        "Belleville 4× ()() — Az Stack", "01_az_base", "buy", "belleville", "4 of 10 pcs",
        "60Si2MnA 25 × 12.2 × 1.5 mm (Series A)",
        "Stack in opposing series ()() — NEVER parallel (()). Tighten gently ~1/7 turn past zero play.",
        [0, 0, 146], [_buy_lnk("AliExpress (10 pcs)", URL_BELL)],
    )
    add_glb_part(
        "v4_az_static", "hw_m12_nyloc_az",
        _hex(19.0, 12.0, z0=124.0 + P.BELLEVILLE_STACK_AZ_H) - _cyl(11.0, 14.0, z0=123.0 + P.BELLEVILLE_STACK_AZ_H),
        MAT_BOLT,
        "M12 Nyloc Nut — Az Top", "01_az_base", "buy", "m12_nyloc", "1 of 4",
        "DIN 985 Nyloc",
        "Locks Azimuth bearing preload inside 08 top recess.",
        [0, 0, 166], [_buy_lnk("Order List", GH_ORDER)],
    )
    for idx, ang in enumerate(P.UNIV_BOLT_ANGLES, start=1):
        rad = math.radians(ang)
        bx, by = P.UNIV_BOLT_R * math.cos(rad), P.UNIV_BOLT_R * math.sin(rad)
        add_glb_part(
            "v4_az_static", f"hw_m8x30_flange_{idx}",
            hex_bolt(8.0, 28.0).translate((bx, by, P.UNIV_FLANGE_H)), MAT_BOLT,
            f"M8×30 Flange Bolt #{idx}", "01_az_base", "buy", "m8_flange", "1 of 6",
            "M8 × 30–35 mm + Nyloc",
            "Clamps Universal Flange (04) directly onto Meade v3.1 Direct-Hub or Heavy Pier Adapter (02).",
            [bx * 0.25, by * 0.25, 28], [_buy_lnk("Order List", GH_ORDER)],
        )
    add_glb_part(
        "v4_az_static", "hw_m6_jackscrew_az",
        hex_bolt(6.0, 20.0).rotate(bd.Axis.X, -90.0).translate((0.0, -70.0, 22.0)), MAT_BOLT,
        "M6 Jackscrew — Az Belt Tension", "01_az_base", "buy", "m6_jack", "1 pc",
        "M6 × 25–30 mm + captive hex nut",
        "Pushes dual-pillar pod (05) rearward to tension 600-3M-15 belt before locking 4× vertical M6 bolts.",
        [0, -45, 0], [_buy_lnk("Order List", GH_ORDER)],
    )

    # --- GROUP 02: Azimuth Drive Pod 66:1 (v4_az_static.glb) ---
    ix, iy = P.AZ_INTER_X, P.AZ_INTER_Y
    add_glb_part(
        "v4_az_static", "p05_az_drive_pod", PP.p05_az_drive_pod_assembled(), MAT_PETG_BLUE,
        "05 Az Drive Pod (Dual-Pillar)", "02_az_drive", "print", "p05", "1 pc",
        "PETG · 5 walls · 12 mm sliding flange",
        "Dual vertical pillars opposing HTD-3M pull with open-upward lower 608 pocket & 2.0 mm air gap to 04 lug.",
        [0, -140, 0], [_step_lnk("05.step", "05_az_drive_pod.step")],
    )
    add_glb_part(
        "v4_az_static", "p05b_az_pod_top_cap", PP.p05b_az_pod_top_cap_assembled(), MAT_PETG_CYAN,
        "05b Az Pod Top Bearing Cap", "02_az_drive", "print", "p05b", "1 pc",
        "PETG · 100% infill · 4× M4",
        "Bolts flat across both -X/-Y pillars eliminating cantilever flex (0.00% oh45).",
        [0, -140, 74], [_step_lnk("05b.step", "05b_az_pod_top_cap.step")],
    )
    add_glb_part(
        "v4_az_static", "p07_96t_gt2_az",
        inter_pulley_96t_gt2().rotate(bd.Axis.X, 180.0).translate((ix, iy, P.AZ_GT2_BELT_Z + 5.3)), MAT_PETG_ORANGE,
        "07 96T GT2 Pulley — Az", "02_az_drive", "print", "p07", "1 of 2",
        "PETG · 0.16 mm · Split M4 D-flat hub",
        "Mounted HUB-DOWN. 43° conical ramp + M4 pinch clamp + M3 backup screw on Ø8 D-flat.",
        [0, -175, 20], [_step_lnk("07.step", "07_inter_pulley_96t_gt2.step")],
    )
    add_glb_part(
        "v4_az_static", "hw_rod_8x72_az",
        _cyl(P.SHAFT_INTER_D, P.SHAFT_INTER_LEN, z0=P.AZ_INTER_Z0, x=ix, y=iy), MAT_STEEL,
        "Chrome Rod Ø8×72 (D-flat) — Az", "02_az_drive", "buy", "rod8", "1 of 2",
        "Hardened h6 Ø8×100 cut to 72 mm",
        "Grind 0.8 mm D-flat (7.20 mm chord) where 07 clamps + small flat for 16T HTD-3M grub screws.",
        [0, -175, -18], [_buy_lnk("AliExpress (2 pcs)", URL_ROD8)],
    )
    lnk_608 = [_buy_lnk("AliExpress (10 pcs)", URL_608)]
    add_glb_part(
        "v4_az_static", "hw_608_az_lower", bearing_608().translate((ix, iy, P.AZ_INTER_LOW_608_Z0)), MAT_BEARING,
        "608-2RS — Az Lower", "02_az_drive", "buy", "608", "1 of 6",
        "8 × 22 × 7 mm, rubber sealed",
        "Drops straight down into 05 open-upward pocket (Z=34..41).",
        [0, -175, 4], lnk_608,
    )
    add_glb_part(
        "v4_az_static", "hw_608_az_upper", bearing_608().translate((ix, iy, P.AZ_INTER_HIGH_608_Z0)), MAT_BEARING,
        "608-2RS — Az Upper", "02_az_drive", "buy", "608", "1 of 6",
        "8 × 22 × 7 mm, rubber sealed",
        "Housed inside bolted 05b top cap (Z=96..103).",
        [0, -175, 62], lnk_608,
    )
    add_glb_part(
        "v4_az_static", "hw_16t_gt2_az",
        pinion_16t_gt2(centered=True).translate((P.AZ_MOTOR_X, P.AZ_MOTOR_Y, P.AZ_GT2_BELT_Z)), MAT_ALU,
        "16T GT2 Alu Pinion — Az", "02_az_drive", "buy", "p16_gt2", "1 of 2",
        "16T GT2 · 5 mm bore · 6 mm belt",
        "Mounts direct on Az NEMA 17 shaft (Z=63.3 mm belt plane). Blue Loctite 243 on grub screws.",
        [45, -180, 12], [_buy_lnk("AliExpress", URL_16GT2)],
    )
    add_glb_part(
        "v4_az_static", "hw_16t_htd3m_az",
        pinion_16t_htd3m(centered=True).translate((ix, iy, P.AZ_HTD_BELT_Z)), MAT_ALU,
        "16T HTD-3M Alu Pinion — Az", "02_az_drive", "buy", "p16_htd", "1 of 2",
        "16T HTD-3M · 8 mm bore · 15 mm belt",
        "Confirm seller total height ≤ 25 mm! Drives 176T bull pulley (11.0:1).",
        [0, -175, 42], [_buy_lnk("AliExpress", URL_16HTD)],
    )
    add_glb_part(
        "v4_az_static", "hw_nema17_az",
        nema17_body().translate((P.AZ_MOTOR_X, P.AZ_MOTOR_Y, P.AZ_MOTOR_Z0)), MAT_MOTOR,
        "NEMA 17 (17HS4401) — Az", "02_az_drive", "buy", "nema17", "1 of 2",
        "42×42×40 mm · 1.8° · 0.42 N·m",
        "Run 1.2 A RMS / Hold 0.55 A RMS via TMC2209 UART (safe PETG temp margin!).",
        [45, -180, -45], [_buy_lnk("BOM Section 4", GH_BOM)],
    )
    add_glb_part(
        "v4_az_static", "hw_belt_240gt2_az",
        belt_loop_3d(P.GT2_DP_LARGE * 0.5, P.C1_DIST, 0.0, P.GT2_DP_SMALL * 0.5, P.GT2_BELT_W, P.GT2_BELT_H).translate((ix, iy, P.AZ_GT2_BELT_Z)),
        MAT_BELT,
        "240-2GT-6 Belt — Az Stage 1", "02_az_drive", "buy", "belt_gt2", "1 of 2",
        "240 mm closed loop, 6 mm wide",
        "Stage 1 (16T→96T = 6.0:1, C1 = 58.35 mm).",
        [25, -165, 22], [_buy_lnk("AliExpress", URL_240GT2)],
    )
    add_glb_part(
        "v4_az_static", "hw_belt_600htd3m_az",
        belt_loop_3d(P.HTD_DP_LARGE * 0.5, 0.0, -P.C2_DIST_AZ, P.HTD_DP_SMALL * 0.5, P.HTD_BELT_W, P.HTD_BELT_H).translate((0.0, 0.0, P.AZ_HTD_BELT_Z)),
        MAT_BELT,
        "600-3M-15 Belt — Az Stage 2", "02_az_drive", "buy", "belt_htd", "1 of 2",
        "600 mm closed loop, 15 mm wide",
        "Stage 2 (16T→176T = 11.0:1, total 66.0:1!).",
        [0, -90, 48], [_buy_lnk("AliExpress", URL_600HTD), _buy_lnk("RS UK OPTIBELT", URL_600RS)],
    )

    # --- GROUP 06 (static pier electronics in v4_az_static.glb) ---
    elec_brkt = (
        bd.Box(104.0, 48.0, 64.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).translate((0.0, -98.0, -145.0))
        + _cyl(122.0, 72.0, z0=-181.0)
    )
    add_glb_part(
        "v4_az_static", "elec_pier_bracket", elec_brkt, MAT_PETG_DARK,
        "Electronics Pier Clamp Bracket", "06_base_payload_elec", "ref", "elec_brkt", "Pier mount",
        "Clamps electronics enclosure to Ø114.3 mm pier",
        "Shown on heavy pier configuration (hidden on Meade tripod).",
        [150, -95, 0], [_buy_lnk("BOM Section 4", GH_BOM)],
        requiresBase="pier",
    )
    add_glb_part(
        "v4_az_static", "p16_elec_body",
        PP.p16_elec_body_local().rotate(bd.Axis.X, 90.0).translate((0.0, -118.0, -145.0)), MAT_PETG_DARK,
        "16 Electronics Enclosure Body", "06_base_payload_elec", "print", "p16", "1 pc",
        "PETG · 4 walls · 25% Gyroid",
        "Houses ESP32-S3, 2× TMC2209, Buck 24→5V, 3× GX16 aviation plugs & 40 mm fan.",
        [175, -115, 0], [_step_lnk("16_body.step", "16_electronics_enclosure_body.step")],
    )
    p17_s = (
        PP.p17_elec_lid_local().rotate(bd.Axis.X, 180.0)
        .translate((0.0, 0.0, P.ELEC_BODY_H + P.ELEC_LID_H - 4.0))
        .rotate(bd.Axis.X, 90.0).translate((0.0, -118.0, -145.0))
    )
    add_glb_part(
        "v4_az_static", "p17_elec_lid", p17_s, MAT_PETG_SLATE,
        "17 Electronics Enclosure Lid", "06_base_payload_elec", "print", "p17", "1 pc",
        "PETG · 4 walls · 4× M4×14",
        "Ventilated lid with 0.96\" SSD1306 OLED cutout.",
        [175, -185, 0], [_step_lnk("17_lid.step", "17_electronics_enclosure_lid.step")],
    )

    # --- GROUP 03: Azimuth Turret & Yoke (v4_az_rotating.glb) ---
    add_glb_part(
        "v4_az_rotating", "p06_176t_htd3m_az",
        bull_pulley_176t_htd3m().translate((0.0, 0.0, P.AZ_BULL_Z0)), MAT_PETG_ORANGE,
        "06 176T HTD-3M Bull Pulley — Az", "03_turret_yoke", "print", "p06", "1 of 2",
        "PETG · 0.16 mm · 44° conical flange",
        "Slice .STEP with Arc Fitting G2/G3 & Random Z-seam! 6× captive M6 pockets @ Ø68 BCD.",
        [0, 0, 108], [_step_lnk("06.step", "06_bull_pulley_176t_htd3m.step")],
    )
    add_glb_part(
        "v4_az_rotating", "p08_az_turret_deck", PP.p08_az_turret_deck_assembled(), MAT_PETG_SLATE,
        "08 Azimuth Turret Deck", "03_turret_yoke", "print", "p08", "1 pc",
        "PETG · 6 walls · Deep 11 mm M6 cbore",
        "Top Ø44×7 mm Belleville recess + tangential M5×45 collar lock (10.2 mm offset) + M5/M6 bolt grids.",
        [0, 0, 185], [_step_lnk("08.step", "08_az_turret_deck.step")],
    )
    add_glb_part(
        "v4_az_rotating", "hw_m5x45_lock_08_az",
        _cyl(5.0, 45.0, z0=-22.5).rotate(bd.Axis.Y, 90.0).translate((0.0, P.CROSS_PIN_OFFSET, P.TURRET_Z0 - P.TURRET_COLLAR_H * 0.5)),
        MAT_SPRING,
        "M5×45 Tangential Lock — 08 Az", "03_turret_yoke", "buy", "m5_lock", "1 of 5",
        "M5 × 45 mm + Nyloc (10.2 mm offset)",
        "Clears M12×140 by 1.7 mm & bites 2.3 mm into filed groove on Az Ø25×3 tube — 100% mechanical lock!",
        [0, 68, 180], [_buy_lnk("Order List", GH_ORDER)],
    )
    for idx, ang in enumerate(P.HTD_BOLT_ANGLES, start=1):
        rad = math.radians(ang)
        bx, by = P.HTD_BOLT_R * math.cos(rad), P.HTD_BOLT_R * math.sin(rad)
        add_glb_part(
            "v4_az_rotating", f"hw_m6x40_az_bull_{idx}",
            hex_bolt(6.0, 40.0).translate((bx, by, P.TURRET_Z1 - 11.0)), MAT_BOLT,
            f"M6×40 Az Bull Bolt #{idx}", "03_turret_yoke", "buy", "m6x40", "1 of 6",
            "M6 × 40 mm SHCS DIN 912",
            "Clamps 08 turret deck to 06 Az bull pulley (Ø68 BCD) engaging 4.6 mm of captive M6 nuts.",
            [bx * 0.2, by * 0.2, 215], [_buy_lnk("Order List", GH_ORDER)],
        )
    add_glb_part(
        "v4_az_rotating", "p09_cheek_left", PP.p09_el_yoke_cheek_left_assembled(), MAT_PETG_YOKE,
        "09 El Yoke Cheek — Left", "03_turret_yoke", "print", "p09", "1 pc",
        "PETG · 6 walls · Outer side-entry M6",
        "Prints flat on inner face (0.56% oh45). Outer side-entry M6 pockets (Z=141..146.6) & 7 mm cbore @ Y=-44,+54.",
        [-115, 0, 235], [_step_lnk("09_left.step", "09_el_yoke_cheek_left.step")],
    )
    add_glb_part(
        "v4_az_rotating", "p10_cheek_right", PP.p10_el_yoke_cheek_right_assembled(), MAT_PETG_YOKE,
        "10 El Yoke Cheek — Right", "03_turret_yoke", "print", "p10", "1 pc",
        "PETG · 6 walls · AS5600 encoder tab",
        "Includes AS5600 mount cleared past 30205 bore + outer side-entry M6 pockets (1.53% oh45).",
        [115, 0, 235], [_step_lnk("10_right.step", "10_el_yoke_cheek_right.step")],
    )
    add_glb_part(
        "v4_az_rotating", "p11_el_drive_cradle", PP.p11_el_rear_brace_assembled(), MAT_PETG_SLATE,
        "11 El Under-Axis Drive Cradle", "03_turret_yoke", "print", "p11", "1 pc",
        "PETG · 5 walls · Side-entry M4 slots",
        "Rigid bolted box frame, open-top 608 saddles, shifted -X idler boss (2 mm clear of motor) & rear M6 @ Y=+54.",
        [0, 68, 215], [_step_lnk("11.step", "11_el_yoke_rear_drive_brace.step")],
    )
    add_glb_part(
        "v4_az_rotating", "p11b_cap_608_left", PP._p11b_cap_at(-26.5, 11.5), MAT_PETG_CYAN,
        "11b 608 Bearing Cap — Left", "03_turret_yoke", "print", "p11b", "1 of 2",
        "PETG · 100% infill · 42.4 mm wide",
        "Bolts down onto 11 left open-top saddle (2× M4×20 into side-entry slots).",
        [-45, 78, 265], [_step_lnk("11b.step", "11b_el_bearing_cap_608.step")],
    )
    add_glb_part(
        "v4_az_rotating", "p11b_cap_608_right", PP._p11b_cap_at(38.0, 9.0), MAT_PETG_CYAN,
        "11b 608 Bearing Cap — Right", "03_turret_yoke", "print", "p11b", "1 of 2",
        "PETG · 100% infill · 42.4 mm wide",
        "Bolts down onto 11 right open-top saddle (2× M4×20 into side-entry slots).",
        [45, 78, 265], [_step_lnk("11b.step", "11b_el_bearing_cap_608.step")],
    )
    add_glb_part(
        "v4_az_rotating", "p11c_idler_arm", PP.p11c_el_belt_tensioner_arm_assembled(), MAT_PETG_BLUE,
        "11c El Belt Tensioner Arm", "03_turret_yoke", "print", "p11c", "1 pc",
        "PETG · 100% infill · 0.00% oh45",
        "Mounts with 2× M5×20 (stops 1.0 mm clear of NEMA 17 motor!). Carries 2× 608-2RS smooth idler.",
        [-95, -20, 255], [_step_lnk("11c.step", "11c_el_belt_tensioner_arm.step")],
    )

    # --- GROUP 04: Elevation Drive & Bearings (v4_az_rotating.glb) ---
    eiy, eiz = P.EL_INTER_Y, P.EL_INTER_Z
    id_y, id_z = PP.EL_IDLER_POS_Y, PP.EL_IDLER_POS_Z
    add_glb_part(
        "v4_az_rotating", "hw_30205_el_left",
        bearing_30205().rotate(bd.Axis.Y, -90.0).translate((-P.EL_CUP_INNER_X, 0.0, P.EL_Z)), MAT_BEARING,
        "NEU 30205 — El Left (C=12)", "04_el_drive", "buy", "30205", "1 of 4",
        "25 × 52 × 16.25 mm (C = 12 mm)",
        "Cup seats inward at X=-66.75; cone proud 1.0 mm at X=-83.0. Direct GO for C=12 mm!",
        [-185, 0, 260], lnk_30205,
    )
    add_glb_part(
        "v4_az_rotating", "hw_30205_el_right",
        bearing_30205().rotate(bd.Axis.Y, 90.0).translate((P.EL_CUP_INNER_X, 0.0, P.EL_Z)), MAT_BEARING,
        "NEU 30205 — El Right (C=12)", "04_el_drive", "buy", "30205", "1 of 4",
        "25 × 52 × 16.25 mm (C = 12 mm)",
        "Cup seats inward at X=+66.75; cone proud 1.0 mm at X=+83.0. Direct GO for C=12 mm!",
        [185, 0, 260], lnk_30205,
    )
    add_glb_part(
        "v4_az_rotating", "hw_rod_8x72_el",
        _cyl(P.SHAFT_INTER_D, P.SHAFT_INTER_LEN, z0=P.EL_INTER_X0).rotate(bd.Axis.Y, 90.0).translate((0.0, eiy, eiz)),
        MAT_STEEL,
        "Chrome Rod Ø8×72 (D-flat) — El", "04_el_drive", "buy", "rod8", "1 of 2",
        "Hardened h6 Ø8×100 cut to 72 mm",
        "Grind 0.8 mm D-flat (7.20 mm chord) for 07 (96T GT2) + small flat for 16T HTD-3M.",
        [0, 118, 250], [_buy_lnk("AliExpress (2 pcs)", URL_ROD8)],
    )
    add_glb_part(
        "v4_az_rotating", "hw_608_el_left",
        bearing_608().rotate(bd.Axis.Y, 90.0).translate((P.EL_BRG_L_X0, eiy, eiz)), MAT_BEARING,
        "608-2RS — El Left Saddle", "04_el_drive", "buy", "608", "1 of 6",
        "8 × 22 × 7 mm, rubber sealed",
        "Drops straight down into 11 left open-top saddle under 11b cap.",
        [-32, 118, 250], lnk_608,
    )
    add_glb_part(
        "v4_az_rotating", "hw_608_el_right",
        bearing_608().rotate(bd.Axis.Y, 90.0).translate((P.EL_BRG_R_X0, eiy, eiz)), MAT_BEARING,
        "608-2RS — El Right Saddle", "04_el_drive", "buy", "608", "1 of 6",
        "8 × 22 × 7 mm, rubber sealed",
        "Drops straight down into 11 right open-top saddle under 11b cap.",
        [52, 118, 250], lnk_608,
    )
    add_glb_part(
        "v4_az_rotating", "hw_608_el_idler_1",
        bearing_608().rotate(bd.Axis.Y, 90.0).translate((-7.0, id_y, id_z)), MAT_BEARING,
        "608-2RS — El Idler #1", "04_el_drive", "buy", "608", "1 of 6",
        "8 × 22 × 7 mm, stacked pair",
        "Back-to-back smooth idler roller on 11c tensioning 600-3M-15 belt.",
        [-95, -55, 280], lnk_608,
    )
    add_glb_part(
        "v4_az_rotating", "hw_608_el_idler_2",
        bearing_608().rotate(bd.Axis.Y, 90.0).translate((0.0, id_y, id_z)), MAT_BEARING,
        "608-2RS — El Idler #2", "04_el_drive", "buy", "608", "1 of 6",
        "8 × 22 × 7 mm, stacked pair",
        "Second 608-2RS forming 14 mm wide smooth roller for 15 mm belt.",
        [-75, -55, 280], lnk_608,
    )
    add_glb_part(
        "v4_az_rotating", "hw_m8x45_idler_bolt",
        _cyl(8.0, 48.0, z0=-40.0).rotate(bd.Axis.Y, 90.0).translate((0.0, id_y, id_z)), MAT_BOLT,
        "M8×45 Idler Axle Bolt", "04_el_drive", "buy", "m8_idler", "1 pc",
        "M8 × 45 mm + Nyloc + 2 washers",
        "Supports stacked 608-2RS idler bearings on 11c arm.",
        [-120, -55, 280], [_buy_lnk("Order List", GH_ORDER)],
    )
    add_glb_part(
        "v4_az_rotating", "p07_96t_gt2_el",
        inter_pulley_96t_gt2().rotate(bd.Axis.Y, -90.0).translate((P.EL_GT2_X + 5.3, eiy, eiz)), MAT_PETG_ORANGE,
        "07 96T GT2 Pulley — El", "04_el_drive", "print", "p07", "1 of 2",
        "PETG · 0.16 mm · Split M4 D-flat hub",
        "Hub faces -X toward motor (X=+15..+25). Teeth centered at X=+31.30 mm.",
        [35, 138, 255], [_step_lnk("07.step", "07_inter_pulley_96t_gt2.step")],
    )
    add_glb_part(
        "v4_az_rotating", "hw_16t_gt2_el",
        pinion_16t_gt2(centered=True).rotate(bd.Axis.Y, 90.0).translate((P.EL_GT2_X, P.EL_MOTOR_Y, P.EL_MOTOR_Z)), MAT_ALU,
        "16T GT2 Alu Pinion — El", "04_el_drive", "buy", "p16_gt2", "1 of 2",
        "16T GT2 · 5 mm bore · 6 mm belt",
        "Mounts on El NEMA 17 shaft (X=+31.30 mm belt plane).",
        [35, -75, 250], [_buy_lnk("AliExpress", URL_16GT2)],
    )
    add_glb_part(
        "v4_az_rotating", "hw_16t_htd3m_el",
        pinion_16t_htd3m(centered=True).rotate(bd.Axis.Y, 90.0).translate((P.EL_HTD_X, eiy, eiz)), MAT_ALU,
        "16T HTD-3M Alu Pinion — El", "04_el_drive", "buy", "p16_htd", "1 of 2",
        "16T HTD-3M · 8 mm bore · 15 mm belt",
        "Centered at X=0 mm. Confirm seller total height ≤ 25 mm!",
        [0, 140, 260], [_buy_lnk("AliExpress", URL_16HTD)],
    )
    add_glb_part(
        "v4_az_rotating", "hw_nema17_el",
        nema17_body().rotate(bd.Axis.Y, 90.0).translate((-20.0, P.EL_MOTOR_Y, P.EL_MOTOR_Z)), MAT_MOTOR,
        "NEMA 17 (17HS4401) — El", "04_el_drive", "buy", "nema17", "1 of 2",
        "42×42×40 mm · 1.8° · 0.42 N·m",
        "1.0 mm clear of 11c M5×20 bolts! Run 1.2 A RMS / Hold 0.55 A RMS.",
        [-50, -95, 240], [_buy_lnk("BOM Section 4", GH_BOM)],
    )
    add_glb_part(
        "v4_az_rotating", "hw_belt_240gt2_el",
        belt_loop_3d(
            P.GT2_DP_LARGE * 0.5, P.EL_MOTOR_Z - P.EL_INTER_Z, P.EL_MOTOR_Y - P.EL_INTER_Y,
            P.GT2_DP_SMALL * 0.5, P.GT2_BELT_W, P.GT2_BELT_H,
        ).rotate(bd.Axis.Y, -90.0).translate((P.EL_GT2_X, eiy, eiz)),
        MAT_BELT,
        "240-2GT-6 Belt — El Stage 1", "04_el_drive", "buy", "belt_gt2", "1 of 2",
        "240 mm closed loop, 6 mm wide",
        "Stage 1 (16T→96T = 6.0:1, C1 = 58.35 mm).",
        [75, 0, 265], [_buy_lnk("AliExpress", URL_240GT2)],
    )
    add_glb_part(
        "v4_az_rotating", "hw_belt_600htd3m_el",
        belt_loop_3d(
            P.HTD_DP_LARGE * 0.5, P.EL_INTER_Z - P.EL_Z, P.EL_INTER_Y,
            P.HTD_DP_SMALL * 0.5, P.HTD_BELT_W, P.HTD_BELT_H,
        ).rotate(bd.Axis.Y, -90.0).translate((P.EL_HTD_X, 0.0, P.EL_Z)),
        MAT_BELT,
        "600-3M-15 Belt — El Stage 2", "04_el_drive", "buy", "belt_htd", "1 of 2",
        "600 mm closed loop, 15 mm wide",
        "Stage 2 tensioned by 11c dual 608-2RS smooth back-idler (total 66.0:1!).",
        [0, 35, 295], [_buy_lnk("AliExpress", URL_600HTD), _buy_lnk("RS UK OPTIBELT", URL_600RS)],
    )

    # --- GROUP 05: El Cradle, Shaft & Counterweights (v4_el_rotating.glb) ---
    add_glb_part(
        "v4_el_rotating", "p06_176t_htd3m_el",
        bull_pulley_176t_htd3m().translate((0.0, 0.0, -P.HTD_BULL_H * 0.5)).rotate(bd.Axis.Y, 90.0), MAT_PETG_ORANGE,
        "06 176T HTD-3M Bull Pulley — El", "05_el_cradle_cw", "print", "p06", "1 of 2",
        "PETG · 0.16 mm · 44° conical flange",
        "Bolted through 12 straddle arms (6× M6×75 @ Ø68 BCD).",
        [0, 0, -40], [_step_lnk("06.step", "06_bull_pulley_176t_htd3m.step")],
    )
    add_glb_part(
        "v4_el_rotating", "p12_el_saddle_cradle", PP.p12_el_saddle_cradle_local(), MAT_PETG_CYAN,
        "12 El Saddle Cradle", "05_el_cradle_cw", "print", "p12", "1 pc",
        "PETG · 6 walls · Split M5 + M5×45 locks",
        "108×104 universal 80×80 M6 deck with split clamps & tangential M5×45 lock bolts at Z=+10.2 mm.",
        [0, 0, 92], [_step_lnk("12.step", "12_el_saddle_cradle.step")],
    )
    for side_i, lbl in ((-1, "left"), (1, "right")):
        sx = side_i
        add_glb_part(
            "v4_el_rotating", f"p12b_spacer_{lbl}", PP.p12b_el_shaft_spacer_local(side=side_i), MAT_PETG_BLUE,
            f"12b Shaft Spacer — {lbl.title()}", "05_el_cradle_cw", "print", "p12b", "1 of 2",
            "PETG · 100% infill · L = 31.0 mm",
            "Centers 12 cradle rigidly between clamp boss (±35.2) & 30205 inner cone (±66.2).",
            [sx * 55, 0, 0], [_step_lnk("12b.step", "12b_el_shaft_spacer.step")],
        )
        xc_lock = side_i * (P.CRADLE_ARM_X0 + P.CRADLE_ARM_T + P.CRADLE_CLAMP_T * 0.5)
        add_glb_part(
            "v4_el_rotating", f"hw_m5x45_lock_12_{lbl}",
            _cyl(5.0, 45.0, z0=-22.5).rotate(bd.Axis.X, -90.0).translate((xc_lock, 0.0, P.CROSS_PIN_OFFSET)),
            MAT_SPRING,
            f"M5×45 Tangential Lock — 12 {lbl.title()}", "05_el_cradle_cw", "buy", "m5_lock", "1 of 5",
            "M5 × 45 mm + Nyloc (10.2 mm offset)",
            "Clears M12×282 rod by 1.7 mm & bites 2.3 mm into filed groove on El Ø25×3 tube.",
            [sx * 32, 65, 22], [_buy_lnk("Order List", GH_ORDER)],
        )
    el_tube = (
        _cyl(P.SHAFT_MAIN_OD, P.SHAFT_EL_LEN, z0=-P.SHAFT_EL_LEN * 0.5)
        - _cyl(P.SHAFT_MAIN_ID, P.SHAFT_EL_LEN + 2.0, z0=-P.SHAFT_EL_LEN * 0.5 - 1.0)
    ).rotate(bd.Axis.Y, 90.0)
    add_glb_part(
        "v4_el_rotating", "hw_tube_el_234", el_tube, MAT_STEEL,
        "Steel Tube Ø25×3 — El Shaft", "05_el_cradle_cw", "buy", "tube25", "L = 234.0 mm",
        "Seamless steel Ø25 × 3 mm (ID 19 mm)",
        "Spans X=-117..+117 mm. Clamped & tangentially locked to 12 & both 15 CW hubs.",
        [0, -45, 0], [_buy_lnk("Order List", GH_ORDER), _buy_lnk("304 Backup (250mm)", URL_TUBE_BK)],
    )
    add_glb_part(
        "v4_el_rotating", "hw_m12x282_rod_el",
        _cyl(12.0, P.M12_EL_ROD_LEN, z0=-P.M12_EL_ROD_LEN * 0.5).rotate(bd.Axis.Y, 90.0), MAT_BOLT,
        "M12×282 Threaded Rod Gr 8.8", "05_el_cradle_cw", "buy", "m12_el", "1 pc",
        "DIN 975 Gr 8.8 (cut 280–285 mm from 1 m)",
        "Upgraded from 265 mm so both M12 Nylocs fully engage with DIN 9021 + 2× () Belleville per side!",
        [0, -90, 0], [_buy_lnk("Order List", GH_ORDER)],
    )
    ang = math.radians(P.CW_ARM_ANGLE_DEG)
    tip_y = P.CW_ARM_R * math.cos(ang)
    tip_z = P.CW_ARM_R * math.sin(ang)
    bh = P.BELLEVILLE_STACK_EL_SIDE_H
    pin15_dy = P.CROSS_PIN_OFFSET * math.cos(ang)
    pin15_dz = P.CROSS_PIN_OFFSET * math.sin(ang)
    for side_i, lbl in ((-1, "left"), (1, "right")):
        sx = side_i
        add_glb_part(
            "v4_el_rotating", f"p15b_preload_sleeve_{lbl}", PP.p15b_el_preload_sleeve_local(side=side_i), MAT_PETG_BLUE,
            f"15b Preload Sleeve — {lbl.title()}", "05_el_cradle_cw", "print", "p15b", "1 of 2",
            "PETG · 100% · L = 15 mm (or steel Ø32×3)",
            "Bridges 30205 inner cone (±83) to 15 CW arm hub (±98). Optional steel ring upgrade for 0% creep!",
            [sx * 95, 0, 0], [_step_lnk("15b.step", "15b_el_preload_sleeve.step")],
        )
        add_glb_part(
            "v4_el_rotating", f"p15_cw_arm_{lbl}", PP.p15_counterweight_arm_hub_local(side=side_i), MAT_PETG_SLATE,
            f"15 CW Arm Hub — {lbl.title()}", "05_el_cradle_cw", "print", "p15", "1 of 2",
            "PETG · 5 walls · M6 clamp + M5×45 lock",
            "Dead-flat inner face prints on Z=0 (1.90% oh45). Mechanically locked at -135° via tangential M5×45!",
            [sx * 140, -15, -15], [_step_lnk("15.step", "15_counterweight_arm_hub.step")],
        )
        x15_mid = side_i * (P.CW_HUB_X0 + P.CW_ARM_W * 0.5)
        p15_bolt = (
            _cyl(5.0, 45.0, z0=-22.5).translate((x15_mid, 0.0, 0.0))
            .rotate(bd.Axis.X, P.CW_ARM_ANGLE_DEG).translate((0.0, pin15_dy, pin15_dz))
        )
        add_glb_part(
            "v4_el_rotating", f"hw_m5x45_lock_15_{lbl}", p15_bolt, MAT_SPRING,
            f"M5×45 Tangential Lock — 15 {lbl.title()}", "05_el_cradle_cw", "buy", "m5_lock", "1 of 5",
            "M5 × 45 mm + Nyloc (10.2 mm offset)",
            "Exact perpendicular cotter-bolt: clears M12 rod by 1.7 mm & bites 2.3 mm into El Ø25×3 tube!",
            [sx * 140, -52, -52], [_buy_lnk("Order List", GH_ORDER)],
        )
        wz0 = 118.0 if side_i > 0 else -121.0
        add_glb_part(
            "v4_el_rotating", f"hw_m12_washer_el_{lbl}",
            (_cyl(37.0, 3.0, z0=wz0) - _cyl(12.6, 5.0, z0=wz0 - 1.0)).rotate(bd.Axis.Y, 90.0), MAT_STEEL,
            f"DIN 9021 Washer — El {lbl.title()}", "05_el_cradle_cw", "buy", "din9021", "1 of 6",
            "M12 heavy flat washer (Ø37 × 3 mm)",
            "Protects 15 outer face under Belleville springs.",
            [sx * 185, 0, 0], [_buy_lnk("Order List", GH_ORDER)],
        )
        bz0 = 121.0 if side_i > 0 else -(121.0 + bh)
        add_glb_part(
            "v4_el_rotating", f"hw_belleville_2x_el_{lbl}",
            (_cyl(P.BELLEVILLE_OD, bh, z0=bz0) - _cyl(P.BELLEVILLE_ID, bh + 2.0, z0=bz0 - 1.0)).rotate(bd.Axis.Y, 90.0),
            MAT_SPRING,
            f"Belleville 2× () — El {lbl.title()}", "05_el_cradle_cw", "buy", "belleville", "2 of 10 pcs",
            "60Si2MnA 25 × 12.2 × 1.5 mm (opposing ())",
            "Total 4× ()() across El axis (2× () per side). NEVER stack parallel (()).",
            [sx * 212, 0, 0], [_buy_lnk("AliExpress (10 pcs)", URL_BELL)],
        )
        nz0 = (121.0 + bh) if side_i > 0 else -(121.0 + bh + 12.0)
        add_glb_part(
            "v4_el_rotating", f"hw_m12_nyloc_el_{lbl}",
            (_hex(19.0, 12.0, z0=nz0) - _cyl(11.0, 14.0, z0=nz0 - 1.0)).rotate(bd.Axis.Y, 90.0), MAT_BOLT,
            f"M12 Nyloc Nut — El {lbl.title()}", "05_el_cradle_cw", "buy", "m12_nyloc", "1 of 4",
            "DIN 985 Nyloc",
            "Fully engages M12×280–285 Gr 8.8 threaded rod.",
            [sx * 238, 0, 0], [_buy_lnk("Order List", GH_ORDER)],
        )
        px0 = P.CW_HUB_X1 if side_i > 0 else -(P.CW_HUB_X1 + P.CW_PLATE_T)
        plate = (
            _cyl(P.CW_PLATE_D, P.CW_PLATE_T, z0=px0) - _cyl(29.0, P.CW_PLATE_T + 2.0, z0=px0 - 1.0)
        ).rotate(bd.Axis.Y, 90.0).translate((0.0, tip_y, tip_z))
        add_glb_part(
            "v4_el_rotating", f"hw_cw_plate_{lbl}", plate, MAT_IRON,
            f"1.25 kg CW Plate — {lbl.title()}", "05_el_cradle_cw", "buy", "cw_plate", "1 of 2–3",
            "Decathlon Ø28–30 mm cast-iron plate",
            "Balances 1.0 m offset parabolic dish neutrally around El pivot.",
            [sx * 195, -55, -55], [_buy_lnk("Order List", GH_ORDER)],
            cwOptional=True,
        )
        cw_bolt = (
            hex_bolt(12.0, 44.0).translate((0.0, 0.0, 142.0)).rotate(bd.Axis.Y, 90.0 if side_i > 0 else -90.0)
            + _cyl(38.0, 6.0, z0=(P.CW_HUB_X1 + P.CW_PLATE_T) if side_i > 0 else -(P.CW_HUB_X1 + P.CW_PLATE_T + 6.0)).rotate(bd.Axis.Y, 90.0)
        ).translate((0.0, tip_y, tip_z))
        add_glb_part(
            "v4_el_rotating", f"hw_m12x80_cw_bolt_{lbl}", cw_bolt, MAT_BOLT,
            f"M12×80 CW Bolt — {lbl.title()}", "05_el_cradle_cw", "buy", "m12_cw", "1 of 2",
            "M12 × 80 mm DIN 933 Gr 8.8",
            "Secures Decathlon barbell plate into captive M12 nut inside 15 tip.",
            [sx * 245, -55, -55], [_buy_lnk("Order List", GH_ORDER)],
            cwOptional=True,
        )

    # --- Base, Payload STL entries & Calibration Gauge in Manifest ---
    stl_entries = [
        {
            "id": "base_heavy_pier_steel", "title": "Heavy Steel Pier (Ref)", "group": "06_base_payload_elec",
            "kind": "ref", "typeKey": "pier", "qty": "Ref", "spec": "Ø114.3 mm steel tripod pier",
            "note": "Heavy base rated for 1.0 m offset dish & 40 km/h winds.",
            "source": "stl", "file": "base_heavy_pier_steel.stl", "parentGroup": "pier",
            "explode": [0, 0, 0], "requiresBase": "pier", "links": [_buy_lnk("Order List", GH_ORDER)],
        },
        {
            "id": "p02_base_adapter_pier", "title": "02 Heavy Pier Adapter (opt.)", "group": "06_base_payload_elec",
            "kind": "print", "typeKey": "p02", "qty": "1 pc", "spec": "PETG · 6 walls · 50% Gyroid",
            "note": "Universal Flange → Heavy Pier adapter (skip on Meade v3.1 Direct-Hub!).",
            "source": "stl", "file": "base_adapter_pier_sub.stl", "parentGroup": "pier",
            "explode": [0, 0, 85], "requiresBase": "pier",
            "links": [_step_lnk("02.step", "02_base_adapter_heavy_pier.step"), _step_lnk("03_mast.step", "03_mast_clamp_50mm_collar.step"), _step_lnk("01_v2.step", "01_base_adapter_meade_v2.step")],
        },
        {
            "id": "meade_tripod_alu", "title": "Meade Tripod Legs (Alu Ref)", "group": "06_base_payload_elec",
            "kind": "ref", "typeKey": "meade", "qty": "Ref", "spec": "Meade Infinity 70 aluminum legs",
            "note": "Preserved v3.1 tripod model (≤ 5 kg payloads).",
            "source": "stl", "file": "base_meade_tripod_alu.stl", "parentGroup": "meade",
            "explode": [0, 0, 0], "requiresBase": "meade", "links": [],
        },
        {
            "id": "meade_tripod_black", "title": "Meade Tripod Hubs (Ref)", "group": "06_base_payload_elec",
            "kind": "ref", "typeKey": "meade", "qty": "Ref", "spec": "Meade Infinity 70 collars",
            "note": "Preserved v3.1 tripod hubs.",
            "source": "stl", "file": "base_meade_tripod_black.stl", "parentGroup": "meade",
            "explode": [0, 0, 15], "requiresBase": "meade", "links": [],
        },
        {
            "id": "meade_v31_direct_hub", "title": "Meade v3.1 Direct-Hub Base", "group": "06_base_payload_elec",
            "kind": "ref", "typeKey": "meade_hub", "qty": "Ref", "spec": "Direct-Hub Triple-Lock (no Y-fork)",
            "note": "Bolts straight onto 04 Universal Flange via 6× M8×30 with exact Ø22.3×3.6 dowel pocket!",
            "source": "stl", "file": "base_meade_v2_adapter.stl", "parentGroup": "meade",
            "explode": [0, 0, 90], "requiresBase": "meade",
            "links": [{"label": "Meade v3.1 Repo", "url": "https://github.com/Chrishack13/meade-infinity70-modular-mount", "buy": False}],
        },
        {
            "id": "meade_v31_hw", "title": "Meade v3.1 Hardware (Ref)", "group": "06_base_payload_elec",
            "kind": "ref", "typeKey": "meade_hub", "qty": "Ref", "spec": "Tripod mounting hardware",
            "note": "Mating bolts & centering hardware for Meade v3.1 Direct-Hub.",
            "source": "stl", "file": "base_adapter_meade_sub.stl", "parentGroup": "meade",
            "explode": [0, 0, 155], "requiresBase": "meade", "links": [],
        },
        {
            "id": "p14_dish_mast_bracket", "title": "14 Dish Mast Bracket (opt.)", "group": "06_base_payload_elec",
            "kind": "print", "typeKey": "p14", "qty": "1 pc", "spec": "PETG · 6 walls · 50% Gyroid",
            "note": "42° gusseted bracket for 1.0 m offset dish with teardrop bores (support-free).",
            "source": "stl", "file": "payload_dish_bracket_local.stl", "parentGroup": "elPivot",
            "explode": [0, 75, 145], "requiresPayload": "dish",
            "links": [_step_lnk("14.step", "14_payload_dish_mast_bracket.step")],
        },
        {
            "id": "payload_dish_1m", "title": "1.0 m Offset Dish (Ref)", "group": "06_base_payload_elec",
            "kind": "ref", "typeKey": "dish", "qty": "Ref", "spec": "Ø1.0 m parabolic offset dish",
            "note": "Reference RF payload; stow El=90° above 40 km/h sustained wind.",
            "source": "stl", "file": "payload_dish_1m_local.stl", "parentGroup": "elPivot",
            "explode": [0, 145, 210], "requiresPayload": "dish", "links": [],
        },
        {
            "id": "p13_vixen_saddle", "title": "13 Vixen Dovetail Saddle (opt.)", "group": "06_base_payload_elec",
            "kind": "print", "typeKey": "p13", "qty": "1 pc", "spec": "PETG · 5 walls · 45% Gyroid",
            "note": "75° Vixen dovetail saddle for Meade Infinity 70 OTA & small telescopes.",
            "source": "stl", "file": "payload_vixen_saddle_local.stl", "parentGroup": "elPivot",
            "explode": [0, 50, 125], "requiresPayload": "telescope",
            "links": [_step_lnk("13.step", "13_payload_vixen_saddle.step")],
        },
        {
            "id": "payload_meade70", "title": "Meade Infinity 70 OTA (Ref)", "group": "06_base_payload_elec",
            "kind": "ref", "typeKey": "telescope", "qty": "Ref", "spec": "70 mm refractor OTA",
            "note": "Shifted forward along dovetail for balance & 0.00 mm³ El=90° clearance above 05b.",
            "source": "stl", "file": "payload_telescope_meade70_local.stl", "parentGroup": "elPivot",
            "explode": [0, 125, 195], "requiresPayload": "telescope", "links": [],
        },
        {
            "id": "p18_fit_test_gauge", "title": "18 Fit-Test Gauge (PRINT 1st!)", "group": "06_base_payload_elec",
            "kind": "print", "typeKey": "p18", "qty": "1 pc", "spec": "PETG · 4 walls · 25% Gyroid",
            "note": "Print FIRST! Stepped 30205, 608, Ø25, Ø8 D-flat bores & GT2/HTD-3M belt wrap test arcs.",
            "source": "catalog", "file": "", "explode": [0, 0, 0],
            "links": [_step_lnk("18_gauge.step", "18_fit_test_bearing_belt_gauge.step")],
        },
    ]
    manifest_parts.extend(stl_entries)

    stats: dict[str, int] = {}
    for glb_key, scn in scenes.items():
        out_glb = models_dir / f"{glb_key}.glb"
        data = scn.export(file_type="glb")
        out_glb.write_bytes(data)
        stats[glb_key] = len(data)
        print(f"  [GLB] {out_glb.name:<24s} {len(scn.geometry):2d} nodes  {len(data)/1e6:.2f} MB")

    manifest_path = models_dir / "v4_parts_manifest.json"
    manifest_path.write_text(
        json.dumps({"version": "4.0", "groups": groups, "parts": manifest_parts}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"  [JSON] {manifest_path.name} ({len(manifest_parts)} total entries)")
    return stats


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
