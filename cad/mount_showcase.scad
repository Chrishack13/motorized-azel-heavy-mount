// ============================================================================
// Complete Motorized Heavy-Duty 2-Axis Az/El Mount Showcase & Sub-Assemblies
// Exports:
//   - All 27 modular PBR STLs for Three.js viewer
//   - 3 full showcase scenes (1m dish + pier, Meade 70 + tripod, exploded)
//   - 8 high-resolution PNG render scenes (OpenCSG color mode, NO --render!)
// ============================================================================

include <params.scad>
use <belt_pulleys.scad>
use <printed_parts.scad>
use <../../meade-infinity70-modular-mount/cad/meade_infinity70_tripod_showcase.scad>
use <../../meade-infinity70-modular-mount/cad/meade_infinity70_adapter_v2.scad>
use <../../meade-infinity70-modular-mount/cad/meade_infinity70_direct_hub_v3.scad>

// --- CLI Dispatch & Pose ---
export_part = "scene_dish_pier";
demo_az     = -28;
demo_el     = 32;
explode_k   = 0.0; // 0 = assembled, 1 = exploded

// ============================================================================
// Standard Hardware Helpers (Bearings, NEMA 17, Bolts, Plates)
// ============================================================================
module bearing_30205() {
    difference() {
        union() {
            color(c_chrome) cylinder(h = b30205_c, d = b30205_od, $fn = 56);
            color(c_steel)  translate([0, 0, 1.5]) cylinder(h = b30205_t - 1.5, d = 38.0, $fn = 48);
        }
        translate([0, 0, -1]) cylinder(h = b30205_t + 2, d = b30205_id, $fn = 48);
    }
}

module bearing_608() {
    difference() {
        color(c_chrome) cylinder(h = b608_w, d = b608_od, $fn = 40);
        translate([0, 0, -1]) cylinder(h = b608_w + 2, d = b608_id, $fn = 28);
    }
}

module nema17_body() {
    // Centered XY=(0,0), Z=0..40, shaft +Z (40..62)
    color(c_motor) {
        translate([0, 0, 20])
            linear_extrude(height = nema_h, center = true)
                rrect2d(nema_w, nema_w, 3.8);
        translate([0, 0, nema_h])
            cylinder(h = 2.0, d = nema_boss_d, $fn = 36);
    }
    color(c_alu) {
        // End-bell caps
        for (zc = [0, nema_h - 6])
            translate([0, 0, zc + 3])
                linear_extrude(height = 6.0, center = true)
                    rrect2d(nema_w + 0.1, nema_w + 0.1, 3.8);
    }
    color(c_chrome) {
        translate([0, 0, nema_h])
            cylinder(h = nema_shaft_len, d = nema_shaft_d, $fn = 24);
        for (sx = [-15.5, 15.5], sy = [-15.5, 15.5])
            translate([sx, sy, nema_h - 0.5])
                cylinder(h = 3.0, d = 3.2, $fn = 16);
    }
}

module hex_bolt(d = 8, len = 25) {
    color(c_chrome) {
        cylinder(h = d * 0.65, r = d * 0.85, $fn = 6);
        translate([0, 0, -len]) cylinder(h = len, d = d, $fn = 20);
    }
}

// ============================================================================
// Base Options: 1) Meade Infinity 70 v3.0 Direct-Hub (No Y-Fork!), 2) Heavy Pier
// ============================================================================
module base_meade_tripod_alu_world() {
    translate([0, 0, meade_v3_hub_rim_z])
        v3_tripod_alu();
}

module base_meade_tripod_black_world() {
    translate([0, 0, meade_v3_hub_rim_z])
        v3_tripod_black();
}

module base_meade_v2_adapter_world() {
    // v3.0 Direct-Hub Triple-Lock Universal Base bolted directly under 04_az_base_housing (Z=0)!
    translate([0, 0, meade_v3_hub_rim_z])
        color(c_petg_blue) universal_base_upright(with_bridge = false);
}

