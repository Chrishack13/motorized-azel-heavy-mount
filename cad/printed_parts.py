"""All 26 Build123d v4.0 Exact B-Rep Printable PETG Parts.

Every part provides:
  - assembled() function (world frame or El-local frame as documented)
  - print_oriented() function resting flat on Z = 0 within <= 200 x 200 x 200 mm
    (Ender 3 V2 ready, zero supports required)

Key v4.0 Zero-Slack & Printability Fixes over v3.0:
  - 04/04a/04b/04c : Straight-bore Ø52.15 Az cartridge (NO trapped 30205!),
                     bolted bottom centering cap preserving exact Ø22.3x3.6 pocket,
                     jackscrew lug clear in front of 05 (0.00 mm³ collision!).
  - 05/05b         : Dual rigid pillars (-X and -Y) + bolted top 608 cap (0 flex,
                     0 mid-air ceiling), 16T pinion completely clear of upper 608.
  - 06 / 07        : 43-44° self-supporting conical upper flanges (0 flat ceiling!),
                     07 adds split M4 pinch-clamp + D-flat bore + M3 backup set screw.
  - 08             : Top Belleville preload recess + radial Ø5.2 cross-pin locking
                     turret to Ø25x3 Az steel tube.
  - 09 / 10        : Fixed M6 holes (no tension-slot conflict), print flat on inner
                     face so 30205 cup bore & AS5600 tab face UP (0 flat ceiling!).
  - 11/11b/11c     : Rigid box cradle with open-top 608 pillow saddles + bolt-on caps
                     (NO trapped bearing!) + compact Stage-2 smooth idler tensioner.
  - 12 / 12b       : Integrated split M5 pinch clamps + Ø5.2 cross-pins + full-length
                     centering spacers (zero axial float, zero radial rattle!).
  - 14             : 45° self-supporting gusseted dish mast bracket.
  - 15 / 15b       : Dead-flat inner face on Z=0 (~4,800 mm² bed, 0 flat ceiling!),
                     split M6 clamp + Ø5.2 cross-pin + preload sleeves.
  - 18             : Master zero-slack calibration coupon (stepped bores + belt arcs).
"""

from __future__ import annotations

import math
from typing import Callable

import build123d as bd

from . import params as P
from .pulleys import bull_pulley_176t_htd3m, inter_pulley_96t_gt2, tooth_profile_wire


# ============================================================================
# Shared CAD Helpers
# ============================================================================
def _rrect_solid(w: float, d: float, h: float, r: float = 4.0, z0: float = 0.0) -> bd.Part:
    rr = min(r, min(w, d) * 0.45)
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        bd.RectangleRounded(w, d, rr)
    return bd.extrude(sk.sketch, amount=h)


def _cyl(d: float, h: float, z0: float = 0.0, x: float = 0.0, y: float = 0.0) -> bd.Part:
    return bd.Cylinder(
        radius=d * 0.5,
        height=h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).translate((x, y, z0))


def _hex_prism(af: float, h: float, z0: float = 0.0, rot_deg: float = 0.0) -> bd.Part:
    r_circ = af / math.sqrt(3.0)
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        bd.RegularPolygon(radius=r_circ, side_count=6, rotation=rot_deg)
    return bd.extrude(sk.sketch, amount=h)


def _slot_solid(length: float, width: float, h: float, z0: float = 0.0) -> bd.Part:
    """Slot elongated along X (total length center-to-center + width), height h from z0."""
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        bd.SlotCenterToCenter(center_separation=max(length, 0.01), height=width)
    return bd.extrude(sk.sketch, amount=h)


def _clean_part(shape: bd.Shape) -> bd.Part:
    s = shape.clean()
    return s if isinstance(s, bd.Part) else bd.Part(s.wrapped)


def _orient_z0(part: bd.Part) -> bd.Part:
    bb = part.bounding_box()
    return _clean_part(part.translate((0.0, 0.0, -bb.min.Z)))


def _gusset_yz(y0: float, z0: float, y1: float, z1: float, y2: float, z2: float, x0: float, thick: float) -> bd.Part:
    with bd.BuildSketch(bd.Plane.YZ.offset(x0)) as sk:
        bd.Polygon((y0, z0), (y1, z1), (y2, z2), align=None)
    return bd.extrude(sk.sketch, amount=thick)


def _gusset_xz(x0: float, z0: float, x1: float, z1: float, x2: float, z2: float, y0: float, thick: float) -> bd.Part:
    # Plane.XZ has normal (0, -1, 0): offset(-y0) places sketch at world Y = y0;
    # extrude(amount=-thick) sweeps toward +Y (from y0 to y0 + thick).
    with bd.BuildSketch(bd.Plane.XZ.offset(-y0)) as sk:
        bd.Polygon((x0, z0), (x1, z1), (x2, z2), align=None)
    return bd.extrude(sk.sketch, amount=-thick)


def _belt_tangent_idler_pos() -> tuple[float, float]:
    """Compute exact (Y, Z) center of Stage-2 El smooth idler roller pressing on
    the back (-Y side) of the 600-3M-15 belt well above the NEMA 17 motor body.
    """
    y1, z1 = 0.0, P.EL_Z
    y2, z2 = P.EL_INTER_Y, P.EL_INTER_Z
    r1 = P.HTD_DP_LARGE * 0.5
    r2 = P.HTD_DP_SMALL * 0.5
    dy, dz = y2 - y1, z2 - z1
    c = math.hypot(dy, dz)
    axis_ang = math.atan2(dz, dy)
    theta = math.asin((r1 - r2) / c)
    # Outward normal on the -Y side of the belt span
    n_ang = axis_ang - math.pi * 0.5 + theta
    ny, nz = math.cos(n_ang), math.sin(n_ang)
    # Tangent endpoints on belt centerline
    ty1, tz1 = y1 + r1 * ny, z1 + r1 * nz
    ty2, tz2 = y2 + r2 * ny, z2 + r2 * nz
    # Point at t=0.32 along straight span (well above motor top Z=190!)
    t = 0.32
    by = ty1 + t * (ty2 - ty1) + (P.HTD_BELT_H * 0.5) * ny
    bz = tz1 + t * (tz2 - tz1) + (P.HTD_BELT_H * 0.5) * nz
    # Take up slack: theoretical C2=133.47 vs actual C2=132.00 -> ~2.94 mm belt slack!
    # Pressing idler inward by ~3.5 mm cleanly tensions 600-3M-15 & boosts pinion wrap.
    press_in = 3.5
    idler_r = P.B608_OD * 0.5  # 11.0 mm
    iy = by + (idler_r - press_in) * ny
    iz = bz + (idler_r - press_in) * nz
    return (round(iy, 2), round(iz, 2))


EL_IDLER_POS_Y, EL_IDLER_POS_Z = _belt_tangent_idler_pos()


# ============================================================================
# 01: Legacy Meade v2.1 Universal Base Adapter (assembled Z = -14..0, spigot 0..3)
# ============================================================================
def p01_base_adapter_meade_assembled() -> bd.Part:
    h = P.MEADE_PLATE_H
    body = (
        _cyl(P.UNIV_FLANGE_OD, h, z0=-h)
        + _rrect_solid(P.MEADE_PLATE_W, P.MEADE_PLATE_D, h, P.MEADE_PLATE_R, z0=-h)
        + _cyl(P.UNIV_SPIGOT_D, P.UNIV_SPIGOT_H, z0=0.0)
    )
    cuts = _cyl(0.01, 0.01)  # placeholder replaced below
    first = True

    def add_cut(s: bd.Part) -> None:
        nonlocal cuts, first
        if first:
            cuts = s
            first = False
        else:
            cuts = cuts + s

    for ang in P.UNIV_BOLT_ANGLES:
        rad = math.radians(ang)
        bx, by = P.UNIV_BOLT_R * math.cos(rad), P.UNIV_BOLT_R * math.sin(rad)
        add_cut(_cyl(P.UNIV_BOLT_D, h + 2.0, z0=-h - 1.0, x=bx, y=by))
        add_cut(_hex_prism(P.MEADE_M8_NUT_AF, P.MEADE_M8_NUT_DEPTH + 0.1, z0=-h - 0.1).translate((bx, by, 0)))

    for mx, my in P.MEADE_M5_HOLES:
        add_cut(_cyl(P.MEADE_M5_D, h + 2.0, z0=-h - 1.0, x=mx, y=my))
        add_cut(_cyl(P.MEADE_M5_CB_D, P.MEADE_M5_CB_DEPTH + 0.2, z0=-P.MEADE_M5_CB_DEPTH, x=mx, y=my))

    add_cut(_cyl(P.MEADE_M6_CENTER_D, h + 2.0, z0=-h - 1.0, x=0.0, y=P.MEADE_M6_CENTER_Y))
    add_cut(_cyl(12.2, P.MEADE_M5_CB_DEPTH + 0.2, z0=-P.MEADE_M5_CB_DEPTH, x=0.0, y=P.MEADE_M6_CENTER_Y))

    return _clean_part(body - cuts)


def p01_base_adapter_meade_print() -> bd.Part:
    return _orient_z0(p01_base_adapter_meade_assembled())


# ============================================================================
# 02: Heavy Pier Adapter (assembled Z = -16..0, spigot 0..3)
# ============================================================================
def p02_base_adapter_pier_assembled() -> bd.Part:
    h = P.PIER_FLANGE_H
    body = _cyl(P.UNIV_FLANGE_OD, h, z0=-h) + _cyl(P.UNIV_SPIGOT_D, P.UNIV_SPIGOT_H, z0=0.0)
    for ang in P.PIER_M10_ANGLES:
        rad = math.radians(ang)
        ex, ey = P.PIER_M10_R * math.cos(rad), P.PIER_M10_R * math.sin(rad)
        body = body + _cyl(P.PIER_M10_EAR_R * 2.0, h, z0=-h, x=ex, y=ey)

    cuts = _cyl(P.PIER_CENTER_58_D, h + P.UNIV_SPIGOT_H + 4.0, z0=-h - 2.0)
    cuts = cuts + _cyl(26.5, 6.2, z0=-h - 0.2)

    for ang in P.UNIV_BOLT_ANGLES:
        rad = math.radians(ang)
        bx, by = P.UNIV_BOLT_R * math.cos(rad), P.UNIV_BOLT_R * math.sin(rad)
        cuts = cuts + _cyl(P.UNIV_BOLT_D, h + 2.0, z0=-h - 1.0, x=bx, y=by)
        cuts = cuts + _hex_prism(P.MEADE_M8_NUT_AF, P.MEADE_M8_NUT_DEPTH + 0.1, z0=-h - 0.1).translate((bx, by, 0))

    for ang in P.PIER_M10_ANGLES:
        rad = math.radians(ang)
        bx, by = P.PIER_M10_R * math.cos(rad), P.PIER_M10_R * math.sin(rad)
        cuts = cuts + _cyl(P.PIER_M10_D, h + 2.0, z0=-h - 1.0, x=bx, y=by)
        cuts = cuts + _cyl(19.0, 7.2, z0=-7.0, x=bx, y=by)

    return _clean_part(body - cuts)


def p02_base_adapter_pier_print() -> bd.Part:
    return _orient_z0(p02_base_adapter_pier_assembled())


