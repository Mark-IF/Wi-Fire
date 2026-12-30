// Contenitore per la millefori a tre fili, The Pill e Shelly 5-Terminal Add-on.
// Quote in mm. L'uscita verso la stufa è sul fronte (y = 0).
part = "base"; // [base,lid,gauge,preview,closed,fit,fit_joint,fit_press]

wall = 1.6;
floor = 1.6;
lid_skin = 1.6;
inner_height = 21.8;
case_w = 99;
case_d = 75;
radius = 3.2;

pcb = [60, 40, 1.6];
pcb_pos = [36.4, 9.5];
pcb_lift = 4.5;
pcb_play = 0.35;
terminal_body = [5.08, 10, 14]; // passo, profondità e altezza sopra PCB
pill = [26, 19.95, 8.5]; // USB-C a destra, micro-USB dell'add-on a sinistra
addon = [23, 44, 10]; // imbocchi fili verso il fronte
addon_pos = [3.0, 14.0];
usb_gap = 0.7;
usb_slot = 15.5;
usb_slot_bottom = 2.2;
usb_slot_height = 10.7;
data_slot = 8;
data_slot_bottom = 4.7;
data_slot_height = 8.8;
lid_fit = 0; // Gioco aggiunto per lato rispetto al profilo nominale.

e = 0.03;
$fn = 40;
rim = floor + inner_height;
pcb_z = floor + pcb_lift;
pcb_top = pcb_z + pcb[2];
pill_pos = [case_w-wall-usb_gap-pill[0], 52];
pill_z = floor + 1.8;
addon_z = floor + 0.8;
usb_y = pill_pos[1] + pill[1]/2;
data_x = pcb_pos[0] + (pcb[0]-19*2.54)/2 + 13*2.54;
pcb_terminal_x = pcb_pos[0] + (pcb[0]-19*2.54)/2 - terminal_body[1]/2;
pcb_first_local_y = pcb_pos[1] + (pcb[1]-13*2.54)/2 + 2.54;
front_clips = [12, case_w-7.5];
rear_clips = [12, 56];
clip_width = 7;
pcb_holds = [10, pcb[0]-7];

assert(wall >= 1.5 && radius > wall, "Controllare parete e raggio");
assert(pcb_top + terminal_body[2] + 1 <= rim, "Aumentare inner_height");
assert(pcb_pos[0]+pcb[0]+pcb_play < case_w-wall, "Allargare case_w");
assert(pill_pos[1]+pill[1]+0.8 < case_d-wall, "Aumentare case_d");
assert(pcb_terminal_x-addon_pos[0]-addon[0] >= 11, "Allargare il canale dei fili locali");
assert(addon_pos[1]-wall >= 12, "Lasciare spazio per la curva dei fili");
assert(pill_pos[1] > pcb_pos[1]+pcb[1]+1.5, "Separare vano Pill e scheda");
assert(lid_fit >= -0.15 && lid_fit <= 0.35, "Correzione fuori intervallo");

module outline(inset=0) {
    translate([radius, radius])
        offset(r=radius-inset)
            square([case_w-2*radius, case_d-2*radius]);
}

module rest(pos, size, height) {
    translate([pos[0],pos[1],floor-e]) cube([size[0],size[1],height+e]);
}

module pcb_cradle() {
    // Appoggi e arresti sui bordi, fuori dalla griglia dei fori.
    for (x=pcb_holds, side=[0,1]) {
        y = side ? pcb[1]-2.8 : 0;
        end_y = side ? pcb[1]+pcb_play : -1.35-pcb_play;
        rest(pcb_pos+[x-3,y], [6,2.8], pcb_lift);
        rest(pcb_pos+[x-3,end_y], [6,1.35], pcb_lift+2.1);
    }
    for (y=[1.0,pcb[1]-5.5]) {
        rest(pcb_pos+[-1.35-pcb_play,y], [1.35,4.5], pcb_lift+1.9);
        rest(pcb_pos+[pcb[0]+pcb_play,y], [1.35,4.5], pcb_lift+1.9);
    }
}

module pill_cradle() {
    rest(pill_pos+[2.1,2.1], [pill[0]-4.2,pill[1]-4.2], pill_z-floor);
    for (x=[5,pill[0]-11], side=[0,1]) {
        y = side ? pill[1]+0.35 : -1.55;
        rest(pill_pos+[x,y], [6,1.2], pill_z-floor+3.8);
    }
    // Arresti ai lati del micro-USB. Sul lato USB-C fa da battuta la parete.
    for (y=[1.8,pill[1]-4.2])
        rest(pill_pos+[-1.55,y], [1.25,2.4], pill_z-floor+4.7);
}

module addon_cradle() {
    rest(addon_pos+[2,5], [addon[0]-4,addon[1]-10], addon_z-floor);
    for (x=[-1.6,addon[0]+0.35], y=[5,addon[1]-13])
        rest(addon_pos+[x,y], [1.25,7], addon_z-floor+3.7);
    for (x=[0.6,addon[0]-3.6])
        rest(addon_pos+[x,addon[1]+0.4], [3,1.3], addon_z-floor+4.0);
    // Battuta bassa sotto l'imbocco del morsetto estraibile.
    rest(addon_pos+[3,-1.7], [addon[0]-6,1.2], addon_z-floor+1.0);
}

