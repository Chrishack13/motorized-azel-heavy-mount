"""Single source of truth for Motorized Az/El Heavy Mount v4.0 (Build123d).

Exact B-Rep Zero-Slack Edition — Ender 3 V2 Printable PETG (220 x 220 x 250 mm).

Coordinate System (Assembled World Frame):
    Origin (0, 0, 0) : Center of bottom mating face of 04_az_base_housing
                       (mates flush with Meade Infinity 70 v3.1 Direct-Hub top
                        deck and Adapters 01/02)
    +X               : Right
    +Y               : Forward (boresight at Az = 0 deg, El = 0 deg)
    +Z               : Up
"""

from __future__ import annotations

import math

# ============================================================================
# Universal Bottom Flange Interface (Z = 0 .. 14 mm)
# ============================================================================
UNIV_FLANGE_OD = 162.0
UNIV_FLANGE_H = 14.0
UNIV_BOLT_BCD = 136.0
UNIV_BOLT_R = UNIV_FLANGE_OD * 0.0 + UNIV_BOLT_BCD / 2.0  # 68.0
UNIV_BOLT_D = 8.5                                         # M8 clearance
UNIV_BOLT_ANGLES = (0, 60, 120, 180, 240, 300)
UNIV_SPIGOT_D = 22.0
UNIV_SPIGOT_H = 3.0
UNIV_POCKET_D = 22.30                                     # +0.30 mm slip fit for Ø22.0 ring/spigot
UNIV_POCKET_DEPTH = 3.60

# ============================================================================
# Legacy Meade Infinity 70 v2.1 Y-Fork Adapter (assembled Z = -14 .. 0)
# ============================================================================
MEADE_PLATE_W = 128.0
MEADE_PLATE_D = 104.0
MEADE_PLATE_H = 14.0
MEADE_PLATE_R = 6.0
MEADE_M5_D = 5.4
MEADE_M5_CB_D = 10.5
MEADE_M5_CB_DEPTH = 6.5
MEADE_M6_CENTER_D = 6.8
MEADE_M6_CENTER_Y = -20.0
MEADE_M8_NUT_AF = 13.3
MEADE_M8_NUT_DEPTH = 7.2
MEADE_M5_HOLES = (
    (-52.0, -40.0), (-20.0, -40.0), (0.0, -40.0), (20.0, -40.0), (52.0, -40.0),
    (-52.0, -20.0), (-20.0, -20.0), (20.0, -20.0), (52.0, -20.0),
    (-20.0,  36.0), (0.0,   36.0),  (20.0,  36.0),
)
# Matches meade-infinity70-modular-mount v3.1 Direct-Hub top deck height
MEADE_V3_HUB_RIM_Z = -26.0

# ============================================================================
# Heavy Pier Adapter (02, assembled Z = -16 .. 0)
# ============================================================================
PIER_FLANGE_H = 16.0
PIER_M10_BCD = 148.0
PIER_M10_R = PIER_M10_BCD / 2.0                           # 74.0
PIER_M10_D = 10.5
PIER_M10_ANGLES = (30, 150, 210, 330)
PIER_M10_EAR_R = 13.5
PIER_CENTER_58_D = 16.2                                   # 5/8"-11 surveyor/pier bolt

# ============================================================================
# 50 mm Steel Mast Split Clamp (03, print x2)
# ============================================================================
MAST_PIPE_D = 50.0
MAST_CLAMP_H = 54.0
MAST_CLAMP_WALL = 12.0
MAST_CLAMP_GAP = 1.5

# ============================================================================
# Standard Bearings
# ============================================================================
# 4x 30205 Tapered Roller Bearings (NEU 30205: d=25, D=52, T=16.25, B=15.0, C=12.0)
B30205_ID = 25.0
B30205_OD = 52.0
B30205_CUP_BORE = 52.15                                   # PETG snug press-fit bore
B30205_T = 16.25
B30205_B = 15.0
B30205_C = 12.0

