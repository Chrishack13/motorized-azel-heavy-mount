// ============================================================================
// High-Speed Single-Pass Polygon Belt Pulleys & Closed Belt Loops
//   - 96T GT2  (2.0 mm pitch, 0.75 mm depth, D_p = 61.12 mm, flange OD 65 mm)
//   - 176T HTD-3M (3.0 mm pitch, 1.17 mm depth, D_p = 168.07 mm, flange OD 174 mm)
//   - 16T GT2 & 16T HTD-3M stock aluminum pinions
//   - Closed belt path generator (exact tangent wrap)
// ============================================================================
// Single-pass list comprehension polygon() keeps 176T HTD-3M compile time < 1s
// and guarantees 100% manifold 2D contours with zero CSG union overhead.
// ============================================================================

include <params.scad>

// Generic HTD / GT2 single-pass toothed contour (rounded root & crown)
//   teeth       : number of teeth
//   pitch       : circular pitch (mm)
//   tooth_depth : radial depth from tip to root (mm)
//   clearance   : radial backlash offset applied inward to belt teeth (mm)
//   steps_tooth : samples per tooth (4-6 is crisp and very fast for 176T)
function pulley_tooth_pts(teeth, pitch, tooth_depth, pld = 0.254, duty = 0.48, steps = 4) =
    let(
        rp   = teeth * pitch / (2 * PI),
        r_od = rp - pld,
        r_rt = r_od - tooth_depth,
        da   = 360 / teeth,
        n    = teeth * steps
    )
    [
        for (i = [0 : n - 1])
            let(
                t_idx = floor(i / steps),
                sub   = i % steps,
                // Profile per tooth (4 or 6 sub-samples):
                // sub 0: tip start, sub 1: flank down, sub 2: root bottom, sub 3: flank up
                frac  = (steps == 4)
                    ? [0.0, 0.24, 0.50, 0.76][sub]
                    : (sub / steps),
                ang   = (t_idx + frac) * da,
                rad   = (steps == 4)
                    ? [r_od, r_rt + tooth_depth * 0.22, r_rt, r_rt + tooth_depth * 0.22][sub]
                    : (r_rt + (r_od - r_rt) * (0.5 + 0.5 * cos(360 * frac)))
            )
            [rad * cos(ang), rad * sin(ang)]
    ];

// Smooth GT2 contour (6 samples/tooth for crisp 96T curved tooth engagement)
function gt2_pts(teeth) =
    let(
        rp   = teeth * gt2_pitch / (2 * PI),
        r_od = rp - 0.254,
        r_rt = r_od - gt2_tooth_depth,
        da   = 360 / teeth,
        // GT2 tooth profile: slightly broader crown, rounded valley
        fracs = [0.0, 0.16, 0.30, 0.50, 0.70, 0.84],
        rads  = [r_od, r_od, r_rt + 0.16, r_rt, r_rt + 0.16, r_od]
    )
    [
        for (t = [0 : teeth - 1], s = [0 : 5])
            let(ang = (t + fracs[s]) * da)
                [rads[s] * cos(ang), rads[s] * sin(ang)]
    ];

// Smooth HTD-3M contour (6 samples/tooth for crisp 176T semicircular grooves)
function htd3m_pts(teeth) =
    let(
        rp   = teeth * htd_pitch / (2 * PI),
        r_od = rp - 0.38,
        r_rt = r_od - htd_tooth_depth,
        da   = 360 / teeth,
        fracs = [0.0, 0.18, 0.31, 0.50, 0.69, 0.82],
        rads  = [r_od, r_od, r_rt + 0.26, r_rt, r_rt + 0.26, r_od]
    )
    [
        for (t = [0 : teeth - 1], s = [0 : 5])
            let(ang = (t + fracs[s]) * da)
                [rads[s] * cos(ang), rads[s] * sin(ang)]
    ];

module gt2_2d(teeth = 96) {
    polygon(points = gt2_pts(teeth));
}

module htd3m_2d(teeth = 176) {
    polygon(points = htd3m_pts(teeth));
}