module cable_anchor() {
    // Passaggio trasversale 2,3 x 5 mm per una fascetta sulla guaina.
    difference() {
        rest([data_x-4.9,3.0], [9.8,6], 5.2);
        translate([data_x-5.0,3.5,floor+1.1]) cube([10,5,2.3]);
    }
}

module snap_pocket(x, back=false) {
    y = back ? case_d-wall-e : wall-0.52;
    translate([x-clip_width/2-0.55,y,rim-5.85])
        cube([clip_width+1.1,0.52+e,2.75]);
}

module base() {
    difference() {
        union() {
            difference() {
                linear_extrude(rim) outline();
                translate([0,0,floor]) linear_extrude(inner_height+e) outline(wall);
            }
            pcb_cradle();
            pill_cradle();
            addon_cradle();
            cable_anchor();
        }
        translate([case_w-wall-e,usb_y-usb_slot/2,usb_slot_bottom])
            cube([wall+2*e,usb_slot,rim]);
        translate([data_x-data_slot/2,-e,data_slot_bottom])
            cube([data_slot,wall+2*e,rim]);
        translate([-e,35,rim-1.65]) cube([wall+2*e,8,rim]);
        for (x=front_clips) snap_pocket(x);
        for (x=rear_clips) snap_pocket(x,true);
    }
}

module lid_collar() {
    // Smusso prima dell'innesto e breve fascia di attrito vicino alla battuta.
    stations = [[-4.2,0.55],[-3.0,0.22],[-0.8,-0.08],[e,-0.08]];
    difference() {
        union() for (i=[0:len(stations)-2])
            hull() for (p=[stations[i],stations[i+1]])
                translate([0,0,rim+p[0]]) linear_extrude(e)
                    outline(wall+lid_fit+p[1]);
        translate([0,0,rim-4.2-e]) linear_extrude(4.2+4*e)
            outline(wall+lid_fit+1.4);
    }
}

module lid_stop(pos, size, bottom) {
    translate([pos[0],pos[1],bottom]) cube([size[0],size[1],rim-bottom+e]);
}

module vent_group(x, y, length) {
    for (i=[0:3]) translate([x,y+i*4,rim-e])
        hull()
            for (dx=[0,length-2])
                translate([dx,0,0]) cylinder(d=2,h=lid_skin+2*e);
}

module port_guards() {
    // Le imboccature lasciano gioco anche con gli spigoli della base già stampati.
    gap = 0.7;
    lid_stop([data_x-data_slot/2+gap,0.18],
             [data_slot-2*gap,wall-0.36],data_slot_bottom+data_slot_height+1);
    lid_stop([case_w-wall+0.18,usb_y-usb_slot/2+gap],
             [wall-0.36,usb_slot-2*gap],usb_slot_bottom+usb_slot_height+1);
}

module lid(gauge=false, collar=true) {
    union() {
        difference() {
            translate([0,0,rim]) linear_extrude(lid_skin) outline();
            if (gauge)
                translate([0,0,rim-e]) linear_extrude(lid_skin+2*e)
                    outline(wall+2.7);
            else {
                vent_group(pill_pos[0]+8.3,55,13);
                vent_group(29,55,16);
            }
        }
        if (collar)
            lid_collar();
        port_guards();
        if (!gauge) {
            for (x=pcb_holds, y=[0.25,pcb[1]-2.15])
                lid_stop(pcb_pos+[x-1.7,y],[3.4,1.9],pcb_top+1.6);
            lid_stop(pill_pos+[7,7],[6,5],pill_z+pill[2]+1.8);
            lid_stop(addon_pos+[8.5,27],[6,6],addon_z+addon[2]+1.8);
        }
    }
}

module pcb_envelope() {
    translate([pcb_pos[0],pcb_pos[1],pcb_z]) cube(pcb);
}

module terminals() {
    x = pcb_pos[0] + (pcb[0]-19*2.54)/2;
    y = pcb_pos[1] + (pcb[1]-13*2.54)/2;
    pitch = terminal_body[0];
    depth = terminal_body[1];
    height = terminal_body[2];
    // J1 e J4 sul lato A, J2 su M14/O14/Q14, J3 su P5/R5.
    for (group=[[1,2],[5,3]])
        translate([x-depth/2,y+group[0]*2.54-pitch/2,pcb_top])
            cube([depth,group[1]*pitch,height]);
    for (group=[[12,0,3],[15,9,2]])
        translate([x+group[0]*2.54-pitch/2,y+group[1]*2.54-depth/2,pcb_top])
            cube([group[2]*pitch,depth,height]);
}

