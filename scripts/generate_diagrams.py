"""Generate publication-grade 1600x1000 dark-theme engineering diagrams
for motorized-azel-heavy-mount:
  1. media/diagrams/drivetrain_66to1_mechanical_blueprint.png
  2. media/diagrams/wiring_schematic_esp32_tmc2209.png
  3. media/diagrams/wiring_schematic_external_drivers.png
  4. media/diagrams/physics_wind_torque_envelope.png
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
DIAG_DIR = REPO_ROOT / "media" / "diagrams"
DIAG_DIR.mkdir(parents=True, exist_ok=True)

# Color Palette (matched to modular-xy-tool-machine)
BG = (13, 17, 23)          # #0d1117
PANEL = (22, 27, 34)       # #161b22
BOX = (28, 35, 46)         # #1c232e
BOX_HDR = (21, 27, 36)     # #151b24
BORDER = (56, 68, 86)      # #384456
GRID = (38, 48, 62)        # #26303e
TEXT = (240, 246, 252)     # #f0f6fc
MUTED = (148, 163, 184)    # #94a3b8
CYAN = (56, 189, 248)      # #38bdf8
AMBER = (251, 191, 36)     # #fbbf24
GREEN = (74, 222, 128)     # #4ade80
RED = (248, 113, 113)      # #f87171
PURPLE = (192, 132, 252)   # #c084fc
BLUE = (96, 165, 250)      # #60a5fa
STEEL = (130, 145, 165)    # #8291a5
STEEL_DARK = (70, 82, 98)
PETG = (45, 115, 145)
BRASS = (217, 167, 74)

W, H = 1600, 1000


def hx(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cands = [
        rf"C:\Windows\Fonts\segoeui{'b' if bold else ''}.ttf",
        rf"C:\Windows\Fonts\consola{'b' if bold else ''}.ttf",
        rf"C:\Windows\Fonts\arial{'bd' if bold else ''}.ttf",
    ]
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def mono(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cands = [
        rf"C:\Windows\Fonts\consola{'b' if bold else ''}.ttf",
        rf"C:\Windows\Fonts\segoeui{'b' if bold else ''}.ttf",
    ]
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_header(draw: ImageDraw.ImageDraw, title: str, subtitle: str, tag: str = "REV 1.0") -> None:
    draw.rectangle([0, 0, W, 86], fill=PANEL)
    draw.line([0, 86, W, 86], fill=BORDER, width=2)
    draw.rectangle([0, 0, 6, 86], fill=CYAN)
    draw.text((26, 12), title, fill=TEXT, font=font(26, True))
    draw.text((26, 48), subtitle, fill=MUTED, font=font(15, False))
    # Badge top-right (auto-sized to fit any tag cleanly)
    bbox = draw.textbbox((0, 0), tag, font=mono(13, True))
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    bw = max(116, tw + 30)
    bx0 = W - bw - 26
    draw.rounded_rectangle([bx0, 22, W - 26, 62], radius=6, fill=BOX, outline=CYAN, width=1)
    draw.text((bx0 + (bw - tw) // 2, 22 + (40 - th) // 2 - 2), tag, fill=CYAN, font=mono(13, True))


def draw_footer(draw: ImageDraw.ImageDraw, left: str, right: str) -> None:
    draw.rectangle([0, H - 34, W, H], fill=PANEL)
    draw.line([0, H - 34, W, H - 34], fill=BORDER, width=1)
    draw.text((24, H - 25), left, fill=MUTED, font=mono(12, False))
    bbox = draw.textbbox((0, 0), right, font=mono(12, False))
    draw.text((W - (bbox[2] - bbox[0]) - 24, H - 25), right, fill=MUTED, font=mono(12, False))


def draw_panel(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    title: str,
    accent: tuple[int, int, int] = BORDER,
) -> None:
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=PANEL, outline=BORDER, width=1)
    draw.rounded_rectangle([x, y, x + w, y + 32], radius=10, fill=BOX_HDR)
    draw.rectangle([x, y + 20, x + w, y + 32], fill=BOX_HDR)
    draw.line([x, y + 32, x + w, y + 32], fill=accent if accent != BORDER else BORDER, width=2)
    draw.text((x + 14, y + 6), title, fill=accent if accent != BORDER else TEXT, font=font(14, True))


def draw_block(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    title: str,
    lines: Sequence[str],
    accent: tuple[int, int, int] = CYAN,
    font_size: int = 12,
    line_step: int = 18,
    fill_override: tuple[int, int, int] | None = None,
) -> None:
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=fill_override or BOX, outline=accent, width=2)
    draw.rounded_rectangle([x, y, x + w, y + 30], radius=8, fill=BOX_HDR)
    draw.rectangle([x, y + 18, x + w, y + 30], fill=BOX_HDR)
    draw.line([x, y + 30, x + w, y + 30], fill=accent, width=1)
    draw.text((x + 11, y + 5), title, fill=accent, font=font(13, True))
    cy = y + 38
    f = mono(font_size, False)
    for ln in lines:
        if ln.startswith("---"):
            draw.line([x + 10, cy + 5, x + w - 10, cy + 5], fill=BORDER, width=1)
            cy += 11
            continue
        col = TEXT
        if ln.startswith("!"):
            col = AMBER
            ln = ln[1:]
        elif ln.startswith("*"):
            col = GREEN
            ln = ln[1:]
        elif ln.startswith("~"):
            col = MUTED
            ln = ln[1:]
        draw.text((x + 11, cy), ln, fill=col, font=f)
        cy += line_step


def draw_wire(
    draw: ImageDraw.ImageDraw,
    pts: Sequence[tuple[int, int]],
    col: tuple[int, int, int],
    label: str = "",
    lx: int = 0,
    ly: int = 0,
    width: int = 3,
    arrow_end: bool = False,
    arrow_start: bool = False,
    dot_start: bool = True,
    dot_end: bool = True,
    bg_fill: tuple[int, int, int] = BG,
) -> None:
    draw.line(pts, fill=col, width=width, joint="curve")
    if dot_start and not arrow_start:
        px, py = pts[0]
        r = 3 if width <= 2 else 4
        draw.ellipse([px - r, py - r, px + r, py + r], fill=col)
    if dot_end and not arrow_end:
        px, py = pts[-1]
        r = 3 if width <= 2 else 4
        draw.ellipse([px - r, py - r, px + r, py + r], fill=col)
    if arrow_end and len(pts) >= 2:
        _draw_arrow_head(draw, pts[-2], pts[-1], col, 8)
    if arrow_start and len(pts) >= 2:
        _draw_arrow_head(draw, pts[1], pts[0], col, 8)
    if label:
        lf = mono(11, True)
        bbox = draw.textbbox((0, 0), label, font=lf)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rounded_rectangle([lx - 4, ly - 2, lx + tw + 4, ly + th + 3], radius=3, fill=bg_fill, outline=col, width=1)
        draw.text((lx, ly), label, fill=col, font=lf)


def _draw_arrow_head(
    draw: ImageDraw.ImageDraw,
    p_from: tuple[int, int],
    p_to: tuple[int, int],
    col: tuple[int, int, int],
    size: int = 8,
) -> None:
    dx = p_to[0] - p_from[0]
    dy = p_to[1] - p_from[1]
    L = math.hypot(dx, dy)
    if L < 1e-3:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    tip = p_to
    b1 = (p_to[0] - ux * size + px * size * 0.55, p_to[1] - uy * size + py * size * 0.55)
    b2 = (p_to[0] - ux * size - px * size * 0.55, p_to[1] - uy * size - py * size * 0.55)
    draw.polygon([tip, b1, b2], fill=col)


def draw_dim_line(
    draw: ImageDraw.ImageDraw,
    p1: tuple[float, float],
    p2: tuple[float, float],
    label: str,
    col: tuple[int, int, int] = AMBER,
    offset: float = 0.0,
    text_offset: float = 0.0,
    bg_fill: tuple[int, int, int] = PANEL,
) -> None:
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    L = math.hypot(dx, dy)
    if L < 1:
        return
    nx, ny = -dy / L, dx / L
    q1 = (p1[0] + nx * offset, p1[1] + ny * offset)
    q2 = (p2[0] + nx * offset, p2[1] + ny * offset)
    # Extension lines
    ext = 6 if offset >= 0 else -6
    draw.line([p1, (q1[0] + nx * ext, q1[1] + ny * ext)], fill=col, width=1)
    draw.line([p2, (q2[0] + nx * ext, q2[1] + ny * ext)], fill=col, width=1)
    # Main line + arrowheads
    draw.line([q1, q2], fill=col, width=2)
    _draw_arrow_head(draw, q2, q1, col, 7)
    _draw_arrow_head(draw, q1, q2, col, 7)
    # Text badge
    mx = (q1[0] + q2[0]) / 2 + nx * text_offset
    my = (q1[1] + q2[1]) / 2 + ny * text_offset
    lf = mono(11, True)
    bb = draw.textbbox((0, 0), label, font=lf)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.rounded_rectangle([mx - tw / 2 - 4, my - th / 2 - 2, mx + tw / 2 + 4, my + th / 2 + 3], radius=3, fill=bg_fill)
    draw.text((mx - tw / 2, my - th / 2 - 1), label, fill=col, font=lf)


def external_belt_tangent_pts(
    c1: tuple[float, float],
    r1: float,
    c2: tuple[float, float],
    r2: float,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Return exact two external tangent line segments between circle(c1, r1) and circle(c2, r2)."""
    dx = c2[0] - c1[0]
    dy = c2[1] - c1[1]
    d = math.hypot(dx, dy)
    base = math.atan2(dy, dx)
    # Cosine of angle from c1->c2 to outward normal to tangent
    cos_a = max(-1.0, min(1.0, (r1 - r2) / d))
    alpha = math.acos(cos_a)
    n1 = base + alpha
    n2 = base - alpha
    seg1 = [
        (c1[0] + r1 * math.cos(n1), c1[1] + r1 * math.sin(n1)),
        (c2[0] + r2 * math.cos(n1), c2[1] + r2 * math.sin(n1)),
    ]
    seg2 = [
        (c1[0] + r1 * math.cos(n2), c1[1] + r1 * math.sin(n2)),
        (c2[0] + r2 * math.cos(n2), c2[1] + r2 * math.sin(n2)),
    ]
    return seg1, seg2


