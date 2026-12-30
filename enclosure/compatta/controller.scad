// Controller case, separate from the DE-9 breakout. Millimetres.
part = "base"; // [base,lid,preview]
hardware_revision = "B"; // [B,C]

pcb = [60, 40];
pill = [19.95, 26, 8.5];
addon = [44, 23, 10];
usb_slot = 14;
data_slot = 8;
terminal_depth = 10;
terminal_height = 14;
inner_height = 24;
wall = 2.4;
floor = 2.4;
lid_thickness = 2.6;

pcb_x = wall + 3.6;
pcb_y = wall + 5.6;
pcb_lift = 4.5;
addon_x = pcb_x + 2.4;
addon_y = pcb_y + pcb[1] + 4.2;
pill_x = addon_x + addon[0] + 3.1;
pill_y = addon_y - 3;
w = max(pill_x + pill[0] + 2.9, addon_x + addon[0] + 6) + wall;
d = addon_y + addon[1] + 3.2 + wall;
h = floor + inner_height;
usb_x = pill_x + pill[0]/2;
pitch = 2.54;
pcb_hole_x = pcb_x + (pcb[0]-19*pitch)/2;
pcb_hole_y = pcb_y + (pcb[1]-13*pitch)/2;
data_x = pcb_hole_x + 13*pitch;
cover_posts = [[4.4,4.4], [w-4.4,4.4], [4.4,d-4.4], [w-4.4,pcb_y+pcb[1]-7]];
e = .03;
$fn = 36;

assert(usb_x - usb_slot/2 > data_x + data_slot/2 + 2, "Serve piu spazio tra le due uscite");
assert(pcb_lift + 1.6 + terminal_height <= inner_height, "Spazio insufficiente per i morsetti");
assert(pill_y > pcb_y + pcb[1], "Serve spazio tra millefori e Pill");

module screw_post(p) {
    translate([p[0],p[1],floor-e]) difference() {
        cylinder(h=inner_height+e,d=7.4);
        translate([0,0,1]) cylinder(h=inner_height,d=2.7);
    }
}

module case_slot(x, slot_width, sill) {
    translate([x-slot_width/2,-e,floor+sill])
        cube([slot_width,wall+2*e,h]);
}

module rear_slot(x, slot_width, sill) {
    translate([x-slot_width/2,d-wall-e,floor+sill])
        cube([slot_width,wall+2*e,h]);
}

module pcb_rest() {
    for (x=[pcb_x,pcb_x+pcb[0]-4.2])
        for (y=[pcb_y,pcb_y+pcb[1]-4.2])
            translate([x,y,floor-e]) cube([4.2,4.2,pcb_lift+e]);
    for (x=[pcb_x-1.45,pcb_x+pcb[0]+.25])
        for (y=[pcb_y+1.4,pcb_y+pcb[1]-6.4])
            translate([x,y,floor-e]) cube([1.2,5,pcb_lift+2.4]);
    for (y=[pcb_y-1.45,pcb_y+pcb[1]+.25])
        translate([pcb_x+7,y,floor-e]) cube([7,1.2,pcb_lift+2.4]);
}

module floor_slot(x,y,length=7,slot_width=2.2) {
    translate([x-length/2,y-slot_width/2,-e])
        cube([length,slot_width,floor+2*e]);
}

module base() {
    difference() {
        union() {
            difference() {
                cube([w,d,h]);
                translate([wall,wall,floor-e])
                    cube([w-2*wall,d-2*wall,inner_height+2*e]);
            }
            pcb_rest();
            for (p=cover_posts) screw_post(p);
            translate([pill_x+3,pill_y+2,floor-e]) cube([pill[0]-6,pill[1]-4,2+e]);
            translate([addon_x+4,addon_y+6,floor-e]) cube([addon[0]-8,9,2+e]);
            // Low separator and rear wire channel.
            translate([pcb_x+29,pcb_y+pcb[1]+.8,floor-e])
                cube([pill_x-pcb_x-31,1.35,5+e]);
            // Cleat on the inner front wall for the cable jacket.
            translate([data_x-5,wall-e,floor-e]) cube([10,1.6,4.5+e]);
        }
        rear_slot(usb_x,usb_slot,4.4);
        case_slot(data_x,data_slot,2.8);
        for (x=[data_x-6,data_x+6])
            translate([x-.95,wall+.4,-e]) cube([1.9,4,floor+2*e]);
        for (x=[usb_x-8,usb_x+8])
            translate([x-.95,d-wall-4.4,-e]) cube([1.9,4,floor+2*e]);
        for (y=[pcb_y-2.1,pcb_y+pcb[1]+2.0])
            floor_slot(pcb_x+13,y);
        for (y=[pill_y-2.0,pill_y+pill[1]+2.1])
            floor_slot(pill_x+pill[0]/2,y);
        for (y=[addon_y-1.6,addon_y+addon[1]+1.55])
            floor_slot(addon_x+26,y);
    }
}

module lid() {
    difference() {
        cube([w,d,lid_thickness]);
        for (p=cover_posts)
            translate([p[0],p[1],-e]) cylinder(h=lid_thickness+2*e,d=3.2);
        for (x=[pcb_x+7:5:pcb_x+22], y=[pcb_y+9,pcb_y+24])
            translate([x,y,-e]) cube([2,5,lid_thickness+2*e]);
        for (y=[pill_y+7:4:pill_y+19])
            translate([pill_x+5,y,-e]) cube([9,2,lid_thickness+2*e]);
    }
}

module terminal_envelopes() {
    pcb_top = floor+pcb_lift+1.6;
    // The left connector is split into J1 and J4 on Rev C.
    translate([pcb_hole_x-terminal_depth/2,pcb_hole_y,pcb_top]) {
        if (hardware_revision == "C") {
            cube([terminal_depth,4*pitch-.15,terminal_height]);
            translate([0,4*pitch+.15,0]) cube([terminal_depth,6*pitch-.15,terminal_height]);
        } else {
            cube([terminal_depth,10*pitch,terminal_height]);
        }
    }
    // J2 is on the front, row 1 on Rev B and row 14 on Rev C.
    translate([data_x-2*pitch,pcb_hole_y-terminal_depth/2,pcb_top])
        cube([(hardware_revision == "C" ? 6 : 4)*pitch,terminal_depth,terminal_height]);
}

module preview() {
    color("#537b8c") base();
    color("#91b2bf") translate([w+9,0,0]) lid();
    color("#53734a") translate([pcb_x,pcb_y,floor+pcb_lift])
        cube([pcb[0],pcb[1],1.6]);
    for (dy=(hardware_revision == "C" ? [7.5,17.7] : [7.5,17.7,27.8]))
        color("#262a31") translate([pcb_x+24.2,pcb_y+dy,floor+pcb_lift+1.6])
            cube([6.5,4.7,5.1]);
    if (hardware_revision == "B")
        color("#262a31") translate([pcb_x+13.7,pcb_y+9.8,floor+pcb_lift+1.6])
            cube([7.2,19,5.1]);
    color("#75a04e") terminal_envelopes();
    color("#ded4c6") translate([pill_x,pill_y,floor+2]) cube(pill);
    color("#41484b") translate([addon_x,addon_y,floor+2]) cube(addon);
    color("#496b60") translate([data_x-2.2,-8,floor+pcb_lift+1.6+4.3]) cube([4.4,15,4.4]);
    color("#253943") translate([usb_x-4.75,d-8.8,floor+4.7]) cube([9.5,16.8,6]);
}

if (part=="base") base();
if (part=="lid") lid();
if (part=="preview") preview();
