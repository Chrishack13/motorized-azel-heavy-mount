// ============================================================================
// All 18 Printable PETG Parts — Heavy-Duty Motorized Az/El Mount
// Every part has an *_assembled() module (mount coordinates) and a *_print()
// module oriented flat on Z = 0 within <= 190 x 190 x 190 mm (Ender 3 V2).
// ============================================================================

include <params.scad>
use <belt_pulleys.scad>

// Dispatch variable for CLI export: -D 'part="01_base_adapter_meade_v2"'
part = "none";

// ============================================================================
// 01: Meade v2.1 Universal Base Adapter (assembled Z = -14..0, spigot 0..3)
// ============================================================================
module p01_base_adapter_meade_assembled() {
    difference() {
        union() {
            // Upper Ø162 mm universal flange collar
            translate([0, 0, -meade_plate_h])
                cylinder(h = meade_plate_h, d = univ_flange_od, $fn = 96);
            // Rounded 128 x 104 mm base covering all Meade M5 corner holes cleanly
            translate([0, 0, -meade_plate_h])
                linear_extrude(height = meade_plate_h)
                    rrect2d(meade_plate_w, meade_plate_d, meade_plate_r);
            // Top centering spigot (Z = 0..3)
            cylinder(h = univ_spigot_h, d = univ_spigot_d, $fn = 48);
        }

        // 6x M8 clearance bores + bottom captive hex nut pockets (13.3 mm AF)
        bolt_circle_pts(univ_bolt_r, univ_bolt_angles) {
            translate([0, 0, -meade_plate_h - 1])
                cylinder(h = meade_plate_h + 2, d = univ_bolt_d, $fn = 32);
            hex_pocket(meade_m8_nut_af, meade_m8_nut_depth + eps, -meade_plate_h - eps);
        }

        // 12x M5 holes (Ø5.4 mm) + top counterbores (Ø10.5 x 6.5 mm deep)
        for (p = meade_m5_holes) {
            translate([p[0], p[1], -meade_plate_h - 1])
                cylinder(h = meade_plate_h + 2, d = meade_m5_d, $fn = 24);
            translate([p[0], p[1], -meade_m5_cb_depth])
                cylinder(h = meade_m5_cb_depth + eps, d = meade_m5_cb_d, $fn = 28);
        }

        // Central 1/4"-20 / M6 hole at (0, -20) + top counterbore
        translate([0, meade_m6_center_y, -meade_plate_h - 1])
            cylinder(h = meade_plate_h + 2, d = meade_m6_center_d, $fn = 28);
        translate([0, meade_m6_center_y, -meade_m5_cb_depth])
            cylinder(h = meade_m5_cb_depth + eps, d = 12.2, $fn = 28);
    }
}

module p01_base_adapter_meade_print() {
    translate([0, 0, meade_plate_h])
        p01_base_adapter_meade_assembled();
}

// ============================================================================
// 02: Heavy Pier Adapter (assembled Z = -16..0, spigot 0..3)
// ============================================================================
module p02_base_adapter_pier_assembled() {
    difference() {
        union() {
            // Main Ø162 mm flange body
            translate([0, 0, -pier_flange_h])
                cylinder(h = pier_flange_h, d = univ_flange_od, $fn = 96);
            // 4x scalloped outer anchor ears @ Ø148 BCD (30,150,210,330 deg -> clear of M8)
            bolt_circle_pts(pier_m10_r, pier_m10_angles)
                translate([0, 0, -pier_flange_h])
                    cylinder(h = pier_flange_h, r = pier_m10_ear_r, $fn = 36);
            // Top centering spigot (Z = 0..3) — flat underside at Z = -pier_flange_h (ZERO supports!)
            cylinder(h = univ_spigot_h, d = univ_spigot_d, $fn = 48);
        }

        // 6x M8 clearance bores + bottom captive hex pockets
        bolt_circle_pts(univ_bolt_r, univ_bolt_angles) {
            translate([0, 0, -pier_flange_h - 1])
                cylinder(h = pier_flange_h + 2, d = univ_bolt_d, $fn = 32);
            hex_pocket(meade_m8_nut_af, meade_m8_nut_depth + eps, -pier_flange_h - eps);
        }

        // 4x M10 outer anchor holes (Ø10.5 mm) + top washer counterbore
        bolt_circle_pts(pier_m10_r, pier_m10_angles) {
            translate([0, 0, -pier_flange_h - 1])
                cylinder(h = pier_flange_h + 2, d = pier_m10_d, $fn = 32);
            translate([0, 0, -7.0])
                cylinder(h = 7.5, d = 19.0, $fn = 36);
        }

        // Central 5/8"-11 (Ø16.2 mm) through bore + recessed 3/8"-16 bushing seat from top
        translate([0, 0, -pier_flange_h - 1])
            cylinder(h = pier_flange_h + univ_spigot_h + 2, d = pier_center_58_d, $fn = 36);
        translate([0, 0, -pier_flange_h - eps])
            cylinder(h = 6.0, d = 26.5, $fn = 36);
    }
}

module p02_base_adapter_pier_print() {
    // 100% flat base at Z = 0 — ZERO supports required!
    translate([0, 0, pier_flange_h])
        p02_base_adapter_pier_assembled();
}

// ============================================================================
// 03: 50 mm Mast Clamp Half-Collar (print x2 for Ø48-50 mm steel pipe)
// ============================================================================
module p03_mast_clamp_collar_local() {
    r_in  = mast_pipe_d / 2;
    r_out = r_in + mast_clamp_wall;   // 37.0 mm
    ear_x = r_out + 18.0;             // 55.0 mm (total width 110 mm)