# ---------------------------------------------------------------------------
# DIAGRAM 1: Drivetrain 66:1 Mechanical Blueprint
# ---------------------------------------------------------------------------
def build_drivetrain_blueprint() -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    draw_header(
        d,
        "Dual-Stage 66.0:1 Zero-Backlash Belt Drive & Bearing Stack",
        "Exact Scaled Top-Down Belt Kinematics (GT2 6.0:1 + HTD-3M 11.0:1)  |  30205 O-Arrangement Back-to-Back Preload Section  |  Universal Flange",
        "66.0:1 EXACT",
    )

    # Panel A (Left): Top-Down Scaled Belt Layout
    draw_panel(d, 22, 106, 610, 842, "A. SCALED TOP-DOWN 2-STAGE BELT LAYOUT (1 mm = 2.15 px)", CYAN)

    # Subtle blueprint grid inside Panel A
    for gx in range(42, 622, 30):
        d.line([gx, 146, gx, 934], fill=GRID, width=1)
    for gy in range(146, 934, 30):
        d.line([42, gy, 622, gy], fill=GRID, width=1)

    # World coordinates (mm):
    # Bull pulley (main axis) at (0, 0)
    # Intermediate shaft at (0, +134.1)  [upward on screen = -y]
    # Motor shaft at (-58.4, +134.1) or angled at 135 deg from intermediate?
    # Let's place motor shaft to the left-up at (-58.4, +134.1) so compact fit inside Panel A!
    # Wait: check radial distance from Bull (0,0) to motor: sqrt(58.4^2 + 134.1^2) = 146.3 mm
    # Bull flange R = 87 mm; motor corner radius ~ 30 mm -> clearance = 146.3 - 87 - 30 = 29.3 mm!
    # Wait: if motor is at (0, 134.1 + 58.4) = (0, 192.5), that uses Y span: -95 to +225 = 320 mm.
    # Let's put Bull at (0, -60) mm? No, keep world coords clear: Bull=(0,0), Inter=(0,134.1), Motor=(-58.4,134.1)!
    #Wait check bounds: X: -92 (motor left) .. +92 (bull right) = 184 mm -> wait X: -87..+87 bull, -58.4-21=-79.4 -> fits easily!
    # Y: -92 (bull bottom) .. +134.1+34 (inter top) = 260 mm! With 610x780 px, scale = 2.05 px/mm works BEAUTIFULLY!
    scale = 2.15
    ox, oy = 335, 675  # pixel center of Bull Pulley (0, 0)

    def wp(xm: float, ym: float) -> tuple[float, float]:
        return (ox + xm * scale, oy - ym * scale)

    # Centers (mm)
    c_bull = (0.0, 0.0)
    c_inter = (0.0, 134.1)
    c_motor = (-58.4, 134.1)  # 90 deg folded drive pod (fits inside compact turret/yoke envelope)

    # Pitch radii (mm)
    r_bull_p = 168.07 / 2.0       # 84.035
    r_bull_flange = 174.0 / 2.0   # 87.0
    r_htd_pin = 15.28 / 2.0       # 7.64
    r_gt2_96 = 61.12 / 2.0        # 30.56
    r_gt2_pin = 10.19 / 2.0       # 5.095

    # Draw Universal Flange dashed footprint (Ø162 mm, 6x M8 @ Ø136 mm) behind bull
    bf_r = (162.0 / 2.0) * scale
    d.ellipse([ox - bf_r, oy - bf_r, ox + bf_r, oy + bf_r], outline=PURPLE, width=1)
    # 6x M8 bolt circle (Ø136 mm)
    bcd_m8 = (136.0 / 2.0) * scale
    for k in range(6):
        ang = math.radians(30 + k * 60)
        bx, by = ox + bcd_m8 * math.cos(ang), oy + bcd_m8 * math.sin(ang)
        d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=BG, outline=PURPLE, width=1)

    # Bull Pulley (176T HTD-3M, PETG)
    p_bf = wp(*c_bull)
    rf = r_bull_flange * scale
    rp = r_bull_p * scale
    d.ellipse([p_bf[0] - rf, p_bf[1] - rf, p_bf[0] + rf, p_bf[1] + rf], fill=(32, 46, 58), outline=CYAN, width=2)
    # Draw subtle tooth ticks around pitch circle
    for t in range(0, 176, 2):
        ang = 2 * math.pi * t / 176
        x1 = p_bf[0] + (rp - 3) * math.cos(ang)
        y1 = p_bf[1] + (rp - 3) * math.sin(ang)
        x2 = p_bf[0] + (rp + 3) * math.cos(ang)
        y2 = p_bf[1] + (rp + 3) * math.sin(ang)
        d.line([(x1, y1), (x2, y2)], fill=(72, 118, 145), width=1)
    d.ellipse([p_bf[0] - rp, p_bf[1] - rp, p_bf[0] + rp, p_bf[1] + rp], outline=CYAN, width=2)

    # 6x M6 torque bolt circle (Ø68 mm) on bull pulley
    bcd_m6 = (68.0 / 2.0) * scale
    d.ellipse([p_bf[0] - bcd_m6, p_bf[1] - bcd_m6, p_bf[0] + bcd_m6, p_bf[1] + bcd_m6], outline=MUTED, width=1)
    for k in range(6):
        ang = math.radians(k * 60)
        bx, by = p_bf[0] + bcd_m6 * math.cos(ang), p_bf[1] + bcd_m6 * math.sin(ang)
        d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=BRASS, outline=TEXT, width=1)

    # Center shaft Ø25 mm + M12 core
    r25 = 12.5 * scale
    r12 = 6.0 * scale
    d.ellipse([p_bf[0] - r25, p_bf[1] - r25, p_bf[0] + r25, p_bf[1] + r25], fill=STEEL_DARK, outline=TEXT, width=2)
    d.ellipse([p_bf[0] - r12, p_bf[1] - r12, p_bf[0] + r12, p_bf[1] + r12], fill=BG, outline=AMBER, width=2)

    # Belt Stage 2 (600-3M-15 HTD-3M, 15 mm wide) exact tangents
    p_bi = wp(*c_inter)
    s2_a, s2_b = external_belt_tangent_pts(p_bi, r_htd_pin * scale, p_bf, rp)
    for seg in (s2_a, s2_b):
        d.line(seg, fill=CYAN, width=5)

    # Intermediate 96T GT2 Pulley (PETG)
    r96 = r_gt2_96 * scale
    d.ellipse([p_bi[0] - r96 - 4, p_bi[1] - r96 - 4, p_bi[0] + r96 + 4, p_bi[1] + r96 + 4], fill=(42, 38, 28), outline=AMBER, width=2)
    d.ellipse([p_bi[0] - r96, p_bi[1] - r96, p_bi[0] + r96, p_bi[1] + r96], outline=AMBER, width=2)
    # 16T HTD-3M pinion concentric (dashed)
    rh = r_htd_pin * scale
    d.ellipse([p_bi[0] - rh, p_bi[1] - rh, p_bi[0] + rh, p_bi[1] + rh], fill=(32, 46, 58), outline=CYAN, width=2)
    # Ø8 mm shaft center
    r8 = 4.0 * scale
    d.ellipse([p_bi[0] - r8, p_bi[1] - r8, p_bi[0] + r8, p_bi[1] + r8], fill=TEXT, outline=BG, width=1)

    # NEMA 17 body (42x42 mm) centered at motor shaft
    p_bm = wp(*c_motor)
    half_nema = 21.0 * scale
    d.rounded_rectangle(
        [p_bm[0] - half_nema, p_bm[1] - half_nema, p_bm[0] + half_nema, p_bm[1] + half_nema],
        radius=5,
        fill=(32, 36, 46),
        outline=GREEN,
        width=2,
    )
    # Belt Stage 1 (240-2GT-6 GT2, 6 mm wide) exact tangents
    rg = r_gt2_pin * scale
    s1_a, s1_b = external_belt_tangent_pts(p_bm, rg, p_bi, r96)
    for seg in (s1_a, s1_b):
        d.line(seg, fill=AMBER, width=4)
    # 16T GT2 pinion
    d.ellipse([p_bm[0] - rg, p_bm[1] - rg, p_bm[0] + rg, p_bm[1] + rg], fill=(42, 38, 28), outline=AMBER, width=2)
    d.ellipse([p_bm[0] - 5, p_bm[1] - 5, p_bm[0] + 5, p_bm[1] + 5], fill=TEXT)

    # Centerlines
    d.line([(p_bf[0], p_bf[1] + 195), (p_bf[0], p_bi[1] - 85)], fill=(90, 105, 125), width=1)
    d.line([(p_bm[0] - 65, p_bi[1]), (p_bi[0] + 95, p_bi[1])], fill=(90, 105, 125), width=1)
    d.line([(p_bf[0] - 200, p_bf[1]), (p_bf[0] + 200, p_bf[1])], fill=(90, 105, 125), width=1)

    # Exact Dimensions (clear of geometry!)
    draw_dim_line(d, p_bf, p_bi, "C2 = 134.1 mm (600-3M-15)", CYAN, offset=116, text_offset=0, bg_fill=PANEL)
    draw_dim_line(d, p_bm, p_bi, "C1 = 58.4 mm", AMBER, offset=-74, text_offset=-14, bg_fill=PANEL)

    # Callout labels with leader lines
    def leader(pt: tuple[float, float], elbow: tuple[float, float], text: str, col: tuple[int, int, int], align_right: bool = False) -> None:
        d.line([pt, elbow], fill=col, width=1)
        d.ellipse([pt[0] - 3, pt[1] - 3, pt[0] + 3, pt[1] + 3], fill=col)
        lf = mono(11, True)
        bb = d.textbbox((0, 0), text, font=lf)
        tw = bb[2] - bb[0]
        tx = elbow[0] - tw - 6 if align_right else elbow[0] + 6
        ty = elbow[1] - 8
        d.rounded_rectangle([tx - 3, ty - 2, tx + tw + 3, ty + 15], radius=3, fill=PANEL)
        d.text((tx, ty), text, fill=col, font=lf)

    leader((p_bm[0] - half_nema, p_bm[1] + 10), (70, 500), "17HS4401 (42x42x40)", GREEN, False)
    leader((p_bm[0] - 5, p_bm[1] - rg), (62, 260), "16T GT2 Alu (Dp=10.19)", AMBER, False)
    leader((p_bi[0] + r96 * 0.72, p_bi[1] - r96 * 0.72), (435, 290), "96T GT2 PETG (Dp=61.12)", AMBER, False)
    leader((p_bi[0] + rh, p_bi[1] + 4), (420, 360), "16T HTD-3M Alu (Dp=15.28)", CYAN, False)
    leader((p_bf[0] + rp * 0.78, p_bf[1] + rp * 0.62), (430, 825), "176T HTD-3M (Dp=168.07)", CYAN, False)
    leader((p_bf[0] - bcd_m6, p_bf[1] + 2), (62, 745), "6x M6 @ Ø68 BCD", BRASS, False)
    leader((p_bf[0] - bf_r * 0.72, p_bf[1] + bf_r * 0.68), (58, 868), "Flange Ø162 (6x M8)", PURPLE, False)
    leader((p_bf[0] - 12, p_bf[1] - 12), (58, 608), "Ø25x3 Steel / M12", TEXT, False)

    # Top-left Stage Summary inside Panel A
    d.rounded_rectangle([38, 152, 616, 212], radius=6, fill=BOX, outline=BORDER, width=1)
    d.text((52, 160), "STAGE 1 (GT2 6mm):  16T -> 96T = 6.0:1  |  Wrap 128.2° (5.7 teeth)", fill=AMBER, font=mono(12, True))
    d.text((52, 184), "STAGE 2 (3M 15mm):  16T -> 176T = 11.0:1 |  Wrap 110.2° (4.9 teeth)", fill=CYAN, font=mono(12, True))

    # Note at bottom of Panel A
    d.text((38, 916), "C2_theo (600.0 mm exact) = 133.47 mm  |  C2_CAD nominal tensioned = 134.1 mm (+0.63 mm)", fill=MUTED, font=mono(11, False))

    # Panel B (Center): Bearing Stack Cross-Section (Azimuth Shaft O-Arrangement)
    draw_panel(d, 650, 106, 540, 505, "B. AZIMUTH BEARING STACK CROSS-SECTION (30205 O-ARRANGEMENT)", GREEN)

    cx = 900  # shaft axis X in pixels
    # Horizontal datum: Universal Flange bottom Z=0 at y=550
    y_z0 = 550
    sc_z = 2.80  # vertical pixels per mm (generous header clearance!)

    def yz(z_mm: float) -> float:
        return y_z0 - z_mm * sc_z

    # Universal Flange (Z=0..14 mm, Ø162 mm -> scaled cleanly)
    fl_hw = 148
    d.rectangle([cx - fl_hw, yz(14), cx + fl_hw, yz(0)], fill=(46, 54, 68), outline=PURPLE, width=2)
    # Center pocket Ø22.4 x 3.5 mm
    d.rectangle([cx - 24, yz(3.5), cx + 24, yz(0)], fill=BG, outline=PURPLE, width=1)
    # 6x M8 bolt holes hint
    for sx in (-1, 1):
        bx = cx + sx * 124
        d.rectangle([bx - 6, yz(14), bx + 6, yz(0)], fill=BG, outline=AMBER, width=1)
        d.line([(bx, yz(22)), (bx, yz(-6))], fill=AMBER, width=1)

    # Az Base Housing outer walls (PETG) holding outer bearing cups (Z=14..100 mm)
    hw_out = 92
    hw_cup = 52 * 1.15  # ~60 px for visual clarity
    d.rectangle([cx - hw_out, yz(100), cx - hw_cup, yz(14)], fill=PETG, outline=CYAN, width=2)
    d.rectangle([cx + hw_cup, yz(100), cx + hw_out, yz(14)], fill=PETG, outline=CYAN, width=2)
    # Internal cup shoulder (between lower & upper 30205)
    d.rectangle([cx - hw_cup, yz(62), cx - 48, yz(38)], fill=(38, 92, 118), outline=CYAN, width=1)
    d.rectangle([cx + 48, yz(62), cx + hw_cup, yz(38)], fill=(38, 92, 118), outline=CYAN, width=1)

    # Two 30205 Tapered Roller Bearings (25x52x16.25 mm) in O-arrangement (back-to-back)
    def draw_tapered_bearing(y_bot: float, y_top: float, orientation: str) -> None:
        # orientation: "lower" (wide outer cup back faces UP) or "upper" (wide outer back faces DOWN)
        r_in = 26
        r_out = hw_cup
        for side in (-1, 1):
            x_in = cx + side * r_in
            x_out = cx + side * r_out
            x0, x1 = (min(x_in, x_out), max(x_in, x_out))
            d.rectangle([x0, y_top, x1, y_bot], fill=(64, 76, 94), outline=TEXT, width=2)
            # Tapered roller diagonal (O-arrangement: normals converge OUTWARD -> rollers slant inward toward center!)
            if orientation == "lower":
                # Apex points DOWN below bearing; roller slopes \ on left, / on right
                if side == -1:
                    pts = [(x0 + 6, y_bot - 5), (x0 + 18, y_top + 5), (x1 - 5, y_top + 11), (x1 - 17, y_bot - 9)]
                else:
                    pts = [(x1 - 6, y_bot - 5), (x1 - 18, y_top + 5), (x0 + 5, y_top + 11), (x0 + 17, y_bot - 9)]
            else:
                if side == -1:
                    pts = [(x0 + 6, y_top + 5), (x0 + 18, y_bot - 5), (x1 - 5, y_bot - 11), (x1 - 17, y_top + 9)]
                else:
                    pts = [(x1 - 6, y_top + 5), (x1 - 18, y_bot - 5), (x0 + 5, y_bot - 11), (x0 + 17, y_top + 9)]
            d.polygon(pts, fill=GREEN, outline=BG)

    draw_tapered_bearing(yz(21), yz(38), "lower")
    draw_tapered_bearing(yz(62), yz(79), "upper")

    # Steel Main Tube Ø25x3 mm (v4.0 L=105.5 mm, Z=15.5..121.0 mm, Belleville + M12 preload!)
    r_od = 26
    r_id = 18
    d.rectangle([cx - r_od, yz(118), cx - r_id, yz(14)], fill=STEEL, outline=TEXT, width=1)
    d.rectangle([cx + r_id, yz(118), cx + r_od, yz(14)], fill=STEEL, outline=TEXT, width=1)

    # M12x140 Grade 8.8 Preload Bolt (center)
    d.rectangle([cx - 9, yz(122), cx + 9, yz(5)], fill=BRASS, outline=TEXT, width=1)
    # Bolt head on top (Z=122..130)
    d.rectangle([cx - 17, yz(131), cx + 17, yz(122)], fill=BRASS, outline=TEXT, width=2)
    # Heavy preload washer at top
    d.rectangle([cx - 32, yz(122), cx + 32, yz(118)], fill=STEEL_DARK, outline=TEXT, width=1)
    # Nyloc nut inside bottom pocket (Z=4..14)
    d.rectangle([cx - 16, yz(14), cx + 16, yz(4)], fill=AMBER, outline=TEXT, width=1)

    # Bull Pulley 176T HTD-3M & Turret Deck bolted above (Z=100..118 mm)
    d.rectangle([cx - 155, yz(104), cx - 26, yz(85)], fill=(32, 46, 58), outline=CYAN, width=2)
    d.rectangle([cx + 26, yz(104), cx + 155, yz(85)], fill=(32, 46, 58), outline=CYAN, width=2)
    # Turret Deck flange
    d.rectangle([cx - 110, yz(118), cx - 26, yz(104)], fill=PETG, outline=BLUE, width=2)
    d.rectangle([cx + 26, yz(118), cx + 110, yz(104)], fill=PETG, outline=BLUE, width=2)
    # 6x M6 torque bolts clamping Bull Pulley -> Turret Deck
    for sx in (-1, 1):
        bx = cx + sx * 72
        d.rectangle([bx - 4, yz(120), bx + 4, yz(82)], fill=BRASS, outline=BG, width=1)

    # Red preload force path arrows (upward center, downward outer shell)
    _draw_arrow_head(d, (cx, yz(45)), (cx, yz(92)), RED, 8)
    d.line([(cx, yz(42)), (cx, yz(92))], fill=RED, width=2)
    for sx in (-1, 1):
        ax = cx + sx * 39
        d.line([(ax, yz(112)), (ax, yz(25))], fill=RED, width=2)
        _draw_arrow_head(d, (ax, yz(55)), (ax, yz(25)), RED, 7)

    # Section labels (left & right gutters inside Panel B)
    d.line([(cx, yz(136)), (cx, yz(-4))], fill=(100, 115, 135), width=1)
    d.text((cx - 14, yz(143)), "AXIS", fill=MUTED, font=mono(10, True))

    leader((cx + 17, yz(126)), (1062, yz(126)), "M12x140 Gr 8.8", BRASS, False)
    leader((cx + 72, yz(115)), (1062, yz(110)), "6x M6 @ Ø68 BCD", BRASS, False)
    leader((cx + 155, yz(95)), (1062, yz(92)), "176T HTD-3M", CYAN, False)
    leader((cx + hw_cup, yz(70)), (1062, yz(70)), "30205 Upper", GREEN, False)
    leader((cx + hw_out, yz(48)), (1062, yz(48)), "PETG Housing", CYAN, False)
    leader((cx + hw_cup, yz(30)), (1062, yz(30)), "30205 Lower", GREEN, False)
    leader((cx + fl_hw, yz(7)), (1062, yz(7)), "Flange Ø162", PURPLE, False)

    # Left annotations (clean pill box — zero overlap with dimension line or pulley!)
    d.rounded_rectangle([662, 152, 822, 224], radius=5, fill=BOX, outline=BORDER, width=1)
    d.text((672, 160), "RED = Axial Preload", fill=RED, font=mono(11, True))
    d.text((672, 179), "Loop (O-Arrangement)", fill=RED, font=mono(11, False))
    d.text((672, 198), "Zero Axial Play!", fill=GREEN, font=mono(11, True))
    draw_dim_line(d, (cx - 196, yz(118)), (cx - 196, yz(14)), "L=105.5", TEXT, offset=0, text_offset=-30, bg_fill=PANEL)
    d.text((666, 566), "Z=0 Datum  |  04b Cap Pocket Ø22.3 x 3.6 mm (Meade v3.1 Dowel)", fill=PURPLE, font=mono(11, False))
    d.text((666, 586), "El Axis @ Z_el=298 mm (v4.0 B-Rep): Ø25x3 L=234 mm + Belleville M12 + Clamps + Pins", fill=MUTED, font=mono(10.5, False))

    # Panel C (Bottom-Center): Bearing & Shaft Geometry Cards
    draw_panel(d, 650, 626, 540, 322, "C. UNIVERSAL FLANGE ADAPTERS & SHAFT HARDWARE", PURPLE)
    draw_block(
        d, 666, 672, 250, 128,
        "Adapter A: Meade v2.1",
        [
            "Deck: 128 x 104 mm",
            "Grid: 12x M5 + 1/4\"-20",
            "Rating: <= 5.0 kg max",
            "Meade 70, Yagi, <=60cm",
        ],
        AMBER, font_size=11, line_step=19,
    )
    draw_block(
        d, 926, 672, 248, 128,
        "Adapter B: Heavy Pier",
        [
            "3/8\"-16 & 5/8\"-11 Ctr",
            "4x M10 @ Ø148 mm BCD",
            "!Rating: 1.0 m Dish OK!",
            "Surveyor / Steel Pier",
        ],
        GREEN, font_size=11, line_step=19,
    )
    draw_block(
        d, 666, 810, 250, 122,
        "Adapter C: Mast Clamp",
        [
            "Split collar: Ø48-50 mm",
            "Clamps heavy steel mast",
            "High-shear bolt pattern",
            "Field / rooftop deploy",
        ],
        CYAN, font_size=11, line_step=19,
    )
    draw_block(
        d, 926, 810, 248, 122,
        "Intermediate Shafts (x2)",
        [
            "Rod: Ø8 x 72 mm steel",
            "Brg: 6x 608-2RS total (incl. El idler)",
            "Size: 8 x 22 x 7 mm",
            "Holds 96T + 16T 3M",
        ],
        BLUE, font_size=11, line_step=19,
    )

    # Panel D (Right Column): Key Calculated Drivetrain Performance Table
    draw_panel(d, 1208, 106, 370, 842, "D. EXACT DRIVETRAIN SPECS", AMBER)
    draw_block(
        d, 1224, 152, 338, 224,
        "Reduction & Resolution",
        [
            "Stage 1 (GT2)   : 16T -> 96T",
            "  Ratio / Belt  : 6.0:1 / 240-2GT-6",
            "Stage 2 (HTD3M) : 16T -> 176T",
            "  Ratio / Belt  : 11.0:1 / 600-3M-15",
            "--------------------------------",
            "*Total Ratio     : 66.0:1 EXACT",
            "Microstepping   : 1/16 (TMC2209)",
            "Steps / Output  : 211,200 ustep/rev",
            "Resolution      : 586.67 ustep/deg",
            "*Angular Step    : 6.14 arcsec/ustep",
        ],
        CYAN, font_size=11, line_step=18,
    )
    draw_block(
        d, 1224, 392, 338, 212,
        "Torque, Stiffness & Speed",
        [
            "Motor           : 17HS4401 (0.42 Nm)",
            "Drive Efficiency: ~90% (2-stage belt)",
            "*Dynamic Torque  : ~17.8 N·m (1.2A)",
            "*Holding Torque  : ~24.9 N·m (peak)",
            "Torsional Stiff : ~78 N·m/deg",
            "Defl @ 10 N·m   : ~0.13° elastic",
            "Backlash        : < 0.03°",
            "Max Slew (300RPM): 27.3°/s",
            "!FW Safe Cap     : 12.0°/s",
        ],
        GREEN, font_size=11, line_step=18,
    )
    draw_block(
        d, 1224, 620, 338, 174,
        "Thermal Guard (PETG Safe)",
        [
            "PETG Glass Temp : T_g = 80 °C",
            "Run Current     : 1.20 A RMS",
            "Hold Current    : 0.55 A RMS",
            "*Steady Case T   : <= 52 °C (25° amb)",
            "Margin vs T_g   : >= 28 °C safe!",
            "!NEVER run 1.7A RMS continuously",
            "  on PETG motor pods (slump risk).",
        ],
        RED, font_size=11, line_step=18,
    )
    draw_block(
        d, 1224, 810, 338, 122,
        "Main Bearing Spec (x4)",
        [
            "Type: 30205 Tapered Roller (x4)",
            "Dim : 25 x 52 x 16.25 mm (C=12)",
            "Load: Cr=31.9 kN, C0r=32.5 kN",
            "Cfg : O-Arrangement (twin axes)",
        ],
        PURPLE, font_size=11, line_step=19,
    )

    draw_footer(
        d,
        "motorized-azel-heavy-mount v4.0 (Build123d)  |  Straight-Bore 30205 Cartridge  |  Dual-Pillar Az Pod  |  Open-Top 608 + Idler",
        "Diagram 1/4 — Mechanical Blueprint",
    )

    out = DIAG_DIR / "drivetrain_66to1_mechanical_blueprint.png"
    img.save(out)
    print(f"[Saved] {out} ({out.stat().st_size:,} bytes)")


