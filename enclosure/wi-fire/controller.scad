// Wi-Fire. Base con sede esterna per Shelly The Pill, coperchio a quattro viti.
// Quote in mm. L'uscita verso la stufa è sul fronte (y = 0).
part = "base"; // [base,lid,preview,closed,gauge,fit,fit_joint]

case_w = 106;
case_d = 70;
wall = 2;
floor = 2.2;
inner_height = 22.3;
lid_skin = 2;
radius = 3.2;

insert_bore = 4;
insert_depth = 7.2;
insert_boss_d = 9.2;
lid_screw_clearance = 3.5;

pcb = [60,40,1.6];
pcb_pos = [41.4,12];
pcb_lift = 5;
pcb_pilots = false;
pcb_hole_inset = [2.5,2.5]; // Solo per pcb_pilots=true. Misurare i fori reali.
pcb_pilot_d = 2.05;
pcb_pilot_depth = 4.7;
terminal_body = [5.08,10,14];

addon = [23,44,10];
addon_pos = [8,14];
pill = [26,19.95,8.5];
pill_pos = [case_w-34.5,case_d+2.6]; // USB-C a destra, micro-USB dell'add-on a sinistra.
cradle_depth = 25;
cradle_floor = 3;
tie_width = 4.2;

data_slot = [9,4.7,9.3]; // larghezza, quota inferiore, altezza libera a case chiuso
addon_slot = [13,4,9.2];

e = 0.03;
$fn = 40;
rim = floor+inner_height;
pcb_z = floor+pcb_lift;
pcb_top = pcb_z+pcb[2];
addon_z = floor+0.8;
data_x = pcb_pos[0]+(pcb[0]-19*2.54)/2+13*2.54;
addon_x = addon_pos[0]+addon[0]/2;
pill_y = pill_pos[1]+pill[1]/2;
pill_z = cradle_floor+0.6;
terminal_x = pcb_pos[0]+(pcb[0]-19*2.54)/2-terminal_body[1]/2;
local_first_y = pcb_pos[1]+(pcb[1]-13*2.54)/2+2.54;
lid_screws = [[6,6],[case_w-6,6],[6,case_d-6],[case_w-6,case_d-6]];
pcb_screws = [
    pcb_pos+[pcb[0]-pcb_hole_inset[0],pcb_hole_inset[1]],
    pcb_pos+[pcb_hole_inset[0],pcb[1]-pcb_hole_inset[1]]
];

assert((insert_boss_d-insert_bore)/2 >= 1.6);
assert(insert_depth >= 6.7 && rim-insert_depth > floor);
assert(pcb_pilot_depth < pcb_lift);
assert(!pcb_pilots ||
    (pcb_hole_inset[0] >= 1.4 && pcb_hole_inset[0] <= 4 &&
     pcb_hole_inset[1] >= 1.4 && pcb_hole_inset[1] <= 4.8),
    "I fori pilota devono cadere sui supporti");
assert(rim-pcb_top-terminal_body[2] >= 1);
assert(terminal_x-addon_pos[0]-addon[0] >= 11 && addon_pos[1]-wall >= 12);
assert(addon_x-2*3.81-0.7 > lid_screws[0][0]+insert_boss_d/2,
    "Lasciare margine fra la colonnina e il primo filo dell'add-on");

module rounded_rect(size, r) {
    translate([r,r]) offset(r=r) square(size-[2*r,2*r]);
}

module outline(inset=0) {
    translate([radius,radius])
        offset(r=radius-inset) square([case_w-2*radius,case_d-2*radius]);
}

module rest(pos, size, height) {
    translate([pos[0],pos[1],floor-e]) cube([size[0],size[1],height+e]);
}

module insert_hole(p, top) {
    translate([p[0],p[1],top-insert_depth])
        cylinder(d=insert_bore,h=insert_depth+e);
    translate([p[0],p[1],top-0.65])
        cylinder(d1=insert_bore,d2=insert_bore+0.55,h=0.65+e);
}

module lid_boss(p) {
    difference() {
        translate([p[0],p[1],floor-e]) cylinder(d=insert_boss_d,h=inner_height+e);
        insert_hole(p,rim);
    }
}

module pcb_cradle() {
    // I quattro appoggi sono esterni alla griglia dei fori. Si forano due diagonali.
    for (x=[0,pcb[0]-5.4], y=[0,pcb[1]-6.2])
        rest(pcb_pos+[x,y],[5.4,6.2],pcb_lift);
    for (y=[0,pcb[1]-3]) {
        rest(pcb_pos+[pcb[0]+0.35,y],[1.3,3],pcb_lift+1.9);
        rest(pcb_pos+[-1.65,y],[1.3,3],pcb_lift+1.9);
    }
    for (y=[-1.65,pcb[1]+0.35])
        rest(pcb_pos+[10,y],[7,1.3],pcb_lift+1.9);
}

