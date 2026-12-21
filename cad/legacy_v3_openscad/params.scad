// ============================================================================
// Heavy-Duty Motorized 2-Axis Az/El Mount (66:1 Dual-Stage Belt Drive)
// Shared Parametric Constants — Ender 3 V2 Printable PETG Edition
// ============================================================================
// Coordinate System:
//   Origin (0, 0, 0) : Center of bottom mating face of Universal Az Base Flange
//   +X               : Right
//   +Y               : Forward (boresight at Az = 0, El = 0)
//   +Z               : Up
// ============================================================================

eps = 0.04;
$fn_smooth = 64;
$fn_fast   = 36;

// --- Universal Bottom Flange Interface (Z = 0..14) ---
univ_flange_od      = 162.0;
univ_flange_h       = 14.0;
univ_bolt_bcd       = 136.0;
univ_bolt_r         = univ_bolt_bcd / 2;   // 68.0
univ_bolt_d         = 8.5;                 // M8 clearance
univ_bolt_angles    = [0, 60, 120, 180, 240, 300];
univ_spigot_d       = 22.0;
univ_spigot_h       = 3.0;
univ_pocket_d       = 22.4;                // +0.4 mm slip clearance
univ_pocket_depth   = 3.5;

// --- Meade Infinity 70 v2.1 Adapter Interface (assembled Z = -14..0) ---
// Shifted +8.0 mm in Y vs reference frame so plate center sits at (0, 0).
meade_plate_w       = 128.0;
meade_plate_d       = 104.0;
meade_plate_h       = 14.0;
meade_plate_r       = 6.0;
meade_m5_d          = 5.4;
meade_m5_cb_d       = 10.5;
meade_m5_cb_depth   = 6.5;
meade_m6_center_d   = 6.8;                 // 1/4"-20 or M6
meade_m6_center_y   = -20.0;
meade_m8_nut_af     = 13.3;                // ISO M8 captive hex pocket
meade_m8_nut_depth  = 7.2;
meade_m5_holes = [
    // Y = -40
    [-52, -40], [-20, -40], [0, -40], [20, -40], [52, -40],
    // Y = -20
    [-52, -20], [-20, -20], [20, -20], [52, -20],
    // Y = +36
    [-20,  36], [0,   36],  [20,  36]
];
// Offset of Meade tripod reference Y-fork origin (0,0,0)_ref in mount world frame (Legacy v2.1)
meade_ref_origin_y  = 8.0;
meade_ref_origin_z  = -48.0;  // Z_ref=34 top of v2.1 adapter sits at Z=-14

// v3.0 Direct-Hub Triple-Lock (Y-fork removed, concentric at X=0, Y=0, NO 01 adapter!)
// Top of v3.0 Ø162 mm universal deck (Z_v3=+26.0) mates directly with 04_az_base_housing (Z=0.0).
meade_v3_hub_rim_z  = -26.0;

// --- Heavy Pier Adapter ---
pier_flange_h       = 16.0;
pier_m10_bcd        = 148.0;
pier_m10_r          = pier_m10_bcd / 2;    // 74.0
pier_m10_d          = 10.5;
pier_m10_angles     = [30, 150, 210, 330]; // 30 deg clear of M8 holes
pier_m10_ear_r      = 13.0;
pier_center_58_d    = 16.2;                // 5/8"-11 surveyor/pier bolt

// --- 50 mm Mast Clamp ---
mast_pipe_d         = 50.0;                // fits Ø48-50 mm steel pipe
mast_clamp_h        = 54.0;
mast_clamp_wall     = 12.0;
mast_clamp_gap      = 1.5;                 // split gap half-offset

// --- Tapered Roller Bearings: 4x 30205 (ID=25, OD=52, T=16.25, C=13.0) ---
b30205_id           = 25.0;
b30205_od           = 52.0;
b30205_cup_bore     = 52.15;               // PETG press-fit bore
b30205_t            = 16.25;
b30205_c            = 13.0;

// --- Radial Ball Bearings: 4x 608-2RS (8x22x7) ---
b608_id             = 8.0;
b608_od             = 22.0;
b608_bore           = 22.2;
b608_w              = 7.0;