module base_adapter_meade_sub_world() {
    // v3.0 bottom clamp plug + M10 tie-rod + star knob + drop-in Az centering ring
    translate([0, 0, meade_v3_hub_rim_z]) {
        v3_bottom_hardware_world();
        translate([0, 0, 24.5])
            color(c_petg_teal) az_centering_ring_local();
    }
}

module base_heavy_pier_steel_world() {
    pier_h = 840.0;
    pier_d = 114.3;  // 4.5" OD heavy structural steel pipe
    top_z  = -pier_flange_h; // -16.0
    bot_z  = top_z - pier_h;

    color(c_cast_iron) {
        // Upper pier flange (mates with 02_base_adapter_heavy_pier.stl at Z=-16)
        translate([0, 0, top_z - 12])
            cylinder(h = 12, d = 178, $fn = 72);
        // Main heavy steel column
        translate([0, 0, bot_z])
            cylinder(h = pier_h - 12, d = pier_d, $fn = 64);
        // 3 heavy ground legs with leveling foot pads
        for (a = [30, 150, 270]) {
            rotate([0, 0, a]) {
                hull() {
                    translate([45, -20, bot_z + 140]) cube([20, 40, 45]);
                    translate([360, -24, bot_z + 18]) cube([45, 48, 36]);
                }
                // Leveling foot pad
                translate([382, 0, bot_z - 14])
                    cylinder(h = 34, d = 76, $fn = 36);
                // Side gusset at top flange
                hull() {
                    translate([pier_d / 2 - 4, -6, top_z - 12]) cube([10, 12, 12]);
                    translate([pier_d / 2 + 24, -6, top_z - 12]) cube([8, 12, 6]);
                    translate([pier_d / 2 - 4, -6, top_z - 88]) cube([8, 12, 10]);
                }
            }
        }
        // Welded pier top flange bolts (visual detail)
        color(c_chrome)
            bolt_circle_pts(pier_m10_r, pier_m10_angles)
                translate([0, 0, top_z - 18])
                    cylinder(h = 6, r = 8.5, $fn = 6);
    }
    // Pier leveling threaded rods
    color(c_chrome)
        for (a = [30, 150, 270])
            rotate([0, 0, a])
                translate([382, 0, bot_z + 16])
                    cylinder(h = 56, d = 16, $fn = 24);
}

// ============================================================================
// Electronics Box Mounted on Rear Pier / Side Bracket
// ============================================================================
module electronics_box_world() {
    // Mounting bracket bridging heavy steel pier pipe (R=57.15) to enclosure back (Y=-118)
    color(c_cast_iron) {
        translate([-52, -98, -145 - 32])
            cube([104, 48, 64]);
        translate([0, 0, -145 - 36])
            cylinder(h = 72, d = 122, $fn = 48);
    }
    translate([0, -118, -145])
        rotate([90, 0, 0]) {
            color(c_petg_dark) p16_elec_body_local();
            color(c_petg_orange)
                translate([0, 0, elec_body_h + elec_lid_h - 4])
                    rotate([180, 0, 0])
                        p17_elec_lid_local();
        }
}

// ============================================================================
// Azimuth Stationary Hardware, Motor & Dual-Stage Belts
// ============================================================================
module az_hardware_steel_world() {
    // Central Ø25x3 steel tube (Z = 14..118)
    color(c_chrome)
        difference() {
            translate([0, 0, shaft_az_z0])
                cylinder(h = shaft_az_len, d = shaft_main_od, $fn = 56);
            translate([0, 0, shaft_az_z0 - 1])
                cylinder(h = shaft_az_len + 2, d = shaft_main_id, $fn = 48);
        }
    // Central M12x135 preload bolt & heavy top washer (turret top at Z=128)
    color(c_steel) {
        translate([0, 0, turret_z1 - 5.0])
            cylinder(h = 4.0, d = 38.0, $fn = 40);
        translate([0, 0, turret_z1 - 1.0])
            cylinder(h = 8.0, r = 9.5, $fn = 6);
        translate([0, 0, 2.0])
            cylinder(h = 128.0, d = 12.0, $fn = 24);
    }