module addon_cradle() {
    rest(addon_pos+[2,4],[addon[0]-4,addon[1]-8],addon_z-floor);
    for (x=[-1.6,addon[0]+0.35], y=[5,addon[1]-13])
        rest(addon_pos+[x,y],[1.25,7],addon_z-floor+3.7);
    for (x=[0.6,addon[0]-3.6])
        rest(addon_pos+[x,addon[1]+0.4],[3,1.3],addon_z-floor+4.0);
    rest(addon_pos+[3,-1.7],[addon[0]-6,1.2],addon_z-floor+1.0);
}

module external_pill_cradle() {
    cx = pill_pos[0]+pill[0]/2;
    tail = case_d+cradle_depth;
    difference() {
        union() {
            translate([pill_pos[0]-2.75,case_d-1.6,0])
                linear_extrude(cradle_floor) rounded_rect([pill[0]+5.5,cradle_depth+1.6],2.2);
            translate([pill_pos[0]+2,pill_pos[1]+2,cradle_floor-e])
                cube([pill[0]-4,pill[1]-4,pill_z-cradle_floor+e]);
            for (x=[5,pill[0]-11], side=[0,1]) {
                y = side ? pill[1]+0.35 : -1.55;
                translate([pill_pos[0]+x,pill_pos[1]+y,cradle_floor-e])
                    cube([6,1.2,4.2+e]);
            }
            // Battute corte agli angoli. Le facce delle due USB restano accessibili.
            for (x=[-1.55,pill[0]+0.35], y=[0.35,pill[1]-2.15])
                translate([pill_pos[0]+x,pill_pos[1]+y,cradle_floor-e])
                    cube([1.2,1.8,4.2+e]);
        }
        for (y=[case_d+0.35,tail-2.25])
            translate([cx-tie_width/2,y,-e]) cube([tie_width,1.9,cradle_floor+2*e]);
        // Canale inferiore per la fascetta. Il ponticello da stampare è largo 5 mm.
        translate([cx-2.5,case_d+0.35,-e]) cube([5,cradle_depth-0.7,1+e]);
    }
}

module cable_bridge(x,y) {
    difference() {
        rest([x-4.9,y],[9.8,6],4.8);
        translate([x-5,y+0.5,floor+1]) cube([10,5,2.1]);
    }
}

module wall_slot(x, port, back=false) {
    y = back ? case_d-wall-e : -e;
    translate([x-port[0]/2,y,port[1]]) cube([port[0],wall+2*e,rim]);
}

module base() {
    difference() {
        union() {
            difference() {
                linear_extrude(rim) outline();
                translate([0,0,floor]) linear_extrude(inner_height+e) outline(wall);
            }
            for (p=lid_screws) lid_boss(p);
            pcb_cradle();
            addon_cradle();
            cable_bridge(data_x,4.4);
            external_pill_cradle();
        }
        wall_slot(data_x,data_slot);
        wall_slot(addon_x,addon_slot,true);
        if (pcb_pilots)
            for (p=pcb_screws)
                translate([p[0],p[1],pcb_z-pcb_pilot_depth])
                    cylinder(d=pcb_pilot_d,h=pcb_pilot_depth+e);
    }
}

module lid_guide() {
    // Riferimento per il montaggio. Il gioco lascia alle viti il serraggio.
    difference() {
        translate([0,0,rim-1.65]) linear_extrude(1.65+e) outline(wall+0.4);
        translate([0,0,rim-1.65-e]) linear_extrude(1.65+3*e) outline(wall+1.65);
        for (p=lid_screws)
            translate([p[0],p[1],rim-2]) cylinder(d=insert_boss_d+0.8,h=3);
    }
}

module lid_port_guard(x, port, back=false) {
    g = 0.7;
    z = port[1]+port[2];
    y = back ? case_d-wall+0.2 : 0.2;
    translate([x-port[0]/2+g,y,z]) cube([port[0]-2*g,wall-0.4,rim-z+e]);
}

module lid() {
    difference() {
        union() {
            translate([0,0,rim]) linear_extrude(lid_skin) outline();
            lid_guide();
            lid_port_guard(data_x,data_slot);
            lid_port_guard(addon_x,addon_slot,true);
        }
        for (p=lid_screws)
            translate([p[0],p[1],rim-2]) cylinder(d=lid_screw_clearance,h=lid_skin+3);
        // Ventilazione sul vano add-on, distante dai morsetti lato stufa.
        for (y=[30:4:46])
            hull() for (x=[9,20])
                translate([x,y,rim-e]) cylinder(d=1.8,h=lid_skin+2*e);
    }
}

module gauge() {
    difference() {
        cylinder(d=insert_boss_d,h=insert_depth+1.8);
        insert_hole([0,0],insert_depth+1.8);
    }
}