// --- Steel Shafts (recessed 1.0 mm inside clamped stacks so M12 preloads 30205!) ---
shaft_main_od       = 25.0;
shaft_main_id       = 19.0;                // Ø25x3 mm steel tube
shaft_az_len        = 112.0;               // Z = 15..127 (clamped stack Z = 14..128)
shaft_az_z0         = 15.0;
shaft_el_len        = 234.0;               // X = -117..+117 (recessed 1 mm inside ±118 CW hubs!)
shaft_inter_d       = 8.0;
shaft_inter_len     = 72.0;

// --- Azimuth Bearing Housing Positions (O-arrangement preload!) ---
az_cup_low_z0       = 14.0;                // Z = 14.00..30.25
az_cup_low_z1       = az_cup_low_z0 + b30205_t;   // 30.25
az_cup_high_z0      = 59.75;               // 29.50 mm solid shoulder; cone meets bull Z=76.00!
az_cup_high_z1      = az_cup_high_z0 + b30205_t;  // 76.00 (1.0 mm proud of housing top 75.0)
az_housing_top_z    = 75.0;                // 1.0 mm clear of Az Bull Pulley bottom (Z=76.0)

// --- Dual-Stage Zero-Backlash Belt Drive (66.0:1 EXACT on both axes) ---
// Stage 1: GT2 2 mm pitch, 16T -> 96T (6.0:1), 240-2GT-6 belt, C1 = 58.4 mm
gt2_pitch           = 2.0;
gt2_tooth_depth     = 0.75;
gt2_small_t         = 16;
gt2_large_t         = 96;
gt2_dp_small        = gt2_small_t * gt2_pitch / PI;   // 10.186
gt2_dp_large        = gt2_large_t * gt2_pitch / PI;   // 61.115
gt2_flange_od_large = 65.0;
gt2_flange_od_small = 16.0;
gt2_belt_w          = 6.0;
gt2_belt_h          = 1.38;
gt2_pulley_belt_h   = 8.0;                 // belt groove height between flanges
gt2_flange_t        = 1.6;
gt2_total_h         = gt2_pulley_belt_h + 2 * gt2_flange_t; // 11.2
c1_dist             = 58.4;

// Stage 2: HTD-3M 3 mm pitch, 16T -> 176T (11.0:1), 600-3M-15 belt, C2 = 134.1 mm
htd_pitch           = 3.0;
htd_tooth_depth     = 1.17;
htd_small_t         = 16;
htd_large_t         = 176;
htd_dp_small        = htd_small_t * htd_pitch / PI;   // 15.279
htd_dp_large        = htd_large_t * htd_pitch / PI;   // 168.068
htd_flange_od_large = 174.0;
htd_flange_od_small = 22.0;
htd_belt_w          = 15.0;
htd_belt_h          = 2.4;
htd_pulley_belt_h   = 18.0;                // belt groove height between flanges
htd_flange_t        = 2.0;
htd_bull_h          = 22.0;                // EXACT bull pulley thickness
htd_bolt_bcd        = 68.0;                // 6x M6 torque bolt circle
htd_bolt_r          = htd_bolt_bcd / 2;    // 34.0
htd_bolt_d          = 6.4;
c2_dist             = 134.1;

// --- NEMA 17 Stepper (17HS4401: 42x42x40 mm) ---
nema_w              = 42.0;
nema_h              = 40.0;
nema_bolt_span      = 31.0;
nema_boss_d         = 22.0;
nema_shaft_d        = 5.0;
nema_shaft_len      = 22.0;

// --- Azimuth Drive Coordinates ---
az_bull_z0          = 76.0;                // Z = 76..98 (seats directly on upper 30205 cone!)
az_bull_z1          = az_bull_z0 + htd_bull_h;        // 98.0
az_htd_belt_z       = 87.0;
az_gt2_belt_z       = 62.0;
az_inter_x          = 0.0;
az_inter_y          = -c2_dist;            // -134.1
az_inter_z0         = 32.0;                // Ø8x72 rod Z=32..104 (inside pod Z=14..103)
az_motor_x          = c1_dist;             // 58.4
az_motor_y          = -c2_dist;            // -134.1
az_motor_z0         = 14.0;                // motor body Z=14..54, shaft up to 76
az_pod_top_z        = 103.0;               // 5.0 mm below turret_z0=108.0 & 8.5 mm below CW!