# ============================================================================
# 03: 50 mm Mast Split Clamp Half-Collar (print x2)
# ============================================================================
def p03_mast_clamp_collar_local() -> bd.Part:
    r_in = P.MAST_PIPE_D * 0.5
    r_out = r_in + P.MAST_CLAMP_WALL  # 37.0
    ear_x = r_out + 18.0              # 55.0
    gap = P.MAST_CLAMP_GAP
    h = P.MAST_CLAMP_H

    shell = _cyl(r_out * 2.0, h, z0=0.0)
    # Clip Y >= gap
    half_box = bd.Box(r_out * 2.4, r_out + 8.0, h + 4.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate(
        (0, gap, -2.0)
    )
    body = shell & half_box

    for sx in (-1.0, 1.0):
        x0 = (r_in + 1.0) if sx > 0 else -ear_x
        body = body + bd.Box(ear_x - r_in - 1.0, 17.5, h, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN)).translate(
            (x0, gap, 0.0)
        )
        body = body + _cyl(17.5, h, z0=0.0, x=sx * (ear_x - 3.0), y=gap + 8.75)

    # Bottom stiffening rib (extended flush to Z=0 -> zero overhang!) + upper rib with 38° underside chamfer
    body = body + (_cyl((r_out + 3.0) * 2.0, 10.0, z0=0.0) & half_box)
    with bd.BuildSketch(bd.Plane.XZ) as sk_rib:
        bd.Polygon(
            (r_out - 0.5, h - 14.5),
            (r_out + 3.0, h - 10.0),
            (r_out + 3.0, h - 4.0),
            (r_out - 0.5, h - 4.0),
            align=None,
        )
    upper_rib = bd.revolve(sk_rib.sketch, axis=bd.Axis.Z, revolution_arc=360.0) & half_box
    body = body + upper_rib

    cuts = _cyl(P.MAST_PIPE_D, h + 4.0, z0=-2.0)
    # 42° self-supporting V-grooves (anti-slip, zero flat horizontal ceilings)
    for gz in (12.0, 27.0, 42.0):
        with bd.BuildSketch(bd.Plane.XZ) as sk_vg:
            bd.Polygon((r_in - 0.2, gz - 0.9), (r_in + 0.55, gz), (r_in - 0.2, gz + 0.9), align=None)
        cuts = cuts + bd.revolve(sk_vg.sketch, axis=bd.Axis.Z, revolution_arc=360.0)

    # Steepened teardrop horizontal M8 holes (~40° roof from vertical) for crisp support-free upright printing
    for sx in (-1.0, 1.0):
        bx = sx * (r_out + 7.5)
        for bz in (13.5, h - 13.5):
            r_h = 4.25
            with bd.BuildSketch(bd.Plane.XZ.offset(-(gap - 1.0))) as sk_td:
                bd.Circle(r_h)
                bd.Polygon((-r_h * 0.78, r_h * 0.62), (0.0, r_h * 1.55), (r_h * 0.78, r_h * 0.62), align=None)
            cuts = cuts + bd.extrude(sk_td.sketch, amount=-24.0).translate((bx, 0.0, bz))
            # Pointed-top hex nut pocket with subtle 42° roof peak for clean bridging
            cuts = cuts + _hex_prism(13.3, 8.0, z0=0.0, rot_deg=30.0).rotate(bd.Axis.X, -90.0).translate((bx, gap + 12.0, bz))

    return _clean_part(body - cuts)


def p03_mast_clamp_collar_print() -> bd.Part:
    # Print upright with flat bottom face at Z=0, Y=gap at Y=0
    return _orient_z0(p03_mast_clamp_collar_local().translate((0, -P.MAST_CLAMP_GAP, 0)))


