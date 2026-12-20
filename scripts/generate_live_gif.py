#!/usr/bin/env python3
"""Generate live animated Az/El tracking telemetry GIF (media/azel_live_tracking.gif).

Simulates a realistic METEOR-M2-4 85-deg overhead LEO pass on the 66.0:1 Dual-Stage
Heavy-Duty Az/El Mount:
  - Left panel : Polar Skyplot with predicted pass arc, live trail & wind-stow ring
  - Top-right  : Real-time Az/El & 17HS4401 motor revolution curves
  - Mid-right  : Real CAD render thumbnails (1.0m Dish / Meade 70 / Exploded)
  - Bot-right  : Live telemetry HUD (Az, El, microsteps, dynamic torque margin)
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RENDERS = ROOT / "media" / "renders"
OUT_GIF = ROOT / "media" / "azel_live_tracking.gif"


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cand = Path("C:/Windows/Fonts") / name
    if cand.exists():
        return ImageFont.truetype(str(cand), size)
    return ImageFont.load_default()


def generate_leo_pass(n_frames: int = 80, max_el_deg: float = 85.0):
    """Exact great-circle unit-sphere LEO satellite pass peaking at max_el_deg."""
    az0 = math.radians(196.0)  # AOS south-southwest
    az1 = math.radians(16.0)   # LOS north-northeast
    # Build pass across symmetric angle phi in [-90, +90] rotated by TCA azimuth
    tca_az = math.radians(106.0)
    el_max = math.radians(max_el_deg)

    u_tca = np.array([
        math.cos(el_max) * math.sin(tca_az),
        math.cos(el_max) * math.cos(tca_az),
        math.sin(el_max),
    ])
    # Along-track tangent orthogonal to u_tca in horizontal plane
    u_dir = np.array([math.sin(az1 - az0 * 0.0) * 0.0, 0.0, 0.0])
    u_dir = np.array([math.cos(tca_az), -math.sin(tca_az), 0.0])
    # Ensure AOS is ~SSW (y < 0)
    if np.dot(u_dir, np.array([0.0, 1.0, 0.0])) < 0:
        u_dir = -u_dir

    # Compute horizon crossing angles
    ts = np.linspace(-math.pi / 2.0 + 0.04, math.pi / 2.0 - 0.04, n_frames)
    az_list, el_list = [], []
    for t in ts:
        v = math.cos(t) * u_tca + math.sin(t) * u_dir
        v = v / np.linalg.norm(v)
        el = math.degrees(math.asin(max(0.0, min(1.0, float(v[2])))))
        az = math.degrees(math.atan2(float(v[0]), float(v[1]))) % 360.0
        az_list.append(az)
        el_list.append(el)

    return np.array(az_list), np.array(el_list)


def build_gif() -> None:
    W, H = 960, 510
    PX, PY, PW, PH = 14, 48, 434, 448  # Polar skyplot panel
    GX, GY, GW, GH = 462, 48, 484, 178  # Az/El chart
    FX, FY, FW, FH = 462, 238, 484, 158  # Real CAD render thumbnails
    HX, HY, HW, HH = 462, 408, 484, 88  # Live telemetry HUD

    f_hdr = load_font("segoeuib.ttf", 16)
    f_sub = load_font("segoeuib.ttf", 11)
    f_mono = load_font("consolab.ttf", 13)
    f_sm = load_font("consola.ttf", 11)
    f_xs = load_font("consola.ttf", 10)

    def prep_thumb(path: Path, tw: int = 148, th: int = 114) -> Image.Image:
        im = Image.open(path).convert("RGB")
        # Crop whitespace gently for crisp framing on dark card
        w, h = im.size
        c = im.crop((int(w * 0.14), int(h * 0.04), int(w * 0.86), int(h * 0.96)))
        return c.resize((tw, th), Image.Resampling.LANCZOS)

    thumbs = [
        ("1.0 m DISH · HEAVY PIER", "66:1 · 30205 · <=40 km/h", (56, 189, 248), prep_thumb(RENDERS / "hero_dish_1m_pier_iso.png")),
        ("MEADE 70 · v2.1 DECK", "Plug-on Adapter A (<=5 kg)", (251, 191, 36), prep_thumb(RENDERS / "hero_meade70_tripod_iso.png")),
        ("EXPLODED PETG STACK", "18 Ender 3 V2 STLs", (74, 222, 128), prep_thumb(RENDERS / "hero_exploded_assembly.png")),
    ]

    az_arr, el_arr = generate_leo_pass(n_frames=76, max_el_deg=85.0)
    # Unwrap azimuth around 0 for smooth curve plotting
    az_unwrapped = np.unwrap(np.radians(az_arr))
    az_unwrapped = np.degrees(az_unwrapped)
    # Shift to keep near [-180, 180]
    az_plot = az_unwrapped - np.round(np.mean(az_unwrapped) / 360.0) * 360.0

    # Pre-render static dark frame
    base = Image.new("RGBA", (W, H), (11, 15, 23, 255))
    sd = ImageDraw.Draw(base)
    sd.rectangle([0, 0, W, 38], fill=(16, 24, 39, 255))
    sd.line([(0, 38), (W, 38)], fill=(45, 62, 88, 255), width=1)
    sd.ellipse([14, 14, 24, 24], fill=(56, 189, 248, 255))
    sd.text((32, 9), "HEAVY-DUTY 66:1 AZ/EL MOUNT · METEOR-M2-4 85° PASS TELEMETRY", fill=(241, 245, 249, 255), font=f_hdr)

    for rx, ry, rw, rh in [(PX, PY, PW, PH), (GX, GY, GW, GH), (FX, FY, FW, FH), (HX, HY, HW, HH)]:
        sd.rounded_rectangle([rx, ry, rx + rw, ry + rh], radius=9, fill=(16, 24, 39, 255), outline=(45, 62, 88, 255), width=1)

    sd.text((PX + 12, PY + 8), "POLAR SKYPLOT · 360° AZ × 0°–90° EL (ZENITH CENTER)", fill=(125, 211, 252, 255), font=f_sm)
    sd.text((GX + 12, GY + 8), "LIVE KINEMATICS: AZIMUTH (CYAN) · ELEVATION (AMBER) · 66.0:1", fill=(125, 211, 252, 255), font=f_sm)
    sd.text((FX + 12, FY + 8), "MODULAR CONFIGURATION GALLERY (UNIVERSAL Ø162 mm 6×M8 FLANGE)", fill=(134, 239, 172, 255), font=f_sm)

    # Draw static polar grid
    pcx, pcy = PX + PW / 2, PY + PH / 2 + 12
    pr_max = 172.0

    def sky_xy(az_deg: float, el_deg: float) -> tuple[float, float]:
        r = pr_max * (90.0 - el_deg) / 90.0
        a = math.radians(az_deg)
        return pcx + r * math.sin(a), pcy - r * math.cos(a)

    for el_ring in (0, 30, 60):
        rr = pr_max * (90.0 - el_ring) / 90.0
        col = (66, 86, 118, 255) if el_ring == 0 else (35, 48, 69, 255)
        sd.ellipse([pcx - rr, pcy - rr, pcx + rr, pcy + rr], outline=col, width=2 if el_ring == 0 else 1)
        sd.text((pcx + 4, pcy - rr + 2), f"{el_ring}°", fill=(100, 116, 139, 255), font=f_xs)

    for a_deg, lbl in [(0, "N"), (90, "E"), (180, "S"), (270, "W")]:
        x1, y1 = sky_xy(a_deg, 0)
        sd.line([(pcx, pcy), (x1, y1)], fill=(35, 48, 69, 255), width=1)
        lx, ly = sky_xy(a_deg, -9.0)
        sd.text((lx - 4, ly - 6), lbl, fill=(148, 163, 184, 255), font=f_sub)

    # Full predicted pass arc (dashed look via dots)
    pass_pts = [sky_xy(float(az_arr[i]), float(el_arr[i])) for i in range(len(az_arr))]
    for i in range(0, len(pass_pts) - 1, 2):
        sd.line([pass_pts[i], pass_pts[i + 1]], fill=(56, 189, 248, 110), width=2)

    # Pre-draw thumbnails onto static frame (we'll highlight active card per frame)
    thumb_boxes = []
    tx0 = FX + 12
    for idx, (title, sub, accent, t_im) in enumerate(thumbs):
        bx = tx0 + idx * 156
        by = FY + 30
        thumb_boxes.append((bx, by, 148, 114, title, sub, accent))
        base.paste(t_im, (bx, by))

    # Chart bounds
    cx0, cy0, cw, ch = GX + 42, GY + 34, GW - 62, GH - 58
    sd.rectangle([cx0, cy0, cx0 + cw, cy0 + ch], fill=(11, 16, 26, 255), outline=(38, 52, 74, 255), width=1)
    for frac in (0.25, 0.5, 0.75):
        gy = cy0 + ch * frac
        sd.line([(cx0, gy), (cx0 + cw, gy)], fill=(28, 39, 57, 255), width=1)

    n = len(az_arr)
    az_min, az_max = float(az_plot.min()) - 10.0, float(az_plot.max()) + 10.0

    def chart_xy_el(i: int, el: float) -> tuple[float, float]:
        return cx0 + (i / (n - 1)) * cw, cy0 + ch * (1.0 - el / 95.0)

    def chart_xy_az(i: int, az: float) -> tuple[float, float]:
        return cx0 + (i / (n - 1)) * cw, cy0 + ch * (1.0 - (az - az_min) / (az_max - az_min))

    el_curve = [chart_xy_el(i, float(el_arr[i])) for i in range(n)]
    az_curve = [chart_xy_az(i, float(az_plot[i])) for i in range(n)]
    sd.line(el_curve, fill=(251, 191, 36, 70), width=2)
    sd.line(az_curve, fill=(56, 189, 248, 70), width=2)

    frames: list[Image.Image] = []
    for i in range(n):
        fr = base.copy()
        d = ImageDraw.Draw(fr)

        cur_az = float(az_arr[i])
        cur_el = float(el_arr[i])
        cur_az_p = float(az_plot[i])
        usteps_az = int(round(cur_az_p * 586.6667))
        usteps_el = int(round(cur_el * 586.6667))
        motor_rev_el = cur_el * 66.0 / 360.0
        # Simulated breeze oscillating gently around 24 km/h
        wind_kmh = 22.0 + 6.0 * math.sin(i * 0.25)
        q = 0.5 * 1.225 * (wind_kmh / 3.6) ** 2
        wind_torque = q * (math.pi * 0.5 ** 2) * 1.4 * 0.12

        # Active skyplot trail
        if i > 0:
            d.line(pass_pts[: i + 1], fill=(56, 189, 248, 255), width=3)

        # AOS / LOS markers
        ax0, ay0 = pass_pts[0]
        lx0, ly0 = pass_pts[-1]
        d.ellipse([ax0 - 4, ay0 - 4, ax0 + 4, ay0 + 4], fill=(74, 222, 128, 255))
        d.ellipse([lx0 - 4, ly0 - 4, lx0 + 4, ly0 + 4], fill=(248, 113, 113, 255))

        # Live satellite & mount reticle
        sx, sy = pass_pts[i]
        d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], outline=(251, 191, 36, 200), width=2)
        d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(251, 191, 36, 255))

        # Subtle small azimuth indicator vector from zenith
        d.line([(pcx, pcy), (sx, sy)], fill=(251, 191, 36, 95), width=1)
        d.text((PX + 14, PY + PH - 22), "AOS (GREEN)  ·  TCA 85.0°  ·  LOS (RED)", fill=(148, 163, 184, 255), font=f_xs)

        # Progress curves
        if i > 0:
            d.line(az_curve[: i + 1], fill=(56, 189, 248, 255), width=2)
            d.line(el_curve[: i + 1], fill=(251, 191, 36, 255), width=2)
        gx_az, gy_az = az_curve[i]
        gx_el, gy_el = el_curve[i]
        d.line([(gx_az, cy0), (gx_az, cy0 + ch)], fill=(148, 163, 184, 90), width=1)
        d.ellipse([gx_az - 4, gy_az - 4, gx_az + 4, gy_az + 4], fill=(56, 189, 248, 255))
        d.ellipse([gx_el - 4, gy_el - 4, gx_el + 4, gy_el + 4], fill=(251, 191, 36, 255))
        d.text((cx0 - 34, cy0 - 2), "90°", fill=(148, 163, 184, 255), font=f_xs)
        d.text((cx0 - 28, cy0 + ch - 10), "0°", fill=(148, 163, 184, 255), font=f_xs)
        d.text((cx0 + 6, cy0 + ch + 5), "AOS", fill=(74, 222, 128, 255), font=f_xs)
        d.text((cx0 + cw / 2 - 10, cy0 + ch + 5), "TCA", fill=(251, 191, 36, 255), font=f_xs)
        d.text((cx0 + cw - 20, cy0 + ch + 5), "LOS", fill=(248, 113, 113, 255), font=f_xs)

        # Highlight rotating gallery card
        active_card = (i * 3) // n
        for idx, (bx, by, bw, bh, title, sub, accent) in enumerate(thumb_boxes):
            outline = accent if idx == active_card else (45, 62, 88, 255)
            d.rectangle([bx - 1, by - 1, bx + bw + 1, by + bh + 1], outline=outline, width=2 if idx == active_card else 1)
            d.rectangle([bx, by + bh - 24, bx + bw, by + bh], fill=(10, 14, 23, 215))
            d.text((bx + 5, by + bh - 20), title, fill=accent if idx == active_card else (203, 213, 225, 255), font=f_xs)
            d.text((bx + 5, by + bh - 9), sub, fill=(148, 163, 184, 255), font=f_xs)

        # Telemetry HUD
        d.text((HX + 14, HY + 12), f"AZ {cur_az:6.2f}°", fill=(56, 189, 248, 255), font=f_mono)
        d.text((HX + 132, HY + 12), f"EL {cur_el:5.2f}°", fill=(251, 191, 36, 255), font=f_mono)
        d.text((HX + 242, HY + 12), f"WIND {wind_kmh:4.1f} km/h", fill=(148, 163, 184, 255), font=f_mono)
        d.text((HX + 372, HY + 12), f"T {wind_torque:4.2f} N·m", fill=(74, 222, 128, 255), font=f_mono)

        d.text((HX + 14, HY + 38), f"17HS4401: {usteps_az:+7d} / {usteps_el:+6d} usteps (1/16)", fill=(226, 232, 240, 255), font=f_sm)
        d.text((HX + 14, HY + 58), f"EL Motor: {motor_rev_el:5.2f} rev  |  Res: 6.14\"/ustep  |  Hold: 0.55A / Run: 1.20A", fill=(148, 163, 184, 255), font=f_xs)

        # Torque margin bar
        bar_x, bar_y, bar_w, bar_h = HX + 356, HY + 42, 114, 12
        d.rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + bar_h], fill=(30, 41, 59, 255), outline=(56, 68, 86, 255))
        fill_frac = min(1.0, wind_torque / 17.8)
        d.rectangle([bar_x + 1, bar_y + 1, bar_x + 1 + int((bar_w - 2) * fill_frac), bar_y + bar_h - 1], fill=(74, 222, 128, 255))
        d.text((bar_x, bar_y + 16), f"Dyn Margin {(1 - fill_frac) * 100:4.1f}%", fill=(134, 239, 172, 255), font=f_xs)

        frames.append(fr.convert("P", palette=Image.Palette.ADAPTIVE, colors=192))

    frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=frames[1:],
        duration=85,
        loop=0,
        optimize=True,
    )
    print(f"Saved {OUT_GIF} ({OUT_GIF.stat().st_size / 1024:.1f} KB, {len(frames)} frames)")


if __name__ == "__main__":
    build_gif()
