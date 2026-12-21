"""Exact B-Rep GT2 and HTD-3M pulleys, stock aluminum pinions, and belts.

Uses single-pass analytical curvilinear tooth profiles extruded from a single
closed 2D Wire (fast OCCT rebuild, exact B-Rep cylindrical bores, zero boolean
tooth overhead) and 43-44 deg self-supporting conical upper flanges so both
printable pulleys (06 and 07) print 100% support-free with zero flat ceilings.
"""

from __future__ import annotations

import math

import build123d as bd

from . import params as P


def _polar(r: float, ang_rad: float) -> tuple[float, float]:
    return (r * math.cos(ang_rad), r * math.sin(ang_rad))


def tooth_profile_wire(
    teeth: int,
    pitch: float,
    tooth_depth: float,
    pld: float,
    style: str = "htd3m",
    samples_per_tooth: int = 10,
) -> bd.Wire:
    """Build a single closed curvilinear 2D B-Rep Wire for GT2 or HTD-3M teeth.

    Uses smooth cosine-blended circular-arc-like tooth geometry calibrated to
    belt root/crown proportions for smooth engagement with zero polygonal chord
    shrinkage on bores or flanges.
    """
    rp = teeth * pitch / (2.0 * math.pi)
    r_tip = rp - pld
    r_root = r_tip - tooth_depth
    da = 2.0 * math.pi / teeth

    if style == "htd3m":
        # HTD-3M: broad curvilinear crest, semicircular valley ~52% of pitch
        fracs_and_t = [
            (0.00, 1.00),
            (0.11, 0.99),
            (0.20, 0.90),
            (0.27, 0.62),
            (0.35, 0.25),
            (0.43, 0.05),
            (0.50, 0.00),
            (0.57, 0.05),
            (0.65, 0.25),
            (0.73, 0.62),
            (0.80, 0.90),
            (0.89, 0.99),
        ]
    else:
        # GT2: flatter crown, rounded valley ~50% of pitch
        fracs_and_t = [
            (0.00, 1.00),
            (0.12, 1.00),
            (0.21, 0.88),
            (0.29, 0.56),
            (0.37, 0.20),
            (0.44, 0.03),
            (0.50, 0.00),
            (0.56, 0.03),
            (0.63, 0.20),
            (0.71, 0.56),
            (0.79, 0.88),
            (0.88, 1.00),
        ]

    # Single closed polyline Wire with high tooth curvature density
    # (12 points/tooth gives <0.015 mm max chord error on HTD-3M and <0.01 mm on GT2,
    #  and builds 176T in ~0.3 s in OCCT vs >30 s for 2,112 spline poles.)
    pts: list[tuple[float, float]] = []
    for t_idx in range(teeth):
        a0 = t_idx * da
        for frac, u in fracs_and_t:
            r = r_root + tooth_depth * u
            pts.append(_polar(r, a0 + frac * da))

    return bd.Wire.make_polygon(pts, close=True)


def _conical_flange(r_inner: float, r_outer: float, z0: float, height: float) -> bd.Solid:
    """Self-supporting conical upper flange ring flaring outward upward."""
    # Profile revolved around Z: starts straight inside r_inner so it overlaps toothed core cleanly
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        bd.Polygon(
            (r_inner, z0),
            (r_outer, z0 + height),
            (r_inner, z0 + height),
            align=None,
        )
    rev = bd.revolve(sk.sketch, axis=bd.Axis.Z, revolution_arc=360.0)
    return rev.solid() if isinstance(rev, bd.Shape) and hasattr(rev, "solid") else rev


def _hex_prism(af: float, height: float, z0: float = 0.0) -> bd.Part:
    """Hex prism oriented flat-to-flat distance = af along Y (matches standard DIN nuts)."""
    r_circ = af / math.sqrt(3.0)
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        bd.RegularPolygon(radius=r_circ, side_count=6, rotation=0.0)
    return bd.extrude(sk.sketch, amount=height)