    difference() {
        union() {
            // Half-ring shell (Y >= mast_clamp_gap)
            intersection() {
                cylinder(h = mast_clamp_h, r = r_out, $fn = 72);
                translate([-r_out - 5, mast_clamp_gap, -1])
                    cube([2 * r_out + 10, r_out + 5, mast_clamp_h + 2]);
            }
            // Twin clamping ears for 4x M8 bolts (2 per side)
            for (sx = [-1, 1]) {
                translate([sx > 0 ? r_in + 1 : -ear_x, mast_clamp_gap, 0])
                    cube([ear_x - r_in - 1, 17.5, mast_clamp_h]);
                // Rounded outer corner lip
                translate([sx * (ear_x - 3), mast_clamp_gap + 8.75, 0])
                    cylinder(h = mast_clamp_h, r = 8.75, $fn = 24);
            }
            // Outer circumferential stiffening ribs
            for (zr = [4, mast_clamp_h - 10]) {
                intersection() {
                    translate([0, 0, zr])
                        cylinder(h = 6, r = r_out + 3.0, $fn = 72);
                    translate([-r_out - 10, mast_clamp_gap, -1])
                        cube([2 * r_out + 20, r_out + 10, mast_clamp_h + 2]);
                }
            }
        }
        // Ø50 mm pipe bore with slight grip relief
        translate([0, 0, -1])
            cylinder(h = mast_clamp_h + 2, r = r_in, $fn = 72);
        // 4x M8 clamping bolt bores + rear hex pockets
        for (sx = [-1, 1], bz = [13.5, mast_clamp_h - 13.5]) {
            translate([sx * (r_out + 7.5), mast_clamp_gap - 1, bz])
                rotate([-90, 0, 0])
                    cylinder(h = 22.0, d = 8.5, $fn = 28);
            translate([sx * (r_out + 7.5), mast_clamp_gap + 12.0, bz])
                rotate([-90, 0, 0])
                    cylinder(h = 8.0, r = 13.3 / (2 * cos(30)), $fn = 6);
        }
        // Anti-slip internal grip grooves
        for (gz = [12, 27, 42])
            translate([0, 0, gz])
                cylinder(h = 1.6, r = r_in + 0.5, $fn = 72);
    }
}

module p03_mast_clamp_collar_print() {
    translate([0, -mast_clamp_gap, 0])
        p03_mast_clamp_collar_local();
}

// ============================================================================
// 04: Azimuth Base Housing (Z = 0..72.5, dual 30205 cups in O-arrangement)
// ============================================================================
module p04_az_base_housing_assembled() {
    barrel_od = 74.0;

    difference() {
        union() {
            // Universal bottom mounting flange (Z = 0..14, OD 162 mm)
            cylinder(h = univ_flange_h, d = univ_flange_od, $fn = 96);

            // Central bearing barrel (Z = 14..72.5)
            cylinder(h = az_housing_top_z, d = barrel_od, $fn = 72);

            // 6x heavy triangular radial gussets linking flange to bearing barrel
            for (a = [30, 90, 150, 210, 270, 330]) {
                rotate([0, 0, a])
                    hull() {
                        translate([barrel_od / 2 - 4, -5, univ_flange_h - eps])
                            cube([6, 10, az_housing_top_z - univ_flange_h - 4]);
                        translate([univ_flange_od / 2 - 14, -5, univ_flange_h - eps])
                            cube([10, 10, 8]);
                    }
            }

            // Flat stepped rear sliding shelf for Az Drive Pod (Z = 0..14, Y = -92..-50)
            // Pod slides along ±5 mm vertical M6 slots & pushes off jackscrew boss at Y=-88!
            translate([-44, -92, 0]) cube([88, 44, univ_flange_h]);
            // Rear jackscrew reaction lug (Z = 14..32, Y = -88..-78) — clear of pod front!
            translate([-12, -88, univ_flange_h - eps]) cube([24, 10, 18]);
        }

        // Centering pocket at (0, 0, 0): Ø22.4 x 3.5 mm deep
        translate([0, 0, -eps])
            cylinder(h = univ_pocket_depth + eps, d = univ_pocket_d, $fn = 48);

        // Central M12 / Ø25 shaft clearance bore
        translate([0, 0, -1])
            cylinder(h = az_housing_top_z + 2, d = 32.0, $fn = 64);

        // Lower 30205 tapered bearing cup bore (Z = 14.00..30.25)
        translate([0, 0, az_cup_low_z0 - eps])
            cylinder(h = b30205_t + eps, d = b30205_cup_bore, $fn = 72);

        // Upper 30205 tapered bearing cup bore (Z = 59.75..76.00; cone projects 1 mm proud!)
        translate([0, 0, az_cup_high_z0])
            cylinder(h = b30205_t + 1.0, d = b30205_cup_bore, $fn = 72);

        // 6x M8 universal mounting bolt holes + spotfaces on flange top
        bolt_circle_pts(univ_bolt_r, univ_bolt_angles) {
            translate([0, 0, -1])
                cylinder(h = univ_flange_h + 2, d = univ_bolt_d, $fn = 32);
            translate([0, 0, univ_flange_h - eps])
                cylinder(h = 40, d = 17.5, $fn = 32);
        }

        // 4x VERTICAL M6 clamping holes + underside captive hex nut pockets (sliding shelf!)
        // Pod sits on top of Z=14 flat shelf with ±5 mm Y-slots and bolts straight down!
        for (sx = [-30, 30], sy = [-84, -68]) {
            translate([sx, sy, -1])
                cylinder(h = univ_flange_h + 2, d = 6.4, $fn = 24);
            hex_pocket(10.3, 6.2, -eps);
        }

        // Horizontal M6 jackscrew hole pushing 05_az_drive_pod rearward (-Y) at Z = 23
        translate([0, -90, 23])
            rotate([-90, 0, 0])
                cylinder(h = 16, d = 6.4, $fn = 24);

        // Small AZ_HOME Hall-effect / optical limit switch mount holes at +X flank
        for (sy = [-8, 8])
            translate([barrel_od / 2 - 6, sy, 62])
                rotate([0, 90, 0])
                    cylinder(h = 12, d = 3.2, $fn = 20);
    }
}

module p04_az_base_housing_print() {
    p04_az_base_housing_assembled();
}

// ============================================================================
// 05: Azimuth Drive Pod (Z = 14..103, sliding flat base on Z=14!)
//   - Holds Az intermediate shaft 608-2RS bearings at (0, -134.1)
//   - Holds Az NEMA 17 vertical at (58.4, -134.1, Z = 14..54), ±4 mm slots
//   - 4x vertical ±5 mm M6 tension slots bolt solidly DOWN onto 04 shelf!
// ============================================================================
module p05_az_drive_pod_assembled() {
    z0 = 14.0;
    z_top = az_pod_top_z; // 103.0 (5.0 mm below turret_z0=108.0 & 8.5 mm below CW!)
    ix = az_inter_x;      // 0.0
    iy = az_inter_y;      // -134.1
    mx = az_motor_x;      // 58.4
    my = az_motor_y;      // -134.1