module terminal_envelopes() {
    p = pcb_pos+[(pcb[0]-19*2.54)/2,(pcb[1]-13*2.54)/2];
    pitch = terminal_body[0];
    depth = terminal_body[1];
    height = terminal_body[2];
    for (g=[[1,2],[5,3]])
        translate([p[0]-depth/2,p[1]+g[0]*2.54-pitch/2,pcb_top])
            cube([depth,g[1]*pitch,height]);
    for (g=[[12,0,3],[15,9,2]])
        translate([p[0]+g[0]*2.54-pitch/2,p[1]+g[1]*2.54-depth/2,pcb_top])
            cube([g[2]*pitch,depth,height]);
}

module tube(points,d) {
    for (i=[0:len(points)-2])
        hull() for (p=[points[i],points[i+1]]) translate(p) sphere(d=d,$fn=12);
}

module local_wires() {
    // GND, IO3, IO2, IO1. Ingombri indicativi, isolante Ø1,4 mm.
    destinations = [1,4,2,3];
    shades = ["#313b42","#ad7f35","#b35a45","#427a99"];
    channel_x = terminal_x-5.3;
    for (i=[0:3]) {
        x = addon_x+(i-2)*3.81;
        bend = wall+2.4+i*1.45;
        end = local_first_y+destinations[i]*2*2.54;
        z0 = addon_z+5;
        z = 9+1.75*i;
        color(shades[i]) tube([
            [x,addon_pos[1],z0],[x,bend+2.9,z0],
            [x+0.9,bend+0.9,(z+z0)/2],[x+2.9,bend,z],
            [channel_x-2.9,bend,z],[channel_x-0.9,bend+0.9,z],
            [channel_x,bend+2.9,z],[channel_x,end-2.8,z],
            [channel_x+0.8,end-0.8,z],[channel_x+2.8,end,z],
            [terminal_x,end,pcb_top+5]
        ],1.4);
    }
}

module plug_keepouts() {
    translate([pill_pos[0]-21,pill_y-5.5,pill_z-0.3]) cube([21,11,9]);
    translate([pill_pos[0]+pill[0],pill_y-7,pill_z-0.3]) cube([13,14,9.5]);
    translate([addon_x-4.5,addon_pos[1]+addon[1],addon_z+1.2])
        cube([9,case_d+6-addon_pos[1]-addon[1],8]);
}

module hardware() {
    translate([pcb_pos[0],pcb_pos[1],pcb_z]) cube(pcb);
    terminal_envelopes();
    translate([addon_pos[0],addon_pos[1],addon_z]) cube(addon);
    translate([pill_pos[0],pill_pos[1],pill_z]) cube(pill);
    plug_keepouts();
    local_wires();
}

module mockup() {
    color("#246148") translate([pcb_pos[0],pcb_pos[1],pcb_z]) cube(pcb);
    color("#7a9c51") terminal_envelopes();
    color("#35434b") translate([addon_pos[0],addon_pos[1],addon_z]) cube(addon);
    color("#7a9c51") translate([addon_pos[0],addon_pos[1],addon_z+0.2])
        cube([addon[0],7,addon[2]]);
    color("#f5f4ed") translate([pill_pos[0],pill_pos[1],pill_z])
        hull() for (x=[5,pill[0]-5],y=[5,pill[1]-5])
            translate([x,y,0]) cylinder(r=5,h=pill[2]);
    color("#202930") {
        translate([pill_pos[0]-17,pill_y-4,pill_z+0.8]) cube([17,8,7]);
        translate([pill_pos[0]+pill[0],pill_y-6,pill_z+0.8]) cube([13,12,7.5]);
        translate([pill_pos[0]+pill[0]/2-1.4,pill_pos[1]-0.45,pill_z+pill[2]])
            cube([2.8,pill[1]+0.9,0.8]);
        // Esempio del percorso esterno. Il cavo vero conserva il suo raggio naturale.
        tube([[addon_x,58,8],[addon_x,74,8],[16,88,7],[7,105,6],[7,123,6],
              [15,142,6],[32,152,6],[52,154,6],[73,148,6],[89,133,6],
              [92,114,6],[84,101,6],[69,98,6],[52,97,6],[39,93,6],
              [41,87,6],[47,pill_y,7],[pill_pos[0]-17,pill_y,7]],3.8);
    }
    color("#ca9c4a") for (p=lid_screws)
        translate([p[0],p[1],rim-5.7]) difference() {
            cylinder(d=4.6,h=5.7);
            translate([0,0,-e]) cylinder(d=2.6,h=5.7+2*e);
        }
    color("#efece5") for (p=pcb_screws)
        translate([p[0],p[1],pcb_top]) cylinder(d=4.5,h=1.6);
    local_wires();
}

if (part=="base") base();
if (part=="lid") translate([0,case_d,rim+lid_skin]) rotate([180,0,0]) lid();
if (part=="gauge") gauge();
if (part=="preview") {
    color("#8eaebc") base();
    mockup();
    color("#9fb8c3") translate([case_w+16,20,-rim]) lid();
}
if (part=="closed") {
    base();
    lid();
}
if (part=="fit") intersection() {
    union() { base(); lid(); }
    translate([0,0,e]) hardware();
}
if (part=="fit_joint")
    intersection() { base(); translate([0,0,e]) lid(); }
