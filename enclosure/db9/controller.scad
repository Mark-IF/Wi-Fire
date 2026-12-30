// Wi-Fire, guscio leggero del breakout DB9 maschio 4+5 morsetti.
// Il connettore sporge da y=0. Quote in mm.
part = "base"; // [base,lid,preview,closed,fit,fit_joint,fit_slide]

breakout = [31,45,18]; // ingombro dichiarato, riservato per intero dietro al frontale
wall = 1.6;
floor = 1.8;
lid_skin = 1.6;
radius = 2.1;
under_board = 2.5;
side_play = 0.9;
top_play = 1.7;
tail_space = 12;

insert_bore = 4;
insert_depth = 7.2;
boss_d = 9;
lid_hole = 3.5;
wire_slot_w = 8.5;
wire_slot_bottom = 4.5;
wire_slot_h = 9;
tie_channel = [5,2.2];
rail_y = 3;
rail_len = 7.5;
guide_play = 0.35;

e = 0.03;
$fn = 40;
body_len = breakout[1];
tray_w = breakout[0]+2*(wall+side_play);
tray_l = body_len+tail_space;
cx = tray_w/2;
board_z = floor+under_board;
rim = board_z+breakout[2]+top_play;
lid_top = rim+lid_skin;
rail_inner = 3.65;
rail_root = 1.7;
rail_top = lid_top+guide_play+2.2;
rail_relief_x = rail_root+guide_play;
slide_in = 8.4;
screws = [[5.8,tray_l-5.5],[tray_w-5.8,tray_l-5.5]];
mount_pad = [tray_w-20,body_len-17,16,16.3]; // x, y, larghezza, lunghezza

assert(wall>=1.5 && radius>wall);
assert((boss_d-insert_bore)/2>=1.6 && insert_depth>=6.7);
assert(tail_space>9 && breakout[2]>0 && body_len>30);
assert(rail_y+rail_len-slide_in>0);

module outline() {
    translate([radius,radius]) offset(r=radius) square([tray_w-2*radius,tray_l-2*radius]);
}

module tray_shell() {
    // Vano aperto dal lato del connettore. La flangia resta davanti alla plastica.
    difference() {
        linear_extrude(rim) outline();
        translate([wall,-e,floor]) cube([tray_w-2*wall,tray_l-wall+e,rim]);
    }
}

module boss(p) {
    difference() {
        translate([p[0],p[1],floor-e]) cylinder(d=boss_d,h=rim-floor+e);
        translate([p[0],p[1],rim-insert_depth]) cylinder(d=insert_bore,h=insert_depth+e);
        translate([p[0],p[1],rim-0.65])
            cylinder(d1=insert_bore,d2=insert_bore+0.55,h=0.65+e);
    }
}

module front_rail() {
    // Traverso con intradosso a 45°. Il tappo scorre sotto, senza flettere.
    translate([0,rail_y+rail_len,rim-e]) rotate([90,0,0])
        linear_extrude(rail_len)
            polygon([
                [0,0], [rail_root,0],
                [rail_root,lid_skin+guide_play+e],
                [rail_inner,lid_skin+guide_play+rail_inner-rail_root+e],
                [rail_inner,rail_top-rim+e], [0,rail_top-rim+e]
            ]);
}

module rise(pos,size,height) {
    translate([pos[0],pos[1],floor-e]) cube([size[0],size[1],height+e]);
}

module standoffs() {
    // Appoggi per la piastra isolante originale. Il pad posteriore resta pieno
    // per marcare i fori reali senza assumere le coordinate dal solo interasse.
    for (x=[(tray_w-breakout[0])/2,tray_w-(tray_w-breakout[0])/2-3.1])
        for (y=[7,body_len-10])
            rise([x,y],[3.1,5],under_board);
    rise([mount_pad[0],mount_pad[1]],[mount_pad[2],mount_pad[3]],under_board);
    // Battute oltre la morsettiera, ai lati del cablaggio centrale.
    for (x=[wall+0.4,tray_w-wall-4.4])
        rise([x,body_len+0.65],[4,2.5],under_board+1.4);
}