    difference() {
        union() {
            // Flat lower sliding flange resting solidly on 04's Z=14 shelf (Y=-92..-60)
            translate([-40, -92, z0])
                cube([80, 32, 10.0]);

            // Base plate linking sliding flange (Y=-92) to intermediate post & motor bay (Z=14..26)
            hull() {
                translate([-40, -92, z0]) cube([80, 10, 12]);
                translate([ix, iy, z0]) cylinder(h = 12, d = 38, $fn = 48);
                translate([mx + 22, my - 22, z0]) cylinder(h = 12, r = 5, $fn = 24);
                translate([mx + 22, my + 24, z0]) cylinder(h = 12, r = 5, $fn = 24);
            }

            // Stiff twin side ribs connecting sliding flange to lower intermediate boss
            for (sx = [-24, 14])
                hull() {
                    translate([sx, -92, z0]) cube([10, 14, 24]);
                    translate([ix - 15, iy - 12, z0]) cube([30, 24, 28]);
                }

            // Lower intermediate bearing housing (608-2RS at Z = 34..41)
            translate([ix, iy, z0])
                cylinder(h = 28.0, d = 36.0, $fn = 48);

            // Rigid -X vertical pillar (X = -44..-35, clears 96T GT2 at X=-32.5 by 2.5 mm!)
            hull() {
                translate([-44, -142, z0]) cube([9, 16, z_top - z0]);
                translate([-40, -92, z0]) cube([10, 16, 36]);
            }
            // Lower bridge from -X pillar to lower 608 hub
            hull() {
                translate([-44, -142, z0]) cube([9, 16, 28]);
                translate([ix, iy, z0]) cylinder(h = 28, d = 36, $fn = 48);
            }
            // Upper cantilevered bridge (Z = 95.2..103) — 0.7 mm clean gap above 600-3M-15 belt top (94.5)!
            hull() {
                translate([-44, -142, 95.2]) cube([10, 16, z_top - 95.2]);
                translate([ix, iy, 95.2]) cylinder(h = z_top - 95.2, d = 36, $fn = 48);
            }

            // NEMA 17 vertical mounting deck at Z = 54..58 (X=+36..+86: 3.5 mm clear of 96T!)
            hull() {
                translate([61.0, my, 54.0])
                    linear_extrude(height = 4.0)
                        rrect2d(50.0, 50.0, 5.0);
                // Side outer wall down to base plate (leaves -Y, +Y open for cooling & wiring!)
                translate([mx + 22, my - 24, z0]) cube([6, 48, 44]);
            }
            // Twin corner support posts under NEMA 17 deck at X=+36 (clear of 96T R=32.5 & belt!)
            translate([36.0, my - 25, z0]) cube([7, 7, 40]);
            translate([36.0, my + 18, z0]) cube([7, 7, 40]);
        }

        // Clear pocket inside motor bay (Z = 14..54) so 42x42x40 NEMA 17 slides right in
        translate([mx, my, z0 - 1])
            linear_extrude(height = 41.2)
                rrect2d(52.0, 44.0, 3.0);

        // NEMA 17 central boss clearance slot (±4 mm in X for Stage 1 GT2 belt tension!)
        translate([mx, my, 53.0])
            linear_extrude(height = 6.5)
                hull() {
                    translate([-4, 0]) circle(d = 23.0, $fn = 36);
                    translate([ 4, 0]) circle(d = 23.0, $fn = 36);
                }

        // 4x M3 NEMA 17 slotted mounting holes (±4 mm in X)
        for (sx = [-15.5, 15.5], sy = [-15.5, 15.5]) {
            translate([mx + sx, my + sy, 53.0])
                linear_extrude(height = 6.5)
                    hull() {
                        translate([-4, 0]) circle(d = 3.4, $fn = 20);
                        translate([ 4, 0]) circle(d = 3.4, $fn = 20);
                    }
        }

        // Intermediate shaft Ø12 mm through clearance in lower & upper bearing bosses
        translate([ix, iy, z0 - 1])
            cylinder(h = z_top - z0 + 2, d = 12.0, $fn = 32);

        // Lower 608-2RS bearing pocket (Z = 34.0..41.0)
        translate([ix, iy, 34.0])
            cylinder(h = b608_w + 2.0, d = b608_bore, $fn = 48);

        // Upper 608-2RS bearing pocket (Z = 95.5..102.5, retained cleanly above Z=95.2 bridge!)
        translate([ix, iy, 95.5])
            cylinder(h = b608_w + 2.0, d = b608_bore, $fn = 48);

        // Clear swept space for 96T GT2 pulley (Z = 53.5..72.0, R = 33.75) so zero rubbing
        translate([ix, iy, 53.5])
            cylinder(h = 18.5, d = 67.5, $fn = 64);

        // Clear swept space for 16T HTD-3M pulley (Z = 75.0..95.2)
        translate([ix, iy, 75.0])
            cylinder(h = 20.3, d = 26.0, $fn = 40);

        // 4x VERTICAL M6 slotted mounting channels (±5 mm travel in Y for Stage 2 tension!)
        for (sx = [-30, 30], sy = [-84, -68]) {
            translate([sx, sy, z0 - 1])
                linear_extrude(height = 14.0)
                    hull() {
                        translate([0, -5]) circle(d = 6.4, $fn = 24);
                        translate([0,  5]) circle(d = 6.4, $fn = 24);
                    }
        }
    }
}

module p05_az_drive_pod_print() {
    translate([-22, 118, -14.0])
        p05_az_drive_pod_assembled();
}

// ============================================================================
// 06: 176T HTD-3M Bull Pulley (Az & El, print x2)
// ============================================================================
module p06_bull_pulley_print() {
    bull_pulley_176t_htd3m();
}

// ============================================================================
// 07: 96T GT2 Intermediate Pulley (Az & El, print x2)
// ============================================================================
module p07_inter_pulley_print() {
    inter_pulley_96t_gt2();
}

// ============================================================================
// 08: Azimuth Turret Deck (184 x 178 x 20 mm, Z = 108..128 + Ø88 collar 98..108)
// ============================================================================
module p08_az_turret_deck_assembled() {
    translate([0, 0, turret_z0]) {
        difference() {
            union() {
                // Main turret plate (Z = 108..128 -> 5.0 mm clear above Az drive pod!)
                translate([0, turret_cy, 0])
                    linear_extrude(height = turret_h)
                        rrect2d(turret_w, turret_d, 10.0);
                // Integral Ø88 mm riser collar (Z = 98..108) bolting straight to Az bull pulley!
                translate([0, 0, -turret_collar_h])
                    cylinder(h = turret_collar_h + eps, d = turret_collar_d, $fn = 72);
            }
            // Center Ø25.2 mm Az steel shaft bore
            translate([0, 0, -turret_collar_h - 1])
                cylinder(h = turret_h + turret_collar_h + 2, d = 25.2, $fn = 64);
            // Center M12 preload washer recess on top face (Z = 123..128)
            translate([0, 0, turret_h - 5.0])
                cylinder(h = 6.0, d = 42.0, $fn = 48);

            // 6x M6 torque bolt circle @ Ø68.0 mm (bolts directly down into Az Bull Pulley!)
            bolt_circle_pts(htd_bolt_r, [0, 60, 120, 180, 240, 300]) {
                translate([0, 0, -turret_collar_h - 1])
                    cylinder(h = turret_h + turret_collar_h + 2, d = htd_bolt_d, $fn = 32);
                translate([0, 0, turret_h - 6.5])
                    cylinder(h = 7.0, d = 11.2, $fn = 28);
            }

            // 8x M6 mounting holes for twin Yoke Cheeks (X = ±70, 4 per side)
            for (sx = [-yoke_x_center, yoke_x_center],
                 sy = [-58, -20, 20, 58]) {
                translate([sx, sy, -1])
                    cylinder(h = turret_h + 2, d = 6.4, $fn = 28);
                translate([sx, sy, -eps])
                    cylinder(h = 6.5, d = 11.4, $fn = 28);
            }

            // 4x M5 mounting holes for Under-Axis El Drive Cradle (11)
            for (sx = [-42, 42], sy = [-44, 44]) {
                translate([sx, sy, -1])
                    cylinder(h = turret_h + 2, d = 5.4, $fn = 24);
            }

            // Cable pass-through slot behind Az pulley center (for El motor/encoder loom)
            translate([0, -64, -1])
                linear_extrude(height = turret_h + 2)
                    rrect2d(32.0, 14.0, 5.0);

            // Weight-saving pockets on front corners (clear of drive cradle)
            for (sx = [-44, 44])
                translate([sx, 68, -1])
                    linear_extrude(height = turret_h + 2)
                        rrect2d(18.0, 14.0, 4.0);
        }
    }
}