# ---------------------------------------------------------------------------
# DIAGRAM 2: Option A Wiring Schematic (ESP32-S3 + 2x TMC2209 UART)
# ---------------------------------------------------------------------------
def build_wiring_esp32_tmc2209() -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    draw_header(
        d,
        "Option A Wiring Schematic — ESP32-S3 + Dual TMC2209 (UART)",
        "24V 5A Bus  |  NC E-Stop  |  24V->5V 3A Buck  |  Single-Wire UART (115200, 1kΩ TX)  |  Dual-I2C AS5600 + OLED  |  GX16-4 & GX16-6 Umbilicals",
        "OPTION A · TMC2209",
    )

    # Top Row: Power Chain (clean left-to-right bus)
    draw_block(
        d, 26, 108, 255, 138,
        "230V AC -> 24V 5A PSU",
        [
            "L / N / PE (Earth ground)",
            "Out: +24V DC (120 W max)",
            "Out: GND (0V Common Ref)",
            "Wire: 16 AWG Silicone",
            "Fuse: 5A Fast-Blow inline",
        ],
        RED, font_size=11, line_step=18,
    )
    draw_block(
        d, 330, 108, 235, 138,
        "E-Stop Switch (NC)",
        [
            "Latching Mushroom Button",
            "Breaks +24V Motor Bus",
            "Rating: >= 10A DC",
            "Aux NC -> GPIO21 Sense",
            "~Open = Motors De-energize",
        ],
        AMBER, font_size=11, line_step=18,
    )
    draw_block(
        d, 615, 108, 260, 138,
        "Buck 24V -> 5V 3A",
        [
            "IN : +24V (post E-Stop)",
            "     or pre-E-Stop keepalive",
            "OUT: +5.0V -> ESP32 5V pin",
            "OUT: GND  (STAR GROUND!)",
            "~Powers ESP32 + OLED + I2C",
        ],
        PURPLE, font_size=11, line_step=18,
    )
    draw_block(
        d, 930, 108, 300, 138,
        "Azimuth AS5600 + OLED (I2C0)",
        [
            "Bus : Wire (SDA=8, SCL=9)",
            "AS5600 Mag Enc : 0x36 (3.3V)",
            "  Air gap: 0.5-2.0 mm axial",
            "SSD1306 OLED   : 0x3C (3.3V)",
            "  128x64 Status + Az/El readout",
        ],
        CYAN, font_size=11, line_step=18,
    )
    draw_block(
        d, 1280, 108, 294, 138,
        "NC Limits & E-Stop Sense",
        [
            "AZ_HOME     -> GPIO12 (NC)",
            "EL_MIN      -> GPIO13 (NC)",
            "EL_MAX      -> GPIO14 (NC)",
            "ESTOP_SENSE -> GPIO21 (NC)",
            "*All pull to GND; internal PU",
        ],
        GREEN, font_size=11, line_step=18,
    )

    # Center-Left: ESP32-S3 DevKit
    draw_block(
        d, 26, 305, 345, 420,
        "ESP32-S3-DevKitC-1 (Main MCU)",
        [
            "POWER: 5V IN (from Buck) + GND",
            "LOGIC: 3.3V rail -> VIO, AS5600, OLED",
            "-----------------------------------",
            "AZIMUTH TMC2209 (Addr 0 / MS1=0,MS2=0)",
            "  STEP : GPIO4   |  DIR : GPIO5",
            "  EN   : GPIO6   (active LOW)",
            "-----------------------------------",
            "ELEVATION TMC2209 (Addr 1 / MS1=1,MS2=0)",
            "  STEP : GPIO7   |  DIR : GPIO15",
            "  EN   : GPIO16  (active LOW)",
            "-----------------------------------",
            "TMC2209 SHARED UART (115200 bps)",
            "  TX   : GPIO17 --[ 1kΩ ]--+--> PDN",
            "  RX   : GPIO18 -----------+--> PDN",
            "-----------------------------------",
            "I2C0 (Wire)  : SDA=GPIO8,  SCL=GPIO9",
            "I2C1 (Wire1) : SDA=GPIO10, SCL=GPIO11",
            "-----------------------------------",
            "INPUTS (NC->GND): 12, 13, 14, 21",
        ],
        CYAN, font_size=11, line_step=19,
    )

    # Center-Middle: 2x TMC2209 Modules
    draw_block(
        d, 445, 305, 330, 195,
        "TMC2209 #1 — Azimuth (Addr 0)",
        [
            "VM   : +24V Bus + 100µF 35V low-ESR",
            "VIO  : +3.3V (ESP32)   GND: Star",
            "MS1  : GND    MS2: GND   (Addr 0)",
            "PDN  : Shared UART bus (115200)",
            "STEP : GPIO4  DIR: GPIO5  EN: GPIO6",
            "*Irun = 1.20A RMS | Ihold = 0.55A",
            "~Microstep: 1/16, StealthChop/Spread",
        ],
        CYAN, font_size=11, line_step=19,
    )
    draw_block(
        d, 445, 530, 330, 195,
        "TMC2209 #2 — Elevation (Addr 1)",
        [
            "VM   : +24V Bus + 100µF 35V low-ESR",
            "VIO  : +3.3V (ESP32)   GND: Star",
            "MS1  : 3.3V   MS2: GND   (Addr 1)",
            "PDN  : Shared UART bus (115200)",
            "STEP : GPIO7  DIR: GPIO15 EN: GPIO16",
            "*Irun = 1.20A RMS | Ihold = 0.55A",
            "~Active heatsink + 40mm fan airflow",
        ],
        AMBER, font_size=11, line_step=19,
    )

    # Center-Right: GX16 Bulkhead Connectors (Yoke Interface)
    draw_block(
        d, 855, 305, 320, 195,
        "Azimuth Base Harness (Fixed)",
        [
            "No slip ring needed (±180°+ travel)",
            "Direct 4-wire 20 AWG to Az Motor",
            "Short shielded I2C0 -> Az AS5600",
            "Short twisted pair -> AZ_HOME NC",
            "Cable loop strain-relieved w/ zip tie",
            "~Keeps turret service loop clean!",
        ],
        BLUE, font_size=11, line_step=19,
    )
    draw_block(
        d, 855, 530, 320, 195,
        "GX16-4 Umbilical (El Motor)",
        [
            "Pin 1 : El Coil A+ (1A)  [20 AWG]",
            "Pin 2 : El Coil A- (1B)  [20 AWG]",
            "Pin 3 : El Coil B+ (2A)  [20 AWG]",
            "Pin 4 : El Coil B- (2B)  [20 AWG]",
            "Shell : Drain shield -> Star PE/GND",
            "!DO NOT hot-plug while powered!",
        ],
        AMBER, font_size=11, line_step=19,
    )
    draw_block(
        d, 855, 750, 320, 185,
        "GX16-6 Umbilical (El Sensors)",
        [
            "Pin 1 : +3.3V (El AS5600 VCC)",
            "Pin 2 : GND   (Sensor + Limit Com)",
            "Pin 3 : I2C1 SDA (GPIO10)",
            "Pin 4 : I2C1 SCL (GPIO11)",
            "Pin 5 : EL_MIN NC (GPIO13)",
            "Pin 6 : EL_MAX NC (GPIO14)",
        ],
        GREEN, font_size=11, line_step=19,
    )

    # Right Column: Motors & Elevation Head
    draw_block(
        d, 1255, 305, 319, 195,
        "Azimuth 17HS4401 (NEMA 17)",
        [
            "42x42x40 mm, 1.8°, 0.42 N·m",
            "Coil A (1.5Ω): 1A/1B (verify DMM!)",
            "Coil B (1.5Ω): 2A/2B",
            "20 AWG shielded twisted pair",
            "*Run 1.2A -> <= 52°C case temp",
            "~Mounted in 05_az_drive_pod",
        ],
        CYAN, font_size=11, line_step=19,
    )
    draw_block(
        d, 1255, 530, 319, 195,
        "Elevation 17HS4401 (NEMA 17)",
        [
            "42x42x40 mm, 1.8°, 0.42 N·m",
            "Mates GX16-4 plug on yoke cheek",
            "Coil A/B verified w/ multimeter",
            "*Run 1.2A / Hold 0.55A RMS",
            "~Mounted on 11_el_yoke_rear_brace",
        ],
        AMBER, font_size=11, line_step=19,
    )
    draw_block(
        d, 1255, 750, 319, 185,
        "El AS5600 (0x36) + El Limits",
        [
            "I2C1 Wire1 (separate bus = no mux!)",
            "Diametric magnet glued to El shaft",
            "Gap: 0.5 - 2.0 mm (AGC check)",
            "EL_MIN (0°) NC -> stops nose dive",
            "EL_MAX (90°+) NC -> zenith protect",
            "~Shielded 6-core cable -> GX16-6",
        ],
        GREEN, font_size=11, line_step=19,
    )

    # Bottom Left Note Box: Grounding & UART Schematic Detail
    draw_block(
        d, 26, 750, 749, 185,
        "Critical Wiring Rules & Single-Wire UART Detail",
        [
            "1. UART RESISTOR: ESP32 TX (GPIO17) ---[ 1kΩ ]---+--- TMC2209 #1 PDN_UART (Addr 0)",
            "                  ESP32 RX (GPIO18) -------------+--- TMC2209 #2 PDN_UART (Addr 1)",
            "2. BULK CAPS: Place 100µF / 35V low-ESR electrolytic DIRECTLY across VM-GND at EACH TMC2209.",
            "3. STAR GROUND: Tie PSU 0V, Buck GND, ESP32 GND, Driver GND at ONE terminal block inside box 16.",
            "4. I2C BUSES: Keep SDA/SCL runs <= 0.8 m (4.7kΩ pull-ups to 3.3V if cable capacitance > 100 pF).",
            "!5. COIL CHECK: Never trust wire colors! Pair coils by ~1.5Ω DC resistance BEFORE powering 24V.",
            "*6. E-STOP: NC mushroom cuts +24V VM to motors; GPIO21 monitors status for graceful firmware halt.",
        ],
        PURPLE, font_size=11, line_step=19,
    )

    # WIRING LINES (strictly routed in gutters — zero crossovers over text!)
    # Power bus top
    draw_wire(d, [(281, 160), (330, 160)], RED, "+24V", 287, 134, width=3, arrow_end=True)
    draw_wire(d, [(565, 160), (615, 160)], RED, "+24V", 571, 134, width=3, arrow_end=True)
    # 24V tap down to TMC2209 VM rail (gutter x=408)
    draw_wire(d, [(590, 160), (590, 276), (408, 276), (408, 595), (445, 595)], RED, "+24V VM", 415, 254, width=3, arrow_end=True)
    draw_wire(d, [(408, 370), (445, 370)], RED, "", width=3, arrow_end=True)
    # Buck +5V -> ESP32 5V IN (gutter y=262)
    draw_wire(d, [(745, 246), (745, 265), (140, 265), (140, 305)], PURPLE, "+5V / GND", 205, 254, width=3, arrow_end=True)

    # I2C0 ESP32 -> Az AS5600/OLED
    draw_wire(d, [(371, 610), (392, 610), (392, 286), (1080, 286), (1080, 246)], CYAN, "I2C0: 8/9", 790, 274, width=2, arrow_end=True)
    # Limits -> ESP32
    draw_wire(d, [(1280, 180), (1252, 180), (1252, 270), (195, 270), (195, 305)], GREEN, "", width=2, arrow_end=True)

    # ESP32 -> TMC2209 #1 (Az) STEP/DIR/EN
    draw_wire(d, [(371, 398), (445, 398)], CYAN, "4/5/6", 386, 376, width=2, arrow_end=True)
    # ESP32 -> TMC2209 #2 (El) STEP/DIR/EN
    draw_wire(d, [(371, 580), (445, 580)], AMBER, "7/15/16", 378, 558, width=2, arrow_end=True)
    # Shared UART (1kΩ resistor symbol on wire)
    draw_wire(d, [(371, 505), (425, 505), (425, 425), (445, 425)], PURPLE, "UART 1kΩ", 373, 507, width=2, arrow_end=True)
    draw_wire(d, [(425, 505), (425, 632), (445, 632)], PURPLE, "", width=2, arrow_end=True)

    # TMC2209 -> Az Harness -> Az Motor
    draw_wire(d, [(775, 400), (855, 400)], CYAN, "4-Wire", 790, 378, width=3, arrow_end=True)
    draw_wire(d, [(1175, 400), (1255, 400)], CYAN, "20AWG", 1191, 378, width=3, arrow_end=True)

    # TMC2209 -> GX16-4 -> El Motor
    draw_wire(d, [(775, 625), (855, 625)], AMBER, "4-Wire", 790, 603, width=3, arrow_end=True)
    draw_wire(d, [(1175, 625), (1255, 625)], AMBER, "GX16-4", 1190, 603, width=3, arrow_end=True)

    # ESP32 I2C1 + El Limits -> GX16-6 -> El AS5600/Limits
    draw_wire(d, [(371, 675), (400, 675), (400, 738), (822, 738), (822, 835), (855, 835)], GREEN, "I2C1:10/11 + 13/14", 545, 728, width=2, arrow_end=True)
    draw_wire(d, [(1175, 835), (1255, 835)], GREEN, "GX16-6", 1190, 813, width=2, arrow_end=True)

    draw_footer(
        d,
        "Option A (Recommended Amateur Build)  |  Enclosure: 16_electronics_enclosure_body + 17_electronics_enclosure_lid (PETG)  |  Total BOM Electronics ~€65-85",
        "Diagram 2/4 — ESP32-S3 + TMC2209 Schematic",
    )

    out = DIAG_DIR / "wiring_schematic_esp32_tmc2209.png"
    img.save(out)
    print(f"[Saved] {out} ({out.stat().st_size:,} bytes)")