# 6x 608-2RS Radial Ball Bearings (4 intermediate + 2 stacked Stage-2 El idler)
B608_ID = 8.0
B608_OD = 22.0
B608_BORE = 22.20                                         # PETG press-fit pocket
B608_W = 7.0

# ============================================================================
# Steel Shafts & Tube Calibrated Fits
# ============================================================================
SHAFT_MAIN_OD = 25.0                                      # Ø25x3 seamless steel tube
SHAFT_MAIN_ID = 19.0
SHAFT_BORE_SNUG = 25.08                                   # Tight zero-rattle PETG hub bore
SHAFT_BORE_SLIP = 25.20                                   # Spacer clearance bore
SHAFT_INTER_D = 8.0                                       # Ø8 h6 chrome rod w/ D-flat
SHAFT_INTER_FLAT_CHORD = 7.20                             # 0.8 mm D-flat depth
SHAFT_INTER_BORE = 8.06                                   # Snug D-bore fit
SHAFT_INTER_LEN = 72.0
CROSS_PIN_D = 5.20                                        # M5 stainless tangential lock-bolt bore
CROSS_PIN_OFFSET = 10.20                                  # Tangential M5 lock-bolt offset (1.7 mm clear of M12 R=6.0; 2.3 mm bite into Ø25x3 tube!)

# ============================================================================
# Azimuth Straight-Bore 30205 Cartridge Stack (Z = 0 .. 128 mm)
# ============================================================================
# Straight Ø52.15 bore runs Z = 0.0 .. 75.0 (NO trapped bearings!)
AZ_BARREL_OD = 80.0
AZ_HOUSING_TOP_Z = 75.0
AZ_RETAINER_BCD_R = 30.5                                  # 4x M4 @ Ø61.0 mm
AZ_RETAINER_ANGLES = (45, 135, 225, 315)
AZ_CAP_OD = 67.6
AZ_CAP_CBORE_D = 68.0

# Bottom centering cap (04b): flush Z=0..4, inner retainer sleeve Z=4..19.25 (touches lower cup C=12 at Z=19.25!)
AZ_BOT_CAP_FLANGE_H = 4.0
# Lower 30205 cup outer face sits at Z = 19.25..31.25 (cone projects up/down: T = 16.25!)
# O-arrangement (back-to-back): cone large faces OUTWARD (lower faces DOWN, upper faces UP)
# Lower 30205: cone back at Z = 15.00, cup back at Z = 31.25 (T=16.25 -> Z=15.00..31.25)
AZ_CUP_LOW_Z0 = 15.00                                     # Lower cone face (seats on steel washer + M12 head!)
AZ_CUP_LOW_Z1 = AZ_CUP_LOW_Z0 + B30205_T                  # 31.25
# Outer cup spacer (04c): Z = 31.25 .. 59.75 (length = 28.50 mm, OD 52.00, ID 42.0)
AZ_SPACER_Z0 = AZ_CUP_LOW_Z1                              # 31.25
AZ_SPACER_Z1 = 59.75                                      # 59.75
AZ_SPACER_LEN = AZ_SPACER_Z1 - AZ_SPACER_Z0               # 28.50
# Upper 30205: cup back at Z = 59.75, cone back at Z = 76.00 (1.0 mm proud of housing top 75.0!)
AZ_CUP_HIGH_Z0 = AZ_SPACER_Z1                             # 59.75
AZ_CUP_HIGH_Z1 = AZ_CUP_HIGH_Z0 + B30205_T                # 76.00 (seats directly against Bull Pulley Z=76.0!)
# Top retainer ring (04a): Z = 72.75 .. 75.00 (2.25 mm thick, recessed into top counterbore)
AZ_TOP_RING_H = 2.25
AZ_TOP_RING_Z0 = AZ_HOUSING_TOP_Z - AZ_TOP_RING_H         # 72.75
# Upper 30205 cup open face sits at Z = AZ_CUP_HIGH_Z0 + B30205_C (71.75 for C=12, 72.75 for C=13).
# 04a inner downward retainer step closes the gap so 04 main housing stays unchanged!
AZ_TOP_CUP_Z1 = AZ_CUP_HIGH_Z0 + B30205_C                 # 71.75 (for C=12.0)
AZ_TOP_RING_STEP_H = max(0.0, AZ_TOP_RING_Z0 - AZ_TOP_CUP_Z1)  # 1.00 mm (C=12.0) / 0.0 (C=13.0)
# Az steel tube (Ø25x3): clamped between lower washer (Z=15.5) & upper turret shoulder (Z=121.0)
# Slightly recessed 0.5 mm past Z=15.0 lower cone so M12 + Belleville preloads cones cleanly!
SHAFT_AZ_Z0 = 15.50
SHAFT_AZ_LEN = 105.50                                     # Z = 15.50 .. 121.00