module p08_az_turret_deck_print() {
    // Flip upside down so flat top face sits on Z = 0, integral collar points upward (ZERO supports!)
    translate([0, -turret_cy, turret_z1])
        rotate([180, 0, 0])
            p08_az_turret_deck_assembled();
}

// ============================================================================
// 09 & 10: Symmetric A-Frame Twin Yoke Cheeks (X = ±70 -> ±58..±82, Z=128..326)
//   - 198 mm tall x 148 mm deep x 24 mm thick (fits 220x220 Ender 3 V2!)
//   - Ends at Y = -72 mm (18 mm clear of El=90° cradle deck at Y=-90!)
//   - 30205 bearing cup bore (Ø52.15 mm) at (Y = 0, Z = 298)
// ============================================================================
module yoke_cheek_profile_2d() {
    // 2D in YZ plane: local X_2d -> world Y, local Y_2d -> world Z
    hull() {
        // Base flange resting on turret deck (Y = -72..+76, Z = 128..140)
        translate([yoke_y_min, yoke_z0])
            square([yoke_y_max - yoke_y_min, 12.0]);
        // Upper bearing boss centered at (0, 298) radius 28 -> top Z = 326!
        translate([0, el_z])
            circle(r = 28.0, $fn = 64);
    }
}

module yoke_cheek_common(is_right = false) {
    // Built in local X in [-12, +12], Y in [yoke_y_min, yoke_y_max], Z in [yoke_z0, yoke_z1]
    difference() {
        union() {
            // Main cheek body (24 mm thick)
            translate([-yoke_thick / 2, 0, 0])
                rotate([90, 0, 90])
                    linear_extrude(height = yoke_thick)
                        yoke_cheek_profile_2d();

            // Heavy outer rim ribs for torsional rigidity
            for (sy = [-48, 42]) {
                hull() {
                    translate([-yoke_thick / 2, sy, yoke_z0])
                        cube([yoke_thick, 10, 12]);
                    translate([-yoke_thick / 2, sy * 0.42, el_z - 16])
                        cube([yoke_thick, 10, 10]);
                }
            }

            // AS5600 encoder & limit switch mount tab on outer face of right cheek
            // Positioned at Y = -44..-22 (4.0 mm clear behind Ø36 mm CW thrust sleeve!)
            if (is_right) {
                translate([yoke_thick / 2 - eps, -44, el_z - 16])
                    cube([6.5, 22, 32]);
            }
        }

        // Through clearance bore for Ø25 El shaft
        translate([-yoke_thick / 2 - 1, 0, el_z])
            rotate([0, 90, 0])
                cylinder(h = yoke_thick + 2, d = 31.0, $fn = 56);

        // 30205 tapered bearing cup bore (Ø52.15 mm x 16.25 mm deep from OUTER face!)
        cup_x0 = is_right ? (yoke_thick / 2 - b30205_t) : (-yoke_thick / 2 - eps);
        translate([cup_x0, 0, el_z])
            rotate([0, 90, 0])
                cylinder(h = b30205_t + eps, d = b30205_cup_bore, $fn = 72);

        // Symmetric A-frame triangular lightening windows (leaving strong diagonal trusses!)
        translate([-yoke_thick / 2 - 1, 0, 0])
            rotate([90, 0, 90])
                linear_extrude(height = yoke_thick + 2) {
                    // Front window
                    polygon([[10, 166], [48, 166], [18, 252]]);
                    // Rear window
                    polygon([[-44, 166], [-6, 166], [-16, 252]]);
                }

        // 4x M6 bottom mounting holes into Turret Deck
        for (sy = [-58, -20, 20, 58]) {
            translate([0, sy, yoke_z0 - 1])
                cylinder(h = 24.0, d = 6.4, $fn = 24);
        }

        // 4x M6 vertically-slotted holes (±4 mm in Z) for Under-Axis El Drive Cradle (11)!
        for (sy = [-44, 44]) {
            translate([-yoke_thick / 2 - 1, sy, 152])
                rotate([0, 90, 0])
                    linear_extrude(height = yoke_thick + 2)
                        hull() {
                            translate([-4.0, 0]) circle(d = 6.4, $fn = 24);
                            translate([ 4.0, 0]) circle(d = 6.4, $fn = 24);
                        }
        }

        // AS5600 encoder & EL_MIN/MAX switch holes on right cheek tab
        if (is_right) {
            for (sz = [el_z - 9, el_z + 9])
                translate([yoke_thick / 2 - 2, -33, sz])
                    rotate([0, 90, 0])
                        cylinder(h = 10, d = 3.2, $fn = 20);
        }
    }
}

module p09_el_yoke_cheek_left_assembled() {
    translate([-yoke_x_center, 0, 0])
        yoke_cheek_common(is_right = false);
}

module p10_el_yoke_cheek_right_assembled() {
    translate([yoke_x_center, 0, 0])
        yoke_cheek_common(is_right = true);
}

module p09_el_yoke_cheek_left_print() {
    // Lay flat on outer side face (Z=0..24)
    translate([-(yoke_y_min + yoke_y_max) / 2, -(yoke_z0 + yoke_z1) / 2, yoke_thick / 2])
        rotate([0, -90, 0])
            yoke_cheek_common(is_right = false);
}