    // 2x 30205 tapered roller bearings in O-arrangement (Z=14..30.25 and Z=56..72.25)
    translate([0, 0, az_cup_low_z0]) bearing_30205();
    translate([0, 0, az_cup_high_z0 + b30205_t])
        rotate([180, 0, 0]) bearing_30205();

    // 6x M8 universal flange bolts
    bolt_circle_pts(univ_bolt_r, univ_bolt_angles)
        translate([0, 0, univ_flange_h])
            hex_bolt(8, 28);

    // Az Intermediate Shaft Ø8x72 mm steel rod (Z = 32..104)
    color(c_chrome)
        translate([az_inter_x, az_inter_y, az_inter_z0])
            cylinder(h = shaft_inter_len, d = shaft_inter_d, $fn = 32);
    // 2x 608-2RS bearings on Az intermediate shaft
    translate([az_inter_x, az_inter_y, 34.0]) bearing_608();
    translate([az_inter_x, az_inter_y, 95.5]) bearing_608();

    // 16T GT2 aluminum pinion on Az NEMA 17 shaft (Z = 62 center)
    color(c_alu)
        translate([az_motor_x, az_motor_y, az_gt2_belt_z])
            pinion_16t_gt2(centered = true);

    // 96T GT2 intermediate pulley (Z = 62 center)
    color(c_petg_orange)
        translate([az_inter_x, az_inter_y, az_gt2_belt_z - 5.6])
            inter_pulley_96t_gt2();

    // 16T HTD-3M aluminum pinion on Az intermediate shaft (Z = 87 center)
    color(c_alu)
        translate([az_inter_x, az_inter_y, az_htd_belt_z])
            pinion_16t_htd3m(centered = true);

    // Stage 2 M6 jackscrew tensioner bolt (pushes pod rearward at Z=23)
    translate([0, -90, 23])
        rotate([-90, 0, 0])
            hex_bolt(6, 20);
}

module az_motor_nema17_world() {
    translate([az_motor_x, az_motor_y, az_motor_z0])
        nema17_body();
}

module az_belts_rubber_world() {
    color(c_rubber) {
        // Stage 1: 240-2GT-6 belt (C1 = 58.4 mm, Z = 62.0)
        translate([az_inter_x, az_inter_y, az_gt2_belt_z])
            belt_loop_3d(gt2_dp_large / 2, c1_dist, 0, gt2_dp_small / 2, gt2_belt_w, gt2_belt_h);
        // Stage 2: 600-3M-15 belt (C2 = 134.1 mm, Z = 87.0)
        translate([0, 0, az_htd_belt_z])
            belt_loop_3d(htd_dp_large / 2, 0, -c2_dist, htd_dp_small / 2, htd_belt_w, htd_belt_h);
    }
}

// ============================================================================
// Azimuth Rotating Turret & Elevation Drive (inside Az frame)
// ============================================================================
module az_bull_pulley_world() {
    color(c_petg_orange)
        translate([0, 0, az_bull_z0])
            bull_pulley_176t_htd3m();
}

module el_drive_hardware_steel_turret() {
    // 2x 30205 bearings in twin cheeks (X = ±68)
    translate([-yoke_x_center - yoke_thick / 2, 0, el_z])
        rotate([0, 90, 0]) bearing_30205();
    translate([yoke_x_center + yoke_thick / 2, 0, el_z])
        rotate([0, -90, 0]) bearing_30205();

    // El Intermediate Shaft Ø8x72 mm steel rod (X = -24..+48)
    color(c_chrome)
        translate([-24, el_inter_y, el_inter_z])
            rotate([0, 90, 0])
                cylinder(h = shaft_inter_len, d = shaft_inter_d, $fn = 32);

    // 2x 608-2RS bearings (aligned with v3.0 under-axis bosses at X=-24 and X=+42)
    translate([-24, el_inter_y, el_inter_z])
        rotate([0, 90, 0]) bearing_608();
    translate([43.5, el_inter_y, el_inter_z])
        rotate([0, 90, 0]) bearing_608();