# Belleville Disc Springs (60Si2MnA DIN 2093 Series A: 25 x 12.2 x 1.5 mm, 4x ()() per axis)
BELLEVILLE_OD = 25.0
BELLEVILLE_ID = 12.2
BELLEVILLE_T = 1.5
BELLEVILLE_STACK_AZ_H = 7.7                               # 4x ()() preloaded (~8.2 mm free)
BELLEVILLE_STACK_EL_SIDE_H = 3.85                         # 2x () per side (4x total)
M12_AZ_BOLT_LEN = 140.0                                   # M12x140 DIN 933 Gr 8.8 (Z=12..152)
M12_EL_ROD_LEN = 282.0                                    # M12x280-285 DIN 975 Gr 8.8 (X=-141..+141)

# ============================================================================
# Dual-Stage Zero-Backlash Belt Drive (EXACT 66.0 : 1 on both axes)
# ============================================================================
# Stage 1: GT2 (p = 2.0 mm), 16T -> 96T (6.0:1), 240-2GT-6 belt
GT2_PITCH = 2.0
GT2_TOOTH_DEPTH = 0.75
GT2_SMALL_T = 16
GT2_LARGE_T = 96
GT2_DP_SMALL = GT2_SMALL_T * GT2_PITCH / math.pi          # 10.186
GT2_DP_LARGE = GT2_LARGE_T * GT2_PITCH / math.pi          # 61.115
GT2_FLANGE_OD_LARGE = 64.0
GT2_FLANGE_OD_SMALL = 16.0
GT2_BELT_W = 6.0
GT2_BELT_H = 1.38
GT2_PULLEY_BELT_H = 7.4                                   # Straight channel for 6 mm belt
GT2_BOT_FLANGE_T = 1.6
GT2_TOP_FLANGE_T = 2.6                                    # 43 deg conical ramp (0 flat ceiling!)
GT2_HUB_EXT_H = 10.0                                      # Split D-flat pinch clamp hub
GT2_TOTAL_H = GT2_BOT_FLANGE_T + GT2_PULLEY_BELT_H + GT2_TOP_FLANGE_T + GT2_HUB_EXT_H  # 21.6
C1_DIST = 58.35                                           # Exact 240-2GT-6 pitch distance