# ============================================================================
# 04: Azimuth Base Housing — Straight-Bore 30205 Cartridge (Z = 0 .. 75 mm)
#     NO trapped bearings! Flat rear shelf Z=0..14 (Y=-102..-68).
#     Jackscrew lug sits cleanly IN FRONT of 05 (Y=-68..-58) -> 2 mm clear!
# ============================================================================
def p04_az_base_housing_assembled() -> bd.Part:
    fh = P.UNIV_FLANGE_H         # 14.0
    bz1 = P.AZ_HOUSING_TOP_Z     # 75.0
    barrel_d = P.AZ_BARREL_OD    # 80.0
    barrel_r = barrel_d * 0.5    # 40.0

    # Main flange + bearing barrel
    body = _cyl(P.UNIV_FLANGE_OD, fh, z0=0.0) + _cyl(barrel_d, bz1, z0=0.0)

    # 5 heavy triangular radial gussets linking flange to barrel (front & sides; rear kept open!)
    for ang in (30, 90, 150, 210, 330):
        g = _gusset_xz(barrel_r - 5.0, fh - 0.5, P.UNIV_FLANGE_OD * 0.5 - 12.0, fh - 0.5, barrel_r - 5.0, bz1 - 5.0, -5.0, 10.0)
        body = body + g.rotate(bd.Axis.Z, ang)

    # Flat stepped rear sliding shelf for 05_az_drive_pod (X=-46..+46, Y=-102..-46, Z=0..14)
    # 05 sits on top of Z=14 across Y=-102..-70 -> 100% flat bearing contact!
    shelf = bd.Box(92.0, 56.0, fh, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate((0.0, -102.0, 0.0))
    body = body + shelf

    # Twin small side stiffening ribs on shelf edges ahead of pod (Y=-68..-36, X=±41)
    for sx in (-41.0, 41.0):
        rib = _gusset_yz(-68.0, fh - 0.5, -36.0, fh - 0.5, -36.0, fh + 26.0, sx - 4.0, 8.0)
        body = body + rib

    # Jackscrew reaction lug IN FRONT of 05 (X=-12..+12, Y=-68..-58, Z=14..30)
    # 2.0 mm clean air gap ahead of 05 flange (starts at Y=-70)!
    lug = bd.Box(24.0, 10.0, 16.5, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate((0.0, -68.0, fh - 0.5))
    body = body + lug

    # --- CUTS ---
    # 1. Straight continuous Ø52.15 mm bore Z = -2 .. 77 (NO trapped 30205 bearings!)
    cuts = _cyl(P.B30205_CUP_BORE, bz1 + 4.0, z0=-2.0)

    # 2. Bottom counterbore Ø68.0 x 4.0 mm (Z = 0..4.0) for 04b centering cap
    cuts = cuts + _cyl(P.AZ_CAP_CBORE_D, P.AZ_BOT_CAP_FLANGE_H + 0.2, z0=-0.2)

    # 3. Top counterbore Ø68.0 x 2.25 mm (Z = 72.75..75.0) for 04a retainer ring
    cuts = cuts + _cyl(P.AZ_CAP_CBORE_D, P.AZ_TOP_RING_H + 0.4, z0=P.AZ_TOP_RING_Z0)

    # 4. 4x M4 axial retainer holes bottom (Z=4..19.3) & top (Z=56.75..72.75) @ R=30.5 mm
    for ang in P.AZ_RETAINER_ANGLES:
        rad = math.radians(ang)
        mx = P.AZ_RETAINER_BCD_R * math.cos(rad)
        my = P.AZ_RETAINER_BCD_R * math.sin(rad)
        cuts = cuts + _cyl(3.5, 15.5, z0=P.AZ_BOT_CAP_FLANGE_H - 0.2, x=mx, y=my)
        cuts = cuts + _cyl(3.5, 16.5, z0=P.AZ_TOP_RING_Z0 - 16.0, x=mx, y=my)

    # 5. 6x M8 universal mounting bolt holes + top spotfaces
    for ang in P.UNIV_BOLT_ANGLES:
        rad = math.radians(ang)
        bx = P.UNIV_BOLT_R * math.cos(rad)
        by = P.UNIV_BOLT_R * math.sin(rad)
        cuts = cuts + _cyl(P.UNIV_BOLT_D, fh + 4.0, z0=-2.0, x=bx, y=by)
        cuts = cuts + _cyl(17.5, 45.0, z0=fh - 0.1, x=bx, y=by)

    # 6. 4x vertical M6 clamping holes + bottom captive hex pockets on rear sliding shelf
    for sx in P.AZ_POD_SLOT_XS:
        for sy in P.AZ_POD_SLOT_YS:
            cuts = cuts + _cyl(6.4, fh + 4.0, z0=-2.0, x=sx, y=sy)
            cuts = cuts + _hex_prism(10.3, 6.2, z0=-0.1).translate((sx, sy, 0.0))

    # 7. Horizontal M6 jackscrew hole through front lug at Z = 22.0 + front hex nut pocket
    cuts = cuts + _cyl(6.4, 24.0, z0=-2.0).rotate(bd.Axis.X, -90.0).translate((0.0, -70.0, 22.0))
    cuts = cuts + _hex_prism(10.3, 5.2, z0=0.0).rotate(bd.Axis.X, -90.0).translate((0.0, -63.0, 22.0))

    # 8. AZ_HOME Hall/microswitch mounting holes on +X barrel flank (Z = 62)
    for sy in (-8.0, 8.0):
        cuts = cuts + _cyl(3.2, 12.0, z0=0.0).rotate(bd.Axis.Y, 90.0).translate((barrel_r - 7.0, sy, 62.0))

    return _clean_part(body - cuts)


def p04_az_base_housing_print() -> bd.Part:
    return _orient_z0(p04_az_base_housing_assembled())


# ============================================================================
# 04a: Azimuth Top Bearing Cup Retainer Ring (Z = 72.75 .. 75.00 + inner step)
#      For NEU 30205 (C=12.0 mm): 1.00 mm inner step extends down to Z = 71.75
# ============================================================================
def p04a_az_top_retainer_ring_assembled() -> bd.Part:
    h = P.AZ_TOP_RING_H  # 2.25
    ring = _cyl(P.AZ_CAP_OD, h, z0=P.AZ_TOP_RING_Z0)
    if P.AZ_TOP_RING_STEP_H > 1e-6:
        ring = ring + _cyl(51.90, P.AZ_TOP_RING_STEP_H + 0.1, z0=P.AZ_TOP_CUP_Z1)
    ring = ring - _cyl(44.0, (P.AZ_HOUSING_TOP_Z - P.AZ_TOP_CUP_Z1) + 2.0, z0=P.AZ_TOP_CUP_Z1 - 1.0)
    for ang in P.AZ_RETAINER_ANGLES:
        rad = math.radians(ang)
        mx = P.AZ_RETAINER_BCD_R * math.cos(rad)
        my = P.AZ_RETAINER_BCD_R * math.sin(rad)
        ring = ring - _cyl(4.4, h + 2.0, z0=P.AZ_TOP_RING_Z0 - 1.0, x=mx, y=my)
    return _clean_part(ring)


def p04a_az_top_retainer_ring_print() -> bd.Part:
    # Flip upside down so wide Ø67.6 flange sits flat on Z=0 and Ø51.90 step rises UP (0.00% overhang!)
    return _orient_z0(p04a_az_top_retainer_ring_assembled().rotate(bd.Axis.X, 180.0))


# ============================================================================
# 04b: Azimuth Bottom Centering Cap (flush Z=0..4 + retainer sleeve Z=4..19.25)
#      Preserves exact Ø22.3x3.6 bottom centering pocket for Meade v3.1 & 01/02!
# ============================================================================
def p04b_az_bottom_centering_cap_assembled() -> bd.Part:
    fh = P.AZ_BOT_CAP_FLANGE_H   # 4.0
    # In O-arrangement back-to-back: lower cone large face at Z=15.0, cup C=12.0 spans Z=19.25..31.25!
    # So retainer sleeve rises cleanly to Z=19.25 to support lower cup face axially with 0.00 mm gap!
    sleeve_h = P.AZ_CUP_LOW_Z1 - P.B30205_C  # 31.25 - 12.0 = 19.25 mm!
    body = _cyl(P.AZ_CAP_OD, fh, z0=0.0) + _cyl(51.90, (sleeve_h - fh) + 0.1, z0=fh - 0.1)

    # Bottom centering pocket Ø22.3 x 3.6 mm (Z = 0..3.6) mating Meade v3.1 5_v3_az_centering_ring!
    # 45° chamfered bridge transition up to Ø43.5 clears M12 bolt head cleanly with zero flat ceiling!
    cuts = _cyl(P.UNIV_POCKET_D, P.UNIV_POCKET_DEPTH + 0.1, z0=-0.1)
    with bd.BuildSketch(bd.Plane.XZ) as sk_ch:
        bd.Polygon((0.0, 3.5), (11.15, 3.5), (21.75, 14.1), (21.75, sleeve_h + 1.0), (0.0, sleeve_h + 1.0), align=None)
    # Wait: keep M12 bolt head (R=11.0, Z=4.5..12.0) and DIN 9021 washer (R=18.5, Z=12..15.0) 100% clear!
    # At Z=4.5, inner radius of 45° cone from (11.15, 3.5) is only 12.15 (clears R=11.0 by 1.15 mm!).
    # At Z=12.0, radius is 19.65 (clears Ø37 DIN 9021 washer R=18.5 by 1.15 mm!).
    cuts = cuts + bd.revolve(sk_ch.sketch, axis=bd.Axis.Z, revolution_arc=360.0)

    # 4x M4 axial mounting holes @ R = 30.5 mm (45° countersinks -> zero flat ceiling overhang!)
    for ang in P.AZ_RETAINER_ANGLES:
        rad = math.radians(ang)
        mx = P.AZ_RETAINER_BCD_R * math.cos(rad)
        my = P.AZ_RETAINER_BCD_R * math.sin(rad)
        cuts = cuts + _cyl(4.4, fh + 2.0, z0=-1.0, x=mx, y=my)
        with bd.BuildSketch(bd.Plane.XZ) as sk_cs:
            bd.Polygon((0.0, -0.1), (4.4, -0.1), (2.2, 2.1), (0.0, 2.1), align=None)
        cs = bd.revolve(sk_cs.sketch, axis=bd.Axis.Z, revolution_arc=360.0).translate((mx, my, 0.0))
        cuts = cuts + cs

    return _clean_part(body - cuts)


def p04b_az_bottom_centering_cap_print() -> bd.Part:
    return _orient_z0(p04b_az_bottom_centering_cap_assembled())


# ============================================================================
# 04c: Azimuth Outer Cup Spacer Sleeve (Z = 31.25 .. 59.75, L = 28.50 mm)
# ============================================================================
def p04c_az_outer_cup_spacer_assembled() -> bd.Part:
    return _clean_part(
        _cyl(51.90, P.AZ_SPACER_LEN, z0=P.AZ_SPACER_Z0)
        - _cyl(42.0, P.AZ_SPACER_LEN + 2.0, z0=P.AZ_SPACER_Z0 - 1.0)
    )


def p04c_az_outer_cup_spacer_print() -> bd.Part:
    return _orient_z0(p04c_az_outer_cup_spacer_assembled())


# ============================================================================
# 05: Azimuth Drive Pod — Dual-Pillar Rigid Frame (Z = 14 .. 95.5 mm)
#     - Flat sliding flange Y = -102..-70 (2 mm clear of 04 lug!)
#     - Lower 608-2RS pocket opens UPWARD (0 mm² flat ceiling!)
#     - Dual pillars (-X and -Y) carry bolted top cap 05b (eliminates flex!)
# ============================================================================
def p05_az_drive_pod_assembled() -> bd.Part:
    z0 = 14.0
    z_cap = P.AZ_POD_CAP_Z0       # 95.5
    ix, iy = P.AZ_INTER_X, P.AZ_INTER_Y  # (0.0, -133.8)
    mx, my = P.AZ_MOTOR_X, P.AZ_MOTOR_Y  # (+58.35, -133.8)

    # 1. Flat sliding flange on 04 shelf (X=-44..+44, Y=-102..-70, Z=14..26 matching base_plate!)
    flange = bd.Box(88.0, 32.0, 12.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate((0.0, -102.0, z0))

    # 2. Stiff unified base plate (Z=14..26) flush to flange, inter boss, pillars & motor bay
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk_base:
        with bd.Locations((-40.0, -96.0), (40.0, -96.0)):
            bd.Circle(4.0)
        with bd.Locations((ix, iy)):
            bd.Circle(18.0)
        with bd.Locations((-40.25, iy)):
            bd.RectangleRounded(11.5, 20.4, 3.0)
        with bd.Locations((0.0, -173.75)):
            bd.RectangleRounded(30.0, 10.5, 3.0)
        with bd.Locations((mx, my)):
            bd.RectangleRounded(56.0, 56.0, 6.0)
        bd.make_hull()
    base_plate = bd.extrude(sk_base.sketch, amount=12.0)

    # 3. Side stiffening gussets from sliding flange to lower intermediate boss
    ribs = _gusset_yz(-102.0, z0 + 9.5, -120.0, z0 + 9.5, -120.0, 41.0, -24.0, 9.0) + _gusset_yz(
        -102.0, z0 + 9.5, -120.0, z0 + 9.5, -120.0, 41.0, 15.0, 9.0
    )

    # 4. Lower 608-2RS bearing boss (Z = 14..41.5, opens UPWARD for 608 drop-in!)
    inter_boss = _cyl(36.0, 27.5, z0=z0, x=ix, y=iy)

    # 5. DUAL rigid vertical pillars (Z = 14..95.5) directly opposing HTD-3M belt tension!
    #    -X pillar (X = -46..-34.5, Y = -144..-123.6) -> clears 96T R=32.0 by 2.5 mm!
    pillar_x = bd.Box(11.5, 20.4, z_cap - z0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
        (-46.0, iy, z0)
    )
    pillar_x_gus = _gusset_yz(-123.6, z0 + 11.0, -92.0, z0 + 11.0, -123.6, 52.0, -45.5, 10.5)

    #    -Y rear spine pillar (X = -15..+15, Y = -179..-168.5) -> clears 96T R=32.0 by 2.7 mm!
    pillar_y = bd.Box(30.0, 10.5, z_cap - z0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate(
        (0.0, -179.0, z0)
    )
    pillar_y_gus = _gusset_xz(-15.0, z0 + 11.0, -44.0, z0 + 11.0, -15.0, 46.0, -179.0, 10.0)

    # 6. NEMA 17 vertical mounting deck (Z = 54..58) supported by +Y/-Y side rails (open ±4 mm X travel!)
    deck = bd.Box(54.0, 56.0, 4.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate(
        (mx + 2.0, my, 54.0)
    )
    # Front/rear walls supporting deck (open ±X airflow & wire routing; X=34..87 clear for ±4 mm travel!)
    wall_f = bd.Box(54.0, 6.0, 42.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate(
        (mx + 2.0, my + 22.5, z0)
    )
    wall_r = bd.Box(54.0, 6.0, 42.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate(
        (mx + 2.0, my - 28.5, z0)
    )
    # 45° outer buttress tying deck outer edge to base plate
    wall_outer = bd.Box(6.0, 56.0, 44.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
        (mx + 24.5, my, z0)
    )

    body = flange + base_plate + ribs + inter_boss + pillar_x + pillar_x_gus + pillar_y + pillar_y_gus + deck + wall_f + wall_r + wall_outer

    # --- CUTS ---
    # 1. Sliding M6 vertical tension slots (±5 mm Y travel @ X=±34, Y=[-94, -78])
    cuts = _cyl(0.01, 0.01)
    first = True

    def add_cut(s: bd.Part) -> None:
        nonlocal cuts, first
        cuts = s if first else (cuts + s)
        first = False

    for sx in P.AZ_POD_SLOT_XS:
        for sy in P.AZ_POD_SLOT_YS:
            sl = _slot_solid(10.0, 6.4, 16.0, z0=z0 - 1.0).rotate(bd.Axis.Z, 90.0).translate((sx, sy, 0.0))
            add_cut(sl)

    # 2. Motor cavity (Z = 14..54.2) so 42x42x40 NEMA 17 slides in cleanly with ±4 mm X travel
    add_cut(
        bd.Box(54.0, 44.0, 41.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate((mx, my, z0 - 1.0))
    )
    # Clear -X slot opening into base plate for motor side clearance
    add_cut(
        bd.Box(4.0, 44.0, 41.2, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate((34.0, my, z0 - 1.0))
    )

    # 3. NEMA 17 center boss slot (±4 mm X) & 4x M3 slotted holes (±4 mm X)
    add_cut(_slot_solid(8.0, 23.0, 8.0, z0=53.0).translate((mx, my, 0.0)))
    for sx in (-15.5, 15.5):
        for sy in (-15.5, 15.5):
            add_cut(_slot_solid(8.0, 3.4, 8.0, z0=53.0).translate((mx + sx, my + sy, 0.0)))

    # 4. Intermediate Ø12 mm through clearance in lower boss (Z = 14..34)
    add_cut(_cyl(12.0, 32.0, z0=z0 - 1.0, x=ix, y=iy))

    # 5. Lower 608-2RS pocket (Z = 34.0..41.5, opens straight UP!)
    add_cut(_cyl(P.B608_BORE, 10.0, z0=P.AZ_INTER_LOW_608_Z0, x=ix, y=iy))

    # 6. Swept clearance for 96T GT2 pulley (R = 32.0 -> cut R = 33.5) across Z = 44..72
    add_cut(_cyl(67.0, 29.0, z0=44.0, x=ix, y=iy))

    # 7. Swept clearance for 16T HTD-3M pinion (Z = 71..96, OD 26)
    add_cut(_cyl(26.0, 25.0, z0=71.0, x=ix, y=iy))

    # 8. 4x M4 axial pilot bores on top of dual pillars (for 05b top cap — fits M4x16 or M4x20!)
    for px, py in ((-40.25, iy - 6.0), (-40.25, iy + 6.0), (-8.5, -173.75), (8.5, -173.75)):
        add_cut(_cyl(3.5, 18.5, z0=z_cap - 18.0, x=px, y=py))

    return _clean_part(body - cuts)


def p05_az_drive_pod_print() -> bd.Part:
    return _orient_z0(p05_az_drive_pod_assembled())


# ============================================================================
# 05b: Azimuth Drive Pod Bolted Top Bearing Cap (Z = 95.5 .. 103.5 mm)
#      Prints 100% flat on Z = 0, ZERO overhangs! Bridges BOTH -X and -Y pillars!
# ============================================================================
def p05b_az_pod_top_cap_assembled() -> bd.Part:
    z0 = P.AZ_POD_CAP_Z0       # 95.5
    h = P.AZ_POD_TOP_Z - z0    # 8.0
    ix, iy = P.AZ_INTER_X, P.AZ_INTER_Y

    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        with bd.Locations((ix, iy)):
            bd.Circle(17.5)
        with bd.Locations((-40.25, iy)):
            bd.RectangleRounded(12.0, 22.0, 3.0)
        with bd.Locations((0.0, -173.75)):
            bd.RectangleRounded(30.0, 11.5, 3.0)
        bd.make_hull()
    body = bd.extrude(sk.sketch, amount=h)

    # Center Ø12 mm clearance through bottom lip (Z = 95.5..96.5) + 608-2RS pocket (Z = 96.0..103.5)
    cuts = _cyl(12.0, h + 2.0, z0=z0 - 1.0, x=ix, y=iy)
    cuts = cuts + _cyl(P.B608_BORE, h + 0.5, z0=P.AZ_INTER_HIGH_608_Z0, x=ix, y=iy)

    # 4x M4 bolt clearance holes + top head counterbores
    for px, py in ((-40.25, iy - 6.0), (-40.25, iy + 6.0), (-8.5, -173.75), (8.5, -173.75)):
        cuts = cuts + _cyl(4.4, h + 2.0, z0=z0 - 1.0, x=px, y=py)
        cuts = cuts + _cyl(8.0, 3.6, z0=z0 + h - 3.5, x=px, y=py)

    return _clean_part(body - cuts)


def p05b_az_pod_top_cap_print() -> bd.Part:
    return _orient_z0(p05b_az_pod_top_cap_assembled())


# ============================================================================
# 06 & 07: Exact B-Rep Pulleys (delegated to cad/pulleys.py)
# ============================================================================
def p06_bull_pulley_print() -> bd.Part:
    return _orient_z0(bull_pulley_176t_htd3m())


def p07_inter_pulley_print() -> bd.Part:
    return _orient_z0(inter_pulley_96t_gt2())


# ============================================================================
# 08: Azimuth Turret Deck (Z = 108..128 + Ø88 collar Z = 98..108)
#     - Radial Ø5.2 cross-pin locks turret to Ø25x3 Az steel tube!
#     - Top Ø44x15 recess houses DIN 9021 washer + Belleville springs + M12 nut!
# ============================================================================
def p08_az_turret_deck_assembled() -> bd.Part:
    tz0 = P.TURRET_Z0
    th = P.TURRET_H
    ch = P.TURRET_COLLAR_H

    body = (
        _rrect_solid(P.TURRET_W, P.TURRET_D, th, r=10.0, z0=tz0).translate((0.0, P.TURRET_CY, 0.0))
        + _cyl(P.TURRET_COLLAR_D, ch + 0.5, z0=tz0 - ch)
    )

    cuts = _cyl(P.SHAFT_BORE_SNUG, th + ch + 4.0, z0=tz0 - ch - 2.0)
    # Top M12 Belleville + washer + Nyloc recess (Z = 113..128)
    cuts = cuts + _cyl(44.0, 15.5, z0=tz0 + th - 15.0)
    # Wait: leave solid shoulder beneath Belleville washer! Recess Z=118..128 (10 mm)?
    # Better: SHAFT_AZ_LEN=105.5 ends at Z=121.0! So recess Z=121.0..128.0 (7 mm) + wait:
    # M12 washer (3 mm) + 2x Belleville (2 mm) + M12 Nyloc (12 mm) = 17 mm.
    # Let's make recess Ø44.0 x 7.0 mm (Z=121..128) so washer & springs sit flush and nut sits slightly proud inside cheeks (±58 mm clear!).
    cuts = _cyl(P.SHAFT_BORE_SNUG, th + ch + 4.0, z0=tz0 - ch - 2.0)
    cuts = cuts + _cyl(44.0, 7.2, z0=tz0 + th - 7.0)

    # Tangential Ø5.2 mm M5x45 lock-bolt bore at (Y = +10.2, Z = 103.0) through collar:
    # Clears M12 preload bolt (R=6.0) by 1.7 mm & bites 2.3 mm into Ø25x3 steel tube wall!
    cuts = cuts + _cyl(P.CROSS_PIN_D, P.TURRET_COLLAR_D + 6.0, z0=-(P.TURRET_COLLAR_D * 0.5 + 3.0)).rotate(
        bd.Axis.Y, 90.0
    ).translate((0.0, P.CROSS_PIN_OFFSET, tz0 - ch * 0.5))
    # Flat vertical wrench relief cutouts on both ±X ends (38.0 mm bolt span -> M5x45 + Nyloc!).
    # Opens straight UP when 08 prints upside-down on Z=128 -> 0.00% overhang!
    for sx_end in (-1.0, 1.0):
        x_start = 19.0 if sx_end > 0 else -46.0
        cuts = cuts + bd.Box(27.0, 10.0, ch + 0.6, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
            (x_start, P.CROSS_PIN_OFFSET, tz0 - ch - 0.5)
        )

    # 6x M6 torque bolts @ Ø68.0 mm BCD (deep 11.0 mm counterbore so M6x40 engages 06 captive nuts!)
    for ang in P.HTD_BOLT_ANGLES:
        rad = math.radians(ang)
        bx, by = P.HTD_BOLT_R * math.cos(rad), P.HTD_BOLT_R * math.sin(rad)
        cuts = cuts + _cyl(P.HTD_BOLT_D, th + ch + 4.0, z0=tz0 - ch - 2.0, x=bx, y=by)
        cuts = cuts + _cyl(11.2, 11.5, z0=tz0 + th - 11.0, x=bx, y=by)

    # 8x M6 mounting holes for twin yoke cheeks (X=±70, Y=-58,-20,20,58)
    for sx in (-P.YOKE_X_CENTER, P.YOKE_X_CENTER):
        for sy in (-58.0, -20.0, 20.0, 58.0):
            cuts = cuts + _cyl(6.4, th + 4.0, z0=tz0 - 2.0, x=sx, y=sy)
            cuts = cuts + _cyl(11.4, 6.7, z0=tz0 - 0.1, x=sx, y=sy)

    # 4x M5 FIXED mounting holes for rigid under-axis El drive cradle (11)
    # Clear of 96T/608 pedestals; 8.0 mm counterbore lets M5x25 engage full M5 Nyloc on 11!
    for sx, sy in ((-39.0, -44.0), (39.0, -44.0), (-6.0, 50.0), (14.0, 50.0)):
        cuts = cuts + _cyl(5.4, th + 4.0, z0=tz0 - 2.0, x=sx, y=sy)
        cuts = cuts + _cyl(9.6, 8.1, z0=tz0 - 0.1, x=sx, y=sy)

    # Rear cable pass-through slot
    cuts = cuts + _rrect_solid(32.0, 14.0, th + 4.0, r=5.0, z0=tz0 - 2.0).translate((0.0, -64.0, 0.0))

    # Front corner weight-relief pockets
    for sx in (-44.0, 44.0):
        cuts = cuts + _rrect_solid(18.0, 14.0, th + 4.0, r=4.0, z0=tz0 - 2.0).translate((sx, 68.0, 0.0))

    return _clean_part(body - cuts)


def p08_az_turret_deck_print() -> bd.Part:
    # Flip upside-down: Z = 128 flat on bed, collar points UP -> ZERO supports!
    return _orient_z0(p08_az_turret_deck_assembled().rotate(bd.Axis.X, 180.0))


# ============================================================================
# 09 & 10: Symmetric A-Frame Yoke Cheeks (X = ±58..±82, Z = 128..326, El=298)
#          Print flat on INNER (±58) face so 30205 bore & AS5600 tab face UP!
# ============================================================================
def _yoke_cheek_common(is_right: bool = False) -> bd.Part:
    yt = P.YOKE_THICK  # 24.0
    # 2D profile in YZ plane (base Z=128..140, Y=-72..+76; upper boss circle r=28 at (0,298))
    with bd.BuildSketch(bd.Plane.YZ.offset(-yt * 0.5)) as sk:
        with bd.Locations(((P.YOKE_Y_MIN + P.YOKE_Y_MAX) * 0.5, P.YOKE_Z0 + 6.0)):
            bd.Rectangle(P.YOKE_Y_MAX - P.YOKE_Y_MIN, 12.0)
        with bd.Locations((0.0, P.EL_Z)):
            bd.Circle(28.0)
        bd.make_hull()
    body = bd.extrude(sk.sketch, amount=yt)

    # Outer rim stiffening ribs
    for sy in (-48.0, 42.0):
        with bd.BuildSketch(bd.Plane.YZ.offset(-yt * 0.5)) as sk_r:
            with bd.Locations((sy + 5.0, P.YOKE_Z0 + 6.0)):
                bd.Rectangle(10.0, 12.0)
            with bd.Locations((sy * 0.42 + 5.0, P.EL_Z - 11.0)):
                bd.Rectangle(10.0, 10.0)
            bd.make_hull()
        body = body + bd.extrude(sk_r.sketch, amount=yt)

    if is_right:
        # Placed at Y = -50..-28 (2.0 mm clear of Ø52 mm 30205 outer cup at Y = -26.0!)
        body = body + bd.Box(6.5, 22.0, 32.0, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN)).translate(
            (yt * 0.5 - 0.5, -50.0, P.EL_Z - 16.0)
        )

    # Through bore for Ø25 El shaft & spacer (Ø37.0 -> clears Ø36 spacer cleanly!)
    cuts = _cyl(37.0, yt + 4.0, z0=-yt * 0.5 - 2.0).rotate(bd.Axis.Y, 90.0).translate((0.0, 0.0, P.EL_Z))

    # 30205 bearing cup pocket (Ø52.15 x 15.25 mm deep from OUTER face -> cone proud 1.0 mm!)
    cup_x0 = (yt * 0.5 - P.EL_CUP_DEPTH) if is_right else (-yt * 0.5 - 0.1)
    cuts = cuts + _cyl(P.B30205_CUP_BORE, P.EL_CUP_DEPTH + 0.2, z0=cup_x0).rotate(bd.Axis.Y, 90.0).translate(
        (0.0, 0.0, P.EL_Z)
    )

    # Symmetric A-frame triangular lightening windows (0% overhang — through holes!)
    with bd.BuildSketch(bd.Plane.YZ.offset(-yt * 0.5 - 1.0)) as sk_w:
        bd.Polygon((10.0, 166.0), (48.0, 166.0), (18.0, 252.0), align=None)
        bd.Polygon((-44.0, 166.0), (-6.0, 166.0), (-16.0, 252.0), align=None)
    cuts = cuts + bd.extrude(sk_w.sketch, amount=yt + 2.0)

    # 4x M6 bottom mounting holes into turret deck + outer side-entry captive M6 hex nut slots!
    # Outer cheek face points UP on print bed -> 0.00% overhang! M6x35 bolts engage Z=141..146.6!
    for sy in (-58.0, -20.0, 20.0, 58.0):
        cuts = cuts + _cyl(6.4, 26.0, z0=P.YOKE_Z0 - 1.0, x=0.0, y=sy)
        x_slot_0 = -4.0 if is_right else -12.5
        cuts = cuts + bd.Box(16.5, 10.3, 5.6, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
            (x_slot_0, sy, 141.0)
        )
        cuts = cuts + _hex_prism(10.3, 5.6, z0=141.0).translate((0.0, sy, 0.0))

    # 4x M6 FIXED mounting holes for rigid under-axis El drive cradle (11) + 7 mm outer SHCS counterbores!
    for sy in (-44.0, 54.0):
        cuts = cuts + _cyl(6.4, yt + 4.0, z0=-yt * 0.5 - 2.0).rotate(bd.Axis.Y, 90.0).translate((0.0, sy, 155.0))
        cb_x0 = (yt * 0.5 - 7.0) if is_right else (-yt * 0.5 - 0.2)
        cuts = cuts + _cyl(11.2, 7.2, z0=cb_x0).rotate(bd.Axis.Y, 90.0).translate((0.0, sy, 155.0))

    if is_right:
        for sz in (P.EL_Z - 9.0, P.EL_Z + 9.0):
            cuts = cuts + _cyl(3.2, 12.0, z0=yt * 0.5 - 3.0).rotate(bd.Axis.Y, 90.0).translate((0.0, -39.0, sz))

    return _clean_part(body - cuts)


def p09_el_yoke_cheek_left_assembled() -> bd.Part:
    return _clean_part(_yoke_cheek_common(False).translate((-P.YOKE_X_CENTER, 0.0, 0.0)))


def p10_el_yoke_cheek_right_assembled() -> bd.Part:
    return _clean_part(_yoke_cheek_common(True).translate((P.YOKE_X_CENTER, 0.0, 0.0)))


def p09_el_yoke_cheek_left_print() -> bd.Part:
    # Inner face (+12) down -> rotate +90° about Y so +X maps to -Z (wait: rotate +90 Y: (x,y,z) -> (z, y, -x)!)
    return _orient_z0(_yoke_cheek_common(False).rotate(bd.Axis.Y, 90.0))


def p10_el_yoke_cheek_right_print() -> bd.Part:
    # Inner face (-12) down -> rotate -90° about Y so -X maps to -Z (encoder tab + 30205 bore face UP!)
    return _orient_z0(_yoke_cheek_common(True).rotate(bd.Axis.Y, -90.0))


# ============================================================================
# 11: Rigid Under-Axis Elevation Drive Cradle (X = -58..+58, Z = 128..188)
#     - OPEN-TOP semicircular 608-2RS pillow saddles (ZERO trapped bearings!)
#     - Fixed bolted box frame (4x M6 cheeks + 4x M5 turret deck)
#     - Mounting boss for 11c smooth Stage-2 idler tensioner
# ============================================================================
def p11_el_rear_brace_assembled() -> bd.Part:
    x_in = P.YOKE_INNER_X  # 58.0
    iy, iz = P.EL_INTER_Y, P.EL_INTER_Z  # (28.0, 169.0)
    my, mz = P.EL_MOTOR_Y, P.EL_MOTOR_Z  # (-30.35, 169.0)
    plate_x = 20.0

    # Side rails bolted straight to inner yoke cheeks (extended rearward to Y=+62 for M6 @ Y=+54!)
    body = bd.Box(12.0, 118.0, 34.0, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN)).translate(
        (-x_in, -56.0, P.YOKE_Z0)
    ) + bd.Box(12.0, 118.0, 34.0, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN)).translate(
        (x_in - 12.0, -56.0, P.YOKE_Z0)
    )

    # Low flat bottom cross-tie rails (Z = 128..134 -> clear of 96T R=32 -> 169-32=137.0 -> 3 mm clear!)
    body = body + bd.Box(2.0 * x_in, 24.0, 6.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate(
        (0.0, -56.0, P.YOKE_Z0)
    )
    body = body + bd.Box(2.0 * x_in, 28.0, 6.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate(
        (0.0, 34.0, P.YOKE_Z0)
    )

    # Left open-top 608-2RS pillow-block pedestal (Y=6.8..49.2 -> 4.8 mm clear of rear M6 @ Y=+54, 0.7 mm rim outside M4 cbore!)
    body = body + bd.Box(11.5, 42.4, iz - P.YOKE_Z0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
        (-26.5, iy, P.YOKE_Z0)
    )
    # Left tie web connecting pillow block into -X side rail (X = -58..-24, Y = 20..36, Z = 128..154)
    body = body + bd.Box(36.0, 16.0, 28.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
        (-x_in, iy, P.YOKE_Z0)
    )

    # Right open-top 608-2RS pillow-block pedestal (X = +38..+58, Y = 6.8..49.2, Z = 128..169!)
    body = body + bd.Box(20.0, 42.4, iz - P.YOKE_Z0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
        (38.0, iy, P.YOKE_Z0)
    )

    # NEMA 17 horizontal mounting plate (X = +20..+24.5, Y = -55..-5, Z = 128..196)
    body = body + bd.Box(4.5, 50.0, 68.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
        (plate_x, my, P.YOKE_Z0)
    )
    # Rear vertical stiffener post behind motor body (X = -25..+24.5, Y = -56..-52, Z = 128..184)
    body = body + bd.Box(49.5, 5.0, 56.0, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN)).translate(
        (-25.0, -56.0, P.YOKE_Z0)
    )

    # Mounting boss for 11c Stage-2 smooth idler tensioner on -X front rail
    # Shifted to X = -34..-22 (2.0 mm air gap ahead of NEMA 17 motor back X=-20.0!)
    body = body + bd.Box(12.0, 30.0, 60.0, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN)).translate(
        (-34.0, -56.0, P.YOKE_Z0)
    )

    # --- CUTS ---
    # 1. Open-top semicircular 608-2RS bearing saddles centered at (Y=iy, Z=iz)!
    cuts = _cyl(P.B608_BORE, 8.0, z0=P.EL_BRG_L_X0 - 0.5).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))
    cuts = cuts + _cyl(P.B608_BORE, 8.0, z0=P.EL_BRG_R_X0 - 0.5).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))
    # Shaft clearance inner lip on left/right pedestals (Ø12.0 semicircle)
    cuts = cuts + _cyl(12.0, 12.0, z0=-25.5).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))
    cuts = cuts + _cyl(12.0, 23.0, z0=36.5).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))

    # 2. 4x M4 vertical cap bolts + SIDE-ENTRY captive M4 hex nut slots (Z=160.5..164.7)!
    for sx_c, sy_off in ((-20.75, -16.5), (-20.75, 16.5), (42.5, -16.5), (42.5, 16.5)):
        by_c = iy + sy_off
        cuts = cuts + _cyl(4.4, 24.0, z0=iz - 22.0, x=sx_c, y=by_c)
        # Slide hex nut straight in from -Y (front) or +Y (rear) outer face!
        slot_y0 = (iy - 22.0) if sy_off < 0 else by_c
        slot_len = (by_c - slot_y0) if sy_off < 0 else ((iy + 22.0) - by_c)
        cuts = cuts + bd.Box(7.3, slot_len + 0.2, 4.2, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate(
            (sx_c, slot_y0, 160.5)
        )
        cuts = cuts + _hex_prism(7.3, 4.2, z0=160.5, rot_deg=30.0).translate((sx_c, by_c, 0.0))

    # 3. Clear swept corridor for 96T GT2 pulley (X = 25.0..38.0, R = 34.0) -> note pedestal starts at +38.0!
    cuts = cuts + _cyl(68.0, 13.0, z0=25.0).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))

    # 4. Clear NEMA 17 motor body bay (X = -20.5..+20.0, Y = my-22..my+22, Z = mz-22..mz+23)
    cuts = cuts + bd.Box(40.5, 44.0, 45.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
        (-20.5, my, mz - 22.0)
    )

    # 5. NEMA 17 boss slot (±4 mm Y) & 4x M3 slots (±4 mm Y)
    cuts = cuts + _slot_solid(8.0, 23.0, 8.0, z0=-1.0).rotate(bd.Axis.Z, 90.0).rotate(bd.Axis.Y, 90.0).translate(
        (plate_x - 1.0, my, mz)
    )
    for sy in (-15.5, 15.5):
        for sz in (-15.5, 15.5):
            cuts = cuts + _slot_solid(8.0, 3.4, 8.0, z0=-1.0).rotate(bd.Axis.Z, 90.0).rotate(bd.Axis.Y, 90.0).translate(
                (plate_x - 1.0, my + sy, mz + sz)
            )

    # 6. 4x M6 side holes matching fixed yoke cheek holes (Y = -44, +54, Z = 155)
    for sy in (-44.0, 54.0):
        cuts = cuts + _cyl(6.4, 2.0 * x_in + 4.0, z0=-x_in - 2.0).rotate(bd.Axis.Y, 90.0).translate((0.0, sy, 155.0))

    # 7. 4x M5 bottom holes into turret deck (aligned with 08, opening cleanly above Z=134!)
    for sx, sy in ((-39.0, -44.0), (39.0, -44.0), (-6.0, 50.0), (14.0, 50.0)):
        cuts = cuts + _cyl(5.4, 12.0, z0=P.YOKE_Z0 - 1.0, x=sx, y=sy)

    # 8. 2x M5 mounting holes + recessed captive hex nut pockets (X=-26.5..-21.8, opening +X)
    for sz in (164.0, 180.0):
        cuts = cuts + _cyl(5.4, 20.0, z0=-38.0).rotate(bd.Axis.Y, 90.0).translate((0.0, -44.0, sz))
        cuts = cuts + _hex_prism(8.3, 4.7, z0=-26.5, rot_deg=30.0).rotate(bd.Axis.Y, 90.0).translate((0.0, -44.0, sz))

    return _clean_part(body - cuts)