    // 16T GT2 pinion on El NEMA 17 shaft (X = +32)
    color(c_alu)
        translate([el_gt2_x, el_motor_y, el_motor_z])
            rotate([0, 90, 0]) pinion_16t_gt2(centered = true);

    // 96T GT2 intermediate pulley (X = +32)
    color(c_petg_orange)
        translate([el_gt2_x - 5.6, el_inter_y, el_inter_z])
            rotate([0, 90, 0]) inter_pulley_96t_gt2();

    // 16T HTD-3M pinion on El intermediate shaft (X = 0)
    color(c_alu)
        translate([el_htd_x, el_inter_y, el_inter_z])
            rotate([0, 90, 0]) pinion_16t_htd3m(centered = true);

    // 6x M6 bolts on Turret Deck securing Az Bull Pulley (seated inside 6.5 mm counterbores!)
    bolt_circle_pts(htd_bolt_r, [0, 60, 120, 180, 240, 300])
        translate([0, 0, turret_z1 - 6.5])
            hex_bolt(6, 36);
}

module el_motor_nema17_turret() {
    // Horizontal NEMA 17 (X = -20..+20, shaft +X to +42)
    translate([-20, el_motor_y, el_motor_z])
        rotate([0, 90, 0])
            nema17_body();
}

module el_belts_rubber_turret() {
    color(c_rubber) {
        // Stage 1: 240-2GT-6 belt (X = +32, horizontal along -Y from inter +28 to motor -30.4!)
        // Under rotate([0,-90,0]): local (dx,dy) -> world (0, dy, dx).
        translate([el_gt2_x, el_inter_y, el_inter_z])
            rotate([0, -90, 0])
                belt_loop_3d(gt2_dp_large / 2, el_motor_z - el_inter_z, el_motor_y - el_inter_y, gt2_dp_small / 2, gt2_belt_w, gt2_belt_h);
        // Stage 2: 600-3M-15 belt (X = 0, YZ plane, C2 = 133.96 mm from (0,298) to (+28,167)!)
        translate([el_htd_x, 0, el_z])
            rotate([0, -90, 0])
                belt_loop_3d(htd_dp_large / 2, el_inter_z - el_z, el_inter_y, htd_dp_small / 2, htd_belt_w, htd_belt_h);
    }
}

// ============================================================================
// Elevation Rotating Group (LOCAL origin = (0, 0, Z_el = 276.0))
// ============================================================================
module el_bull_pulley_local() {
    color(c_petg_orange)
        translate([-htd_bull_h / 2, 0, 0])
            rotate([0, 90, 0])
                bull_pulley_176t_htd3m();
}

module el_shaft_steel_local() {
    // Ø25x3 steel tube L=230 mm (X = -115..+115)
    color(c_chrome)
        difference() {
            rotate([0, 90, 0])
                cylinder(h = shaft_el_len, d = shaft_main_od, center = true, $fn = 56);
            rotate([0, 90, 0])
                cylinder(h = shaft_el_len + 2, d = shaft_main_id, center = true, $fn = 48);
        }
    // M12x260 preload threaded rod + outer nuts/washers (shaft_el_len=234, hubs ±98..±118)
    color(c_steel) {
        rotate([0, 90, 0]) cylinder(h = 260.0, d = 12.0, center = true, $fn = 24);
        for (sx = [-1, 1]) {
            translate([sx * 118, 0, 0])
                rotate([0, sx * 90, 0]) cylinder(h = 4, d = 34, $fn = 40);
            translate([sx * 122, 0, 0])
                rotate([0, sx * 90, 0]) cylinder(h = 8, r = 9.5, $fn = 6);
        }
    }
}