# Stage 2: HTD-3M (p = 3.0 mm), 16T -> 176T (11.0:1), 600-3M-15 belt
HTD_PITCH = 3.0
HTD_TOOTH_DEPTH = 1.17
HTD_SMALL_T = 16
HTD_LARGE_T = 176
HTD_DP_SMALL = HTD_SMALL_T * HTD_PITCH / math.pi          # 15.279
HTD_DP_LARGE = HTD_LARGE_T * HTD_PITCH / math.pi          # 168.068
HTD_FLANGE_OD_LARGE = 174.0
HTD_FLANGE_OD_SMALL = 22.0
HTD_BELT_W = 15.0
HTD_BELT_H = 2.40
HTD_BOT_FLANGE_T = 2.0
HTD_PULLEY_BELT_H = 16.0                                  # Straight channel for 15 mm belt
HTD_TOP_FLANGE_T = 4.0                                    # 44 deg conical ramp (0 flat ceiling!)
HTD_BULL_H = HTD_BOT_FLANGE_T + HTD_PULLEY_BELT_H + HTD_TOP_FLANGE_T  # 22.00
HTD_BOLT_BCD = 68.0                                       # 6x M6 torque bolt circle
HTD_BOLT_R = HTD_BOLT_BCD / 2.0                           # 34.0
HTD_BOLT_D = 6.4
HTD_BOLT_ANGLES = (0, 60, 120, 180, 240, 300)
C2_DIST_THEO = 133.47
C2_DIST_AZ = 133.80                                       # Slight preload (+0.33 mm, ±5 mm pod slot)

# ============================================================================
# NEMA 17 Stepper (17HS4401: 42 x 42 x 40 mm)
# ============================================================================
NEMA_W = 42.0
NEMA_H = 40.0
NEMA_BOLT_SPAN = 31.0
NEMA_BOSS_D = 22.0
NEMA_SHAFT_D = 5.0
NEMA_SHAFT_LEN = 22.0