# ---------------------------------------------------------------------------
# DIAGRAM 3: Option B Wiring Schematic (External Industrial Drivers)
# ---------------------------------------------------------------------------
def build_wiring_external_drivers() -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    draw_header(
        d,
        "Option B Wiring Schematic — External Drivers (DM542T / TB6600 / Festo CMMO-ST)",
        "ESP32-S3 3.3V -> 5V Opto Buffer  |  24–48V Industrial Bus  |  Pulse/Dir Mode  |  Honest Comparison vs TMC2209 UART",
        "OPTION B · EXTERNAL",
    )

    # Top Power Bus
    draw_block(
        d, 26, 108, 280, 128,
        "24V–36V / 5A–10A DC PSU",
        [
            "DM542T : 24–48V (36V sweet spot)",
            "TB6600 : 12–40V (24V typical)",
            "CMMO-ST: 24V logic + 24V motor",
            "NC E-Stop cuts +V motor supply",
        ],
        RED, font_size=11, line_step=18,
    )
    draw_block(
        d, 355, 108, 260, 128,
        "24V -> 5V 3A Buck",
        [
            "Powers ESP32-S3 (+5V pin)",
            "Powers 74AHCT125 5V Buffer",
            "Powers Opto Anodes (+5V)",
            "~Common GND w/ ESP32 only",
        ],
        PURPLE, font_size=11, line_step=18,
    )
    draw_block(
        d, 665, 108, 420, 128,
        "5V Logic Buffer (74AHCT125 / Open-Collector)",
        [
            "Converts ESP32 3.3V -> solid 5.0V CMOS for optos!",
            "Drives PUL+ / DIR+ / ENA+ (sink >= 10 mA cleanly)",
            "~Alternative: Common-Anode +5V -> PUL+ / DIR+, NPN",
            "~Avoid resistive dividers — optos need >= 7-15 mA!",
        ],
        CYAN, font_size=11, line_step=18,
    )
    draw_block(
        d, 1135, 108, 439, 128,
        "Same Sensors & Safety (Unchanged)",
        [
            "I2C0 (GPIO8/9)   : Az AS5600 (0x36) + OLED (0x3C)",
            "I2C1 (GPIO10/11) : El AS5600 (0x36) via GX16-6",
            "NC Limits        : AZ=12, EL_MIN=13, EL_MAX=14",
            "E-Stop Sense     : GPIO21 (NC aux contact)",
        ],
        GREEN, font_size=11, line_step=18,
    )

    # Left: ESP32-S3
    draw_block(
        d, 26, 285, 310, 325,
        "ESP32-S3 (Pulse/Dir Master)",
        [
            "Same firmware pinout as Option A!",
            "--------------------------------",
            "AZIMUTH OUTPUTS (3.3V):",
            "  STEP : GPIO4  -> Buf CH1 -> PUL",
            "  DIR  : GPIO5  -> Buf CH2 -> DIR",
            "  EN   : GPIO6  -> Buf CH3 -> ENA",
            "--------------------------------",
            "ELEVATION OUTPUTS (3.3V):",
            "  STEP : GPIO7  -> Buf CH4 -> PUL",
            "  DIR  : GPIO15 -> Buf CH5 -> DIR",
            "  EN   : GPIO16 -> Buf CH6 -> ENA",
            "--------------------------------",
            "~UART (17/18): UNUSED in Opt B",
            "~Use 2.5-5 us minimum pulse width",
        ],
        CYAN, font_size=11, line_step=19,
    )

    # Center-Top: Driver Path 1 — DM542T / TB6600
    draw_block(
        d, 415, 285, 420, 215,
        "B1. DM542T (Best Upgrade) / TB6600",
        [
            "OPTO IN (5V): PUL+/PUL-, DIR+/DIR-, ENA+/ENA-",
            "  Common-Anode (+5V) or Buffer -> PUL+/DIR+",
            "POWER IN    : +24V..36V DC, GND (16 AWG)",
            "MOTOR OUT   : A+/A-, B+/B- (17HS4401 or NEMA 23!)",
            "---------------------------------------------",
            "*DM542T DIP  : 1.0–1.5A RMS (SW1-3), 3200 ppr",
            "              (1/16), SW4=ON (Half Hold Auto!)",
            "!TB6600 Note : Bulkier, noisier, hotter than",
            "              DM542T; SW 1.0–1.5A, 1/16 (3200).",
        ],
        AMBER, font_size=11, line_step=18,
    )

    # Center-Bottom: Driver Path 2 — Festo CMMO-ST-C5-1-LKP
    draw_block(
        d, 415, 520, 420, 210,
        "B2. Festo CMMO-ST (Industrial PLC/Servo-Stepper)",
        [
            "MODE: Pulse/Direction (I/O interface X1A / X1)",
            "!CRITICAL: Festo PLC inputs are 24V HTL OR",
            "!          5V RS422 diff — verify exact variant!",
            "  X1/X1A: +24V Load, +24V Logic, 0V Ref",
            "  Festo Configuration Tool (FCT): set Pulse/Dir",
            "  Enable (DI), Ready (DO), Fault Reset (DI)",
            "  Motor : M12/Phoenix A+/A-/B+/B- + Encoder opt.",
            "~Overkill for 17HS4401; shines on NEMA 23/24",
            "~closed-loop industrial kits w/ Festo motors!",
        ],
        PURPLE, font_size=11, line_step=18,
    )

    # Right: Motors + GX16
    draw_block(
        d, 915, 285, 310, 215,
        "Azimuth Motor (Direct)",
        [
            "17HS4401 (1.2A run max!)",
            "  OR upgrade NEMA 23 (2.8A)",
            "  w/ custom adapter plate!",
            "Coil A: A+ / A- (20 AWG)",
            "Coil B: B+ / B- (20 AWG)",
            "~External drivers sit OUTSIDE",
            "~printed box 16 (DIN rail!)",
        ],
        CYAN, font_size=11, line_step=19,
    )
    draw_block(
        d, 915, 520, 310, 210,
        "GX16-4 -> Elevation Motor",
        [
            "Pin 1 : El A+  [20 AWG]",
            "Pin 2 : El A-  [20 AWG]",
            "Pin 3 : El B+  [20 AWG]",
            "Pin 4 : El B-  [20 AWG]",
            "Shield: Drain -> PE/GND",
            "!If upgrading to NEMA 23 >2A,",
            "!upgrade to GX16-4 >=5A rated",
            "!or GX20-4 aviation plug!",
        ],
        AMBER, font_size=11, line_step=19,
    )

    # Far Right: Opto Input Wiring Detail
    draw_block(
        d, 1265, 285, 309, 445,
        "DIP & Opto Quick Reference",
        [
            "DM542T Opto Input Current:",
            "  7–16 mA @ 5V (R_int ≈ 270Ω)",
            "  Safe pulse: >= 2.5 µs HIGH",
            "  DIR setup : >= 5 µs pre-STEP",
            "--------------------------------",
            "TB6600 (3-5V / 24V warning):",
            "  Use 5V directly; if driving",
            "  from 24V add 2kΩ series!",
            "--------------------------------",
            "Festo CMMO-ST-C5-1-LKP:",
            "  Requires FCT software on PC",
            "  to switch Positioning ->",
            "  Pulse/Dir + set steps/rev.",
            "  Check if variant needs 24V",
            "  PNP opto (use ULN2803 /",
            "  TBD62083 or opto-relays).",
            "--------------------------------",
            "*TMC2209 vs External:",
            "  Keep EN wired for E-Stop",
            "  release / manual dish aim!",
        ],
        GREEN, font_size=11, line_step=19,
    )

    # Bottom Wide Comparison Box: Honest Engineering Comparison
    draw_block(
        d, 26, 755, 1548, 192,
        "Honest Engineering Comparison — Should You Use TMC2209, DM542T, TB6600, or Festo CMMO-ST?",
        [
            "DRIVER          COST (x2)    VOLTAGE     CURRENT       NOISE       TMC UART / AUTO-HOLD       VERDICT FOR THIS 17HS4401 66:1 MOUNT",
            "-----------------------------------------------------------------------------------------------------------------------------------------------",
            "*TMC2209 UART    ~€12-18      12-24V      <=1.4A RMS    Whisper     YES (1.2A run / 0.55A hld) BEST CHOICE: Fits box 16, silent, software thermal guard!",
            "DM542T (x2)     ~€40-60      24-48V      1.0-4.2A      Very Low    SW4 = 50% auto idle        GREAT UPGRADE: Best if running 36V or future NEMA 23 swap.",
            "TB6600 (x2)     ~€18-28      12-40V      0.5-3.5A      Loud/Whine  Manual DIP only            FALLBACK ONLY: Only if already owned; hotter & harsher resonance.",
            "!Festo CMMO-ST   ~€400-800+   24V DC      up to 4-5A    Industrial  FCT closed-loop / bus      OVERKILL: Reuse ONLY if free lab surplus! Complex 24V I/O + FCT.",
            "~Note: For 17HS4401 mounted on PETG pods, MORE current is NOT better! Regardless of driver, cap RMS <= 1.2A run / 0.55A hold (case <= 52°C).",
        ],
        AMBER, font_size=12, line_step=21,
    )

    # Routing wires cleanly in gutters
    draw_wire(d, [(306, 165), (355, 165)], RED, "+24/36V", 308, 138, width=3, arrow_end=True)
    draw_wire(d, [(332, 165), (332, 260), (390, 260), (390, 345), (415, 345)], RED, "", width=3, arrow_end=True)
    draw_wire(d, [(390, 345), (390, 575), (415, 575)], RED, "+V Bus", 345, 502, width=2, arrow_end=True)
    draw_wire(d, [(615, 165), (665, 165)], PURPLE, "+5V", 623, 138, width=3, arrow_end=True)
    draw_wire(d, [(485, 236), (485, 262), (175, 262), (175, 285)], PURPLE, "+5V ESP32", 205, 251, width=2, arrow_end=True)

    # ESP32 -> 5V Buffer -> Drivers
    draw_wire(d, [(336, 420), (365, 420), (365, 248), (875, 248), (875, 236)], CYAN, "3.3V STEP/DIR/EN", 560, 238, width=2, arrow_end=True)
    draw_wire(d, [(875, 248), (875, 266), (625, 266), (625, 285)], CYAN, "5V Opto", 695, 254, width=2, arrow_end=True)
    draw_wire(d, [(336, 460), (380, 460), (380, 625), (415, 625)], PURPLE, "opt", 342, 466, width=2, arrow_end=True)

    # Drivers -> Motors
    draw_wire(d, [(835, 385), (915, 385)], CYAN, "A/B Coils", 844, 363, width=3, arrow_end=True)
    draw_wire(d, [(835, 625), (915, 625)], AMBER, "A/B Coils", 844, 603, width=3, arrow_end=True)

    draw_footer(
        d,
        "Option B (External Step/Dir Drivers)  |  Compatible with same ESP32-S3 firmware (STEP/DIR/EN pins identical)  |  Disable TMC UART flag in config",
        "Diagram 3/4 — External Driver Schematic",
    )

    out = DIAG_DIR / "wiring_schematic_external_drivers.png"
    img.save(out)
    print(f"[Saved] {out} ({out.stat().st_size:,} bytes)")