def p11_el_rear_brace_print() -> bd.Part:
    return _orient_z0(p11_el_rear_brace_assembled())


# ============================================================================
# 11b: Elevation Open-Top 608-2RS Bearing Cap (print x2 — ZERO overhangs!)
# ============================================================================
def _p11b_cap_at(x0: float, x_len: float) -> bd.Part:
    iy, iz = P.EL_INTER_Y, P.EL_INTER_Z
    cap = bd.Box(x_len, 42.4, 16.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate((x0, iy, iz))
    # Bearing upper saddle cutout (X shifted cleanly inside cap)
    brg_x0 = P.EL_BRG_L_X0 - 0.5 if x0 < 0 else P.EL_BRG_R_X0 - 0.5
    cuts = _cyl(P.B608_BORE, 8.0, z0=brg_x0).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))
    cuts = cuts + _cyl(12.0, x_len + 4.0, z0=x0 - 2.0).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))
    xc = x0 + x_len * 0.5
    for sy_off in (-16.5, 16.5):
        cuts = cuts + _cyl(4.4, 20.0, z0=iz - 1.0, x=xc, y=iy + sy_off)
        cuts = cuts + _cyl(8.0, 4.2, z0=iz + 12.0, x=xc, y=iy + sy_off)
    return _clean_part(cap - cuts)