# ============================================================================
# Azimuth Drive Coordinates (Dual-Pillar Pod 05 + Bolted Top Cap 05b)
# ============================================================================
AZ_BULL_Z0 = 76.00                                        # Seats directly on upper 30205 cone!
AZ_BULL_Z1 = AZ_BULL_Z0 + HTD_BULL_H                      # 98.00
AZ_HTD_BELT_Z = AZ_BULL_Z0 + HTD_BOT_FLANGE_T + HTD_PULLEY_BELT_H / 2.0  # 86.00
# Stage-1 GT2 plane at Z = 62.0 -> 96T pulley sits Z = 56.7..78.3? Wait:
# Careful! Keep 96T hub completely BELOW 16T HTD-3M teeth!
# If GT2 belt center = 56.5:
#   96T bottom flange Z = 51.2..52.8
#   96T teeth         Z = 52.8..60.2 (belt center = 56.5!)
#   96T conical top   Z = 60.2..62.8
#   96T pinch hub     Z = 62.8..72.8 (10 mm tall, ZERO interference!)
#   16T HTD-3M pinion Z = 73.5..98.5 (boss 73.5..76.5, teeth 78.0..94.0, top flange 94.0..95.5!)
#   Upper 608-2RS     Z = 96.0..103.0 (in 05b cap Z = 95.5..103.5!) -> ZERO pinion/bearing overlap!
#   Lower 608-2RS     Z = 34.0..41.0 (in 05 lower boss, opens upward!)
#   Intermediate Ø8 rod: Z = 33.0..105.0 (L = 72.0 mm exact!)
#   Wait: check NEMA 17 shaft reach for GT2 belt center = 56.5!
#     Motor Z = 14.0..54.0? Then deck Z=54..58 would hit Z=56.5 belt!
#     So mount motor inverted/lower? Even better: place motor Z = 10..50? No, shelf is Z=14.
#     Move NEMA 17 body Z = 14.0..48.0? No, 17HS4401 is 40 mm tall -> shaft tip Z = 54+22 = 76!
#     Wait: we want deck at Z=48? Can't put 40 mm motor inside Z=14..48 (only 34 mm).
#     Easy! Place 96T bottom flange Z=59.2, belt center Z=64.5? Check:
#       If GT2 belt center = 63.0:
#         NEMA 17 body Z=14..54, deck Z=54..58 (clear below 58.3!)
#         96T bottom flange Z = 57.7..59.3 (0.3 mm below 58 -> use 58.5..60.1 -> belt Z=63.8)
#         Wait! Let's invert 96T OR mount 96T with its hub pointing DOWNWARD!
#         YES!! Hub DOWNWARD on Az intermediate shaft!
#         Look at how clean that is:
#           Lower 608-2RS  Z = 34.0..41.0
#           96T pinch hub  Z = 47.0..57.0 (10 mm tall, BELOW 96T flange — total clearance!)
#           96T teeth      Z = 59.6..67.0 (GT2 belt center = 63.3 mm! Motor shaft Z=54..76 hits dead center!)
#           96T top ramp   Z = 57.0..59.6 (wait: flipped upside-down in assembly, printed hub-up on Z=0!)
#           96T top flange Z = 67.0..68.6 (clean 1.6 mm gap above belt!)
#           16T HTD-3M     Z = 73.5..95.5 (15 mm belt at Z = 86.0 -> teeth Z=78.0..94.0, boss/flange DOWN at Z=71.0..78.0!)
#           Wait: check total length: 96T top = 68.6, 16T bottom boss = 71.0 -> 2.4 mm air gap!
#           16T HTD-3M top flange = 95.5 -> Upper 608-2RS at Z = 96.0..103.0 -> 0.5 mm air gap!
#           05b cap Z = 95.5..103.5 -> 4.5 mm air gap below turret Z = 108.0!
#           AND NEMA 17 deck Z = 54..58 is at X = +36..+87 (clear of 96T R=32.0 by 4.0 mm)!
#         ZERO OVERLAPS. 100% STANDARD 72 mm ROD. 100% SAME 07_inter_pulley_96t_gt2 PART!!
AZ_GT2_BELT_Z = 63.30                                     # Dead center of NEMA 17 shaft (54..76)!
AZ_INTER_X = 0.0
AZ_INTER_Y = -C2_DIST_AZ                                  # -133.80
AZ_INTER_Z0 = 33.0                                        # Ø8 x 72 rod: Z = 33.0 .. 105.0
AZ_INTER_LOW_608_Z0 = 34.0                                # 34.0 .. 41.0
AZ_INTER_HIGH_608_Z0 = 96.0                               # 96.0 .. 103.0 (in 05b cap)
AZ_MOTOR_X = C1_DIST                                      # +58.35
AZ_MOTOR_Y = -C2_DIST_AZ                                  # -133.80
AZ_MOTOR_Z0 = 14.0                                        # Body Z = 14..54, shaft Z = 54..76
AZ_POD_CAP_Z0 = 95.5
AZ_POD_TOP_Z = 103.5                                      # 4.5 mm below turret_z0=108.0!
AZ_POD_SLOT_XS = (-34.0, 34.0)
AZ_POD_SLOT_YS = (-94.0, -78.0)

# ============================================================================
# Azimuth Turret Deck (08, Z = 108 .. 128 mm + Ø88 collar Z = 98 .. 108 mm)
# ============================================================================
TURRET_W = 188.0                                          # X = -94 .. +94
TURRET_D = 160.0                                          # Y = -78 .. +82
TURRET_H = 20.0
TURRET_Z0 = 108.0                                         # 4.5 mm clear above Az pod cap (103.5)!
TURRET_Z1 = TURRET_Z0 + TURRET_H                          # 128.0
TURRET_COLLAR_H = 10.0                                    # Z = 98.0 .. 108.0
TURRET_COLLAR_D = 88.0
TURRET_CY = 2.0

# ============================================================================
# Elevation Symmetric A-Frame Yoke (09/10, Z = 128 .. 326, El pivot Z = 298)
# ============================================================================
EL_Z = 298.0                                              # MUST stay 298.0 for docs/index.html!
YOKE_X_CENTER = 70.0
YOKE_THICK = 24.0                                         # X = ±58 .. ±82 (inner clear = 116 mm!)
YOKE_Z0 = 128.0
YOKE_Z1 = 326.0
YOKE_Y_MIN = -72.0                                        # 18 mm clear of El=90° cradle deck
YOKE_Y_MAX = 76.0
YOKE_INNER_X = YOKE_X_CENTER - YOKE_THICK / 2.0           # 58.0
YOKE_OUTER_X = YOKE_X_CENTER + YOKE_THICK / 2.0           # 82.0

