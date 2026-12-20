#!/usr/bin/env python3
"""v3.0 EXHAUSTIVE All-Part 3D Volumetric Collision Audit (trimesh + manifold3d)
& Anisotropic PETG Structural Safety Factor Dashboard.

Tests EVERY moving Elevation component across El in [0, 15, 30, 45, 60, 75, 82, 90]°:
  - el_cradle_petg_local vs cheeks, drive_cradle, belts, motor, hardware, turret_deck
  - payload_vixen_saddle_local + payload_telescope_meade70_local vs ALL turret/az parts
  - payload_dish_bracket_local + payload_dish_1m_local vs ALL turret/az/pier/elec parts
  - el_counterweights_local vs cheeks, turret_deck, az_drive_pod, pier
  - Az 360° sweep (turret_deck vs az_drive_pod)
  - All stationary & belt-corridor pairs
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "docs" / "models"
OUT_PNG = ROOT / "media" / "diagrams" / "structural_collision_verification.png"

EL_Z = 298.0  # v3.0 Under-Axis Symmetric A-Frame pivot height (mm)


def load_mesh(name: str) -> trimesh.Trimesh:
    m = trimesh.load_mesh(MODELS_DIR / name, force="mesh")
    m.process(validate=True)
    return m


def rot_z(deg: float) -> np.ndarray:
    return trimesh.transformations.rotation_matrix(math.radians(deg), [0, 0, 1])


def rot_x(deg: float) -> np.ndarray:
    return trimesh.transformations.rotation_matrix(math.radians(deg), [1, 0, 0])


def trans(x: float, y: float, z: float) -> np.ndarray:
    return trimesh.transformations.translation_matrix([x, y, z])


def aabb_overlap(a: trimesh.Trimesh, b: trimesh.Trimesh, margin: float = 0.05) -> bool:
    return bool(
        (a.bounds[0][0] <= b.bounds[1][0] + margin and a.bounds[1][0] >= b.bounds[0][0] - margin)
        and (a.bounds[0][1] <= b.bounds[1][1] + margin and a.bounds[1][1] >= b.bounds[0][1] - margin)
        and (a.bounds[0][2] <= b.bounds[1][2] + margin and a.bounds[1][2] >= b.bounds[0][2] - margin)
    )


def vol_inter(a: trimesh.Trimesh, b: trimesh.Trimesh) -> tuple[float, str, list | None]:
    if not aabb_overlap(a, b):
        return 0.0, "no_aabb", None
    try:
        inter = trimesh.boolean.intersection([a, b], engine="manifold")
        if inter is None or len(inter.faces) == 0:
            return 0.0, "empty", None
        v = max(0.0, float(abs(inter.volume)))
        bb = inter.bounds.round(2).tolist() if v > 0.1 else None
        return v, "manifold", bb
    except Exception as exc:
        return -1.0, f"err:{exc}", None


def run_audit() -> tuple[list[dict], list[dict]]:
    names = [
        "az_housing_petg.stl",
        "az_drive_pod_petg.stl",
        "az_motor_nema17.stl",
        "az_belts_rubber.stl",
        "az_bull_pulley_petg.stl",
        "az_turret_deck_petg.stl",
        "el_yoke_cheeks_petg.stl",
        "el_rear_brace_petg.stl",
        "el_motor_nema17.stl",
        "el_belts_rubber.stl",
        "el_drive_hardware_steel.stl",
        "el_bull_pulley_local.stl",
        "el_cradle_petg_local.stl",
        "el_counterweights_local.stl",
        "payload_vixen_saddle_local.stl",
        "payload_telescope_meade70_local.stl",
        "payload_dish_bracket_local.stl",
        "payload_dish_1m_local.stl",
        "base_heavy_pier_steel.stl",
        "base_meade_tripod_black.stl",
        "base_meade_v2_adapter.stl",
        "base_adapter_meade_sub.stl",
        "electronics_box_petg.stl",
    ]
    M = {n: load_mesh(n) for n in names}
    print(f"Loaded {len(M)} PBR STLs (all watertight: {all(m.is_watertight for m in M.values())})")
    for n, m in M.items():
        if not m.is_watertight:
            print(f"  [NON-WT] {n}")

    checks: list[dict] = []

    def chk(label: str, group: str, a: trimesh.Trimesh, b: trimesh.Trimesh, allow: float = 0.5) -> float:
        v, meth, bb = vol_inter(a, b)
        st = "PASS" if (0.0 <= v <= allow) else "FAIL"
        checks.append({"label": label, "group": group, "vol": v, "status": st, "bb": bb})
        if st == "FAIL":
            print(f"  [FAIL] {label:58s} vol={v:8.2f} mm3  bbox={bb}")
        return v

    print("\n=== 1. STATIONARY, DRIVE CORRIDORS & 360° AZ SWEEP ===")
    for lbl, a, b in [
        ("Az Motor vs Az Drive Pod", M["az_motor_nema17.stl"], M["az_drive_pod_petg.stl"]),
        ("Az Belts vs Az Base Housing", M["az_belts_rubber.stl"], M["az_housing_petg.stl"]),
        ("Az Belts vs Az Drive Pod", M["az_belts_rubber.stl"], M["az_drive_pod_petg.stl"]),
        ("Az Bull Pulley vs Az Base Housing", M["az_bull_pulley_petg.stl"], M["az_housing_petg.stl"]),
        ("El Belts vs El Drive Cradle (11)", M["el_belts_rubber.stl"], M["el_rear_brace_petg.stl"]),
        ("El Belts vs El Yoke Cheeks", M["el_belts_rubber.stl"], M["el_yoke_cheeks_petg.stl"]),
        ("El Motor vs El Drive Cradle (11)", M["el_motor_nema17.stl"], M["el_rear_brace_petg.stl"]),
        ("El Motor vs El Turret Deck", M["el_motor_nema17.stl"], M["az_turret_deck_petg.stl"]),
        ("El Bull Pulley vs El Cradle (local)", M["el_bull_pulley_local.stl"], M["el_cradle_petg_local.stl"]),
        ("El Bull Pulley vs El Yoke Cheeks", M["el_bull_pulley_local.stl"].copy().apply_transform(trans(0, 0, EL_Z)), M["el_yoke_cheeks_petg.stl"]),
        ("El Drive Hardware vs El Drive Cradle (11)", M["el_drive_hardware_steel.stl"], M["el_rear_brace_petg.stl"]),
        ("Meade v3 Base vs Az Base Housing (04)", M["base_meade_v2_adapter.stl"], M["az_housing_petg.stl"]),
        ("Meade v3 Base vs Az Drive Pod (05)", M["base_meade_v2_adapter.stl"], M["az_drive_pod_petg.stl"]),
        ("Meade v3 Base vs Meade Tripod Hub", M["base_meade_v2_adapter.stl"], M["base_meade_tripod_black.stl"]),
        ("Meade v3 Hardware vs Az Base Housing (04)", M["base_adapter_meade_sub.stl"], M["az_housing_petg.stl"]),
        ("Meade v3 Hardware vs Meade v3 Base", M["base_adapter_meade_sub.stl"], M["base_meade_v2_adapter.stl"]),
        ("Meade v3 Hardware vs Meade Tripod Hub", M["base_adapter_meade_sub.stl"], M["base_meade_tripod_black.stl"]),
        ("Meade v3 Tripod Hub vs Az Drive Pod (05)", M["base_meade_tripod_black.stl"], M["az_drive_pod_petg.stl"]),
    ]:
        v = chk(lbl, "Static/Drive", a, b)
        if v <= 0.5:
            print(f"  [PASS] {lbl:58s} vol={v:6.2f} mm3")

    for az in (0, 30, 60, 90, 135, 180):
        td = M["az_turret_deck_petg.stl"].copy().apply_transform(rot_z(az))
        v = chk(f"Turret Deck vs Az Pod (Az={az}°)", "Az 360°", td, M["az_drive_pod_petg.stl"])
        if v <= 0.5:
            print(f"  [PASS] Turret Deck vs Az Pod (Az={az:3d}°)                         vol={v:6.2f} mm3")
        vm = chk(f"Turret Deck vs Meade v3 Base (Az={az}°)", "Az 360°", td, M["base_meade_v2_adapter.stl"])
        if vm <= 0.5:
            print(f"  [PASS] Turret Deck vs Meade v3 Base (Az={az:3d}°)                    vol={vm:6.2f} mm3")

    print("\n=== 2. EXHAUSTIVE ALL-PART ELEVATION SWEEP (El = 0°..90°, Az = 0°) ===")
    els = [0, 15, 30, 45, 60, 75, 82, 90]
    row_names = ["El Cradle (12)", "Vixen + Meade 70", "Dish Brkt + 1.0m", "Counterweights (15)"]
    mat = np.zeros((len(row_names), len(els)))

    turret_targets = [
        ("cheeks", M["el_yoke_cheeks_petg.stl"]),
        ("drive_11", M["el_rear_brace_petg.stl"]),
        ("el_belts", M["el_belts_rubber.stl"]),
        ("el_motor", M["el_motor_nema17.stl"]),
        ("turret", M["az_turret_deck_petg.stl"]),
        ("az_pod", M["az_drive_pod_petg.stl"]),
    ]
    dish_extra_targets = [
        ("pier", M["base_heavy_pier_steel.stl"]),
        ("elec_box", M["electronics_box_petg.stl"]),
    ]

    for j, el in enumerate(els):
        tf = trans(0, 0, EL_Z) @ rot_x(el)
        cradle = M["el_cradle_petg_local.stl"].copy().apply_transform(tf)
        vixen = M["payload_vixen_saddle_local.stl"].copy().apply_transform(tf)
        tele = M["payload_telescope_meade70_local.stl"].copy().apply_transform(tf)
        dbrkt = M["payload_dish_bracket_local.stl"].copy().apply_transform(tf)
        dish = M["payload_dish_1m_local.stl"].copy().apply_transform(tf)
        cw = M["el_counterweights_local.stl"].copy().apply_transform(tf)

        # Row 0: Cradle vs ALL turret/drive/belt/cheek parts
        v0 = max(chk(f"Cradle vs {tn} @ El={el}°", "El Sweep", cradle, tb) for tn, tb in turret_targets)
        # Also cradle vs el_drive_hardware_steel (96T/16T)
        v0 = max(v0, chk(f"Cradle vs el_hw @ El={el}°", "El Sweep", cradle, M["el_drive_hardware_steel.stl"]))
        mat[0, j] = v0

        # Row 1: Vixen + Meade 70 vs ALL turret/drive/belt/cheek/az_pod parts
        v1 = 0.0
        for pn, pm in [("Vixen", vixen), ("Meade70", tele)]:
            for tn, tb in turret_targets:
                v1 = max(v1, chk(f"{pn} vs {tn} @ El={el}°", "El Sweep", pm, tb))
            v1 = max(v1, chk(f"{pn} vs el_hw @ El={el}°", "El Sweep", pm, M["el_drive_hardware_steel.stl"]))
        mat[1, j] = v1

        # Row 2: Dish Bracket + 1.0 m Dish vs ALL turret/drive/pier/elec parts
        v2 = 0.0
        for pn, pm in [("DishBrkt", dbrkt), ("Dish1m", dish)]:
            for tn, tb in turret_targets + dish_extra_targets:
                v2 = max(v2, chk(f"{pn} vs {tn} @ El={el}°", "El Sweep", pm, tb))
            v2 = max(v2, chk(f"{pn} vs el_hw @ El={el}°", "El Sweep", pm, M["el_drive_hardware_steel.stl"]))
        mat[2, j] = v2

        # Row 3: Counterweights vs cheeks, turret, az_pod, pier
        v3 = max(chk(f"CW vs {tn} @ El={el}°", "El Sweep", cw, tb)
                 for tn, tb in [("cheeks", M["el_yoke_cheeks_petg.stl"]),
                                ("turret", M["az_turret_deck_petg.stl"]),
                                ("az_pod", M["az_drive_pod_petg.stl"]),
                                ("meade_v3", M["base_meade_v2_adapter.stl"]),
                                ("pier", M["base_heavy_pier_steel.stl"])])
        mat[3, j] = v3

        print(f"  El={el:2d}°  cradle={v0:6.2f}  vixen+tele={v1:6.2f}  dish={v2:6.2f}  cw={v3:6.2f} mm3")

    print("\n=== 3. AZIMUTH x ELEVATION CORNERS (Az in [45, 90, 180] x El in [0, 90]) ===")
    for az in (45, 90, 180):
        t_az = rot_z(az)
        for el in (0, 90):
            tf = t_az @ trans(0, 0, EL_Z) @ rot_x(el)
            cw = M["el_counterweights_local.stl"].copy().apply_transform(tf)
            dish = M["payload_dish_1m_local.stl"].copy().apply_transform(tf)
            vc = max(chk(f"CW vs az_pod Az={az} El={el}", "Az×El", cw, M["az_drive_pod_petg.stl"]),
                     chk(f"CW vs pier Az={az} El={el}", "Az×El", cw, M["base_heavy_pier_steel.stl"]))
            vd = max(chk(f"Dish vs az_pod Az={az} El={el}", "Az×El", dish, M["az_drive_pod_petg.stl"]),
                     chk(f"Dish vs pier Az={az} El={el}", "Az×El", dish, M["base_heavy_pier_steel.stl"]),
                     chk(f"Dish vs elec Az={az} El={el}", "Az×El", dish, M["electronics_box_petg.stl"]))
            print(f"  Az={az:3d}° El={el:2d}°  cw={vc:6.2f}  dish={vd:6.2f} mm3")

    # === 4. Anisotropic PETG Structural Safety Factors ===
    def wind_f(v_kmh: float) -> float:
        return 0.5 * 1.225 * (v_kmh / 3.6) ** 2 * (math.pi * 0.5 ** 2) * 1.4

    F40, F50 = wind_f(40.0), wind_f(50.0)
    M40, M50 = F40 * 0.12, F50 * 0.14
    fos_data = [
        {"part": "09/10 A-Frame Cheeks\n(XY Bending)", "fos40": 45.0 / ((F40 * 170.0 + 14.0 * 9.81 * 50.0) / 51200.0), "fos50": 45.0 / ((F50 * 170.0 + 14.0 * 9.81 * 50.0) / 51200.0)},
        {"part": "12 El Cradle Deck\n(14 mm PETG)", "fos40": 45.0 / ((M40 * 1000.0 * 0.35 + 10.0 * 9.81 * 20.0) / (104.0 * 14.0 ** 2 / 6.0)), "fos50": 45.0 / ((M50 * 1000.0 * 0.35 + 10.0 * 9.81 * 20.0) / (104.0 * 14.0 ** 2 / 6.0))},
        {"part": "06 176T HTD-3M\n(Tooth Shear)", "fos40": 18.0 / ((M40 / 0.08403) / (30.0 * 15.0 * 1.5)), "fos50": 18.0 / ((M50 / 0.08403) / (30.0 * 15.0 * 1.5))},
        {"part": "15 CW Arm Hub\n(20×38 mm XY)", "fos40": 45.0 / ((2.5 * 9.81 * 112.0 * 1.2) / (20.0 * 38.0 ** 2 / 6.0)), "fos50": 45.0 / ((2.5 * 9.81 * 112.0 * 1.8) / (20.0 * 38.0 ** 2 / 6.0))},
        {"part": "14 Dish Bracket\n(Z Interlayer)", "fos40": 28.0 / ((M40 * 1000.0 * 0.5) / (60.0 * 12.0 ** 2 / 6.0 * 2.5)), "fos50": 28.0 / ((M50 * 1000.0 * 0.5) / (60.0 * 12.0 ** 2 / 6.0 * 2.5))},
        {"part": "04 Az Shoulder\n(Compression)", "fos40": 50.0 / ((2500.0 + F40 * 2.5) / (math.pi * (74.0 ** 2 - 52.15 ** 2) / 4.0)), "fos50": 50.0 / ((2500.0 + F50 * 3.0) / (math.pi * (74.0 ** 2 - 52.15 ** 2) / 4.0))},
    ]

    n_pass = sum(1 for c in checks if c["status"] == "PASS")
    print(f"\n=== SUMMARY: {n_pass} / {len(checks)} ALL-PART CHECKS PASSED ===")
    render_dashboard(mat, row_names, els, fos_data, checks)
    return checks, fos_data


def render_dashboard(mat: np.ndarray, row_names: list[str], els: list[int],
                     fos_data: list[dict], checks: list[dict]) -> None:
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "figure.facecolor": "#0d1117", "axes.facecolor": "#161b22",
        "axes.edgecolor": "#30363d", "axes.labelcolor": "#e6edf3",
        "text.color": "#e6edf3", "xtick.color": "#9da7b3", "ytick.color": "#9da7b3",
        "grid.color": "#262c36", "font.family": "DejaVu Sans",
    })
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 9.4), dpi=100, gridspec_kw={"width_ratios": [1.18, 1.05]})
    fig.subplots_adjust(left=0.11, right=0.96, top=0.72, bottom=0.13, wspace=0.40)

    n_pass = sum(1 for c in checks if c["status"] == "PASS")
    n_tot = len(checks)
    badge_col = "#22c55e" if n_pass == n_tot else "#ef4444"

    fig.text(0.035, 0.935, "v3.0 Exhaustive All-Part 0°–90° Boolean Audit & PETG Structural FoS",
             fontsize=19.5, fontweight="bold", color="#f0f6fc")
    fig.text(0.035, 0.892,
             f"Under-Axis A-Frame Yoke (Z_el=298 mm) | {n_pass}/{n_tot} trimesh/manifold3d Checks | Closed-Form FoS",
             fontsize=11.5, color="#8b949e")
    fig.text(0.825, 0.912, f"{n_pass}/{n_tot} ZERO-CLASH" if n_pass == n_tot else f"{n_tot - n_pass} CLASHES!",
             fontsize=11.5, fontweight="bold", color=badge_col,
             bbox=dict(boxstyle="round,pad=0.45", facecolor="#0d1117", edgecolor=badge_col, linewidth=1.8))

    vmax_plot = max(5.0, float(mat.max()))
    im = ax1.imshow(mat, cmap="RdYlGn_r", vmin=0.0, vmax=vmax_plot, aspect="auto")
    ax1.set_xticks(range(len(els)))
    ax1.set_xticklabels([f"{e}°" for e in els], fontsize=9.8)
    ax1.set_yticks(range(len(row_names)))
    ax1.set_yticklabels(row_names, fontsize=10.2)
    ax1.set_xlabel("Elevation Angle (El = 0° Horizon → 90° Zenith Stow)", fontsize=10.5)
    ax1.set_title("(a) All-Part Boolean Interference Matrix (mm³)\nvs Cheeks, Under-Axis Drive (11), Belts, Motor, Turret, Pod & Pier",
                  fontsize=11.8, fontweight="bold", pad=14, color="#f0f6fc")
    for i in range(len(row_names)):
        for j in range(len(els)):
            v = mat[i, j]
            txt = "0.0\nOK" if v <= 0.5 else f"{v:.0f}\nHIT"
            ax1.text(j, i, txt, ha="center", va="center", fontsize=8.8, fontweight="bold",
                     color="#0d1117" if v <= 0.5 else "#ffffff")
    cbar = fig.colorbar(im, ax=ax1, fraction=0.04, pad=0.03)
    cbar.set_label("Max Intersection Vol (mm³)", color="#c9d1d9")

    y = np.arange(len(fos_data))
    h = 0.34
    f40 = [min(d["fos40"], 40.0) for d in fos_data]
    f50 = [min(d["fos50"], 40.0) for d in fos_data]
    bars40 = ax2.barh(y + h / 2, f40, height=h, color="#38bdf8", edgecolor="#0d1117", label="Operating 40 km/h Wind (9.98 N·m)")
    bars50 = ax2.barh(y - h / 2, f50, height=h, color="#f59e0b", edgecolor="#0d1117", label="Peak Gust 50 km/h Survival (18.18 N·m)")
    ax2.axvline(2.5, color="#22c55e", linestyle="--", linewidth=1.6, label="Target FoS ≥ 2.5× (PETG)")
    ax2.axvline(1.0, color="#ef4444", linestyle=":", linewidth=1.6, label="Yield Limit (1.0×)")
    ax2.set_yticks(y)
    ax2.set_yticklabels([d["part"] for d in fos_data], fontsize=9.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 48)
    ax2.set_xlabel("Analytical Factor of Safety (× Yield, display capped @ 40×)", fontsize=10.2)
    ax2.set_title("(b) Anisotropic PETG Safety Factors (Closed-Form)\n4–5 Walls, 40–50% Gyroid | Print Orientation Accounted",
                  fontsize=11.8, fontweight="bold", pad=48, color="#f0f6fc")
    ax2.grid(axis="x", alpha=0.35)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), ncol=2,
               facecolor="#0d1117", edgecolor="#30363d", fontsize=8.3)
    for b, d in zip(bars40, fos_data):
        raw = d["fos40"]
        ax2.text(min(raw, 40.0) + 0.5, b.get_y() + b.get_height() / 2,
                 f"{raw:.1f}×" if raw < 40 else f"{raw:.0f}× (>40)", va="center", fontsize=8.5, color="#7dd3fc", fontweight="bold")
    for b, d in zip(bars50, fos_data):
        raw = d["fos50"]
        ax2.text(min(raw, 40.0) + 0.5, b.get_y() + b.get_height() / 2,
                 f"{raw:.1f}×" if raw < 40 else f"{raw:.0f}× (>40)", va="center", fontsize=8.5, color="#fcd34d", fontweight="bold")

    fig.text(0.035, 0.035,
             "v3.0 Under-Axis A-Frame:  Inner Cheeks ±58 mm (116 mm) vs Deck 108 mm (+4 mm/side)  |  "
             "Yoke Y=-72..+76  |  El Drive Under Axis (Y=+28, Z=167)  |  Closed-Form Bounds (ccx/gmsh not installed)",
             fontsize=9.1, color="#8b949e")
    fig.savefig(OUT_PNG, facecolor="#0d1117")
    plt.close(fig)
    print(f"Saved -> {OUT_PNG}")


if __name__ == "__main__":
    checks, _ = run_audit()
    sys.exit(1 if any(c["status"] == "FAIL" for c in checks) else 0)