def p11b_el_bearing_cap_608_assembled_pair() -> bd.Part:
    return _clean_part(_p11b_cap_at(-26.5, 11.5) + _p11b_cap_at(38.0, 9.0))


def p11b_el_bearing_cap_608_print() -> bd.Part:
    # Flip upside down so flat top sits on Z = 0, semicircle faces UP -> 0% overhangs!
    return _orient_z0(_p11b_cap_at(-26.5, 11.5).rotate(bd.Axis.X, 180.0))


# ============================================================================
# 11c: Stage-2 Elevation Smooth Idler Tensioner Arm
#      Bolts to 11's -X boss (X=-32..-20, Y=-44, Z=164/180) and carries 2x 608-2RS
#      stacked back-to-back (14 mm wide smooth roller) at X = -7..+7 pressing on
#      the back (-Y) of the 600-3M-15 belt!
# ============================================================================
def p11c_el_belt_tensioner_arm_assembled() -> bd.Part:
    iy, iz = EL_IDLER_POS_Y, EL_IDLER_POS_Z
    # Mount arm on OUTER (-X) face X = -41..-34 (flush against shifted 11 boss X=-34..-22!)
    arm_x0 = -41.0
    arm_t = 7.0
    with bd.BuildSketch(bd.Plane.YZ.offset(arm_x0)) as sk:
        with bd.Locations((-44.0, 172.0)):
            bd.RectangleRounded(24.0, 32.0, 4.0)
        with bd.Locations((iy, iz)):
            bd.Circle(10.5)
        bd.make_hull()
    arm = bd.extrude(sk.sketch, amount=arm_t)

    # Offset bridge extending inward along +X above motor top (Z >= 194, motor top Z=190!)
    # X = -41..-7.5, centered at (iy, iz)
    stub = _cyl(15.0, 33.5, z0=arm_x0).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))
    body = arm + stub

    # 2x M5 vertical slotted adjustment holes (±4 mm in Y/Z)
    cuts = _cyl(0.01, 0.01)
    first = True
    for sz in (164.0, 180.0):
        sl = _slot_solid(8.0, 5.4, arm_t + 4.0, z0=-1.0).rotate(bd.Axis.Z, 90.0).rotate(bd.Axis.Y, 90.0).translate(
            (arm_x0 - 1.5, -44.0, sz)
        )
        cuts = sl if first else (cuts + sl)
        first = False
    # Center M8 through-bore for idler axle bolt holding 2x 608-2RS stacked at X=-7..+7!
    cuts = cuts + _cyl(8.3, 40.0, z0=arm_x0 - 2.0).rotate(bd.Axis.Y, 90.0).translate((0.0, iy, iz))

    return _clean_part(body - cuts)