# Elevation 30205 O-arrangement pocket in cheeks:
#   Cup outer face flush with X = ±82.0? No: let cone back protrude 1.0 mm past outer face (±83.0)!
#   Pocket depth = B30205_T - 1.0 = 15.25 -> cup spans X = ±66.75 .. ±79.75, cone back at ±83.0!
#   Inner cheek wall X = ±58.0 .. ±66.75 (8.75 mm solid shoulder backing 30205 cup!)
EL_CUP_DEPTH = B30205_T - 1.0                             # 15.25 mm
EL_CUP_INNER_X = YOKE_OUTER_X - EL_CUP_DEPTH              # 66.75 mm
EL_CONE_OUTER_X = EL_CUP_INNER_X + B30205_T               # 83.00 mm (1.0 mm proud of cheek ±82)

# Under-Axis Rigid Elevation Drive Cradle (11, fixed box frame + 11c idler)
EL_INTER_Y = 28.0
EL_INTER_Z = 169.0                                        # C2 = hypot(28, 298-169) = 132.00 mm (slack for idler!)
EL_MOTOR_Y = EL_INTER_Y - C1_DIST                         # -30.35 mm (C1 = 58.35 mm exact!)
EL_MOTOR_Z = 169.0
EL_HTD_X = 0.0                                            # 176T & 16T HTD-3M belt plane X = 0
EL_GT2_X = 33.0                                           # 96T & 16T GT2 belt plane X = +33.0
EL_INTER_X0 = -24.0                                       # Ø8 x 72 rod: X = -24.0 .. +48.0
# Bearing saddle centers (open-top semicircular saddles + 11b caps):
EL_BRG_L_X0 = -23.0                                       # X = -23.0 .. -16.0 (7 mm wide 608-2RS)
EL_BRG_R_X0 = 40.5                                        # Wait: check 96T hub clearance!
# Let's place 96T with its pinch hub facing -X (toward motor) or +X (toward right bearing):
#   EL_GT2_X = 33.0 -> GT2 belt spans X = 30.0 .. 36.0 (width 6 mm)
#   If 96T flange (bottom) at +X side: X = 36.7..38.3; teeth X = 29.3..36.7; ramp X = 26.7..29.3; hub X = 16.7..26.7
#   Wait: NEMA 17 body X = -20..+20, plate X = +20..+24.5 -> shaft X = +20..+42 -> 16T GT2 sits X = 25..41!
#   So at Y = +28 (clear of motor Y = -30.35):
#     16T HTD-3M teeth X = -8.25..+8.25 (belt center X = 0, width 15 mm: X = -7.5..+7.5)
#     16T HTD-3M boss  X = -15.5..-8.5 (clear of left 608 at X = -23..-16 by 0.5 mm!)
#     16T HTD-3M flng  X = +8.25..+9.75
#     96T pinch hub    X = +15.0..+25.0 (5.25 mm clear of 16T HTD-3M flange!)
#     96T conical ramp X = +25.0..+27.6
#     96T GT2 teeth    X = +27.6..+35.0 (belt center X = +31.3 -> fits NEMA shaft X=+20..+42!)
#     96T bot flange   X = +35.0..+36.6
#     Right 608-2RS    X = +39.0..+46.0 (2.4 mm clear of 96T flange, inside rod X = -24..+48!)
EL_GT2_X = 31.30
EL_BRG_R_X0 = 39.0                                        # X = 39.0 .. 46.0 (rod ends at +48.0!)
# Stage-2 Idler tensioner (2x 608-2RS stacked back-to-back, 14 mm wide, Ø22 OD)
# Presses gently from -Y side inward on the back of the 600-3M-15 belt!
EL_IDLER_Y = -20.0
EL_IDLER_Z = 205.0                                        # Adjusted cleanly during check to kiss belt back

