// Rev A. All dimensions in mm. The default is a fit prototype with cable slots.
part = "base"; // [base,lid,preview]
pcb = [88, 55];
pcb_origin = [5, 42];
pcb_mount_inset = 2.5;
pcb_clearance_under = 5;
inner_height = 32;
wall = 2.8;
floor = 2.8;
lid_thickness = 3;
// Official housing sizes, without plug, connectors or bend clearance.
pill = [26, 19.95, 8.5];
addon = [44, 23, 10];
// Set after measuring the breakout and its fully seated mating cable.
// Order: body depth (along X), maximum width (along Y), maximum height.
db9_measured = [0, 0, 0];
db9_cutout = [0, 0]; // measured aperture Y width, Z height. Zero means cable slot.
db9_center_y = 72;
db9_cutout_bottom = 7;
db9_panel_bolt_pitch = 0; // set only if a panel fixture and its fasteners are measured
db9_panel_bolt_d = 3.2;
usb_c_slot = 13; // plug opening allowance; measure your cable
stove_cable_slot = 12;

$fn = 36;
inside_x = max(135, pcb_origin[0]+pcb[0]+10+db9_measured[0]+7);
inside_y = max(103, pcb_origin[1]+pcb[1]+6);
outer = [inside_x+2*wall, inside_y+2*wall];
base_h = floor+inner_height;
pcb_x = wall+pcb_origin[0];
pcb_y = wall+pcb_origin[1];
db9_y = wall+db9_center_y;
db9_bay_x = wall+pcb_origin[0]+pcb[0]+7;
cover_posts = [[wall+3.6, wall+3.6], [outer[0]-wall-3.6, wall+3.6],
               [wall+3.6, outer[1]-wall-3.6], [outer[0]-wall-3.6, outer[1]-wall-3.6]];
board_posts = [
    for (x = [pcb_mount_inset, pcb[0]-pcb_mount_inset])
        for (y = [pcb_mount_inset, pcb[1]-pcb_mount_inset])
            [pcb_x+x, pcb_y+y]
];

assert(pcb[0] >= 88 && pcb[1] >= 55, "Millefori dimensionata per almeno 88 x 55 mm.");
assert(db9_measured[2] <= inner_height-3, "Aumentare inner_height per breakout e cavi.");
assert(db9_cutout[1]+db9_cutout_bottom < inner_height-2, "Apertura DB9 troppo alta.");
assert(db9_measured[1] == 0 || db9_measured[1]/2 + 6 < min(db9_center_y,inside_y-db9_center_y),
       "Larghezza breakout incompatibile con profondita della scatola o posizione.");

module strap_slots(x, y, width) {
    for (side = [-1, 1])
        translate([x-4.5, y+side*(width/2+2)-1.1, -.1])
            cube([9, 2.2, floor+.2]);
}

module post(p, height, outside_d, bore_d) {
    translate([p[0], p[1], floor-.05])
        difference() {
            cylinder(h=height+.05, d=outside_d);
            translate([0,0,.1]) cylinder(h=height+.2, d=bore_d);
        }
}

module base() {
    difference() {
        union() {
            difference() {
                cube([outer[0], outer[1], base_h]);
                translate([wall, wall, floor])
                    cube([inside_x, inside_y, inner_height+.1]);
            }
            for (p=cover_posts) post(p, inner_height, 7.4, 2.7);
            for (p=board_posts) post(p, pcb_clearance_under, 4.8, 2.4);
            // Raised supports for straps, clear of the factory terminals.
            translate([wall+10, wall+11, floor-.02]) cube([pill[0]-7, 7, 1.9]);
            translate([wall+44, wall+12, floor-.02]) cube([addon[0]-11, 7, 1.9]);
        }
        // Open-top USB notch, put the measured cable and strain relief through it.
        translate([-.1, wall+18-usb_c_slot/2, floor+12])
            cube([wall+.2, usb_c_slot, base_h-floor]);
        if (db9_cutout[0]>0 && db9_cutout[1]>0) {
            translate([outer[0]-wall-.1, db9_y-db9_cutout[0]/2, floor+db9_cutout_bottom])
                cube([wall+.2, db9_cutout[0], db9_cutout[1]]);
            if (db9_panel_bolt_pitch > 0)
                for (side=[-1,1])
                    translate([outer[0]-wall-.1, db9_y+side*db9_panel_bolt_pitch/2,
                               floor+db9_cutout_bottom+db9_cutout[1]/2])
                        rotate([0,90,0]) cylinder(h=wall+.2, d=db9_panel_bolt_d);
        } else {
            // Portable mating cable through the wall. Breakout restrained inside the bay.
            translate([outer[0]-wall-.1, db9_y-stove_cable_slot/2, floor+11])
                cube([wall+.2, stove_cable_slot, base_h-floor]);
        }
        strap_slots(wall+18, wall+14.5, pill[1]);
        strap_slots(wall+58, wall+16, addon[1]);
        strap_slots(wall+25, wall+16, 5); // allowance for cable tie near USB
        strap_slots(db9_bay_x+12, db9_y, db9_measured[1] > 0 ? db9_measured[1] : 21);
    }
}

module lid() {
    difference() {
        cube([outer[0], outer[1], lid_thickness]);
        for (p=cover_posts)
            translate([p[0],p[1],-.1]) cylinder(h=lid_thickness+.2, d=3.3);
        for (x=[24:8:56], y=[49,96])
            translate([x,y,-.1]) cube([3,8,lid_thickness+.2]);
        for (x=[outer[0]-53:8:outer[0]-21], y=[49,96])
            translate([x,y,-.1]) cube([3,8,lid_thickness+.2]);
    }
}

if (part == "base") base();
if (part == "lid") lid();
if (part == "preview") {
    base();
    color("LightSteelBlue", .7) translate([0,0,base_h+8]) lid();
}