module p10_el_yoke_cheek_right_print() {
    translate([-(yoke_y_min + yoke_y_max) / 2, -(yoke_z0 + yoke_z1) / 2, yoke_thick / 2])
        rotate([0, -90, 0])
            yoke_cheek_common(is_right = true);
}

// ============================================================================
// 11: Under-Axis Elevation Drive Cradle (v3.0 — X=-58..+58, Y=-58..+64, Z=128..188)
//   - Sits ENTIRELY BELOW Elevation pivot -> 100% clear of 0°–90° cradle & payloads!
//   - Holds El intermediate shaft 608-2RS at (Y = +28.0, Z = 167.0)
//   - Holds El NEMA 17 horizontal at (Y = -30.4, Z = 167.0), shaft +X
//   - 100% OPEN BELT CORRIDORS: HTD-3M X∈[-12.5,+12.5], GT2 X∈[+24.8,+41.2]
// ============================================================================
module p11_el_rear_brace_assembled() {
    x_in = yoke_x_center - yoke_thick / 2;  // 58.0
    iy   = el_inter_y;                      // +28.0
    iz   = el_inter_z;                      // 167.0
    my   = el_motor_y;                      // -30.4
    mz   = el_motor_z;                      // 167.0
    plate_x = 20.0;                         // NEMA 17 mounting face (motor X=-20..+20)