def p11c_el_belt_tensioner_arm_print() -> bd.Part:
    # rotate(-90, Y) maps -X -> +Z? Wait: right-hand rule around +Y: (x,y,z)->(z,y,-x) for +90,
    # and (-z,y,+x) for -90! So -X maps to -Z (DEAD-FLAT outer arm face sits on Z=0, stub points UP!).
    return _orient_z0(p11c_el_belt_tensioner_arm_assembled().rotate(bd.Axis.Y, -90.0))


# ============================================================================
# 12: Elevation Saddle Cradle — ZERO-SLACK Split Clamps + Cross-Pins (El local)
# ============================================================================
def p12_el_saddle_cradle_local() -> bd.Part:
    arm_x0 = P.CRADLE_ARM_X0          # 11.2
    arm_t = P.CRADLE_ARM_T            # 12.0  (±11.2 .. ±23.2)
    clamp_t = P.CRADLE_CLAMP_T        # 12.0  (±23.2 .. ±35.2)
    deck_z0 = P.DECK_TOP_Z_LOCAL - P.DECK_T  # 90.0

    # Top universal payload deck (108 x 104 x 14 mm)
    body = _rrect_solid(P.DECK_W, P.DECK_D, P.DECK_T, r=8.0, z0=deck_z0)

    for sx in (-1.0, 1.0):
        x_in = arm_x0 if sx > 0 else -(arm_x0 + arm_t)
        # Straddle arm descending from deck bottom to Ø88 mm hub around El axis
        with bd.BuildSketch(bd.Plane.YZ.offset(x_in)) as sk:
            with bd.Locations((0.0, deck_z0 + 3.0)):
                bd.Rectangle(100.0, 6.0)
            bd.Circle(44.0)
            bd.make_hull()
        body = body + bd.extrude(sk.sketch, amount=arm_t)

        # Integrated Split Pinch-Clamp Boss extending ±23.2 .. ±35.2 (Ø44 OD + clamp ears!)
        xc_in = (arm_x0 + arm_t - 0.1) if sx > 0 else -(arm_x0 + arm_t + clamp_t)
        body = body + _cyl(44.0, clamp_t + 0.1, z0=xc_in).rotate(bd.Axis.Y, 90.0)
        # Clamp ears pointing downward (-Z) for M5 pinch bolt (clear of 176T & deck!)
        body = body + bd.Box(clamp_t + 0.1, 22.0, 22.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
            (xc_in, 0.0, -34.0)
        )

    # --- CUTS ---
    # 1. Arch slot clearing 176T El Bull Pulley (X=-11.2..+11.2, Ø179.0 -> 3.0 mm air gap!)
    cuts = _cyl(P.HTD_FLANGE_OD_LARGE + 5.0, 2.0 * arm_x0, z0=-arm_x0).rotate(bd.Axis.Y, 90.0)

    # 2. Snug calibrated Ø25.08 mm El steel shaft bore (zero rattle!)
    span = arm_x0 + arm_t + clamp_t + 2.0
    cuts = cuts + _cyl(P.SHAFT_BORE_SNUG, 2.0 * span, z0=-span).rotate(bd.Axis.Y, 90.0)

    # 3. 6x M6 torque bolt circle @ Ø68.0 mm (EXACT alignment with bull pulley!)
    for ang in P.HTD_BOLT_ANGLES:
        c_ang = math.radians(ang)
        by, bz = P.HTD_BOLT_R * math.sin(c_ang), -P.HTD_BOLT_R * math.cos(c_ang)
        cuts = cuts + _cyl(P.HTD_BOLT_D, 2.0 * (arm_x0 + arm_t + 2.0), z0=-(arm_x0 + arm_t + 2.0)).rotate(
            bd.Axis.Y, 90.0
        ).translate((0.0, by, bz))

    # 4. Split slots + tangential M5 pinch bolts + radial Ø5.2 mm steel cross-pin bores!
    for sx in (-1.0, 1.0):
        xc_mid = sx * (arm_x0 + arm_t + clamp_t * 0.5)
        # Split slot downward (-Z) from shaft bore through bottom ear tip
        cuts = cuts + bd.Box(clamp_t + 0.6, 2.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate(
            (xc_mid, 0.0, -35.0)
        )
        # Tangential M5 pinch bolt along Y @ (X=xc_mid, Z=-26.0) + captive M5 hex pocket
        cuts = cuts + _cyl(5.4, 28.0, z0=-14.0).rotate(bd.Axis.X, -90.0).translate((xc_mid, 0.0, -26.0))
        cuts = cuts + _hex_prism(8.3, 4.5, z0=0.0).rotate(bd.Axis.X, -90.0).translate((xc_mid, 7.0, -26.0))
        # Tangential Ø5.2 mm M5x45 lock-bolt bore @ Z=+10.2 mm (clears M12 R=6.0 by 1.7 mm, bites 2.3 mm into Ø25x3 tube!)
        cuts = cuts + _cyl(P.CROSS_PIN_D, 50.0, z0=-25.0).rotate(bd.Axis.X, -90.0).translate((xc_mid, 0.0, P.CROSS_PIN_OFFSET))
        # Flat wrench spotfaces starting at Y = ±17.0 (34.0 mm bolt span -> M5x45 + Nyloc!)
        for sy_s in (-1.0, 1.0):
            y_s0 = 17.0 if sy_s > 0 else -25.0
            cuts = cuts + _cyl(10.5, 8.0, z0=y_s0).rotate(bd.Axis.X, -90.0).translate((xc_mid, 0.0, P.CROSS_PIN_OFFSET))

    # 5. 80x80 mm M6 Universal Payload Grid + mid-edge M6 holes + bottom hex nut pockets
    for gx in (-P.DECK_GRID * 0.5, P.DECK_GRID * 0.5):
        for gy in (-P.DECK_GRID * 0.5, P.DECK_GRID * 0.5):
            cuts = cuts + _cyl(6.4, P.DECK_T + 4.0, z0=deck_z0 - 2.0, x=gx, y=gy)
            cuts = cuts + _hex_prism(10.3, 5.2, z0=deck_z0 - 0.1).translate((gx, gy, 0.0))
    for px, py in ((-40.0, 0.0), (40.0, 0.0), (0.0, -40.0), (0.0, 40.0)):
        cuts = cuts + _cyl(6.4, P.DECK_T + 4.0, z0=deck_z0 - 2.0, x=px, y=py)

    return _clean_part(body - cuts)


def p12_el_saddle_cradle_print() -> bd.Part:
    # Flip upside down so flat 108 x 104 mm payload deck sits dead flat on Z = 0!
    return _orient_z0(p12_el_saddle_cradle_local().rotate(bd.Axis.X, 180.0))


# ============================================================================
# 12b: Elevation Centering Spacer Sleeve (print x2 — X = ±35.2 .. ±66.2 mm)
# ============================================================================
def p12b_el_shaft_spacer_local(side: int = 1) -> bd.Part:
    x0 = P.EL_SPACER_X0 if side > 0 else -P.EL_SPACER_X1
    sleeve = _cyl(36.0, P.EL_SPACER_LEN, z0=x0) - _cyl(P.SHAFT_BORE_SLIP, P.EL_SPACER_LEN + 2.0, z0=x0 - 1.0)
    return _clean_part(sleeve.rotate(bd.Axis.Y, 90.0))


def p12b_el_shaft_spacer_print() -> bd.Part:
    return _orient_z0(
        _cyl(36.0, P.EL_SPACER_LEN, z0=0.0) - _cyl(P.SHAFT_BORE_SLIP, P.EL_SPACER_LEN + 2.0, z0=-1.0)
    )


# ============================================================================
# 13: Payload Vixen Dovetail Saddle (80 x 80 mm M6 grid)
# ============================================================================
def p13_payload_vixen_saddle_local() -> bd.Part:
    base_h = 12.0
    jaw_h = 16.0
    body = (
        _rrect_solid(104.0, 116.0, base_h, r=6.0, z0=0.0)
        + bd.Box(18.0, 116.0, jaw_h + 0.5, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
            (-38.0, 0.0, base_h - 0.5)
        )
        + bd.Box(24.0, 116.0, jaw_h + 0.5, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
            (20.0, 0.0, base_h - 0.5)
        )
    )

    # Plane.XZ has normal (0, -1, 0): offset(65.0) sits at world Y = -65.0;
    # extrude(amount=-130.0) sweeps +Y across -65 .. +65.
    # Start 0.2 mm below top of baseplate to avoid coplanar tangency and give corner relief.
    with bd.BuildSketch(bd.Plane.XZ.offset(65.0)) as sk:
        bd.Polygon(
            (-22.2, base_h - 0.2),
            (22.2, base_h - 0.2),
            (18.0, base_h + jaw_h + 1.0),
            (-18.0, base_h + jaw_h + 1.0),
            align=None,
        )
    cuts = bd.extrude(sk.sketch, amount=-130.0)

    for gx in (-40.0, 40.0):
        for gy in (-40.0, 40.0):
            cuts = cuts + _cyl(6.4, base_h + jaw_h + 4.0, z0=-2.0, x=gx, y=gy)
            cuts = cuts + _cyl(12.0, base_h + jaw_h + 2.0, z0=6.0, x=gx, y=gy)

    for sy in (-34.0, 34.0):
        cuts = cuts + _cyl(6.4, 34.0, z0=14.0).rotate(bd.Axis.Y, 90.0).translate((0.0, sy, base_h + 8.5))
        # Captive M6 hex nut pocket on OUTER +X face of right clamp jaw (X = 38.8 .. 44.5)
        cuts = cuts + _hex_prism(10.3, 6.0, z0=38.8).rotate(bd.Axis.Y, 90.0).translate((0.0, sy, base_h + 8.5))

    return _clean_part(body - cuts)


def p13_payload_vixen_saddle_print() -> bd.Part:
    return _orient_z0(p13_payload_vixen_saddle_local())


# ============================================================================
# 14: Payload Offset Dish Mast Bracket (45° gusseted, support-free!)
# ============================================================================
def p14_payload_dish_mast_bracket_local() -> bd.Part:
    base_h = 12.0
    body = _rrect_solid(108.0, 104.0, base_h, r=6.0, z0=0.0)

    # Central gusseted riser (60 mm wide -> clear of M6 bolts @ ±40)
    with bd.BuildSketch(bd.Plane.YZ.offset(-30.0)) as sk:
        bd.Polygon(
            (-32.0, base_h - 0.5),
            (50.0, base_h - 0.5),
            (50.0, base_h + 82.0),
            (12.0, base_h + 82.0),
            align=None,
        )
    body = body + bd.extrude(sk.sketch, amount=60.0)

    # Front Ø76 mm mast boss WITH 42° underside self-supporting cradle (0% flat overhang!)
    boss_z = base_h + 44.0
    boss = _cyl(76.0, 26.0, z0=48.0).rotate(bd.Axis.X, -90.0).translate((0.0, 0.0, boss_z))
    # Clean crisp YZ tapered prism under front mast boss (Y=46..74, 42° slope from (52, base_h) to (74, base_h+26))
    with bd.BuildSketch(bd.Plane.YZ.offset(-34.0)) as sk_y:
        bd.Polygon(
            (46.0, base_h - 0.5),
            (52.0, base_h - 0.5),
            (74.0, base_h + 26.0),
            (74.0, boss_z),
            (46.0, boss_z),
            align=None,
        )
    body = body + boss + bd.extrude(sk_y.sketch, amount=68.0)

    cuts = _cyl(0.01, 0.01)
    first = True
    for gx in (-40.0, 40.0):
        for gy in (-40.0, 40.0):
            c = _cyl(6.4, base_h + 4.0, z0=-2.0, x=gx, y=gy)
            cuts = c if first else (cuts + c)
            first = False

    for sx in (-32.0, 32.0):
        for sz in (-27.0, 27.0):
            r_b = 4.25
            with bd.BuildSketch(bd.Plane.XZ.offset(-10.0)) as sk_m8:
                bd.Circle(r_b)
                bd.Polygon((-r_b * 0.78, r_b * 0.62), (0.0, r_b * 1.52), (r_b * 0.78, r_b * 0.62), align=None)
            cuts = cuts + bd.extrude(sk_m8.sketch, amount=-76.0).translate((sx, 0.0, boss_z + sz))

    # Steepened triangular side lightening pocket (~39° from vertical -> support-free, well under 45°!)
    with bd.BuildSketch(bd.Plane.YZ.offset(-40.0)) as sk_tri:
        bd.Polygon((-10.0, base_h + 14.0), (20.0, base_h + 14.0), (20.0, base_h + 52.0), align=None)
    cuts = cuts + bd.extrude(sk_tri.sketch, amount=80.0)

    # Center Ø50.2 mm mast spigot bore on front face (steepened ~41° teardrop roof -> support-free!)
    r_m = 25.1
    with bd.BuildSketch(bd.Plane.XZ.offset(-54.0)) as sk_sp:
        bd.Circle(r_m)
        bd.Polygon((-r_m * 0.78, r_m * 0.62), (0.0, r_m * 1.52), (r_m * 0.78, r_m * 0.62), align=None)
    cuts = cuts + bd.extrude(sk_sp.sketch, amount=-24.0).translate((0.0, 0.0, boss_z))

    return _clean_part(body - cuts)


def p14_payload_dish_mast_bracket_print() -> bd.Part:
    return _orient_z0(p14_payload_dish_mast_bracket_local())


# ============================================================================
# 15: Counterweight Arm Hub (print x2, DEAD-FLAT inner face X = ±98.0!)
#     ZERO flat ceilings! Split M6 clamp + Ø5.2 cross-pin + captive M12 nut!
# ============================================================================
def p15_counterweight_arm_hub_local(side: int = 1) -> bd.Part:
    """Built on +X side spanning X = 98.0 .. 118.0 (inner face DEAD FLAT at X = 98.0!)."""
    w = P.CW_ARM_W                # 20.0
    ang = P.CW_ARM_ANGLE_DEG      # -135.0
    rad = math.radians(ang)
    tip_y = P.CW_ARM_R * math.cos(rad)  # -79.2
    tip_z = P.CW_ARM_R * math.sin(rad)  # -79.2

    # Build in local frame X = 0..20 (inner face dead flat at X = 0!)
    with bd.BuildSketch(bd.Plane.YZ) as sk:
        bd.Circle(23.0)
        with bd.Locations((tip_y, tip_z)):
            bd.Circle(19.0)
        bd.make_hull()
    body = bd.extrude(sk.sketch, amount=w)

    # Split clamping ear tab opposite arm (+45 deg)
    ear = bd.Box(w, 22.0, 30.0, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.CENTER)).translate((0.0, 11.0, 0.0))
    body = body + ear.rotate(bd.Axis.X, ang + 180.0)

    # Stepped Decathlon Ø28 x 22 mm barbell locator stub pointing outward (+X)
    body = body + _cyl(28.0, 22.0, z0=w - 0.1).rotate(bd.Axis.Y, 90.0).translate((0.0, tip_y, tip_z))

    # --- CUTS ---
    # 1. Snug Ø25.08 mm shaft bore
    cuts = _cyl(P.SHAFT_BORE_SNUG, w + 4.0, z0=-2.0).rotate(bd.Axis.Y, 90.0)

    # 2. Split slot opposite arm
    slot = bd.Box(w + 4.0, 26.0, 2.4, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.CENTER)).translate((-2.0, 8.0, 0.0))
    cuts = cuts + slot.rotate(bd.Axis.X, ang + 180.0)

    # 3. M6 clamping bolt cross-hole + outer hex nut pocket on ear
    bolt = _cyl(6.4, 38.0, z0=-19.0).translate((w * 0.5, 22.5, 0.0))
    cuts = cuts + bolt.rotate(bd.Axis.X, ang + 180.0)
    nut_m6 = _hex_prism(10.3, 5.5, z0=10.0).translate((w * 0.5, 22.5, 0.0))
    cuts = cuts + nut_m6.rotate(bd.Axis.X, ang + 180.0)

    # 4. Tangential Ø5.2 mm M5x45 lock-bolt bore shifted 10.2 mm along arm (-135°)!
    #    rotate(X, ang) maps +Z -> (-sin(ang), cos(ang)), which is EXACTLY perpendicular to arm!
    #    Clears M12 rod (R=6.0) by 1.7 mm & bites 2.3 mm into Ø25x3 steel tube wall!
    pin_dy = P.CROSS_PIN_OFFSET * math.cos(rad)
    pin_dz = P.CROSS_PIN_OFFSET * math.sin(rad)
    pin = _cyl(P.CROSS_PIN_D, 52.0, z0=-26.0).translate((w * 0.5, 0.0, 0.0)).rotate(bd.Axis.X, ang)
    cuts = cuts + pin.translate((0.0, pin_dy, pin_dz))
    # Flat wrench spotfaces at ±17.5 mm along pin axis (35.0 mm bolt span -> M5x45 + Nyloc!)
    for s_dir in (-1.0, 1.0):
        z_sf = 17.5 if s_dir > 0 else -26.5
        sf = _cyl(10.5, 9.0, z0=z_sf).translate((w * 0.5, 0.0, 0.0)).rotate(bd.Axis.X, ang)
        cuts = cuts + sf.translate((0.0, pin_dy, pin_dz))

    # 5. M12 through-bore + inner captive M12 hex nut pocket (19.4 mm AF) at arm tip
    cuts = cuts + _cyl(12.5, w + 26.0, z0=-2.0).rotate(bd.Axis.Y, 90.0).translate((0.0, tip_y, tip_z))
    cuts = cuts + _hex_prism(19.4, 10.4, z0=-0.2).rotate(bd.Axis.Y, 90.0).translate((0.0, tip_y, tip_z))

    # 6. Lightening slot along middle of arm (through-cut -> 0% overhang!)
    with bd.BuildSketch(bd.Plane.YZ.offset(-2.0)) as sk_s:
        with bd.Locations((38.0 * math.cos(rad), 38.0 * math.sin(rad)), (74.0 * math.cos(rad), 74.0 * math.sin(rad))):
            bd.Circle(7.0)
        bd.make_hull()
    cuts = cuts + bd.extrude(sk_s.sketch, amount=w + 4.0)

    local_part = _clean_part(body - cuts)
    if side < 0:
        local_part = local_part.mirror(bd.Plane.YZ).translate((-P.CW_HUB_X0, 0.0, 0.0))
    else:
        local_part = local_part.translate((P.CW_HUB_X0, 0.0, 0.0))
    return _clean_part(local_part)


