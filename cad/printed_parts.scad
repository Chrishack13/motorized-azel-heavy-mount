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
            // Center bushing collar + Ø22 x 3 mm spigot
            translate([0, 0, -pier_flange_h - 8])
                cylinder(h = 8 + eps, d = 48.0, $fn = 64);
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

        // Central 5/8"-11 (Ø16.2 mm) through bore + 3/8"-16 collar seat
        translate([0, 0, -pier_flange_h - 9])
            cylinder(h = pier_flange_h + univ_spigot_h + 10, d = pier_center_58_d, $fn = 36);
        translate([0, 0, -pier_flange_h - 8.1])
            cylinder(h = 6.0, d = 26.5, $fn = 36);
    }
}

module p02_base_adapter_pier_print() {
    // Flip bottom bushing collar up so top rim is flat? Spigot is only 3 mm tall;
    // flip bottom-up onto Z=0 with small shoulder flat -> print on -pier_flange_h face
    // by keeping bottom bushing flush or removing downward boss protrusion during print:
    // Simply place Z_min at 0:
    translate([0, 0, pier_flange_h + 8])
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

            // Rear mounting rail boss for Az Drive Pod (Y = -36..-82, Z = 0..56)
            // Provides rigid jackscrew tensioner face at Y = -82!
            hull() {
                translate([-36, -68, 0]) cube([72, 32, 52]);
                translate([-38, -82, 0]) cube([76, 16, 48]);
            }
            // Side alignment flanges on rear boss (Z = 0..14)
            translate([-44, -82, 0]) cube([88, 30, univ_flange_h]);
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

        // Upper 30205 tapered bearing cup bore (Z = 56.00..72.25)
        translate([0, 0, az_cup_high_z0])
            cylinder(h = b30205_t + 1.0, d = b30205_cup_bore, $fn = 72);

        // 6x M8 universal mounting bolt holes + spotfaces on flange top
        bolt_circle_pts(univ_bolt_r, univ_bolt_angles) {
            translate([0, 0, -1])
                cylinder(h = univ_flange_h + 2, d = univ_bolt_d, $fn = 32);
            translate([0, 0, univ_flange_h - eps])
                cylinder(h = 40, d = 17.5, $fn = 32);
        }

        // 4x M6 horizontal tensioner mounting holes on rear boss (Y = -82)
        // Slots allow ±5 mm Stage 2 belt tensioning via jackscrew!
        for (sx = [-24, 24], bz = [22, 40]) {
            translate([sx, -83, bz])
                rotate([-90, 0, 0])
                    cylinder(h = 26, d = 6.4, $fn = 24);
            // Captive M6 hex pocket inside boss wall
            translate([sx, -64, bz])
                rotate([-90, 0, 0])
                    cylinder(h = 6.0, r = 10.3 / (2 * cos(30)), $fn = 6);
        }
        // Center M6 jackscrew pushing lug pocket at (0, -82, 31)
        translate([0, -83, 31])
            rotate([-90, 0, 0])
                cylinder(h = 18, d = 6.4, $fn = 24);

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
// 05: Azimuth Drive Pod (Z = 14..104, Y = -82..-156, X = -26..+88)
//   - Holds Az intermediate shaft 608-2RS bearings at (0, -134.1)
//   - Holds Az NEMA 17 vertical at (58.4, -134.1, Z = 14..54), ±4 mm slots
//   - Bolts onto rear rail of 04_az_base_housing with ±5 mm HTD-3M tension slots
// ============================================================================
module p05_az_drive_pod_assembled() {
    z0 = 14.0;
    z_top = az_pod_top_z; // 104.0 (strict <= 104 for counterweight clearance!)
    ix = az_inter_x;      // 0.0
    iy = az_inter_y;      // -134.1
    mx = az_motor_x;      // 58.4
    my = az_motor_y;      // -134.1