    difference() {
        union() {
            // Left & right side mounting rails bolted directly to inner yoke cheeks (X=±58)
            for (sx = [-x_in, x_in - 12])
                translate([sx, -56, yoke_z0])
                    cube([12, 114, 34]);

            // Low flat bottom cross-tie rails (Z=128..133.5 -> clears 96T Z=134.5 & belts!)
            translate([-x_in, -56, yoke_z0])
                cube([2 * x_in, 24, 5.5]);
            translate([-x_in, 34, yoke_z0])
                cube([2 * x_in, 24, 5.5]);

            // Left 608-2RS bearing boss at X = -24..-13 (clear of HTD-3M at X=-11..+11!)
            translate([-24, iy, iz])
                rotate([0, 90, 0])
                    cylinder(h = 11, d = 34.0, $fn = 48);
            // Left spine tying bearing boss straight into left side rail (-58..-46)
            translate([-x_in, iy - 10, yoke_z0])
                cube([44, 20, iz - yoke_z0 + 17]);

            // Right 608-2RS bearing boss at X = +43.5..+58 (clears 96T collar X=42.9 + ties to cheek!)
            translate([43.5, iy, iz])
                rotate([0, 90, 0])
                    cylinder(h = 14.5, d = 34.0, $fn = 48);
            // Right spine supporting bearing boss straight from base rail (Z=128)
            translate([43.5, iy - 10, yoke_z0])
                cube([14.5, 20, iz - yoke_z0 + 17]);

            // NEMA 17 horizontal mounting plate at X = +20..+24.5 (clear of GT2 X=+26..+38!)
            translate([plate_x, my, mz])
                rotate([0, 90, 0])
                    linear_extrude(height = 4.5)
                        rrect2d(50.0, 54.0, 5.0);
            // Anchor NEMA plate down to front bottom rail (Z=128..146, clear of belt!)
            translate([plate_x, -56, yoke_z0])
                cube([4.5, 50, 20]);
            // Rear vertical stiffener post behind motor body (X=-24..-20, Y=-56..-48)
            translate([-24, -56, yoke_z0])
                cube([48.5, 6, 48]);
        }

        // Intermediate shaft Ø12 mm through-bore at (Y = +28, Z = 167)
        translate([-x_in - 1, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = 2 * x_in + 2, d = 12.0, $fn = 36);

        // Twin 608-2RS bearing pockets (Ø22.2 mm)
        translate([-24.5, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = b608_w + 1.5, d = b608_bore, $fn = 48);
        translate([43.5, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = b608_w + 1.5, d = b608_bore, $fn = 48);

        // Swept clearance for 96T GT2 pulley & collar at X = +24.8..+43.3 (OD 68 mm)
        translate([24.8, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = 18.5, d = 68.0, $fn = 64);

        // Open Stage-1 GT2 belt slot between motor (-30.4) & inter (+28.0) at X=+24.8..+41.5
        translate([24.8, my - 10, iz - 34.0])
            cube([16.7, 74.0, 68.0]);

        // Swept clearance for 16T HTD-3M pulley & belt corridor at X = -12.8..+12.8
        translate([-12.8, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = 25.6, d = 28.0, $fn = 40);
        // Open upward Stage-2 HTD-3M corridor (X=-12.8..+12.8, Y=-2..+50, Z=154..220)
        translate([-12.8, -2, 152])
            cube([25.6, 56, 60]);

        // Clear bay for NEMA 17 motor body (X = -21..+20, Y = -52..-8, Z = 144..190)
        translate([-21, my - 22.0, mz - 22.5])
            cube([41.2, 44.0, 45.0]);

        // NEMA 17 boss slot (±4 mm in Y for Stage 1 GT2 belt tension!)
        translate([plate_x - 1, my, mz])
            rotate([0, 90, 0])
                linear_extrude(height = 7.0)
                    hull() {
                        translate([0, -4]) circle(d = 23.0, $fn = 36);
                        translate([0,  4]) circle(d = 23.0, $fn = 36);
                    }

        // 4x M3 NEMA 17 slotted holes (±4 mm in Y)
        for (sy = [-15.5, 15.5], sz = [-15.5, 15.5]) {
            translate([plate_x - 1, my + sy, mz + sz])
                rotate([0, 90, 0])
                    linear_extrude(height = 7.0)
                        hull() {
                            translate([0, -4]) circle(d = 3.4, $fn = 20);
                            translate([0,  4]) circle(d = 3.4, $fn = 20);
                        }
        }

        // 4x M6 side holes matching left & right yoke cheeks (Y = ±44, Z = 152)
        for (sy = [-44, 44]) {
            translate([-x_in - 1, sy, 152])
                rotate([0, 90, 0])
                    cylinder(h = 2 * x_in + 2, d = 6.4, $fn = 24);
        }

        // 4x M5 bottom holes into turret deck (X = ±42, Y = ±44)
        for (sx = [-42, 42], sy = [-44, 44]) {
            translate([sx, sy, yoke_z0 - 1])
                cylinder(h = 12, d = 5.4, $fn = 24);
        }
    }
}

module p11_el_rear_brace_print() {
    translate([0, 0, -yoke_z0])
        p11_el_rear_brace_assembled();
}

// ============================================================================
// 12: Elevation Saddle Cradle (local origin = El axis (0, 0, Z_el=286))
//   - Straddles 176T El Bull Pulley (X = -11..+11)
//   - Bolts onto pulley via 6x M6 @ Ø68 mm (EXACT 0° phase alignment!)
//   - Universal Payload Deck (120x110x14 mm) at Z_local = 90..104 (3.0 mm air gap!)
// ============================================================================
module p12_el_saddle_cradle_local() {
    arm_x0 = 11.2;          // clears bull pulley flange face (X = ±11.0)
    arm_t  = 12.0;          // arms at X = ±11.2..±23.2 (32.8 mm clear of cheeks ±56!)

    difference() {
        union() {
            // Solid 14 mm Top Universal Payload Deck (Z_local = +90..+104)
            translate([0, 0, deck_top_z_local - deck_t])
                linear_extrude(height = deck_t)
                    rrect2d(deck_w, deck_d, 8.0);

            // Twin straddle arms descending to Ø68 mm torque bolt ring & Ø25 shaft hub
            for (sx = [-1, 1]) {
                hull() {
                    translate([sx > 0 ? arm_x0 : -(arm_x0 + arm_t), -50, deck_top_z_local - deck_t])
                        cube([arm_t, 100, 6.0]);
                    translate([sx > 0 ? arm_x0 : -(arm_x0 + arm_t), 0, 0])
                        rotate([0, 90, 0])
                            cylinder(h = arm_t, d = 88.0, $fn = 72);
                }
            }
        }

        // Arch slot clearing 176T El Bull Pulley (X = -11.2..+11.2, D = 179.0 mm -> 3.0 mm air gap!)
        translate([-arm_x0, 0, 0])
            rotate([0, 90, 0])
                cylinder(h = 2 * arm_x0, d = htd_flange_od_large + 5.0, $fn = 96);

        // Center Ø25.2 mm El steel shaft bore
        translate([-(arm_x0 + arm_t + 1), 0, 0])
            rotate([0, 90, 0])
                cylinder(h = 2 * (arm_x0 + arm_t + 1), d = 25.2, $fn = 64);

        // 6x M6 torque bolt circle @ Ø68.0 mm — EXACT 0° alignment with rotate([0,90,0]) bull pulley!
        for (a = [0, 60, 120, 180, 240, 300]) {
            rotate([a, 0, 0])
                translate([-(arm_x0 + arm_t + 1), 0, -htd_bolt_r])
                    rotate([0, 90, 0])
                        cylinder(h = 2 * (arm_x0 + arm_t + 1), d = htd_bolt_d, $fn = 28);
        }

        // 80 x 80 mm M6 Universal Payload Grid (4 corner + 4 mid-edge + center)
        for (gx = [-deck_grid / 2, deck_grid / 2], gy = [-deck_grid / 2, deck_grid / 2]) {
            translate([gx, gy, deck_top_z_local - deck_t - 1])
                cylinder(h = deck_t + 2, d = 6.4, $fn = 28);
            // Bottom M6 hex nut pocket
            hex_pocket(10.3, 5.2, deck_top_z_local - deck_t - eps);
        }
        // Extra 4x M6 holes @ (±40, 0) and (0, ±40)
        for (p = [[-40, 0], [40, 0], [0, -40], [0, 40]]) {
            translate([p[0], p[1], deck_top_z_local - deck_t - 1])
                cylinder(h = deck_t + 2, d = 6.4, $fn = 24);
        }
    }
}

module p12_el_saddle_cradle_print() {
    // Flip upside down so flat 120 x 110 mm Payload Deck sits cleanly on Z = 0!
    translate([0, 0, deck_top_z_local])
        rotate([180, 0, 0])
            p12_el_saddle_cradle_local();
}

// ============================================================================
// 13: Payload Vixen Dovetail Saddle (bolts onto 80 x 80 mm M6 grid)
// ============================================================================
module p13_payload_vixen_saddle_local() {
    base_h = 12.0;
    jaw_h  = 16.0;
    difference() {
        union() {
            linear_extrude(height = base_h)
                rrect2d(104.0, 116.0, 6.0);
            // Left fixed dovetail jaw
            translate([-38, -58, base_h - eps])
                cube([18, 116, jaw_h + eps]);
            // Right angled clamp jaw
            translate([20, -58, base_h - eps])
                cube([24, 116, jaw_h + eps]);
        }
        // Vixen 75-deg dovetail pocket (44 mm bottom, ~36 mm top throat)
        translate([0, -65, base_h])
            rotate([-90, 0, 0])
                linear_extrude(height = 130)
                    polygon([[-22.2, 0], [22.2, 0], [18.0, 17.0], [-18.0, 17.0]]);
        // 4x M6 grid mounting holes (80 x 80 mm) + DEEP top counterbores clearing clamping jaws!
        for (gx = [-40, 40], gy = [-40, 40]) {
            translate([gx, gy, -1])
                cylinder(h = base_h + jaw_h + 2, d = 6.4, $fn = 24);
            translate([gx, gy, 6.0])
                cylinder(h = base_h + jaw_h, d = 12.0, $fn = 28);
        }
        // Twin M6 brass-thumbscrew clamping holes on +X jaw
        for (sy = [-34, 34]) {
            translate([16, sy, base_h + 8.5])
                rotate([0, 90, 0])
                    cylinder(h = 30, d = 6.4, $fn = 24);
        }
    }
}

module p13_payload_vixen_saddle_print() {
    p13_payload_vixen_saddle_local();
}

// ============================================================================
// 14: Payload Offset Dish Mast Bracket (bolts onto 80 x 80 mm M6 grid)
// ============================================================================
module p14_payload_dish_mast_bracket_local() {
    base_h = 12.0;
    difference() {
        union() {
            // Base plate matching 108 x 104 mm cradle deck (4 mm clear inside ±58 cheeks!)
            linear_extrude(height = base_h)
                rrect2d(108.0, 104.0, 6.0);
            // Narrowed gusset cradle (60 mm wide -> 10 mm clear around M6 bolts @ ±40!)
            hull() {
                translate([-30, -32, base_h - eps]) cube([60, 80, 8]);
                translate([-30, 12, base_h + 52]) cube([60, 36, 38]);
            }
            // Twin Ø50 mm mast clamp boss ears on forward face
            translate([0, 48, base_h + 44])
                rotate([-90, 0, 0])
                    cylinder(h = 26, d = 76, $fn = 48);
        }
        // 4x M6 grid mounting holes (80 x 80 mm)
        for (gx = [-40, 40], gy = [-40, 40]) {
            translate([gx, gy, -1])
                cylinder(h = base_h + 2, d = 6.4, $fn = 24);
        }
        // 4x M8 dish backing-plate bolt pattern (64 x 54 mm)
        for (sx = [-32, 32], sz = [-27, 27]) {
            translate([sx, 10, base_h + 44 + sz])
                rotate([-90, 0, 0])
                    cylinder(h = 72, d = 8.5, $fn = 28);
        }
        // Weight-relief cavity through side of bracket
        translate([-50, -18, base_h + 18])
            cube([100, 30, 34]);
        // Center Ø50.2 mm mast spigot bore on front face
        translate([0, 56, base_h + 44])
            rotate([-90, 0, 0])
                cylinder(h = 22, d = 50.2, $fn = 64);
    }
}

module p14_payload_dish_mast_bracket_print() {
    p14_payload_dish_mast_bracket_local();
}

// ============================================================================
// 15: Counterweight Arm Hub (print x2, clamps Ø25 El shaft at X = ±106)
//   - Arm extends at -135° (rearward & downward) to R_cw = 112 mm!
//   - Integrated 16 mm Ø36 thrust sleeve presses 30205 inner cone directly!
//   - Captive M12 hex nut pocket + stepped Ø28 mm Decathlon barbell collar!
// ============================================================================
module p15_counterweight_arm_hub_local() {
    arm_w = cw_arm_w;       // 20.0 mm (local X = -10..+10 -> world X = ±96..±116)
    ang   = cw_arm_angle_deg; // -135°
    tip_y = cw_arm_r * cos(ang); // -79.2 mm
    tip_z = cw_arm_r * sin(ang); // -79.2 mm

    difference() {
        union() {
            // Integrated 16 mm Ø36 mm inner-race preload thrust sleeve (X = -26..-10)
            translate([-arm_w / 2 - 16.0, 0, 0])
                rotate([0, 90, 0])
                    cylinder(h = 16.0 + eps, d = 36.0, $fn = 56);
            // Split shaft clamping boss at (0, 0, 0)
            rotate([0, 90, 0])
                cylinder(h = arm_w, d = 46.0, center = true, $fn = 56);
            // Clamping ear tab opposite arm
            rotate([ang + 180, 0, 0])
                translate([-arm_w / 2, 12, -16])
                    cube([arm_w, 18, 32]);
            // Tapered rigid arm extending at -135° to R_cw = 112 mm
            hull() {
                rotate([0, 90, 0])
                    cylinder(h = arm_w, d = 40.0, center = true, $fn = 48);
                translate([0, tip_y, tip_z])
                    rotate([0, 90, 0])
                        cylinder(h = arm_w, d = 38.0, center = true, $fn = 48);
            }
            // Stepped barbell plate locator stub (Ø28 mm x 22 mm, protrudes outward +X)
            translate([arm_w / 2 - eps, tip_y, tip_z])
                rotate([0, 90, 0])
                    cylinder(h = 22.0, d = 28.0, $fn = 48);
        }
        // Ø25.1 mm shaft clamp bore (extends through thrust sleeve!)
        translate([-arm_w / 2 - 17, 0, 0])
            rotate([0, 90, 0])
                cylinder(h = arm_w + 18, d = 25.1, $fn = 56);
        // Split slot opposite arm
        rotate([ang + 180, 0, 0])
            translate([-arm_w / 2 - 1, 8.0, -1.2])
                cube([arm_w + 2, 24.0, 2.4]);
        // M6 clamping bolt cross-hole
        rotate([ang + 180, 0, 0])
            translate([0, 21, -20])
                cylinder(h = 40, d = 6.4, $fn = 24);
        // M12 through-bore + inner captive M12 hex nut pocket (19.4 mm AF) at tip
        translate([-arm_w / 2 - 1, tip_y, tip_z])
            rotate([0, 90, 0])
                cylinder(h = arm_w + 25, d = 12.5, $fn = 32);
        translate([-arm_w / 2 - eps, tip_y, tip_z])
            rotate([0, 90, 0])
                cylinder(h = 10.2, r = 19.4 / (2 * cos(30)), $fn = 6);
        // Weight-relief slot along middle of arm
        hull() {
            translate([-arm_w / 2 - 1, 38 * cos(ang), 38 * sin(ang)])
                rotate([0, 90, 0]) cylinder(h = arm_w + 2, d = 14, $fn = 24);
            translate([-arm_w / 2 - 1, 74 * cos(ang), 74 * sin(ang)])
                rotate([0, 90, 0]) cylinder(h = arm_w + 2, d = 14, $fn = 24);
        }
    }
}

module p15_counterweight_arm_hub_print() {
    // Lay flat on outer arm side (X=+10) so thrust sleeve & barbell stub point cleanly UP (+Z)!
    translate([0, 0, arm_print_z()])
        rotate([0, -90, 0])
            p15_counterweight_arm_hub_local();
}
function arm_print_z() = 26.0;

// ============================================================================
// 16 & 17: Electronics Enclosure Body & Lid (ESP32 + 2x TMC2209 + Buck)
// ============================================================================
module p16_elec_body_local() {
    difference() {
        union() {
            linear_extrude(height = elec_body_h)
                rrect2d(elec_w, elec_d, 6.0);
            // Twin side mounting ears (fits heavy pier or base rail)
            for (sx = [-elec_w / 2 - 8, elec_w / 2 + 8], sy = [-28, 28])
                translate([sx, sy, 0])
                    cylinder(h = 6.0, d = 18.0, $fn = 28);
        }
        // Hollow interior cavity
        translate([0, 0, elec_wall])
            linear_extrude(height = elec_body_h)
                rrect2d(elec_w - 2 * elec_wall, elec_d - 2 * elec_wall, 4.0);
        // 4x corner M4 lid-screw pilot holes (leaves solid corner bosses!)
        // Re-add corner bosses then drill cleanly below
        // Cable gland holes: 3x GX16 (Ø16.2: GX16-4, GX16-6, E-Stop) on -Y, DC (Ø12.5) + USB-C (14x10) on +X
        for (gx = [-38, 0, 38])
            translate([gx, -elec_d / 2 - 1, 22])
                rotate([-90, 0, 0])
                    cylinder(h = 10, d = 16.2, $fn = 32);
        translate([elec_w / 2 - 6, -16, 22])
            rotate([0, 90, 0])
                cylinder(h = 10, d = 12.5, $fn = 28);
        translate([elec_w / 2 - 6, 16, 22])
            rotate([0, 90, 0])
                linear_extrude(height = 10)
                    rrect2d(10, 14, 2);
        // Real 40x40 mm cooling fan vent cutout (Ø37 mm + 4x M3 @ 32x32 mm) on -X wall
        translate([-elec_w / 2 - 1, 0, 24])
            rotate([0, 90, 0]) {
                cylinder(h = 10, d = 34.0, $fn = 40);
                for (fy = [-16, 16], fz = [-16, 16])
                    translate([fy, fz, 0]) cylinder(h = 10, d = 3.2, $fn = 18);
            }
        // Mounting ear M5 holes
        for (sx = [-elec_w / 2 - 8, elec_w / 2 + 8], sy = [-28, 28])
            translate([sx, sy, -1])
                cylinder(h = 10, d = 5.4, $fn = 24);
    }
    // 4x internal corner screw bosses with M4 pilots + 4x PCB standoffs
    difference() {
        union() {
            for (sx = [-1, 1], sy = [-1, 1])
                translate([sx * (elec_w / 2 - 7), sy * (elec_d / 2 - 7), elec_wall])
                    cylinder(h = elec_body_h - elec_wall, d = 11.0, $fn = 24);
            for (px = [-42, 42], py = [-30, 30])
                translate([px, py, elec_wall])
                    cylinder(h = 6.0, d = 7.5, $fn = 20);
        }
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * (elec_w / 2 - 7), sy * (elec_d / 2 - 7), elec_body_h - 16])
                cylinder(h = 18, d = 3.5, $fn = 20);
        for (px = [-42, 42], py = [-30, 30])
            translate([px, py, elec_wall + 1])
                cylinder(h = 7, d = 2.6, $fn = 16);
    }
}

module p17_elec_lid_local() {
    difference() {
        union() {
            linear_extrude(height = elec_lid_h - 4.0)
                rrect2d(elec_w, elec_d, 6.0);
            // Inner sealing lip
            translate([0, 0, elec_lid_h - 4.0 - eps])
                linear_extrude(height = 4.0)
                    rrect2d(elec_w - 2 * elec_wall - 0.8, elec_d - 2 * elec_wall - 0.8, 3.6);
        }
        // Hollow inner lid relief
        translate([0, 0, 3.0])
            linear_extrude(height = elec_lid_h)
                rrect2d(elec_w - 18, elec_d - 18, 4.0);
        // 4x corner M4 counterbored screws
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * (elec_w / 2 - 7), sy * (elec_d / 2 - 7), -1])
                cylinder(h = elec_lid_h + 2, d = 4.4, $fn = 24);
            translate([sx * (elec_w / 2 - 7), sy * (elec_d / 2 - 7), -eps])
                cylinder(h = 3.6, d = 8.4, $fn = 24);
        }
        // 0.96" SSD1306 OLED window cutout (27.0 x 14.5 mm) + 4x M2 mount bosses
        translate([0, -14, -1])
            linear_extrude(height = elec_lid_h + 2)
                rrect2d(27.0, 14.5, 1.5);
        for (ox = [-11.75, 11.75], oy = [-25.75, -2.25])
            translate([ox, oy, -1])
                cylinder(h = elec_lid_h + 2, d = 2.4, $fn = 16);
        // Subtle ventilation louver slots above OLED
        for (ly = [10, 17, 24])
            translate([-24, ly, -1])
                cube([48, 2.4, 8.0]);
    }
}