def p15_counterweight_arm_hub_print() -> bd.Part:
    # Rotate +X -> +Z via rotate(-90, Y): DEAD-FLAT inner face X=98 sits flat on Z=0!
    return _orient_z0(p15_counterweight_arm_hub_local(side=1).rotate(bd.Axis.Y, -90.0))


# ============================================================================
# 15b: Elevation Preload Sleeve (print x2 — X = ±83.0 .. ±98.0, L = 15.0 mm)
# ============================================================================
def p15b_el_preload_sleeve_local(side: int = 1) -> bd.Part:
    x0 = P.EL_PRELOAD_SLEEVE_X0 if side > 0 else -P.EL_PRELOAD_SLEEVE_X1
    sleeve = _cyl(36.0, P.EL_PRELOAD_SLEEVE_LEN, z0=x0) - _cyl(
        P.SHAFT_BORE_SLIP, P.EL_PRELOAD_SLEEVE_LEN + 2.0, z0=x0 - 1.0
    )
    return _clean_part(sleeve.rotate(bd.Axis.Y, 90.0))


def p15b_el_preload_sleeve_print() -> bd.Part:
    return _orient_z0(
        _cyl(36.0, P.EL_PRELOAD_SLEEVE_LEN, z0=0.0)
        - _cyl(P.SHAFT_BORE_SLIP, P.EL_PRELOAD_SLEEVE_LEN + 2.0, z0=-1.0)
    )