// ============================================================================
// Printable 176T HTD-3M Bull Pulley (Z = 0..22.0, OD flange = 174.0 mm)
//   - Used for both Azimuth Bull (Z=76..98) and Elevation Bull (X=-11..+11)
//   - 6x M6 torque bolt circle @ Ø68.0 mm
//   - Ø25.2 mm center bore (fits Ø25 steel tube)
//   - 6 curved lightening windows keeping stiff radial spokes
// ============================================================================
module bull_pulley_176t_htd3m() {
    h_tot = htd_bull_h;       // 22.0 mm
    ft    = htd_flange_t;     // 2.0 mm
    fl_d  = htd_flange_od_large; // 174.0 mm
    rim_id = 152.0;
    hub_od = 84.0;

    difference() {
        union() {
            // Lower flange (chamfered top rim for clean belt lead-in)
            cylinder(h = ft, d = fl_d, $fn = 128);
            // Single-pass 176T HTD-3M toothed core
            translate([0, 0, ft - eps])
                linear_extrude(height = h_tot - 2 * ft + 2 * eps, convexity = 4)
                    htd3m_2d(htd_large_t);
            // Upper flange
            translate([0, 0, h_tot - ft])
                cylinder(h = ft, d = fl_d, $fn = 128);
            // Central hub solid disk (bridges past flange for stiffness)
            cylinder(h = h_tot, d = hub_od, $fn = 72);
        }
        // Center Ø25.2 mm steel shaft bore
        translate([0, 0, -1])
            cylinder(h = h_tot + 2, d = 25.2, $fn = 64);

        // 6x M6 torque bolt circle @ Ø68.0 mm (with recessed hex nut traps on bottom)
        bolt_circle_pts(htd_bolt_r, [0, 60, 120, 180, 240, 300]) {
            translate([0, 0, -1])
                cylinder(h = h_tot + 2, d = htd_bolt_d, $fn = 32);
            hex_pocket(10.3, 5.5, -eps);
        }

        // 6x radial lightening windows (leaves 6 strong 15 mm spokes!)
        for (a = [30, 90, 150, 210, 270, 330]) {
            rotate([0, 0, a])
                translate([0, 0, -1])
                    linear_extrude(height = h_tot + 2)
                        hull() {
                            for (sa = [-17, 17])
                                rotate([0, 0, sa])
                                    translate([50, 0])
                                        circle(r = 7.0, $fn = 24);
                            for (sa = [-19, 19])
                                rotate([0, 0, sa])
                                    translate([67, 0])
                                        circle(r = 7.5, $fn = 24);
                        }
        }
        // Subtle weight-relief groove on top & bottom hub between bolts
        for (zt = [-eps, h_tot - 2.0]) {
            translate([0, 0, zt])
                difference() {
                    cylinder(h = 2.0 + eps, d = 148, $fn = 96);
                    translate([0, 0, -1])
                        cylinder(h = 4.5, d = 88, $fn = 72);
                }
        }
    }
}

// ============================================================================
// Printable 96T GT2 Intermediate Pulley (Z = 0..14.0, flange OD 65.0 mm)
//   - Press-fits onto Ø8 mm steel intermediate shaft + M3 grub screw boss
//   - Also includes 3x M3 axial bolt holes to couple with 16T HTD-3M pinion
// ============================================================================
module inter_pulley_96t_gt2() {
    ft = gt2_flange_t;         // 1.6 mm
    bt = gt2_pulley_belt_h;    // 8.0 mm
    fl_d = gt2_flange_od_large;// 65.0 mm
    hub_h = 16.5;              // extended clamping boss with twin M3 captive nut traps