// ============================================================================
// 18: Fit-Test Bearing & Belt Calibration Coupon (Ender 3 V2 gauge)
// ============================================================================
module p18_fit_test_gauge_print() {
    w = 132.0;
    d = 76.0;
    h = 14.0;
    difference() {
        union() {
            linear_extrude(height = h)
                rrect2d(w, d, 6.0);
            // Raised GT2 tooth arc test tab on +Y edge
            translate([-34, d / 2 - 2, 0])
                intersection() {
                    linear_extrude(height = 10.0, convexity = 4)
                        translate([0, -24]) gt2_2d(96);
                    translate([-22, -4, -1]) cube([44, 14, 12]);
                }
            // Raised HTD-3M tooth arc test tab on +Y edge
            translate([26, d / 2 - 2, 0])
                intersection() {
                    linear_extrude(height = 10.0, convexity = 4)
                        translate([0, -78]) htd3m_2d(176);
                    translate([-26, -4, -1]) cube([52, 14, 12]);
                }
        }
        // 30205 tapered bearing cup bore (Ø52.15 mm)
        translate([-30, -2, -1])
            cylinder(h = h + 2, d = b30205_cup_bore, $fn = 72);
        // Ø25.2 mm steel tube pocket
        translate([22, -14, -1])
            cylinder(h = h + 2, d = 25.2, $fn = 56);
        // 608-2RS bearing bore (Ø22.2 mm)
        translate([48, 12, -1])
            cylinder(h = h + 2, d = b608_bore, $fn = 48);
        // Ø8.15 mm intermediate rod hole + M6/M8/M12 bolt check holes + M3 hex nut check
        translate([22, 18, -1]) cylinder(h = h + 2, d = 8.15, $fn = 28);
        translate([48, -18, -1]) cylinder(h = h + 2, d = 6.4, $fn = 24);
        translate([48, -3, -1]) cylinder(h = h + 2, d = 8.5, $fn = 28);
        translate([-1, -24, -1]) cylinder(h = h + 2, d = 12.4, $fn = 32);
        translate([-50, 26, -eps]) cube([2.8, 5.7, 6.0], center = true);
    }
}