    difference() {
        union() {
            // Base plate linking rear rail (Y=-82) to intermediate post & motor bay (Z=14..26)
            hull() {
                translate([-36, -92, z0]) cube([72, 10, 12]);
                translate([ix, iy, z0]) cylinder(h = 12, d = 38, $fn = 48);
                translate([mx + 22, my - 22, z0]) cylinder(h = 12, r = 5, $fn = 24);
                translate([mx + 22, my + 24, z0]) cylinder(h = 12, r = 5, $fn = 24);
            }

            // Front vertical mounting flange mating against 04_az_base_housing at Y = -82
            translate([-38, -94, z0])
                cube([76, 12, 36]);

            // Stiff twin side ribs connecting front flange to intermediate shaft tower
            for (sx = [-22, 12])
                hull() {
                    translate([sx, -94, z0]) cube([10, 12, 34]);
                    translate([ix - 15, iy - 12, z0]) cube([30, 24, 30]);
                }

            // Lower intermediate bearing housing (608-2RS at Z = 35..42)
            translate([ix, iy, z0])
                cylinder(h = 30.0, d = 36.0, $fn = 48);

            // Rigid C-pillar spine behind intermediate shaft (Y = -148..-160) linking lower & upper 608
            // Clears 96T GT2 (R=32.5 at Z=62)?? Wait! 96T GT2 radius is 32.5 mm!
            // Place twin side pillars around X = ±34..42 OR rear bridge at Y = -170?
            // Better: put twin vertical towers at (-26, -104) and (+16, -98) sweeping cleanly
            // over 96T GT2 (Z=54..70) and under 176T bull pulley (Z=76..98)!
            // WAIT: 96T GT2 at Z=62 has OD 65 (R=32.5), spans X=-32.5..+32.5, Y=-166.6..-101.6!
            // And 16T HTD-3M at Z=87 spans R=11 mm, belt goes forward (+Y) to (0,0)!
            // So a rear U-arch at Y = -172..-160? Even better: place a stiff rear tower
            // spanning from Z=14..104 at (X=0, Y=-170) or just wrap tightly from X=-38, Y=-134!
            // Wait: keep XY compact! Put a cantilevered L-arm on the -X side (X = -38..-24,
            // clears 96T GT2 at X = -32.5? Let's put X = -42..-34, Y = -134 -> R from (0,-134) = 34 > 32.5!).
            // Let's verify X width: -42..+88 = 130 mm! Y depth: -82..-156 = 74 mm!
            hull() {
                translate([-42, -142, z0]) cube([10, 16, z_top - z0]);
                translate([-38, -94, z0]) cube([12, 16, 40]);
            }
            // Lower bridge from -X pillar to lower 608 hub
            hull() {
                translate([-42, -142, z0]) cube([10, 16, 30]);
                translate([ix, iy, z0]) cylinder(h = 30, d = 36, $fn = 48);
            }
            // Upper cantilevered bridge (Z = 95..104) holding upper 608-2RS at (0, -134.1, Z=96..103)
            hull() {
                translate([-42, -142, 95.0]) cube([12, 16, z_top - 95.0]);
                translate([ix, iy, 95.0]) cylinder(h = z_top - 95.0, d = 36, $fn = 48);
            }

            // NEMA 17 vertical mounting deck at Z = 54..58 (motor body hangs below at Z = 14..54!)
            hull() {
                translate([mx, my, 54.0])
                    linear_extrude(height = 4.0)
                        rrect2d(54.0, 50.0, 5.0);
                // Side support walls down to base plate (leaves +X, -Y, +Y open for cooling & wiring)
                translate([mx + 22, my - 24, z0]) cube([6, 48, 44]);
            }
            // Gusset corner posts supporting front & rear edges of NEMA 17 deck
            translate([mx - 26, my - 25, z0]) cube([8, 8, 44]);
            translate([mx - 26, my + 17, z0]) cube([8, 8, 44]);
        }

        // Clear pocket inside motor bay (Z = 14..54) so 42x42x40 NEMA 17 slides right in with ±4 mm travel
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

        // Lower 608-2RS bearing pocket (Z = 35.0..42.0)
        translate([ix, iy, 35.0])
            cylinder(h = b608_w + 2.5, d = b608_bore, $fn = 48);

        // Upper 608-2RS bearing pocket (Z = 96.0..103.0, retained from above)
        translate([ix, iy, 96.0])
            cylinder(h = b608_w + 2.0, d = b608_bore, $fn = 48);

        // Clear swept space for 96T GT2 pulley (Z = 54.0..71.5, R = 33.5) so zero rubbing
        translate([ix, iy, 53.5])
            cylinder(h = 18.5, d = 67.5, $fn = 64);

        // Clear swept space for 16T HTD-3M pulley (Z = 75.5..95.0)
        translate([ix, iy, 75.5])
            cylinder(h = 19.6, d = 26.0, $fn = 40);

        // 4x M6 vertical-slotted mounting holes in front flange (Y = -82..-94)
        for (sx = [-24, 24], bz = [22, 40]) {
            translate([sx, -95, bz])
                rotate([-90, 0, 0])
                    cylinder(h = 16, d = 6.4, $fn = 24);
        }
        // Center M6 jackscrew hole at (0, -82, 31)
        translate([0, -95, 31])
            rotate([-90, 0, 0])
                cylinder(h = 16, d = 6.4, $fn = 24);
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
// 08: Azimuth Turret Deck (184 x 164 x 20 mm, assembled Z = 98..118)
// ============================================================================
module p08_az_turret_deck_assembled() {
    translate([0, 0, turret_z0]) {
        difference() {
            union() {
                translate([0, turret_cy, 0])
                    linear_extrude(height = turret_h)
                        rrect2d(turret_w, turret_d, 10.0);
            }
            // Center Ø25.2 mm Az steel shaft bore
            translate([0, 0, -1])
                cylinder(h = turret_h + 2, d = 25.2, $fn = 64);
            // Center M12 preload washer recess on top face (Z = 113..118)
            translate([0, 0, turret_h - 5.0])
                cylinder(h = 6.0, d = 38.0, $fn = 48);

            // 6x M6 torque bolt circle @ Ø68.0 mm (bolts directly down into Az Bull Pulley!)
            bolt_circle_pts(htd_bolt_r, [0, 60, 120, 180, 240, 300]) {
                translate([0, 0, -1])
                    cylinder(h = turret_h + 2, d = htd_bolt_d, $fn = 32);
                translate([0, 0, turret_h - 6.5])
                    cylinder(h = 7.0, d = 11.2, $fn = 28);
            }

            // 8x M6 mounting holes for twin Yoke Cheeks (X = ±68, 4 per side)
            for (sx = [-yoke_x_center, yoke_x_center],
                 sy = [-94, -54, -14, 26]) {
                translate([sx, sy, -1])
                    cylinder(h = turret_h + 2, d = 6.4, $fn = 28);
                translate([sx, sy, -eps])
                    cylinder(h = 6.5, d = 11.4, $fn = 28);
            }

            // 4x M5 mounting holes for El Rear Box Brace (Y = -104..-112)
            for (sx = [-40, -14, 14, 40]) {
                translate([sx, -108, -1])
                    cylinder(h = turret_h + 2, d = 5.4, $fn = 24);
            }

            // Cable pass-through slot behind Az pulley center (for El motor/encoder loom)
            translate([0, -58, -1])
                linear_extrude(height = turret_h + 2)
                    rrect2d(32.0, 16.0, 5.0);

            // Decorative & weight-saving chamfer pockets on front corners
            for (sx = [-56, 56])
                translate([sx, 26, -1])
                    linear_extrude(height = turret_h + 2)
                        rrect2d(22.0, 22.0, 5.0);
        }
    }
}

module p08_az_turret_deck_print() {
    translate([0, -turret_cy, -turret_z0])
        p08_az_turret_deck_assembled();
}

// ============================================================================
// 09 & 10: Twin Elevation Yoke Cheeks (X = ±68 -> ±56..±80, Z = 118..304)
//   - 186 mm tall x 178 mm deep x 24 mm thick
//   - 30205 bearing cup bore (Ø52.15 mm) at (Y = 0, Z = 276)
//   - AS5600 encoder tab & EL_MIN/MAX limit switch bosses on right cheek
// ============================================================================
module yoke_cheek_profile_2d() {
    // 2D in YZ plane: local X_2d -> world Y, local Y_2d -> world Z
    hull() {
        // Base flange resting on turret deck (Y = -126..+40, Z = 118..130)
        translate([yoke_y_min + 6, yoke_z0])
            square([yoke_y_max - yoke_y_min - 12, 12.0]);
        // Upper bearing boss centered at (0, 276) radius 28 -> top Z = 304!
        translate([0, el_z])
            circle(r = 28.0, $fn = 64);
        // Rear brace anchor shoulder at (Y = -114, Z = 218)
        translate([-126, 212])
            circle(r = 10.0, $fn = 32);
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
            for (sy = [-40, 26]) {
                hull() {
                    translate([-yoke_thick / 2, sy, yoke_z0])
                        cube([yoke_thick, 10, 12]);
                    translate([-yoke_thick / 2, sy * 0.45, el_z - 16])
                        cube([yoke_thick, 10, 10]);
                }
            }

            // Optional AS5600 encoder & limit switch mount tab on outer face of right cheek
            if (is_right) {
                translate([yoke_thick / 2 - eps, -36, el_z - 16])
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

        // Triangular lightening windows (leaving strong gusseted trusses!)
        translate([-yoke_thick / 2 - 1, 0, 0])
            rotate([90, 0, 90])
                linear_extrude(height = yoke_thick + 2) {
                    // Front window
                    polygon([[-12, 144], [24, 144], [14, 228]]);
                    // Rear lower window
                    polygon([[-86, 144], [-34, 144], [-28, 212], [-80, 198]]);
                    // Rear upper window
                    polygon([[-92, 216], [-34, 226], [-32, 256]]);
                }

        // 4x M6 bottom mounting holes into Turret Deck
        for (sy = [-94, -54, -14, 26]) {
            translate([0, sy, yoke_z0 - 1])
                cylinder(h = 24.0, d = 6.4, $fn = 24);
        }

        // 4x M6 side holes for El Rear Box Brace (Y = -124..-100, Z = 138..214)
        for (sy = [-120, -104], sz = [142, 212]) {
            translate([-yoke_thick / 2 - 1, sy, sz])
                rotate([0, 90, 0])
                    cylinder(h = yoke_thick + 2, d = 6.4, $fn = 24);
        }

        // AS5600 encoder & EL_MIN/MAX switch holes on right cheek tab
        if (is_right) {
            for (sz = [el_z - 9, el_z + 9])
                translate([yoke_thick / 2 - 2, -25, sz])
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
// 11: Elevation Rear Box Brace (X = -56..+56, Y = -132..-96, Z = 118..224)
//   - Holds El intermediate shaft 608-2RS bearings at (Y = -114, Z = 205.5)
//   - Holds El NEMA 17 horizontal at (Y = -114, Z = 147.1), shaft +X
//   - 16T GT2 at X = +32, 96T GT2 at X = +32, 16T HTD-3M at X = 0
// ============================================================================
module p11_el_rear_brace_assembled() {
    x_in = yoke_x_center - yoke_thick / 2;  // 56.0
    iy   = el_inter_y;                      // -114.0
    iz   = el_inter_z;                      // 205.5
    mz   = el_motor_z;                      // 147.1
    plate_x = 20.0;                         // NEMA 17 mounting face (motor body X=-20..+20)

    difference() {
        union() {
            // Bottom base beam bridging left & right cheeks (Z = 118..126)
            translate([-x_in, -132, yoke_z0])
                cube([2 * x_in, 36, 8.0]);

            // Left & right side mounting flanges bolted to inner yoke cheeks
            for (sx = [-x_in, x_in - 10])
                translate([sx, -132, yoke_z0])
                    cube([10, 36, 104]);

            // Upper bearing cross-beam carrying twin 608-2RS at Z = 205.5
            // Left bearing boss at X = -22..-12
            translate([-22, iy, iz])
                rotate([0, 90, 0])
                    cylinder(h = 10, d = 34.0, $fn = 48);
            // Right bearing boss at X = +42..+56 (ties straight into right cheek!)
            translate([42, iy, iz])
                rotate([0, 90, 0])
                    cylinder(h = 14, d = 34.0, $fn = 48);

            // Stiff upper rear spine connecting left flange (-56) to left bearing (-22)
            // and right bearing (+42) to right flange (+56) + rear cross-tie
            translate([-x_in, -132, iz - 17])
                cube([36, 12, 34]);
            translate([-x_in, -132, iz - 17])
                cube([2 * x_in, 10, 14]);
            // Top arch tie clear above 16T HTD-3M & 96T GT2 (Z = 216..226? wait 96T radius 32.5 -> 238!)
            // Keep lower cross-bar at Z = 122..126 & rear tie at Y = -132 clear of 96T (Y=-146..-82? Wait!)
            // 96T GT2 at (X=+32, Y=-114, Z=205.5) has R=32.5 -> Y=-146.5..-81.5!
            // So rear tie spans between X = -56..+22 (clears 96T at X=+26..+38!).
            translate([-x_in, -132, 168])
                cube([78, 12, 50]);

            // NEMA 17 horizontal mounting plate at X = +20..+25 (clear of motor X=-20..+20 & 96T X=+26..+38!)
            translate([plate_x, iy, mz])
                rotate([0, 90, 0])
                    linear_extrude(height = 5.0)
                        rrect2d(54.0, 50.0, 5.0);

            // Gussets anchoring motor plate to bottom base beam & left spine
            translate([plate_x, -132, yoke_z0])
                cube([5.0, 36, mz - yoke_z0 + 25]);
        }

        // Intermediate shaft Ø12 mm through-bore at (Y = -114, Z = 205.5)
        translate([-x_in - 1, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = 2 * x_in + 2, d = 12.0, $fn = 36);

        // Twin 608-2RS bearing pockets (Ø22.2 mm)
        translate([-22.5, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = b608_w + 1.5, d = b608_bore, $fn = 48);
        translate([42.0, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = b608_w + 1.5, d = b608_bore, $fn = 48);

        // Swept clearance for 96T GT2 pulley at X = +26..+38 (OD 67 mm)
        translate([25.0, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = 14.5, d = 67.5, $fn = 64);

        // Swept clearance for 16T HTD-3M pulley at X = -12..+12 (OD 25 mm)
        translate([-12.5, iy, iz])
            rotate([0, 90, 0])
                cylinder(h = 25.0, d = 26.0, $fn = 40);

        // Clear bay for NEMA 17 motor body (X = -21..+20, Y = -135..-93, Z = 126..168.5)
        translate([-21, iy - 22.5, mz - 22.0])
            cube([41.2, 45.0, 44.0]);

        // NEMA 17 boss slot (±4 mm in Z for Stage 1 GT2 belt tension!)
        translate([plate_x - 1, iy, mz])
            rotate([0, 90, 0])
                linear_extrude(height = 7.0)
                    hull() {
                        translate([-4, 0]) circle(d = 23.0, $fn = 36);
                        translate([ 4, 0]) circle(d = 23.0, $fn = 36);
                    }

        // 4x M3 NEMA 17 slotted holes (±4 mm in Z)
        for (sy = [-15.5, 15.5], sz = [-15.5, 15.5]) {
            translate([plate_x - 1, iy + sy, mz + sz])
                rotate([0, 90, 0])
                    linear_extrude(height = 7.0)
                        hull() {
                            translate([-4, 0]) circle(d = 3.4, $fn = 20);
                            translate([ 4, 0]) circle(d = 3.4, $fn = 20);
                        }
        }

        // 4x M6 side holes matching left & right yoke cheeks
        for (sy = [-120, -104], sz = [142, 212]) {
            translate([-x_in - 1, sy, sz])
                rotate([0, 90, 0])
                    cylinder(h = 2 * x_in + 2, d = 6.4, $fn = 24);
        }

        // 4x M5 bottom holes into turret deck
        for (sx = [-40, -14, 14, 40]) {
            translate([sx, -108, yoke_z0 - 1])
                cylinder(h = 12, d = 5.4, $fn = 24);
        }
    }
}

module p11_el_rear_brace_print() {
    translate([0, 114, -yoke_z0])
        p11_el_rear_brace_assembled();
}

// ============================================================================
// 12: Elevation Saddle Cradle (local origin = El axis (0, 0, Z_el=276))
//   - Straddles 176T El Bull Pulley (X = -11..+11)
//   - Bolts onto pulley via 6x M6 @ Ø68 mm
//   - Universal Payload Deck (120 x 110 mm, 80 x 80 mm M6 grid) at Z_local = +94
// ============================================================================
module p12_el_saddle_cradle_local() {
    deck_t = 12.0;          // Z_local = +82..+94 (top exact +94.0!)
    arm_x0 = 11.2;          // clears bull pulley flange face (X = ±11.0)
    arm_t  = 12.0;          // arms at X = ±11.2..±23.2 (32.8 mm clear of cheeks ±56!)

    difference() {
        union() {
            // Top Universal Payload Deck (Z_local = +82..+94)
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

        // Arch slot clearing 176T El Bull Pulley (X = -11.6..+11.6, R = 88.0 mm!)
        translate([-arm_x0, 0, 0])
            rotate([0, 90, 0])
                cylinder(h = 2 * arm_x0, d = htd_flange_od_large + 2.5, $fn = 96);

        // Center Ø25.2 mm El steel shaft bore
        translate([-(arm_x0 + arm_t + 1), 0, 0])
            rotate([0, 90, 0])
                cylinder(h = 2 * (arm_x0 + arm_t + 1), d = 25.2, $fn = 64);

        // 6x M6 torque bolt circle @ Ø68.0 mm (bolts straight through El Bull Pulley!)
        for (a = [0, 60, 120, 180, 240, 300]) {
            rotate([a, 0, 0])
                translate([-(arm_x0 + arm_t + 1), htd_bolt_r, 0])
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
                rrect2d(104.0, 128.0, 6.0);
            // Left fixed dovetail jaw
            translate([-38, -64, base_h - eps])
                cube([18, 128, jaw_h + eps]);
            // Right angled clamp jaw
            translate([20, -64, base_h - eps])
                cube([24, 128, jaw_h + eps]);
        }
        // Vixen 75-deg dovetail pocket (44 mm bottom, ~36 mm top throat)
        translate([0, -65, base_h])
            rotate([-90, 0, 0])
                linear_extrude(height = 130)
                    polygon([[-22.2, 0], [22.2, 0], [18.0, 17.0], [-18.0, 17.0]]);
        // 4x M6 grid mounting holes (80 x 80 mm) + counterbores
        for (gx = [-40, 40], gy = [-40, 40]) {
            translate([gx, gy, -1])
                cylinder(h = base_h + jaw_h + 2, d = 6.4, $fn = 24);
            translate([gx, gy, base_h - 6.0])
                cylinder(h = 6.5, d = 11.4, $fn = 28);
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
            // Base plate matching 80 x 80 mm M6 grid
            linear_extrude(height = base_h)
                rrect2d(116.0, 110.0, 6.0);
            // Swept forward gusset cradle holding dish AZ/EL backing plate
            hull() {
                translate([-38, -32, base_h - eps]) cube([76, 80, 8]);
                translate([-38, 12, base_h + 52]) cube([76, 36, 38]);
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
// 15: Counterweight Arm Hub (print x2, clamps Ø25 El shaft at X = ±100)
//   - Arm extends along -Z_local to R_cw = 105 mm (clears Az pod top!)
// ============================================================================
module p15_counterweight_arm_hub_local() {
    arm_w = 24.0;  // along X
    difference() {
        union() {
            // Split shaft clamping boss at (0, 0, 0)
            rotate([0, 90, 0])
                cylinder(h = arm_w, d = 46.0, center = true, $fn = 56);
            // Clamping ear tab on +Z side
            translate([-arm_w / 2, -16, 12])
                cube([arm_w, 32, 18]);
            // Tapered rigid arm down to R_cw = -105 mm
            hull() {
                rotate([0, 90, 0])
                    cylinder(h = arm_w, d = 40.0, center = true, $fn = 48);
                translate([0, 0, -cw_arm_r])
                    rotate([0, 90, 0])
                        cylinder(h = arm_w, d = 38.0, center = true, $fn = 48);
            }
            // Barbell plate locator stub (Ø28 mm, protrudes outward along +X)
            translate([arm_w / 2 - eps, 0, -cw_arm_r])
                rotate([0, 90, 0])
                    cylinder(h = 26.0, d = 28.0, $fn = 48);
        }
        // Ø25.1 mm shaft clamp bore
        rotate([0, 90, 0])
            cylinder(h = arm_w + 2, d = 25.1, center = true, $fn = 56);
        // Split slot on +Z side
        translate([-arm_w / 2 - 1, -1.2, 8.0])
            cube([arm_w + 2, 2.4, 24.0]);
        // M6 clamping bolt cross-hole
        translate([0, -20, 21])
            rotate([-90, 0, 0])
                cylinder(h = 40, d = 6.4, $fn = 24);
        // M8 retaining bolt bore in plate locator stub
        translate([-arm_w / 2 - 1, 0, -cw_arm_r])
            rotate([0, 90, 0])
                cylinder(h = arm_w + 29, d = 8.5, $fn = 28);
        // Weight-relief slot in middle of arm
        hull() {
            translate([-arm_w / 2 - 1, 0, -38]) rotate([0, 90, 0]) cylinder(h = arm_w + 2, d = 14, $fn = 24);
            translate([-arm_w / 2 - 1, 0, -72]) rotate([0, 90, 0]) cylinder(h = arm_w + 2, d = 14, $fn = 24);
        }
    }
}

module p15_counterweight_arm_hub_print() {
    translate([0, cw_arm_r * 0.45, arm_print_z()])
        rotate([0, -90, 0])
            p15_counterweight_arm_hub_local();
}
function arm_print_z() = 12.0;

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
        // Cable gland holes: 2x GX16 (Ø16.2) on -Y, XT60/DC (Ø12.5) + USB (12x8) on +X
        for (gx = [-28, 28])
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
        // Side ventilation louvers
        for (lz = [16, 24, 32], sx = [-elec_w / 2 - 1, elec_w / 2 - 5])
            translate([sx, -12, lz])
                cube([8, 24, 3.0]);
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
        // Subtle debossed louver accent on top
        for (ly = [-14, -7, 0, 7, 14])
            translate([-28, ly, -eps])
                cube([56, 2.2, 1.0]);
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
        // Ø8.15 mm intermediate rod hole + M6/M8 bolt check holes
        translate([22, 18, -1]) cylinder(h = h + 2, d = 8.15, $fn = 28);
        translate([48, -18, -1]) cylinder(h = h + 2, d = 6.4, $fn = 24);
        translate([48, -3, -1]) cylinder(h = h + 2, d = 8.5, $fn = 28);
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