// --- Elevation Turret & Drive Coordinates (v3.0 Under-Axis Symmetric A-Frame!) ---
turret_w            = 188.0;               // X = -94..+94
turret_d            = 160.0;               // Y = -78..+82 (clears El=90° cradle & telescope!)
turret_h            = 20.0;
turret_z0           = 108.0;               // 5.0 mm clear above az_pod_top_z=103.0 across 360°!
turret_z1           = turret_z0 + turret_h;           // 128.0
turret_collar_h     = 10.0;                // Ø88 mm integral riser collar Z=98..108
turret_collar_d     = 88.0;
turret_cy           = 2.0;                 // X=-94..+94, Y=-78..+82

el_z                = 298.0;               // Elevation pivot world Z (+12 mm vs v2)
yoke_x_center       = 70.0;                // Twin cheeks centered at X = ±70
yoke_thick          = 24.0;                // X = ±58..±82 (inner clear = 116 mm!)
yoke_z0             = 128.0;
yoke_z1             = 326.0;               // 198 mm tall (fits 220x220 Ender 3 V2!)
yoke_y_min          = -72.0;               // Ends at Y=-72 -> 18 mm clear of El=90° deck (-90)!
yoke_y_max          = 76.0;                // 148 mm deep, symmetric A-frame!

// Under-Axis Elevation Drive (exact same 600-3M-15 & 240-2GT-6 belts, 66.0:1!)
el_inter_y          = 28.0;                // hypot(28, 298-167) = 133.96 mm exact!
el_inter_z          = 167.0;               // 96T bottom = 134.5 > 128.0 turret top!
el_motor_y          = el_inter_y - c1_dist;           // -30.4 mm (C1 = 58.4 mm exact!)
el_motor_z          = 167.0;               // NEMA body Z=146..188, Y=-51.4..-9.4!
el_gt2_x            = 32.0;                // 16T & 96T GT2 belt plane X=+32
el_htd_x            = 0.0;                 // 16T & 176T HTD-3M belt plane X=0

// --- Elevation Saddle & Payload Deck (local origin at 0, 0, Z_el=298) ---
deck_w              = 108.0;               // X = -54..+54 (4.0 mm clear inside ±58 cheeks!)
deck_d              = 104.0;               // Y_local = -52..+52
deck_grid           = 80.0;                // 80 x 80 mm M6 grid
deck_t              = 14.0;                // Solid 14 mm PETG deck (Z_local = 90..104)
deck_top_z_local    = 104.0;               // 3.0 mm air gap above 176T flange R=87.0!

// --- Counterweights (angled -135° rearward-downward, outboard of turret ±94) ---
cw_hub_x            = 108.0;               // 20 mm arm -> X=±98..±118 (4 mm clear of deck!)
cw_arm_w            = 20.0;
cw_arm_r            = 112.0;               // plate center radius from El axis
cw_arm_angle_deg    = -135.0;              // rear & down opposite dish CG (effective @ El=0!)
cw_plate_d          = 125.0;               // 1.25 kg plate OD
cw_plate_t          = 18.0;

// --- Electronics Enclosure ---
elec_w              = 130.0;
elec_d              = 96.0;
elec_body_h         = 46.0;
elec_lid_h          = 12.0;
elec_wall           = 3.6;

// --- Preview Color Palette (OpenCSG) ---
c_petg_blue   = [0.16, 0.44, 0.80];
c_petg_dark   = [0.19, 0.22, 0.27];
c_petg_orange = [0.92, 0.46, 0.14];
c_petg_teal   = [0.14, 0.58, 0.64];
c_steel       = [0.78, 0.81, 0.86];
c_chrome      = [0.88, 0.90, 0.94];
c_brass       = [0.85, 0.68, 0.24];
c_alu         = [0.74, 0.77, 0.82];
c_rubber      = [0.09, 0.10, 0.12];
c_motor       = [0.20, 0.22, 0.26];
c_cast_iron   = [0.14, 0.15, 0.18];
c_dish_white  = [0.91, 0.93, 0.96];
c_meade_blue  = [0.08, 0.28, 0.66];
c_pcb_green   = [0.12, 0.42, 0.24];

// --- Utility Modules ---
module rrect2d(w, d, r = 4) {
    rr = min(r, min(w, d) * 0.48);
    offset(r = rr)
        square([max(w - 2 * rr, 0.1), max(d - 2 * rr, 0.1)], center = true);
}

module hex_pocket(af, depth, z0 = 0) {
    translate([0, 0, z0])
        cylinder(h = depth, r = af / (2 * cos(30)), $fn = 6);
}

module bolt_circle_pts(r, angles) {
    for (a = angles)
        rotate([0, 0, a])
            translate([r, 0, 0])
                children();
}