module micro_usb_envelope() {
    // Riserva geometrica per il plug originale, innestato sul lato interno.
    translate([pill_pos[0]-21,usb_y-5.5,pill_z-0.55]) cube([21,11,9]);
}

module usb_c_envelope() {
    translate([pill_pos[0]+pill[0],usb_y-7,pill_z-0.6]) cube([10,14,9.5]);
}

module cable_path(points, diameter) {
    for (i=[0:len(points)-2])
        hull() for (p=[points[i],points[i+1]]) translate(p) sphere(d=diameter,$fn=12);
}

module local_wires(include_bench_supply=false) {
    // Ordine GND, IO3, IO2, IO1. L'ultimo morsetto, 5V, serve al banco.
    // I centri degli imbocchi del 5-Terminal e le quote z sono nominali.
    destinations = [1,4,2,3,0];
    shades = ["#313b42","#ad7f35","#b35a45","#427a99","#b8293c"];
    channel_x = pcb_terminal_x-5.3;
    for (i=[0:(include_bench_supply ? 4 : 3)]) {
        start_x = addon_pos[0] + addon[0]/2 + (i-2)*3.81;
        bend_y = wall+2.4+i*1.45;
        end_y = pcb_first_local_y+destinations[i]*2*2.54;
        z_start = addon_z+5;
        z_lane = 8.3+1.75*i;
        color(shades[i]) cable_path([
            [start_x,addon_pos[1],z_start],
            [start_x,bend_y+2.9,z_start],
            [start_x+0.9,bend_y+0.9,(z_lane+z_start)/2],
            [start_x+2.9,bend_y,z_lane],
            [channel_x-2.9,bend_y,z_lane],
            [channel_x-0.9,bend_y+0.9,z_lane],
            [channel_x,bend_y+2.9,z_lane],
            [channel_x,end_y-2.8,z_lane],
            [channel_x+0.8,end_y-0.8,z_lane],
            [channel_x+2.8,end_y,z_lane],
            [pcb_terminal_x,end_y,pcb_top+5]
        ],1.4);
    }
}

module parts_for_fit() {
    pcb_envelope();
    terminals();
    translate([pill_pos[0],pill_pos[1],pill_z]) cube(pill);
    translate([addon_pos[0],addon_pos[1],addon_z]) cube(addon);
    micro_usb_envelope();
    usb_c_envelope();
    local_wires(include_bench_supply=true);
}

module mockup() {
    color("#246148") pcb_envelope();
    color("#7a9c51") terminals();
    color("#f5f4ed") translate([pill_pos[0],pill_pos[1],pill_z])
        hull() for (x=[5,pill[0]-5], y=[5,pill[1]-5])
            translate([x,y,0]) cylinder(r=5,h=pill[2]);
    color("#36434a") translate([addon_pos[0],addon_pos[1]+8,addon_z])
        cube([addon[0],addon[1]-8,addon[2]]);
    color("#86a958") translate([addon_pos[0],addon_pos[1],addon_z])
        cube([addon[0],8,addon[2]]);
    color("#36434a") micro_usb_envelope();
    color("#566671") usb_c_envelope();
    local_wires();
    color("#383f48") {
        cable = [
            [14.5,58.4,6], [14.5,64,5], [17,69,4.5], [23,71,4.5],
            [51,71,4.5], [56,69,4.5], [57,65,4.5], [55,60,4.5],
            [50,57,4.5], [34,57,4.5], [28,59,4.5], [27,64,4.5],
            [30,68,4.5], [36,68,4.5], [44,66,5], [pill_pos[0]-21,usb_y,7]
        ];
        cable_path(cable,2.2);
    }
    color("#34434b") translate([pill_pos[0]+13,usb_y,pill_z+pill[2]-e])
        linear_extrude(2*e) text("THE PILL",size=2.7,halign="center",valign="center");
    color("#fafafa") {
        translate([addon_pos[0]+11.5,addon_pos[1]+24,addon_z+addon[2]-e])
            rotate([0,0,90]) linear_extrude(2*e)
                text("5-TERMINAL",size=2.7,halign="center",valign="center");
        translate([pcb_pos[0]+28,pcb_pos[1]+24,pcb_top-e])
            linear_extrude(2*e) text("60 x 40",size=3.7,halign="center",valign="center");
    }
}

if (part == "base") base();
if (part == "lid" || part == "gauge")
    translate([0,case_d,rim+lid_skin]) rotate([180,0,0]) lid(gauge=part=="gauge");
if (part == "preview") {
    color("#8eaebc") base();
    mockup();
    color("#9fb8c3") translate([case_w+10,case_d,rim+lid_skin]) rotate([180,0,0]) lid();
}
if (part == "closed") {
    color("#8eaebc") base();
    color("#9fb8c3") lid();
}
if (part == "fit")
    intersection() {
        union() { base(); lid(); }
        translate([0,0,e]) parts_for_fit();
    }
if (part == "fit_joint")
    intersection() {
        base();
        translate([0,0,e]) lid(collar=false);
    }
if (part == "fit_press")
    intersection() {
        base();
        lid_collar();
    }