# ============================================================================
# Elevation Saddle Cradle & Zero-Play Clamped Shaft Stack (local origin El)
# ============================================================================
DECK_W = 108.0                                            # X = -54 .. +54 (4.0 mm clear inside ±58)
DECK_D = 104.0                                            # Y_local = -52 .. +52
DECK_GRID = 80.0                                          # 80 x 80 mm M6 grid
DECK_T = 14.0                                             # Z_local = 90 .. 104
DECK_TOP_Z_LOCAL = 104.0                                  # 3.0 mm gap above 176T R=87.0

# Straddle arms X = ±11.2 .. ±23.2; integrated pinch-clamp bosses X = ±23.2 .. ±35.2
CRADLE_ARM_X0 = 11.2
CRADLE_ARM_T = 12.0                                       # ±11.2 .. ±23.2
CRADLE_CLAMP_T = 12.0                                     # ±23.2 .. ±35.2 (split clamp + M5 cross-pin!)
CRADLE_CLAMP_X1 = CRADLE_ARM_X0 + CRADLE_ARM_T + CRADLE_CLAMP_T  # 35.2
# Centering spacers (12b, x2): X = ±35.2 .. ±66.2 (clear of 30205 cone front @ ±66.75!)
EL_SPACER_X0 = CRADLE_CLAMP_X1                            # 35.2
EL_SPACER_X1 = EL_CUP_INNER_X - 0.55                      # 66.20
EL_SPACER_LEN = EL_SPACER_X1 - EL_SPACER_X0               # 31.00

# Counterweight arms (15, x2): X = ±98.0 .. ±118.0 (DEAD-FLAT inner face X = ±98.0!)
CW_HUB_X0 = 98.0
CW_ARM_W = 20.0                                           # X = ±98.0 .. ±118.0
CW_HUB_X1 = CW_HUB_X0 + CW_ARM_W                          # 118.0
CW_ARM_R = 112.0
CW_ARM_ANGLE_DEG = -135.0
CW_PLATE_D = 125.0                                        # 1.25 kg Decathlon plate (Ø28 bore)
CW_PLATE_T = 18.0
# Preload sleeves (15b, x2): X = ±83.0 .. ±98.0 (bridges 30205 cone back -> CW hub)
EL_PRELOAD_SLEEVE_X0 = EL_CONE_OUTER_X                    # 83.0
EL_PRELOAD_SLEEVE_X1 = CW_HUB_X0                          # 98.0
EL_PRELOAD_SLEEVE_LEN = EL_PRELOAD_SLEEVE_X1 - EL_PRELOAD_SLEEVE_X0  # 15.0
# Steel tube recessed 1.0 mm inside ±118.0 CW outer faces (M12 + Belleville preload!)
SHAFT_EL_LEN = 234.0                                      # X = -117.0 .. +117.0

# ============================================================================
# Electronics Enclosure (16 body + 17 lid)
# ============================================================================
ELEC_W = 130.0
ELEC_D = 96.0
ELEC_BODY_H = 46.0
ELEC_LID_H = 12.0
ELEC_WALL = 3.6
ELEC_LIP_H = 4.0

# ============================================================================
# Exact Belt Tangent Length Utility
# ============================================================================
def belt_pitch_length(dp1: float, dp2: float, center_dist: float) -> float:
    """Return exact closed-belt pitch length for two pulleys at center_dist."""
    if center_dist <= abs(dp2 - dp1) * 0.5:
        raise ValueError("Center distance too small for belt wrap")
    theta = math.asin((dp2 - dp1) / (2.0 * center_dist))
    return 2.0 * center_dist * math.cos(theta) + 0.5 * math.pi * (dp1 + dp2) + (dp2 - dp1) * theta