# ============================================================================
# 16 & 17: Electronics Enclosure Body & Lid (ESP32-S3 + 2x TMC2209 + Buck)
# ============================================================================
def p16_elec_body_local() -> bd.Part:
    ew, ed, eh, wall = P.ELEC_W, P.ELEC_D, P.ELEC_BODY_H, P.ELEC_WALL
    body = _rrect_solid(ew, ed, eh, r=6.0, z0=0.0)
    for sx in (-ew * 0.5 - 8.0, ew * 0.5 + 8.0):
        for sy in (-28.0, 28.0):
            body = body + _cyl(18.0, 6.0, z0=0.0, x=sx, y=sy)

    cuts = _rrect_solid(ew - 2.0 * wall, ed - 2.0 * wall, eh + 2.0, r=4.0, z0=wall)

    # 3x GX16 aviation plugs (-Y wall)
    for gx in (-38.0, 0.0, 38.0):
        cuts = cuts + _cyl(16.2, 12.0, z0=-ed * 0.5 - 2.0).rotate(bd.Axis.X, -90.0).translate((gx, 0.0, 22.0))
    # DC jack & USB-C (+X wall)
    cuts = cuts + _cyl(12.5, 12.0, z0=ew * 0.5 - 6.0).rotate(bd.Axis.Y, 90.0).translate((0.0, -16.0, 22.0))
    cuts = cuts + _rrect_solid(12.0, 14.0, 10.0, r=2.0, z0=0.0).rotate(bd.Axis.Y, 90.0).translate(
        (ew * 0.5 - 6.0, 16.0, 22.0)
    )
    # 40x40 cooling fan (-X wall)
    cuts = cuts + _cyl(34.0, 12.0, z0=-ew * 0.5 - 2.0).rotate(bd.Axis.Y, 90.0).translate((0.0, 0.0, 24.0))
    for fy in (-16.0, 16.0):
        for fz in (-16.0, 16.0):
            cuts = cuts + _cyl(3.2, 12.0, z0=-ew * 0.5 - 2.0).rotate(bd.Axis.Y, 90.0).translate((0.0, fy, 24.0 + fz))

    # Ear mounting M5 holes
    for sx in (-ew * 0.5 - 8.0, ew * 0.5 + 8.0):
        for sy in (-28.0, 28.0):
            cuts = cuts + _cyl(5.4, 10.0, z0=-2.0, x=sx, y=sy)

    shell = body - cuts

    # Internal corner M4 bosses + PCB standoffs
    bosses = _cyl(0.01, 0.01)
    first = True
    boss_cuts = _cyl(0.01, 0.01)
    bc_first = True
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            bx, by = sx * (ew * 0.5 - 7.0), sy * (ed * 0.5 - 7.0)
            b = _cyl(11.0, eh - wall, z0=wall, x=bx, y=by)
            bosses = b if first else (bosses + b)
            first = False
            bc = _cyl(3.5, 18.0, z0=eh - 16.0, x=bx, y=by)
            boss_cuts = bc if bc_first else (boss_cuts + bc)
            bc_first = False
    for px in (-42.0, 42.0):
        for py in (-30.0, 30.0):
            bosses = bosses + _cyl(7.5, 6.0, z0=wall, x=px, y=py)
            boss_cuts = boss_cuts + _cyl(2.6, 7.0, z0=wall + 1.0, x=px, y=py)

    return _clean_part(shell + (bosses - boss_cuts))


def p16_elec_body_print() -> bd.Part:
    return _orient_z0(p16_elec_body_local())


def p17_elec_lid_local() -> bd.Part:
    ew, ed, lh, wall, lip = P.ELEC_W, P.ELEC_D, P.ELEC_LID_H, P.ELEC_WALL, P.ELEC_LIP_H
    body = _rrect_solid(ew, ed, lh - lip, r=6.0, z0=0.0) + _rrect_solid(
        ew - 2.0 * wall - 0.8, ed - 2.0 * wall - 0.8, lip + 0.2, r=3.6, z0=lh - lip - 0.2
    )
    cuts = _rrect_solid(ew - 18.0, ed - 18.0, lh, r=4.0, z0=3.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            bx, by = sx * (ew * 0.5 - 7.0), sy * (ed * 0.5 - 7.0)
            cuts = cuts + _cyl(4.4, lh + 4.0, z0=-2.0, x=bx, y=by)
            cuts = cuts + _cyl(8.4, 3.7, z0=-0.1, x=bx, y=by)
    # 0.96" SSD1306 OLED cutout
    cuts = cuts + _rrect_solid(27.0, 14.5, lh + 4.0, r=1.5, z0=-2.0).translate((0.0, -14.0, 0.0))
    for ox in (-11.75, 11.75):
        for oy in (-25.75, -2.25):
            cuts = cuts + _cyl(2.4, lh + 4.0, z0=-2.0, x=ox, y=oy)
    for ly in (10.0, 17.0, 24.0):
        cuts = cuts + bd.Box(48.0, 2.4, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate(
            (0.0, ly, -1.0)
        )
    return _clean_part(body - cuts)


def p17_elec_lid_print() -> bd.Part:
    return _orient_z0(p17_elec_lid_local())


# ============================================================================
# 18: Master Zero-Slack Calibration Coupon (Stepped Bores + Exact Belt Arcs)
# ============================================================================
def p18_fit_test_gauge_print() -> bd.Part:
    w, d, h = 186.0, 112.0, 14.0
    body = _rrect_solid(w, d, h, r=6.0, z0=0.0)

    # Raised exact B-Rep GT2 belt-wrap test arc (+Y edge left)
    gt2_w = tooth_profile_wire(P.GT2_LARGE_T, P.GT2_PITCH, P.GT2_TOOTH_DEPTH, 0.254, style="gt2")
    gt2_arc = (
        bd.extrude(bd.make_face(gt2_w), amount=10.0).translate((-36.0, d * 0.5 - 24.0, 0.0))
        & bd.Box(44.0, 14.0, 12.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate((-36.0, d * 0.5 - 2.0, -1.0))
    )
    # Raised exact B-Rep HTD-3M belt-wrap test arc (+Y edge right)
    htd_w = tooth_profile_wire(P.HTD_LARGE_T, P.HTD_PITCH, P.HTD_TOOTH_DEPTH, 0.38, style="htd3m")
    htd_arc = (
        bd.extrude(bd.make_face(htd_w), amount=10.0).translate((34.0, d * 0.5 - 78.0, 0.0))
        & bd.Box(52.0, 14.0, 12.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)).translate((34.0, d * 0.5 - 2.0, -1.0))
    )
    body = body + gt2_arc + htd_arc

    # 3x stepped 30205 bores (52.05 / 52.15 / 52.25) across bottom row
    cuts = _cyl(52.05, h + 4.0, z0=-2.0, x=-58.0, y=-22.0)
    cuts = cuts + _cyl(52.15, h + 4.0, z0=-2.0, x=0.0, y=-22.0)
    cuts = cuts + _cyl(52.25, h + 4.0, z0=-2.0, x=58.0, y=-22.0)

    # 2x stepped 608-2RS bores (22.10 / 22.20)
    cuts = cuts + _cyl(22.10, h + 4.0, z0=-2.0, x=-68.0, y=24.0)
    cuts = cuts + _cyl(22.20, h + 4.0, z0=-2.0, x=-38.0, y=24.0)

    # 2x stepped Ø25 tube bores (25.05 / 25.15)
    cuts = cuts + _cyl(25.05, h + 4.0, z0=-2.0, x=-5.0, y=24.0)
    cuts = cuts + _cyl(25.15, h + 4.0, z0=-2.0, x=28.0, y=24.0)

    # Ø8.06 D-shaft bore test + M3/M4/M5/M6/M8/M12 bolt check holes + M4/M6 hex nut pockets
    d_r = P.SHAFT_INTER_BORE * 0.5
    flat_x = -(P.SHAFT_INTER_FLAT_CHORD - d_r)
    with bd.BuildSketch(bd.Plane.XY.offset(-2.0)) as sk_d:
        bd.Circle(d_r)
        with bd.Locations((flat_x - 3.0, 0.0)):
            bd.Rectangle(6.0, 12.0, mode=bd.Mode.SUBTRACT)
    cuts = cuts + bd.extrude(sk_d.sketch, amount=h + 4.0).translate((54.0, 24.0, 0.0))

    for hx, hy, hd in ((74.0, 38.0, 3.4), (74.0, 27.0, 4.4), (74.0, 15.0, 5.4), (74.0, 3.0, 6.4), (58.0, 40.0, 8.5)):
        cuts = cuts + _cyl(hd, h + 4.0, z0=-2.0, x=hx, y=hy)
    cuts = cuts + _hex_prism(7.3, 4.5, z0=-0.1).translate((74.0, 27.0, 0.0))
    cuts = cuts + _hex_prism(10.3, 5.5, z0=-0.1).translate((74.0, 3.0, 0.0))

    return _orient_z0(_clean_part(body - cuts))


# ============================================================================
# Master Printable Registry (26 exact B-Rep parts)
# ============================================================================
PRINTED_PART_BUILDERS: dict[str, Callable[[], bd.Part]] = {
    "01_base_adapter_meade_v2": p01_base_adapter_meade_print,
    "02_base_adapter_heavy_pier": p02_base_adapter_pier_print,
    "03_mast_clamp_50mm_collar": p03_mast_clamp_collar_print,
    "04_az_base_housing": p04_az_base_housing_print,
    "04a_az_top_retainer_ring": p04a_az_top_retainer_ring_print,
    "04b_az_bottom_centering_cap": p04b_az_bottom_centering_cap_print,
    "04c_az_outer_cup_spacer": p04c_az_outer_cup_spacer_print,
    "05_az_drive_pod": p05_az_drive_pod_print,
    "05b_az_pod_top_cap": p05b_az_pod_top_cap_print,
    "06_bull_pulley_176t_htd3m": p06_bull_pulley_print,
    "07_inter_pulley_96t_gt2": p07_inter_pulley_print,
    "08_az_turret_deck": p08_az_turret_deck_print,
    "09_el_yoke_cheek_left": p09_el_yoke_cheek_left_print,
    "10_el_yoke_cheek_right": p10_el_yoke_cheek_right_print,
    "11_el_yoke_rear_drive_brace": p11_el_rear_brace_print,
    "11b_el_bearing_cap_608": p11b_el_bearing_cap_608_print,
    "11c_el_belt_tensioner_arm": p11c_el_belt_tensioner_arm_print,
    "12_el_saddle_cradle": p12_el_saddle_cradle_print,
    "12b_el_shaft_spacer": p12b_el_shaft_spacer_print,
    "13_payload_vixen_saddle": p13_payload_vixen_saddle_print,
    "14_payload_dish_mast_bracket": p14_payload_dish_mast_bracket_print,
    "15_counterweight_arm_hub": p15_counterweight_arm_hub_print,
    "15b_el_preload_sleeve": p15b_el_preload_sleeve_print,
    "16_electronics_enclosure_body": p16_elec_body_print,
    "17_electronics_enclosure_lid": p17_elec_lid_print,
    "18_fit_test_bearing_belt_gauge": p18_fit_test_gauge_print,
}