module el_counterweights_local() {
    tip_y = cw_arm_r * cos(cw_arm_angle_deg); // -79.2 mm
    tip_z = cw_arm_r * sin(cw_arm_angle_deg); // -79.2 mm
    for (sx = [-1, 1]) {
        translate([sx * cw_hub_x, 0, 0]) {
            color(c_petg_dark)
                scale([sx, 1, 1])
                    p15_counterweight_arm_hub_local();
            // 1.25 kg cast-iron barbell plate (Ø125 mm x 18 mm) on -135° arm tip
            color(c_cast_iron)
                translate([sx * 11.0, tip_y, tip_z])
                    rotate([0, sx * 90, 0])
                        difference() {
                            union() {
                                cylinder(h = cw_plate_t, d = cw_plate_d, $fn = 72);
                                translate([0, 0, -2]) cylinder(h = 2, d = cw_plate_d - 12, $fn = 64);
                            }
                            translate([0, 0, -3]) cylinder(h = cw_plate_t + 6, d = 29.0, $fn = 40);
                        }
            // M12 retaining washer/bolt
            color(c_chrome)
                translate([sx * 31.0, tip_y, tip_z])
                    rotate([0, sx * 90, 0]) cylinder(h = 6.0, d = 38.0, $fn = 36);
        }
    }
}

// ============================================================================
// Payloads (mounted onto Universal Payload Deck at Z_local = +94.0)
// ============================================================================
module payload_dish_bracket_local() {
    translate([0, 0, deck_top_z_local]) {
        color(c_petg_blue) p14_payload_dish_mast_bracket_local();
        // Short Ø50 mm steel offset mast stub
        color(c_chrome)
            translate([0, 62, 56])
                rotate([-90, 0, 0])
                    cylinder(h = 98, d = 48.0, $fn = 48);
    }
}

module payload_dish_1m_local() {
    // Realistic 1.0 m offset parabolic reflector (Ø1000 mm)
    // Placed forward in +Y so El=0..90 deg completely clears pier & yoke!
    dish_y   = 215.0;
    dish_z   = deck_top_z_local + 78.0; // 172 mm above El axis
    dish_r   = 500.0;                   // 1.0 m diameter!
    focal    = 620.0;
    tilt_off = 22.0;                    // realistic 22-deg offset geometry

    translate([0, dish_y, dish_z]) {
        // Backing AZ/EL steel clamp bracket
        color(c_cast_iron) {
            translate([0, -56, 0])
                cube([110, 88, 128], center = true);
            translate([0, -28, 0])
                rotate([-90, 0, 0])
                    cylinder(h = 34, d = 160, $fn = 48);
        }

        // Curved 1.0 m offset parabolic dish shell (lightweight stacked loft rings)
        color(c_dish_white) {
            rotate([-90, 0, 0]) {
                steps = 10;
                for (i = [0 : steps - 1]) {
                    r0 = dish_r * i / steps;
                    r1 = dish_r * (i + 1) / steps;
                    z0 = (r0 * r0) / (4 * focal);
                    z1 = (r1 * r1) / (4 * focal);
                    scale([1.0, 1.08, 1.0])
                        hull() {
                            translate([0, 0, z0])
                                cylinder(h = 4.0, r = max(r0, 12), $fn = 56);
                            translate([0, 0, z1])
                                cylinder(h = 4.0, r = r1, $fn = 56);
                        }
                }
            }
        }
        // Subtle dish lip edge rim
        color([0.75, 0.78, 0.82])
            translate([0, (dish_r * dish_r) / (4 * focal), 0])
                rotate([-90, 0, 0])
                    scale([1.0, 1.08, 1.0])
                        difference() {
                            cylinder(h = 10, r = dish_r + 6, $fn = 64);
                            translate([0, 0, -1]) cylinder(h = 12, r = dish_r - 8, $fn = 64);
                        }

        // Offset LNB Feed Boom (lower lip sweeping to focal point)
        feed_y = focal * 0.90;
        feed_z = -245.0;
        color(c_alu) {
            hull() {
                translate([0, 62, -dish_r * 0.92]) sphere(d = 24, $fn = 16);
                translate([0, feed_y - 35, feed_z]) sphere(d = 20, $fn = 16);
            }
            // Twin thin upper stabilization struts
            for (sx = [-1, 1])
                hull() {
                    translate([sx * dish_r * 0.65, 68, -dish_r * 0.55]) sphere(d = 10, $fn = 14);
                    translate([0, feed_y - 25, feed_z + 18]) sphere(d = 10, $fn = 14);
                }
        }
        // LNB Feedhorn & Ku/X-band receiver block
        color(c_cast_iron)
            translate([0, feed_y - 10, feed_z])
                rotate([-108, 0, 0])
                    cylinder(h = 85, d = 56, $fn = 32);
        color(c_petg_orange)
            translate([0, feed_y - 42, feed_z - 10])
                rotate([-108, 0, 0])
                    cylinder(h = 24, d = 64, $fn = 32);
        color(c_brass)
            translate([0, feed_y - 58, feed_z - 15])
                rotate([-108, 0, 0])
                    cylinder(h = 16, d = 38, $fn = 28);
    }
}