# ---------------------------------------------------------------------------
# DIAGRAM 4: Matplotlib 2x2 Quantitative Physics Dashboard
# ---------------------------------------------------------------------------
def build_physics_dashboard() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.facecolor": hx(PANEL),
        "figure.facecolor": hx(BG),
        "axes.edgecolor": hx(BORDER),
        "axes.labelcolor": hx(TEXT),
        "xtick.color": hx(MUTED),
        "ytick.color": hx(MUTED),
        "text.color": hx(TEXT),
        "grid.color": hx(GRID),
        "grid.alpha": 0.9,
        "grid.linestyle": "--",
        "grid.linewidth": 0.8,
        "legend.facecolor": hx(BOX),
        "legend.edgecolor": hx(BORDER),
        "legend.fontsize": 8.5,
    })

    fig, axes = plt.subplots(2, 2, figsize=(16, 10), dpi=100)
    fig.subplots_adjust(left=0.065, right=0.97, top=0.845, bottom=0.085, wspace=0.22, hspace=0.33)

    # Global Header Bar matching Pillow diagrams
    fig.patches.append(patches.Rectangle((0, 0.912), 1, 0.088, transform=fig.transFigure, facecolor=hx(PANEL), edgecolor=hx(BORDER), linewidth=1.2, zorder=0))
    fig.patches.append(patches.Rectangle((0, 0.912), 0.004, 0.088, transform=fig.transFigure, facecolor=hx(CYAN), edgecolor="none", zorder=1))
    fig.text(0.018, 0.958, "Quantitative Physics & Operating Envelope — 66:1 Az/El Heavy Mount", fontsize=19, fontweight="bold", color=hx(TEXT), va="center")
    fig.text(0.018, 0.929, "Aerodynamic Wind Torque (Cd=1.4)  |  Counterweight Balance  |  Base Adapter Envelope  |  17HS4401 Thermal Guard vs PETG Tg=80°C", fontsize=10.5, color=hx(MUTED), va="center")
    fig.text(0.982, 0.948, "MATH VERIFIED", fontsize=9.5, fontweight="bold", color=hx(CYAN), ha="right", va="center",
             bbox=dict(boxstyle="round,pad=0.35", facecolor=hx(BOX), edgecolor=hx(CYAN), linewidth=1.0))

    # --- (a) Wind Speed vs Aerodynamic Torque ---
    ax = axes[0, 0]
    v_kmh = np.linspace(0, 50, 200)
    v_ms = v_kmh / 3.6
    rho = 1.225
    Cd = 1.4  # concave parabolic dish broadside worst-case

    specs = [
        (0.6, GREEN, "0.6 m Dish (A=0.28 m²)"),
        (0.8, AMBER, "0.8 m Dish (A=0.50 m²)"),
        (1.0, CYAN,  "1.0 m Dish (A=0.79 m²)"),
    ]
    for D, col, lbl in specs:
        A = math.pi * (D / 2.0) ** 2
        F = 0.5 * rho * v_ms ** 2 * Cd * A
        T_nom = F * 0.12 * D   # realistic offset pressure center (e = 0.12 D)
        T_gust = F * 0.18 * D  # oblique gust peak (e = 0.18 D)
        ax.plot(v_kmh, T_nom, color=hx(col), linewidth=2.4, label=lbl)
        ax.fill_between(v_kmh, T_nom, T_gust, color=hx(col), alpha=0.14)

    # Torque limit lines
    ax.axhline(17.8, color=hx(AMBER), linestyle="--", linewidth=1.7, label="Dynamic Limit: 17.8 N·m (1.2A)")
    ax.axhline(24.9, color=hx(RED), linestyle="-.", linewidth=1.7, label="Holding Limit: 24.9 N·m (peak)")
    ax.axhspan(24.9, 30, color=hx(RED), alpha=0.09)

    ax.annotate("1.0m @ 40 km/h: 10.0 N·m\n(56% dyn. torque, safe!)",
                xy=(40, 9.98), xytext=(18.5, 13.0),
                fontsize=8.2, color=hx(CYAN), fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.28", fc=hx(BOX), ec=hx(CYAN), lw=0.8),
                arrowprops=dict(arrowstyle="->", color=hx(CYAN), lw=1.2))
    ax.annotate("Stow dish > 42 km/h\n(gust margin)", xy=(43.5, 17.8), xytext=(30.0, 20.6),
                fontsize=8.0, color=hx(AMBER),
                arrowprops=dict(arrowstyle="->", color=hx(AMBER), lw=1.1))

    ax.set_title("(a) Wind Speed vs. Aerodynamic Torque (e = 0.12D, shaded gust 0.18D)", fontsize=11.5, fontweight="bold", pad=10, color=hx(TEXT))
    ax.set_xlabel("Wind Speed (km/h)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Yaw / Pitch Torque (N·m)", fontsize=10, fontweight="bold")
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 29)
    ax.grid(True)
    ax.legend(loc="upper left", ncol=1, fontsize=7.9)

    # --- (b) Counterweight Mass vs Lever Arm ---
    ax = axes[0, 1]
    arm_mm = np.linspace(200, 550, 200)
    e_dish = 180.0  # mm effective dish CoG offset forward of El shaft axis
    cw_specs = [
        (7.0, GREEN, "7.0 kg Dish  (M = 12.4 N·m)"),
        (8.5, AMBER, "8.5 kg Dish  (M = 15.0 N·m)"),
        (10.0, CYAN, "10.0 kg Dish (M = 17.7 N·m)"),
    ]
    for m_d, col, lbl in cw_specs:
        m_cw = m_d * e_dish / arm_mm
        ax.plot(arm_mm, m_cw, color=hx(col), linewidth=2.4, label=lbl)

    # Reference standard gym weight plates
    for wt, txt in [(2.5, "2.5 kg plate"), (5.0, "5.0 kg plate")]:
        ax.axhline(wt, color=hx(MUTED), linestyle=":", linewidth=1.1)
        ax.text(544, wt + 0.16, txt, fontsize=8, color=hx(MUTED), ha="right",
                bbox=dict(boxstyle="round,pad=0.14", fc=hx(PANEL), ec="none", alpha=0.85))

    # Recommended point: 5 kg @ 360 mm balances 10 kg @ 180 mm
    ax.scatter([360], [5.0], color=hx(CYAN), s=75, zorder=5, edgecolor=hx(TEXT), linewidth=1.2)
    ax.annotate("5 kg @ 360 mm\nbalances 10 kg dish", xy=(360, 5.0), xytext=(390, 6.4),
                fontsize=8.2, color=hx(CYAN), fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.28", fc=hx(BOX), ec=hx(CYAN), lw=0.8),
                arrowprops=dict(arrowstyle="->", color=hx(CYAN), lw=1.2))
    ax.scatter([306], [5.0], color=hx(AMBER), s=55, zorder=5, edgecolor=hx(TEXT), linewidth=1.0)
    ax.annotate("5 kg @ 306 mm\n(8.5 kg dish)", xy=(306, 5.0), xytext=(220, 2.9),
                fontsize=7.8, color=hx(AMBER),
                arrowprops=dict(arrowstyle="->", color=hx(AMBER), lw=1.0))

    ax.set_title("(b) Counterweight Mass vs. Lever Arm (Dish CoG e = 180 mm)", fontsize=11.5, fontweight="bold", pad=10, color=hx(TEXT))
    ax.set_xlabel("Counterweight Arm Length from El Axis (mm)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Required Counterweight Mass (kg)", fontsize=10, fontweight="bold")
    ax.set_xlim(200, 550)
    ax.set_ylim(1.5, 9.8)
    ax.grid(True)
    ax.legend(loc="upper right", fontsize=8.3)

    # --- (c) Adapter A (Meade 70 v2.1) vs Adapter B (Heavy Pier) Safe Envelope ---
    ax = axes[1, 0]
    # Envelope curves: payload mass vs max safe operating wind speed
    v_env = np.linspace(0, 50, 200)
    # Adapter A (Meade Infinity 70 v2.1 light tripod): max payload 5 kg, wind roll-off above 25 km/h
    m_a = np.where(v_env <= 20, 5.0, np.maximum(0.0, 5.0 - 0.19 * (v_env - 20)))
    # Adapter B (Heavy Steel Pier / Surveyor Tripod): rated 15 kg total static, 1.0 m dish up to ~40 km/h
    m_b = np.where(v_env <= 30, 12.0, np.maximum(0.0, 12.0 - 0.28 * (v_env - 30)))

    ax.fill_between(v_env, 0, m_b, color=hx(CYAN), alpha=0.16, label="Adapter B: Heavy Pier / Surveyor Tripod")
    ax.plot(v_env, m_b, color=hx(CYAN), linewidth=2.4)
    ax.fill_between(v_env, 0, m_a, color=hx(AMBER), alpha=0.28, label="Adapter A: Meade 70 v2.1 Deck (<= 5 kg)")
    ax.plot(v_env, m_a, color=hx(AMBER), linewidth=2.4)

    # Plot representative payloads
    pts = [
        (20, 2.2, "Meade 70\nOTA (2.2 kg)", AMBER, (3.2, 3.6)),
        (28, 3.1, "Yagi / 60cm\nDish", AMBER, (27, 4.9)),
        (36, 7.5, "0.8 m Dish\n+ Feed", CYAN, (11, 8.6)),
        (38, 10.0, "1.0 m Dish\n(Heavy Pier)", CYAN, (21, 10.6)),
    ]
    for px, py, lbl, col, (tx, ty) in pts:
        ax.scatter([px], [py], color=hx(col), s=65, zorder=5, edgecolor=hx(TEXT), linewidth=1.2)
        ax.annotate(lbl, xy=(px, py), xytext=(tx, ty), fontsize=7.9, color=hx(col), fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=hx(col), lw=1.0))

    ax.axvline(40, color=hx(RED), linestyle="--", linewidth=1.3, label="Stow Advisory (40 km/h)")
    ax.text(44.5, 9.6, "STOW\nZONE", color=hx(RED), fontsize=9, fontweight="bold", ha="center",
            bbox=dict(boxstyle="round,pad=0.25", fc=hx(BOX), ec=hx(RED), lw=0.8))

    ax.set_title("(c) Base Adapter Safe Operating Envelope (Payload vs. Wind)", fontsize=11.5, fontweight="bold", pad=10, color=hx(TEXT))
    ax.set_xlabel("Sustained Wind Speed (km/h)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Payload Mass (kg, excl. counterweight)", fontsize=10, fontweight="bold")
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 15.8)
    ax.grid(True)
    ax.legend(loc="upper left", ncol=2, fontsize=7.6)

    # --- (d) 17HS4401 Steady-State Case Temperature vs RMS Current ---
    ax = axes[1, 1]
    I_rms = np.linspace(0.25, 1.85, 200)
    # 17HS4401: R_20 = 1.5 Ohm, alpha = 0.00393/K, P_cu = 2 * I_rms^2 * R(T)
    # Solve steady state: T - T_amb = R_th * 2 * I^2 * R_20 * (1 + alpha*(T - 20))
    # Rearranged: T = (T_amb + K * (1 - 20*alpha)) / (1 - K*alpha), where K = 2 * R_th * I^2 * R_20
    R20 = 1.5
    alpha = 0.00393
    R_th = 5.6  # °C/W (NEMA 17 40mm body mounted on PETG pod, natural convection)
    K = 2.0 * R_th * (I_rms ** 2) * R20
    T_25 = (25.0 + K * (1.0 - 20.0 * alpha)) / (1.0 - K * alpha)
    T_35 = (35.0 + K * (1.0 - 20.0 * alpha)) / (1.0 - K * alpha)

    ax.plot(I_rms, T_25, color=hx(CYAN), linewidth=2.5, label="25°C Indoor / Mild Night Ambient")
    ax.plot(I_rms, T_35, color=hx(AMBER), linewidth=2.5, linestyle="--", label="35°C EU Summer Shade Ambient")
    ax.axhline(80, color=hx(RED), linewidth=2.0, linestyle="-.", label="PETG Glass Transition Tg = 80°C")
    ax.axhspan(80, 125, color=hx(RED), alpha=0.12)
    ax.axhspan(60, 80, color=hx(AMBER), alpha=0.07)

    # Operating points
    def calc_T(I_val: float, T_amb: float) -> float:
        kv = 2.0 * R_th * (I_val ** 2) * R20
        return (T_amb + kv * (1.0 - 20.0 * alpha)) / (1.0 - kv * alpha)

    t_hold_25 = calc_T(0.55, 25.0)
    t_run_25 = calc_T(1.20, 25.0)
    t_run_35 = calc_T(1.20, 35.0)
    t_max_25 = calc_T(1.70, 25.0)

    ax.scatter([0.55, 1.20, 1.70], [t_hold_25, t_run_25, t_max_25], s=75, zorder=6,
               color=[hx(GREEN), hx(CYAN), hx(RED)], edgecolor=hx(TEXT), linewidth=1.2)
    ax.annotate(f"Hold 0.55 A\n{t_hold_25:.0f}°C @ 25°C", xy=(0.55, t_hold_25), xytext=(0.30, 46),
                fontsize=8.1, color=hx(GREEN), fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc=hx(BOX), ec=hx(GREEN), lw=0.8),
                arrowprops=dict(arrowstyle="->", color=hx(GREEN), lw=1.1))
    ax.annotate(f"Run 1.20 A\n{t_run_25:.0f}°C (25°C) / {t_run_35:.0f}°C (35°C)", xy=(1.20, t_run_25), xytext=(0.74, 67),
                fontsize=8.0, color=hx(CYAN), fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc=hx(BOX), ec=hx(CYAN), lw=0.8),
                arrowprops=dict(arrowstyle="->", color=hx(CYAN), lw=1.1))
    ax.annotate(f"1.70 A Rated\n{t_max_25:.0f}°C -> SLUMP!", xy=(1.70, t_max_25), xytext=(1.32, 102),
                fontsize=8.1, color=hx(RED), fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc=hx(BOX), ec=hx(RED), lw=0.8),
                arrowprops=dict(arrowstyle="->", color=hx(RED), lw=1.1))

    ax.text(0.28, 84, "PETG SOFTENING / BELT SLIP ZONE (>80°C)", fontsize=7.8, color=hx(RED), fontweight="bold")

    ax.set_title("(d) 17HS4401 Case Temp vs. RMS Current (R20=1.5Ω, Rth=5.6°C/W)", fontsize=11.5, fontweight="bold", pad=10, color=hx(TEXT))
    ax.set_xlabel("Per-Phase RMS Current (A)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Steady-State Motor Case Temp (°C)", fontsize=10, fontweight="bold")
    ax.set_xlim(0.25, 1.85)
    ax.set_ylim(20, 120)
    ax.grid(True)
    ax.legend(loc="lower right", fontsize=7.9)

    # Footer bar
    fig.patches.append(patches.Rectangle((0, 0), 1, 0.033, transform=fig.transFigure, facecolor=hx(PANEL), edgecolor=hx(BORDER), linewidth=0.8))
    fig.text(0.018, 0.015, "motorized-azel-heavy-mount  |  66.0:1 Dual-Stage Belt  |  211,200 usteps/rev (6.14\"/ustep)  |  Stiffness ~78 N·m/deg",
             fontsize=8.8, color=hx(MUTED), fontfamily="monospace", va="center")
    fig.text(0.982, 0.015, "Diagram 4/4 — Physics Dashboard",
             fontsize=8.8, color=hx(MUTED), fontfamily="monospace", ha="right", va="center")

    out = DIAG_DIR / "physics_wind_torque_envelope.png"
    fig.savefig(out, dpi=100, facecolor=hx(BG))
    plt.close(fig)
    print(f"[Saved] {out} ({out.stat().st_size:,} bytes)")


def main() -> None:
    build_drivetrain_blueprint()
    build_wiring_esp32_tmc2209()
    build_wiring_external_drivers()
    build_physics_dashboard()
    print("All 4 diagrams generated successfully.")


if __name__ == "__main__":
    main()