// ============================================================================
// Top-Level CLI Dispatch (all 18 printable parts)
// ============================================================================
if (part == "01_base_adapter_meade_v2")        p01_base_adapter_meade_print();
else if (part == "02_base_adapter_heavy_pier") p02_base_adapter_pier_print();
else if (part == "03_mast_clamp_50mm_collar")  p03_mast_clamp_collar_print();
else if (part == "04_az_base_housing")         p04_az_base_housing_print();
else if (part == "05_az_drive_pod")            p05_az_drive_pod_print();
else if (part == "06_bull_pulley_176t_htd3m")  p06_bull_pulley_print();
else if (part == "07_inter_pulley_96t_gt2")    p07_inter_pulley_print();
else if (part == "08_az_turret_deck")          p08_az_turret_deck_print();
else if (part == "09_el_yoke_cheek_left")      p09_el_yoke_cheek_left_print();
else if (part == "10_el_yoke_cheek_right")     p10_el_yoke_cheek_right_print();
else if (part == "11_el_yoke_rear_drive_brace") p11_el_rear_brace_print();
else if (part == "12_el_saddle_cradle")        p12_el_saddle_cradle_print();
else if (part == "13_payload_vixen_saddle")    p13_payload_vixen_saddle_print();
else if (part == "14_payload_dish_mast_bracket") p14_payload_dish_mast_bracket_print();
else if (part == "15_counterweight_arm_hub")   p15_counterweight_arm_hub_print();
else if (part == "16_electronics_enclosure_body") p16_elec_body_local();
else if (part == "17_electronics_enclosure_lid")  p17_elec_lid_local();
else if (part == "18_fit_test_bearing_belt_gauge") p18_fit_test_gauge_print();