module payload_vixen_saddle_local() {
    color(c_petg_teal)
        translate([0, 0, deck_top_z_local])
            p13_payload_vixen_saddle_local();
    // Twin brass locking knobs
    color(c_brass)
        for (sy = [-34, 34])
            translate([50, sy, deck_top_z_local + 20.5])
                rotate([0, 90, 0])
                    cylinder(h = 16, d = 16, $fn = 24);
}

module payload_telescope_meade70_local() {
    z0 = deck_top_z_local + 12.0; // bottom of dovetail inside Vixen saddle
    ota_z = z0 + 68.0;

    // Vixen dovetail bar
    color(c_cast_iron)
        translate([0, 0, z0 + 6])
            cube([42, 160, 12], center = true);

    // Shifted forward +45 mm along rail for balance & 100% El=90° zenith clearance!
    translate([0, 45.0, 0]) {
    // Twin cradle rings
    color(c_cast_iron)
        for (ry = [-50, 50]) {
            translate([0, ry, ota_z])
                rotate([-90, 0, 0])
                    cylinder(h = 18, d = 88, center = true, $fn = 48);
            translate([0, ry, (z0 + 12 + ota_z) / 2])
                cube([30, 18, ota_z - (z0 + 12)], center = true);
        }

    // Meade-blue anodized 70 mm refractor OTA
    color(c_meade_blue)
        translate([0, -210, ota_z])
            rotate([-90, 0, 0])
                cylinder(h = 460, d = 76, $fn = 56);

    // Dew shield & blue-coated objective glass
    color(c_cast_iron)
        translate([0, 235, ota_z])
            rotate([-90, 0, 0])
                cylinder(h = 115, d = 92, $fn = 56);
    color([0.12, 0.45, 0.72])
        translate([0, 275, ota_z])
            rotate([-90, 0, 0])
                cylinder(h = 4, d = 72, $fn = 48);

    // Focuser + twin focus wheels + diagonal + eyepiece + red-dot finder
    color(c_cast_iron) {
        translate([0, -260, ota_z])
            rotate([-90, 0, 0])
                cylinder(h = 54, d = 54, $fn = 40);
        translate([0, -295, ota_z]) cube([32, 38, 32], center = true);
        translate([0, -295, ota_z + 16]) cylinder(h = 34, d = 32, $fn = 32);
        // Red-dot finder
        translate([0, -140, ota_z + 46]) cube([14, 24, 22], center = true);
        translate([0, -140, ota_z + 64])
            rotate([-90, 0, 0]) cylinder(h = 98, d = 24, center = true, $fn = 24);
    }
    color(c_chrome) {
        translate([0, -280, ota_z])
            rotate([0, 90, 0]) cylinder(h = 92, d = 6, $fn = 20);
        for (sx = [-44, 44])
            translate([sx, -280, ota_z])
                rotate([0, 90, 0]) cylinder(h = 10, d = 28, center = true, $fn = 28);
        translate([0, -295, ota_z + 48]) cylinder(h = 16, d = 26, $fn = 28);
    }
    }
}