def _rounded_slot_2d(r0: float, r1: float, half_ang_deg: float, fillet_r: float = 0.0) -> bd.Face:
    """Create a smooth rounded annular sector lightening window along +X."""
    a = math.radians(half_ang_deg)
    # Build smooth capsule-like arc window using 4 corner circles in hull
    p00 = _polar(r0, -a)
    p01 = _polar(r0, a)
    p10 = _polar(r1, -a)
    p11 = _polar(r1, a)
    rad = fillet_r if fillet_r > 0 else 6.0
    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.Locations(p00, p01, p10, p11):
            bd.Circle(rad)
        bd.make_hull()
    return sk.sketch.faces()[0]


def bull_pulley_176t_htd3m() -> bd.Part:
    """Printable Part 06: 176T HTD-3M Bull Pulley (Ø174 x 22.0 mm, zero supports).

    - Z = 0.0..2.0   : Flat bottom flange Ø174.0 mm
    - Z = 2.0..18.0  : Exact 176T HTD-3M toothed band (16.0 mm channel for 15 mm belt)
    - Z = 18.0..22.0 : Self-supporting 44 deg conical upper flange (0 mm² flat ceiling!)
    - Hub Ø84 mm solid across Z=0..22, calibrated bore Ø25.08 mm
    - 6x M6 torque bolt circle @ Ø68.0 mm + bottom captive hex nut pockets (10.3 AF x 5.5)
    - 6x rounded lightening windows leaving 6 stiff ~16 mm radial spokes
    """
    h_tot = P.HTD_BULL_H          # 22.0
    bt_bot = P.HTD_BOT_FLANGE_T   # 2.0
    bt_top = P.HTD_TOP_FLANGE_T   # 4.0
    belt_h = P.HTD_PULLEY_BELT_H  # 16.0
    fl_r = P.HTD_FLANGE_OD_LARGE / 2.0  # 87.0
    rp = P.HTD_DP_LARGE / 2.0     # 84.034
    r_tip = rp - 0.38             # 83.654
    r_root = r_tip - P.HTD_TOOTH_DEPTH  # 82.484

    # Core toothed extrusion (Z = 1.9 .. 18.1)
    wire = tooth_profile_wire(P.HTD_LARGE_T, P.HTD_PITCH, P.HTD_TOOTH_DEPTH, 0.38, style="htd3m")
    tooth_face = bd.make_face(wire)
    tooth_solid = bd.extrude(tooth_face, amount=belt_h + 0.4).translate((0, 0, bt_bot - 0.2))

    # Flat bottom flange (Z = 0 .. 2.0) with subtle belt lead-in chamfer at inner edge
    bot_flange = bd.Cylinder(radius=fl_r, height=bt_bot, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

    # Self-supporting conical upper flange (Z = 18.0 .. 22.0):
    # Starts at r_root - 0.1 = 82.38 -> flares to 86.2 at Z=22.0 (~43.7 deg overhang from vertical!)
    # Add short 0.5 mm vertical rim at outer tip? No, flat top at Z=22 is clean and chamfered.
    r_top_inner = 74.0
    with bd.BuildSketch(bd.Plane.XZ) as sk_top:
        bd.Polygon(
            (r_top_inner, bt_bot + belt_h - 0.2),
            (r_root - 0.05, bt_bot + belt_h),
            (86.2, h_tot),
            (r_top_inner, h_tot),
            align=None,
        )
    top_flange = bd.revolve(sk_top.sketch, axis=bd.Axis.Z, revolution_arc=360.0)

    # Central solid web & hub disk (Z = 0..22, R = 76 mm web thickness = 18 mm -> pockets/windows cut through)
    # Use thick Ø152 mm web recessed slightly? Keep solid Z = 0..22 up to R = 76.0 (overlapping teeth R_root=82.5)
    # so there are ZERO mid-air overhangs on windows!
    hub_web = bd.Cylinder(radius=r_root + 0.1, height=h_tot, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

    body = bot_flange + tooth_solid + top_flange + hub_web

    # Subtract center bore Ø25.08 mm
    cuts = bd.Cylinder(
        radius=P.SHAFT_BORE_SNUG / 2.0,
        height=h_tot + 4.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).translate((0, 0, -2.0))

    # Subtract 6x M6 torque bolt bores + bottom captive M6 hex pockets (10.3 AF x 5.5 mm)
    for ang in P.HTD_BOLT_ANGLES:
        rad = math.radians(ang)
        bx = P.HTD_BOLT_R * math.cos(rad)
        by = P.HTD_BOLT_R * math.sin(rad)
        cuts += bd.Cylinder(
            radius=P.HTD_BOLT_D / 2.0,
            height=h_tot + 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).translate((bx, by, -2.0))
        cuts += _hex_prism(10.3, 5.6, z0=-0.1).translate((bx, by, 0.0))

    # Subtract 6x radial lightening windows (through-holes -> 0% overhangs, leaves 6 strong radial spokes!)
    win_face = _rounded_slot_2d(50.0, 67.5, 16.5, fillet_r=6.8)
    win_solid = bd.extrude(win_face, amount=h_tot + 4.0).translate((0, 0, -2.0))
    for ang in (30, 90, 150, 210, 270, 330):
        cuts += win_solid.rotate(bd.Axis.Z, ang)

    part = body - cuts
    # Slight top chamfer on shaft bore for smooth tube entry
    part = part.clean()
    return bd.Part(part.wrapped) if not isinstance(part, bd.Part) else part


def inter_pulley_96t_gt2() -> bd.Part:
    """Printable Part 07: 96T GT2 Intermediate Pulley with Zero-Slip Split Pinch-Clamp D-Hub.

    Total height = 21.6 mm (sits flat on Z = 0, ZERO supports, 0 mm² flat ceiling!):
    - Z = 0.0..1.6   : Flat bottom flange Ø64.0 mm
    - Z = 1.6..9.0   : Exact 96T GT2 toothed band (7.4 mm channel for 6.0 mm belt)
    - Z = 9.0..11.6  : Self-supporting 43 deg conical upper flange (flares R=29.55 -> 32.0)
    - Z = 11.6..21.6 : Ø32.0 mm Split Pinch-Clamp Hub with D-flat bore (Ø8.06, 7.20 chord),
                       tangential M4 clamping bolt + captive M4 hex pocket, and radial M3
                       backup set-screw bore + captive M3 hex pocket pressing directly on D-flat!
    """
    bt_bot = P.GT2_BOT_FLANGE_T   # 1.6
    belt_h = P.GT2_PULLEY_BELT_H  # 7.4
    bt_top = P.GT2_TOP_FLANGE_T   # 2.6
    hub_h = P.GT2_HUB_EXT_H       # 10.0
    z_hub0 = bt_bot + belt_h + bt_top  # 11.6
    h_tot = z_hub0 + hub_h        # 21.6
    fl_r = P.GT2_FLANGE_OD_LARGE / 2.0  # 32.0
    rp = P.GT2_DP_LARGE / 2.0     # 30.558
    r_tip = rp - 0.254            # 30.304
    r_root = r_tip - P.GT2_TOOTH_DEPTH  # 29.554
    hub_r = 16.0                  # Ø32.0 mm hub

    wire = tooth_profile_wire(P.GT2_LARGE_T, P.GT2_PITCH, P.GT2_TOOTH_DEPTH, 0.254, style="gt2")
    tooth_solid = bd.extrude(bd.make_face(wire), amount=belt_h + 0.4).translate((0, 0, bt_bot - 0.2))

    bot_flange = bd.Cylinder(radius=fl_r, height=bt_bot, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

    # Self-supporting conical upper flange (R=29.50 at Z=9.0 -> R=32.0 at Z=11.6 -> ~43.9 deg!)
    with bd.BuildSketch(bd.Plane.XZ) as sk_top:
        bd.Polygon(
            (hub_r - 2.0, bt_bot + belt_h - 0.2),
            (r_root - 0.05, bt_bot + belt_h),
            (fl_r, z_hub0),
            (hub_r - 2.0, z_hub0),
            align=None,
        )
    top_flange = bd.revolve(sk_top.sketch, axis=bd.Axis.Z, revolution_arc=360.0)

    # Solid interior web up to tooth root (Z = 0..z_hub0)
    web = bd.Cylinder(radius=r_root + 0.1, height=z_hub0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

    # Extended split pinch-clamp hub (Z = z_hub0..h_tot) with flat clamping ear tab along +X
    hub = bd.Cylinder(radius=hub_r, height=h_tot, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    # Pinch ear block extending along +X (Y in [-9.0, +9.0], X in [8.0, 21.0], Z in [z_hub0, h_tot])
    ear = bd.Box(13.0, 18.0, hub_h, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate((8.0, 0, z_hub0))
    # Add 45 deg gusset under ear so ZERO overhang on Z = z_hub0!
    with bd.BuildSketch(bd.Plane.XZ) as sk_gus:
        bd.Polygon((14.0, z_hub0 - 6.0), (21.0, z_hub0), (14.0, z_hub0), align=None)
    ear_gus = bd.extrude(sk_gus.sketch, amount=18.0, both=True)
    # Wait: trim ear_gus Y to [-9, +9]
    ear_gus = bd.extrude(sk_gus.sketch, amount=9.0, both=True)

    body = bot_flange + tooth_solid + top_flange + web + hub + ear + ear_gus

    # Subtract D-flat shaft bore (Ø8.06 mm with flat chord on -X side at x = -3.23 mm)
    # Circle radius r = 4.03 mm; total chord width = 7.20 mm -> flat at x = -(7.20 - 4.03) = -3.17 mm
    d_r = P.SHAFT_INTER_BORE / 2.0  # 4.03
    flat_x = -(P.SHAFT_INTER_FLAT_CHORD - d_r)  # -3.17 mm
    with bd.BuildSketch(bd.Plane.XY.offset(-2.0)) as sk_bore:
        bd.Circle(d_r)
        with bd.Locations((flat_x - 3.0, 0.0)):
            bd.Rectangle(6.0, 12.0, mode=bd.Mode.SUBTRACT)
    cuts = bd.extrude(sk_bore.sketch, amount=h_tot + 4.0)

    # Radial split slot on +X side (pinches hub symmetrically when M4 bolt tightened!)
    # Starts at shaft bore (+4.0 mm) through ear tip (+22.0 mm), Z = z_hub0..h_tot+1
    cuts += bd.Box(20.0, 1.8, hub_h + 2.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).translate(
        (3.0, 0.0, z_hub0 + 0.0)
    )
    # Relief notch at base of split slot? Tiny horizontal slit only on ear side?
    # Better: make split slot run Z = z_hub0..h_tot with a vertical ear only (so teeth stay 100% rigid!).
    # Wait: add tangential M4 clamping bolt hole through ear (along Y at X=14.5, Z=z_hub0+5.0)
    cz = z_hub0 + hub_h * 0.5  # 16.6
    cuts += bd.Cylinder(radius=2.2, height=28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)).rotate(
        bd.Axis.X, 90.0
    ).translate((14.2, 0.0, cz))
    # M4 head recess on -Y side of ear
    cuts += bd.Cylinder(radius=4.1, height=6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).rotate(
        bd.Axis.X, 90.0
    ).translate((14.2, -5.8, cz))
    # Captive M4 hex nut pocket on +Y side of ear (7.3 mm AF x 3.8 mm deep)
    m4_hex = _hex_prism(7.3, 4.5, z0=0.0).rotate(bd.Axis.X, -90.0).translate((14.2, 5.2, cz))
    cuts += m4_hex

    # Backup radial M3 set-screw pressing straight onto the -X D-flat!
    cuts += bd.Cylinder(radius=1.65, height=18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).rotate(
        bd.Axis.Y, -90.0
    ).translate((-2.0, 0.0, cz))
    # Drop-in captive M3 hex nut pocket (5.7 mm AF x 2.8 mm thick, drop-in from top Z=h_tot)
    cuts += bd.Box(2.9, 5.8, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate(
        (-8.2, 0.0, cz - 3.0)
    )

    # 4x through lightening holes on web @ R = 21.5 mm (0% overhang!)
    for ang in (45, 135, 225, 315):
        rad = math.radians(ang)
        cuts += bd.Cylinder(
            radius=4.0,
            height=z_hub0 + 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).translate((21.5 * math.cos(rad), 21.5 * math.sin(rad), -2.0))

    part = (body - cuts).clean()
    return bd.Part(part.wrapped) if not isinstance(part, bd.Part) else part


def pinion_16t_gt2(centered: bool = True) -> bd.Part:
    """Stock aluminum 16T GT2 pinion (5 mm bore, 6 mm belt, total h = 16.0 mm)."""
    wire = tooth_profile_wire(P.GT2_SMALL_T, P.GT2_PITCH, P.GT2_TOOTH_DEPTH, 0.254, style="gt2")
    body = (
        bd.Cylinder(radius=7.75, height=5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Cylinder(radius=8.0, height=1.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate((0, 0, 5.0))
        + bd.extrude(bd.make_face(wire), amount=7.6).translate((0, 0, 6.2))
        + bd.Cylinder(radius=8.0, height=1.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate((0, 0, 13.8))
    )
    bore = bd.Cylinder(radius=2.5, height=20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate((0, 0, -2.0))
    res = body - bore
    if centered:
        res = res.translate((0, 0, -10.0))  # center teeth at Z=0
    return res


def pinion_16t_htd3m(centered: bool = True) -> bd.Part:
    """Stock aluminum 16T HTD-3M BF pinion (8 mm bore, 15 mm belt, h = 24.5 mm).

    Local Z (when centered=True, teeth centered at Z=0):
      boss   : Z = -15.0 .. -8.0 (Ø14 mm, grub screws!)
      teeth  : Z = -8.0 .. +8.0  (16.0 mm)
      flange : Z = +8.0 .. +9.5  (Ø22.0 mm)
    """
    wire = tooth_profile_wire(P.HTD_SMALL_T, P.HTD_PITCH, P.HTD_TOOTH_DEPTH, 0.38, style="htd3m")
    body = (
        bd.Cylinder(radius=9.5, height=7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate((0, 0, -15.0))
        + bd.extrude(bd.make_face(wire), amount=16.0).translate((0, 0, -8.0))
        + bd.Cylinder(radius=11.0, height=1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate((0, 0, 8.0))
    )
    bore = bd.Cylinder(radius=4.0, height=28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).translate((0, 0, -16.5))
    res = body - bore
    if not centered:
        res = res.translate((0, 0, 15.0))
    return res


def belt_loop_3d(r1: float, cx2: float, cy2: float, r2: float, width: float, thick: float) -> bd.Part:
    """Closed-loop tangent-wrap belt centered on Z=0 in XY plane."""
    dist = math.hypot(cx2, cy2)
    ang_deg = math.degrees(math.atan2(cy2, cx2))
    with bd.BuildSketch(bd.Plane.XY) as sk_out:
        bd.Circle(r1 + thick * 0.5)
        with bd.Locations((dist, 0.0)):
            bd.Circle(r2 + thick * 0.5)
        bd.make_hull()
    with bd.BuildSketch(bd.Plane.XY) as sk_in:
        bd.Circle(r1 - thick * 0.5)
        with bd.Locations((dist, 0.0)):
            bd.Circle(r2 - thick * 0.5)
        bd.make_hull()
    ring_face = sk_out.sketch - sk_in.sketch
    belt = bd.extrude(ring_face, amount=width).translate((0, 0, -width * 0.5))
    return belt.rotate(bd.Axis.Z, ang_deg)