module strain_relief() {
    y = body_len+3.8;
    difference() {
        rise([cx-4.9,y],[9.8,6.6],4.6);
        translate([cx-5,y+0.8,floor+1.1])
            cube([10,tie_channel[0],tie_channel[1]]);
    }
}

module base() {
    difference() {
        union() {
            tray_shell();
            front_rail();
            translate([tray_w,0,0]) mirror([1,0,0]) front_rail();
            for (p=screws) boss(p);
            standoffs();
            strain_relief();
        }
        translate([cx-wire_slot_w/2,tray_l-wall-e,wire_slot_bottom])
            cube([wire_slot_w,wall+2*e,rim]);
    }
}

module lid() {
    union() {
        difference() {
            translate([0,0,rim]) linear_extrude(lid_skin) outline();
            for (x=[-e,tray_w-rail_relief_x])
                translate([x,-e,rim-e])
                    cube([rail_relief_x+e,rail_y+rail_len+0.8,rim]);
            for (p=screws)
                translate([p[0],p[1],rim-e]) cylinder(d=lid_hole,h=lid_skin+2*e);
        }
        // Il risalto lascia il passaggio a U aperto mentre si posa il cavo.
        z = wire_slot_bottom+wire_slot_h;
        translate([cx-wire_slot_w/2+0.65,tray_l-wall+0.16,z])
            cube([wire_slot_w-1.3,wall-0.32,rim-z+e]);
    }
}

module breakout_envelope() {
    translate([cx-breakout[0]/2,0,board_z]) cube([breakout[0],body_len,breakout[2]]);
}

module tube(points,d) {
    for (i=[0:len(points)-2])
        hull() for (p=[points[i],points[i+1]]) translate(p) sphere(d=d,$fn=16);
}

module cable() {
    tube([[cx,body_len-0.7,10],[cx,body_len+4.1,9.3],
          [cx,tray_l+0.3,9],[cx,tray_l+12,9]],5.2);
}

module mockup() {
    bx = cx-breakout[0]/2;
    color("#587c50") translate([bx,0,board_z]) cube([breakout[0],body_len-2.6,1.6]);
    color("#333740") translate([bx,-2.5,board_z+1.6]) cube([breakout[0],12.2,14]);
    color("#b9bec5") {
        translate([bx,-3.6,board_z+2.8]) cube([breakout[0],1.2,10.7]);
        translate([cx-8.45,-8.6,board_z+4.1]) cube([16.9,5,8]);
    }
    for (n=[0,1]) {
        x = bx+4+12.6*n;
        count = 5-n;
        color("#839e51") translate([x,9.7,board_z+1.6])
            cube([8.6,count*5.08,breakout[2]-1.6]);
        color("#ced0b7") for (i=[0:count-1])
            translate([x+4.3,12.24+i*5.08,board_z+breakout[2]])
                cylinder(d=3.4,h=0.2);
    }
    color("#323941") cable();
    color("#c59b50") for (p=screws)
        translate([p[0],p[1],rim-5.7]) difference() {
            cylinder(d=4.6,h=5.7);
            translate([0,0,-e]) cylinder(d=2.6,h=5.7+2*e);
        }
}

if (part=="base") base();
if (part=="lid") translate([0,tray_l,lid_top]) rotate([180,0,0]) lid();
if (part=="preview") {
    color("#8eaebc") base();
    mockup();
    color("#a4bac4") translate([tray_w+12,0,-rim]) lid();
}
if (part=="closed") { base(); lid(); }
if (part=="fit") intersection() {
    union() { base(); lid(); }
    translate([0,0,e]) breakout_envelope();
    cable();
}
if (part=="fit_joint")
    intersection() { base(); translate([0,0,e]) lid(); }
if (part=="fit_slide")
    intersection() {
        base();
        union() for (y=[0:slide_in/8:slide_in])
            translate([0,y,e]) lid();
    }