// ============================================================================
// Full Assembled Mount & Exploded View Helpers
// ============================================================================
module mount_core(az = demo_az, el = demo_el, payload = "dish", k = 0.0) {
    // Base housing & Az drive pod (stationary)
    color(c_petg_blue) p04_az_base_housing_assembled();
    translate([0, -k * 65, 0]) {
        color(c_petg_teal) p05_az_drive_pod_assembled();
        az_motor_nema17_world();
        az_belts_rubber_world();
    }
    az_hardware_steel_world();

    // Rotating Azimuth Turret
    rotate([0, 0, az]) {
        translate([0, 0, k * 55]) {
            az_bull_pulley_world();
        }
        translate([0, 0, k * 115]) {
            color(c_petg_dark) p08_az_turret_deck_assembled();
            translate([-k * 55, 0, 0]) color(c_petg_blue) p09_el_yoke_cheek_left_assembled();
            translate([ k * 55, 0, 0]) color(c_petg_blue) p10_el_yoke_cheek_right_assembled();
            translate([0, -k * 60, 0]) {
                color(c_petg_teal) p11_el_rear_brace_assembled();
                el_motor_nema17_turret();
                el_belts_rubber_turret();
            }
            el_drive_hardware_steel_turret();

            // Elevation Rotating Group (local origin at 0, 0, Z_el = 276)
            translate([0, 0, el_z + k * 90]) {
                rotate([el, 0, 0]) {
                    el_bull_pulley_local();
                    el_shaft_steel_local();
                    translate([0, 0, k * 55]) color(c_petg_dark) p12_el_saddle_cradle_local();
                    translate([k * 65, 0, 0]) el_counterweights_local();

                    if (payload == "dish") {
                        translate([0, 0, k * 110]) {
                            payload_dish_bracket_local();
                            translate([0, k * 90, 0]) payload_dish_1m_local();
                        }
                    } else if (payload == "telescope") {
                        translate([0, 0, k * 110]) {
                            payload_vixen_saddle_local();
                            translate([0, 0, k * 60]) payload_telescope_meade70_local();
                        }
                    }
                }
            }
        }
    }
}

module scene_dish_pier(az = demo_az, el = demo_el) {
    base_heavy_pier_steel_world();
    color(c_petg_dark) p02_base_adapter_pier_assembled();
    electronics_box_world();
    mount_core(az, el, payload = "dish", k = 0.0);
}

module scene_meade70_tripod(az = demo_az, el = demo_el) {
    base_meade_tripod_alu_world();
    base_meade_tripod_black_world();
    base_meade_v2_adapter_world();
    base_adapter_meade_sub_world();
    mount_core(az, el, payload = "telescope", k = 0.0);
}

module scene_exploded() {
    translate([0, 0, -90]) color(c_petg_dark) p01_base_adapter_meade_assembled();
    mount_core(az = -25, el = 20, payload = "telescope", k = 1.0);
}

// Detail cutaway view showing O-arrangement 30205 bearings inside Az base housing
module scene_detail_az_bearings() {
    difference() {
        union() {
            az_hardware_steel_world();
            color(c_petg_dark) p08_az_turret_deck_assembled();
            color(c_petg_orange) translate([0, 0, az_bull_z0]) bull_pulley_176t_htd3m();
            color(c_petg_blue) p04_az_base_housing_assembled();
        }
        // Clean cutaway quadrant exposing both 30205 tapered roller bearings & shaft
        color([0.38, 0.44, 0.52])
            translate([0, -250, -30]) cube([250, 250, 200]);
    }
}

module scene_detail_belts() {
    color(c_petg_blue) p04_az_base_housing_assembled();
    color(c_petg_teal) p05_az_drive_pod_assembled();
    az_hardware_steel_world();
    az_motor_nema17_world();
    az_belts_rubber_world();
    az_bull_pulley_world();
}

module scene_detail_el_yoke() {
    mount_core(az = 0, el = 22, payload = "none", k = 0.0);
}