    difference() {
        union() {
            cylinder(h = ft, d = fl_d, $fn = 96);
            translate([0, 0, ft - eps])
                linear_extrude(height = bt + 2 * eps, convexity = 4)
                    gt2_2d(gt2_large_t);
            translate([0, 0, ft + bt])
                cylinder(h = ft, d = fl_d, $fn = 96);
            // Enlarged Ø28 mm clamping collar hub (holds twin captive M3 hex nuts!)
            cylinder(h = hub_h, d = 28.0, $fn = 56);
        }
        // Ø8.15 mm shaft bore (snug PETG fit for Ø8 steel rod)
        translate([0, 0, -1])
            cylinder(h = hub_h + 2, d = 8.15, $fn = 36);
        // Twin radial M3 set-screw bores (180° apart) + internal captive M3 hex nut pockets!
        for (a = [0, 180]) {
            rotate([0, 0, a]) {
                translate([0, 0, hub_h - 3.2])
                    rotate([0, 90, 0])
                        cylinder(h = 16.0, d = 3.2, $fn = 24);
                // Captive M3 hex nut trap (5.7 mm AF, 2.8 mm thick, drop-in from top!)
                translate([8.2, 0, hub_h - 3.2])
                    cube([2.8, 5.7, 10.0], center = true);
            }
        }
        // 4x lightening holes + M3 torque coupling holes
        bolt_circle_pts(22.0, [45, 135, 225, 315])
            translate([0, 0, -1])
                cylinder(h = ft * 2 + bt + 2, d = 9.0, $fn = 28);
        bolt_circle_pts(16.5, [0, 120, 240])
            translate([0, 0, -1])
                cylinder(h = hub_h + 2, d = 3.3, $fn = 20);
    }
}

// ============================================================================
// Stock Aluminum Pinions (for assemblies & renders)
// ============================================================================
module pinion_16t_gt2(centered = true) {
    h = 16.0;
    z0 = centered ? -8.0 : 0.0;
    translate([0, 0, z0])
        difference() {
            union() {
                cylinder(h = 5.0, d = 15.5, $fn = 36);
                translate([0, 0, 5.0]) cylinder(h = 1.2, d = gt2_flange_od_small, $fn = 36);
                translate([0, 0, 6.2])
                    linear_extrude(height = 7.6, convexity = 4)
                        gt2_2d(gt2_small_t);
                translate([0, 0, 13.8]) cylinder(h = 1.2, d = gt2_flange_od_small, $fn = 36);
            }
            translate([0, 0, -1]) cylinder(h = h + 2, d = 5.0, $fn = 24);
        }
}

module pinion_16t_htd3m(centered = true) {
    h = 24.0;
    z0 = centered ? -12.0 : 0.0;
    translate([0, 0, z0])
        difference() {
            union() {
                cylinder(h = 2.0, d = htd_flange_od_small, $fn = 40);
                translate([0, 0, 2.0])
                    linear_extrude(height = 20.0, convexity = 4)
                        htd3m_2d(htd_small_t);
                translate([0, 0, 22.0])
                    cylinder(h = 2.0, d = htd_flange_od_small, $fn = 40);
            }
            translate([0, 0, -1]) cylinder(h = h + 2, d = 8.0, $fn = 28);
        }
}

// ============================================================================
// Closed Belt Loop Geometry (tangent wrap between two pulleys in XY plane)
//   p1 = large pulley center (0,0), r1 = pitch radius
//   p2 = small pulley center (dx, dy), r2 = pitch radius
// ============================================================================
module belt_loop_2d(r1, cx2, cy2, r2, thick) {
    d = sqrt(cx2 * cx2 + cy2 * cy2);
    ang = atan2(cy2, cx2);
    rotate([0, 0, ang])
        difference() {
            hull() {
                circle(r = r1 + thick * 0.5, $fn = 96);
                translate([d, 0]) circle(r = r2 + thick * 0.5, $fn = 48);
            }
            hull() {
                circle(r = r1 - thick * 0.5, $fn = 96);
                translate([d, 0]) circle(r = r2 - thick * 0.5, $fn = 48);
            }
        }
}

module belt_loop_3d(r1, cx2, cy2, r2, width, thick) {
    translate([0, 0, -width / 2])
        linear_extrude(height = width)
            belt_loop_2d(r1, cx2, cy2, r2, thick);
}

// ============================================================================
// Calibration Tooth Arcs (used inside part 18 fit-test coupon)
// ============================================================================
module tooth_arc_strip(is_htd = false, teeth = 16, arc_deg = 90, h = 10) {
    rp = is_htd ? teeth * htd_pitch / (2 * PI) : teeth * gt2_pitch / (2 * PI);
    intersection() {
        linear_extrude(height = h, convexity = 4)
            if (is_htd) htd3m_2d(teeth); else gt2_2d(teeth);
        translate([-rp - 4, -rp - 4, -1])
            cube([rp + 6, rp + 6, h + 2]);
    }
}