module scene_detail_base_adapter() {
    translate([0, 0, meade_v3_hub_rim_z]) {
        color(c_cast_iron) cast_hub_real_v3();
        m6_thumbscrew_real_v3();
        color(c_petg_blue) universal_base_upright(with_bridge = false);
        v3_bottom_hardware_world();
        translate([0, 0, 24.5])
            color(c_petg_teal) az_centering_ring_local();
    }
    color(c_petg_orange) p04_az_base_housing_assembled();
    bolt_circle_pts(univ_bolt_r, univ_bolt_angles)
        translate([0, 0, univ_flange_h])
            hex_bolt(8, 28);
}

// ============================================================================
// Top-Level CLI Dispatch
// ============================================================================
// --- 27 Modular PBR STLs (docs/models/*.stl) ---
if (export_part == "base_meade_tripod_alu")             base_meade_tripod_alu_world();
else if (export_part == "base_meade_tripod_black")      base_meade_tripod_black_world();
else if (export_part == "base_meade_v2_adapter")        base_meade_v2_adapter_world();
else if (export_part == "base_adapter_meade_sub")       base_adapter_meade_sub_world();
else if (export_part == "base_heavy_pier_steel")        base_heavy_pier_steel_world();
else if (export_part == "base_adapter_pier_sub")        p02_base_adapter_pier_assembled();
else if (export_part == "az_housing_petg")              p04_az_base_housing_assembled();
else if (export_part == "az_drive_pod_petg")            p05_az_drive_pod_assembled();
else if (export_part == "az_hardware_steel")            az_hardware_steel_world();
else if (export_part == "az_motor_nema17")              az_motor_nema17_world();
else if (export_part == "az_belts_rubber")              az_belts_rubber_world();
else if (export_part == "electronics_box_petg")         electronics_box_world();
else if (export_part == "az_bull_pulley_petg")          az_bull_pulley_world();
else if (export_part == "az_turret_deck_petg")          p08_az_turret_deck_assembled();
else if (export_part == "el_yoke_cheeks_petg") {
    p09_el_yoke_cheek_left_assembled();
    p10_el_yoke_cheek_right_assembled();
}
else if (export_part == "el_rear_brace_petg")           p11_el_rear_brace_assembled();
else if (export_part == "el_drive_hardware_steel")      el_drive_hardware_steel_turret();
else if (export_part == "el_motor_nema17")              el_motor_nema17_turret();
else if (export_part == "el_belts_rubber")              el_belts_rubber_turret();
// Local origin (0, 0, Z_el=276)
else if (export_part == "el_bull_pulley_local")         el_bull_pulley_local();
else if (export_part == "el_cradle_petg_local")         p12_el_saddle_cradle_local();
else if (export_part == "el_shaft_steel_local")         el_shaft_steel_local();
else if (export_part == "el_counterweights_local")      el_counterweights_local();
else if (export_part == "payload_dish_1m_local")        payload_dish_1m_local();
else if (export_part == "payload_dish_bracket_local")   payload_dish_bracket_local();
else if (export_part == "payload_telescope_meade70_local") payload_telescope_meade70_local();
else if (export_part == "payload_vixen_saddle_local")   payload_vixen_saddle_local();

// --- Composite Showcase Scenes & PNG Renders ---
else if (export_part == "scene_dish_pier")              scene_dish_pier(demo_az, demo_el);
else if (export_part == "scene_meade70_tripod")         scene_meade70_tripod(demo_az, demo_el);
else if (export_part == "scene_exploded")               scene_exploded();
else if (export_part == "scene_detail_az_bearings")     scene_detail_az_bearings();
else if (export_part == "scene_detail_belts")           scene_detail_belts();
else if (export_part == "scene_detail_el_yoke")         scene_detail_el_yoke();
else if (export_part == "scene_detail_base_adapter")    scene_detail_base_adapter();
else if (export_part == "scene_zenith_90")              scene_dish_pier(az = 0, el = 90);
