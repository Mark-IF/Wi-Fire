"""Rev B pin map, compact perfboard rendering and KiCad export source."""

from collections import defaultdict
from html import escape
from math import atan2, degrees, dist
from pathlib import Path
import csv
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from generate import write_kicad


parts = {}


def part(ref, value, spec, kind, at, numbers, names, pads, nets):
    parts[ref] = (value, spec, kind, at, {
        number: ("" if name == "-" else name, None if pad == "-" else pad,
                 None if net == "-" else net)
        for number, name, pad, net in zip(numbers.split(), names.split(), pads.split(),
                                          nets.split(), strict=True)
    })


part("J1", "Pill Add-on", "Morsetto a vite 5 poli (oppure 2 + 3), passo 5,08 mm", "connector", (49, 50),
     "1 2 3 4 5", "5V GND IO2_TX IO1_RX IO3_BIAS", "A2 A4 A6 A8 A10",
     "V5_USB GND_P TX_GPIO3 RX_GPIO4 BIAS_GPIO6")
part("J2", "Doppino DB9", "Morsetto a vite 2 poli, passo 5,08 mm", "connector", (335, 53),
     "1 2", "DATA GND", "M1 O1", "DATA GND_S")
part("J3", "Breakout DB9", "Pin numerati, 3 e guscio liberi", "connector", (339, 105),
     "1 2 3 4 5 6 7 8 9 S", "NC NC NC NC NC NC GND_S DATA NC Guscio",
     "- - - - - - - - - -", "- - - - - - GND_S DATA - -")
part("U1", "PC817C TX", "DIP-4, zoccolo, tacca in alto", "opto_tx", (202, 49),
     "1 2 3 4", "A K E C", "H3 H4 K4 K3", "TX_LED GND_P TX_STACK TX_COL")
part("U2", "PC817C RX", "DIP-4, zoccolo, tacca in basso", "opto_rx", (202, 94),
     "1 2 3 4", "A K E C", "K8 K7 H7 H8", "RX_LED GND_S GND_P RX_GPIO4")
part("U3", "PC817C GATE", "DIP-4, zoccolo, tacca in alto", "opto_tx", (202, 139),
     "1 2 3 4", "A K E C", "H11 H12 K12 K11", "GATE_LED GATE_N GND_S TX_STACK")
part("U4", "CD74HCT221E", "TI PDIP-16, monostabile non retriggerabile", "logic", (113, 171),
     "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16",
     "~1A 1B ~1CLR ~1Q 2Q 2CX 2RC GND ~2A 2B ~2CLR ~2Q 1Q 1CX 1RC VCC",
     "D4 D5 D6 D7 D8 D9 D10 D11 G11 G10 G9 G8 G7 G6 G5 G4",
     "GND_P TRIG_HCT RESET_N GATE_N - - - GND_P GND_P GND_P GND_P - - TIMING_CX TIMING_RCX V5_USB")
part("U5", "MCP130-475DI/TO", "Microchip TO-92 ordinamento D, RST VDD VSS", "supervisor", (50, 204),
     "1 2 3", "RST VDD VSS", "A12 B12 C12", "RESET_N V5_USB GND_P")
part("JP1", "APERTO", "Header 1x2 2,54 mm + shunt", "jumper", (270, 47),
     "1 2", "- -", "M4 N4", "DATA TX_SER")

for number, value, pads, nets, at, mounting in [
    (1, "330 Ω", "D1 H1", "TX_GPIO3 TX_LED", (119, 40), "assiale"),
    (2, "10 kΩ", "B14 C14", "TX_GPIO3 GND_P", (119, 59), "verticale"),
    (3, "300 kΩ", "E12 E14", "BIAS_GPIO6 RX_GPIO4", (119, 93), "verticale"),
    (4, "51 kΩ", "K6 O6", "DATA RX_LED", (275, 92), "assiale"),
    (5, "330 Ω", "L5 O5", "TX_SER TX_COL", (275, 67), "assiale"),
    (6, "1,5 kΩ", "G12 G14", "V5_USB GATE_LED", (119, 140), "verticale"),
    (7, "22 kΩ", "E2 E3", "BIAS_GPIO6 TRIG_HCT", (49, 102), "verticale"),
    (8, "10 kΩ", "F13 H13", "BIAS_GPIO6 GND_P", (49, 120), "verticale"),
    (9, "100 kΩ", "H5 H6", "V5_USB TIMING_RCX", (49, 145), "verticale"),
]:
    part(f"R{number}", value, f"¼ W, {mounting}", "resistor", at, "1 2", "- -", pads, nets)

part("C1", "470 nF", "Film 5,08 mm, non polarizzato", "capacitor", (121, 214),
     "1 2", "- -", "D12 D14", "TIMING_RCX TIMING_CX")
part("C2", "100 nF", "Ceramico 2,54 mm, vicino a U4.16", "capacitor", (121, 232),
     "1 2", "- -", "G2 G3", "V5_USB GND_P")


def coordinate(pad):
    return ord(pad[0])-ord("A")+1, int(pad[1:])


pad_map = {}
by_net = defaultdict(list)
for ref, (_, _, _, _, pins) in parts.items():
    for number, (_, pad, net) in pins.items():
        if pad:
            col, row = coordinate(pad)
            assert 1 <= col <= 15 and 1 <= row <= 14 and col not in {9,10}
            assert pad not in pad_map, (pad, ref)
            pad_map[pad] = (ref,number)
        if net:
            by_net[net].append((ref,number,pad))


def make_wires(by_net=by_net):
    wires = []
    for net, endpoints in by_net.items():
        pads = sorted((p for _,_,p in endpoints if p), key=coordinate)
        assert len(pads) >= 2
        assert len({coordinate(p)[0] < 9 for p in pads}) == 1, net
        current = pads.pop(0)
        while pads:
            next_pad = min(pads, key=lambda p: (dist(coordinate(current), coordinate(p)), p))
            wires.append((current,next_pad,net))
            pads.remove(next_pad)
            current = next_pad
    return wires


wires = make_wires()


def write_tables():
    with (ROOT/"bom.csv").open("w",encoding="utf-8-sig",newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("Riferimento","Quantità","Valore","Specifica"))
        for ref,(value,spec,*_) in parts.items():
            writer.writerow((ref,1,value,spec))
        writer.writerows((
            ("Z1–Z3",3,"Zoccolo DIP-4","Passo 7,62 mm fra file, preferire strisce basse"),
            ("PCB1",1,"Millefori 60 × 40 mm","20 × 14 fori a passo 2,54 mm, area utilizzata A–O × 1–14"),
            ("M1",1,"Shelly The Pill","Con 5-Terminal Add-on"),
            ("CB1",1,"USB-C","Cavo con plug e piega compatibili con il contenitore"),
            ("CB2",1,"Doppino isolato","Fra J2 e breakout J3, pin 8 e 7"),
        ))
    lines=[
        "# Cablaggio millefori compatta Rev B","",
        "Fili isolati sul retro. Coordinate della serigrafia reale, con A1 in alto a sinistra dal lato componenti.",
        "Sul retro lascia la riga 1 in alto. La colonna A è a destra. Rimuovi il rame delle colonne I e J e tieni i fili fuori dalla fascia.",
        "",
        "| Filo | Da | A | Rete |","|---|---|---|---|",
    ]
    for i,(a,b,net) in enumerate(wires,1):
        ra,na=pad_map[a]
        rb,nb=pad_map[b]
        lines.append(f"| W{i:02} | **{a}** ({ra}.{na}) | **{b}** ({rb}.{nb}) | `{net}` |")
    lines += [
        "", "## Cavetti esterni", "",
        "| Dall’esterno | Alla scheda |",
        "|---|---|",
        "| Add-on 5V | J1.1 / A2 |",
        "| Add-on GND | J1.2 / A4 |",
        "| Add-on IO2 | J1.3 / A6 |",
        "| Add-on IO1 | J1.4 / A8 |",
        "| Add-on IO3 | J1.5 / A10 |",
        "| DB9 **pin 8**, morsetto marcato CTS | J2.1 / M1 |",
        "| DB9 **pin 7**, morsetto marcato RTS | J2.2 / O1 |",
        "",
        "J1 e J2 sono morsetti a vite a passo 5,08 mm, cioè un foro occupato, uno libero, poi il successivo. I fori per ingresso dei fili guardano a sinistra su J1 e verso il bordo della riga 1 su J2. J1 può essere composto da un blocco da 2 e uno da 3 poli affiancati. Appoggiali a secco per controllare passo, corpo e diametro dei piedini. Sostieni la plastica quando stringi le viti.",
        "",
        "I ruoli DATA e massa dipendono dalla conferma sulla porta N100. Il morsetto del breakout marcato GND è il **pin 5**, libero. Il pin 3 e il guscio restano liberi. Misura prima la continuità fra contatto e morsetto a DB9 scollegata.",
        "",
        "## Posizioni dei componenti", "",
        "| Riferimento | Piedini da sinistra verso destra o secondo numero |",
        "|---|---|",
    ]
    for ref,(_,_,_,_,pins) in parts.items():
        pads = ", ".join(f"{number} = **{pad}**" for number,(_,pad,_) in pins.items() if pad)
        if pads:
            lines.append(f"| {ref} | {pads} |")
    lines += ["", "U4.13/G7 è misurabile con la sonda per leggere la durata della finestra Q. U4.4/D7 è la sua uscita complementare e alimenta il LED di U3. JP1 parte senza shunt.", ""]
    (ROOT/"wiring.md").write_text("\n".join(lines),encoding="utf-8",newline="\n")


def render(parts=parts, wires=wires, pad_map=pad_map, *, revision="B",
           warning="JP1 APERTO DURANTE IL COLLAUDO",
           connector_note="J2 M1 e O1 → DB9.8 e DB9.7",
           assembly_note="R1, R4 e R5 in piano, le altre resistenze verticali. U2: tacca verso la riga 14. JP1 aperto.",
           orientation="A1 in alto a sinistra. Le tacche di U1 e U3 guardano verso la riga 1.",
           top_row=1, left_connectors=("J1",), pill_note="J1 A2–A10 → Pill", wire_routes=None,
           resistor_size=None, wiring_filename="wiring.md", shared_pads=(), rear_caption=None,
           show_resistor_values=False):
    step = 31
    def grid_point(col, row, rear=False):
        row_offset = abs(row - top_row)
        return (1010+(20-col)*step if rear else 126+(col-1)*step, 264+row_offset*step)

    def point(pad, rear=False):
        return grid_point(*coordinate(pad), rear=rear)

    footer_offset = 62 if show_resistor_values else 0
    height = 860 + footer_offset
    shape = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1740 {height}" width="1740" height="{height}">',
             '<defs><radialGradient id="gold"><stop stop-color="#ffdc93"/><stop offset="1" stop-color="#93703a"/></radialGradient><linearGradient id="shell" x2=".3" y2="1"><stop stop-color="#49505a"/><stop offset="1" stop-color="#15191f"/></linearGradient><linearGradient id="res" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#f3dcb0"/><stop offset=".75" stop-color="#ba9c65"/><stop offset="1" stop-color="#997c48"/></linearGradient></defs>',
             '<rect width="100%" height="100%" fill="#edf1f3"/>',
             '<g font-family="Segoe UI,Arial,sans-serif">']
    def rect(x,y,w,h,fill,r=0,stroke="none"):
        shape.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>')
    def circle(x,y,r,fill,stroke="none"):
        shape.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>')
    def text(x,y,s,n=18,color="#183144",weight=450,anchor="start"):
        shape.append(f'<text x="{x}" y="{y}" font-size="{n}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')
    def path(d,color,w):
        shape.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

    rect(36,27,1668,79,"#172c39",15)
    text(62,65,"Micronova N100 · Millefori compatta",31,"#fff",700)
    text(64,91,f"Rev {revision} con morsetti · 60 × 40 mm · griglia A–T × 1–14, passo 2,54 mm",17,"#cce2e9")
    text(1665,76,warning,19,"#ffd999",700,"end")
    for rear in (False,True):
        x=1010 if rear else 126
        rect(36+(866 if rear else 0),125,802,628 if rear else 628+footer_offset,"#fff",16,"#cdd9dc")
        text(x-62,158,"Lato saldature · specchiato" if rear else "Lato componenti",25,weight=720)
        rear_note = rear_caption or f"Riga {top_row} in alto, colonna A a destra. Gli incroci sono isolati."
        text(x-62,184,rear_note if rear else orientation,16)
        rect(x-70,225,732,488,"#182e27",12)
        rect(x-72,221,732,488,"#305b46",12,"#234331")
        band_x = min(point("I1",rear)[0],point("J1",rear)[0])
        rect(band_x-12,222,55,486,"#274534",4)
        for col in range(1,21):
            px,_=point(f"{chr(64+col)}1",rear)
            text(px,234,chr(64+col),12,"#e0edda",650,"middle")
        for row in range(1,15):
            _,py=point(f"A{row}",rear)
            text(x-63 if rear else x+620,py+4,str(row),13,"#e0edda",700,"middle")
            for col in range(1,21):
                px,_=point(f"{chr(64+col)}{row}",rear)
                if col in {9,10}:
                    path(f"M{px-3},{py-3}l6,6m-6,0l6,-6","#719b7c",.9)
                else:
                    circle(px,py,7.9,"url(#gold)","#204332")
                    circle(px,py,3.4,"#172825")
        if not rear:
            for ref,(value,spec,kind,_,pins) in parts.items():
                physical=[(n,point(pad)) for n,(_,pad,_) in pins.items() if pad]
                if not physical:
                    continue
                xs,ys=zip(*(loc for _,loc in physical))
                x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
                is_opto=kind.startswith("opto")
                if kind=="connector":
                    if ref in left_connectors:
                        rect(x0-59,y0-30,120,y1-y0+60,"#629842",6,"#294124")
                        rect(x0-57,y0-28,28,y1-y0+56,"#4b7a36",4)
                        if len(left_connectors) == 1:
                            text(x0,y1+53,ref,16,"#fff",750,"middle")
                        else:
                            text(x0+31,y0-14,ref,16,"#fff",750,"middle")
                    else:
                        rect(x0-30,y0-58,x1-x0+60,116,"#629842",6,"#294124")
                        rect(x0-28,y0-56,x1-x0+56,26,"#4b7a36",4)
                        label_y = y0 - 20 if resistor_size is not None else y0 + 80
                        text((x0+x1)/2,label_y,ref,16,"#fff",750,"middle")
                    for number,(px,py) in physical:
                        if ref in left_connectors:
                            rect(px-53,py-9,18,18,"#233023",2)
                            text(px+36,py+5,number,15,"#edf5db",750,"middle")
                        else:
                            rect(px-9,py-53,18,17,"#233023",2)
                            text(px,py+39,number,15,"#edf5db",750,"middle")
                        circle(px,py,15.4,"#c4cec1","#294124")
                        path(f"M{px-9},{py+7}l18,-14","#596660",3.7)
                    continue
                elif kind in {"logic","opto_tx","opto_rx"}:
                    rx=x0+8
                    width=x1-x0-16
                    rect(rx,y0-14,width,y1-y0+28,"url(#shell)",7,"#141e1d")
                    circle((x0+x1)/2,(y1+14 if kind=="opto_rx" else y0-14),7,"#305b46")
                    px,py=dict(physical)["1"]
                    circle(px+(-14 if kind=="opto_rx" else 14),py,3.8,"#fdf0bc")
                    text((x0+x1)/2,(y0+y1)/2+5,ref,16,"#fff",750,"middle")
                elif kind=="resistor":
                    (_,a),(_,b)=physical
                    path(f"M{a[0]},{a[1]} L{b[0]},{b[1]}","#cdd7d2",4.5)
                    standing="verticale" in spec
                    if resistor_size is not None and not standing:
                        length, diameter = (dim * step / 2.54 for dim in resistor_size)
                        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                        angle = round(degrees(atan2(b[1] - a[1], b[0] - a[0])), 3)
                        if angle > 90:
                            angle -= 180
                        elif angle <= -90:
                            angle += 180
                        if angle:
                            shape.append(f'<g transform="rotate({angle:g} {cx} {cy})">')
                        rect(cx-length/2,cy-diameter/2,length,diameter,"url(#res)",5,"#674f30")
                        text(cx,cy+4,f"{ref} · {value}",14 if show_resistor_values else 12,"#2b251a",750,"middle")
                        if angle:
                            shape.append("</g>")
                    elif standing:
                        circle(a[0],a[1],9,"url(#res)","#6d5034")
                        circle(a[0],a[1],4,"#7c5f44")
                        text(a[0]+1,a[1]-12,ref,13,"#fff",700,"middle")
                    elif x0==x1:
                        mid=(y0+y1)/2
                        rect(x0-9,mid-29,18,58,"url(#res)",5,"#674f30")
                        text(x0,mid+4,ref,12,"#2b251a",750,"middle")
                    else:
                        mid=(x0+x1)/2
                        rect(mid-30,y0-8,60,16,"url(#res)",5,"#674f30")
                        text(mid,y0+4,ref,12,"#2b251a",750,"middle")
                elif kind=="capacitor":
                    rect(x0-12,y0-10,x1-x0+24,y1-y0+20,"#cb9a2e",4,"#805d21")
                    text((x0+x1)/2,(y0+y1)/2+4,ref,12,"#231a0e",750,"middle")
                elif kind in {"supervisor","jumper"}:
                    rect(x0+8,y0-11,x1-x0-16,22,"url(#shell)",5)
                    text((x0+x1)/2,y0+23 if kind=="jumper" else y0-14,ref,13,"#fff",700,"middle")
                for number,(px,py) in physical:
                    fill = "#ffd26d" if number=="1" else "#d3e0dc"
                    circle(px,py,4.8,fill)
                    if is_opto:
                        text(px+(12 if coordinate(pins[number][1])[0]>10 else -12),py+4,number,
                             12,fill,760,"start" if coordinate(pins[number][1])[0]>10 else "end")
        else:
            for i,(a,b,net) in enumerate(wires,1):
                x0,y0=point(a,True)
                x1,y1=point(b,True)
                nudge=(i%7-3)*3
                col0,row0=coordinate(a)
                col1,row1=coordinate(b)
                edge = point("H1" if col0<9 else "K1",True)[0]
                cx=(x0+x1)/2+nudge if col0!=col1 or col0 not in {8,11} else edge
                cy=(y0+y1)/2-nudge
                tone={"V5_USB":"#ef6056","GND_P":"#1e2429","GND_S":"#d5a04b","DATA":"#68dbd2",
                      "RX_GPIO4":"#56c1f3","BIAS_GPIO6":"#eac65d"}.get(net,"#a1c39f")
                d=f"M{x0},{y0} Q{cx},{cy} {x1},{y1}"
                if wire_routes is not None:
                    bends = [grid_point(*waypoint, rear=True) for waypoint in wire_routes[(a, b)]]
                    d = "M" + " L".join(f"{px:g},{py:g}" for px, py in [(x0,y0), *bends, (x1,y1)])
                    tone = {"GND_P":"#bac5cb", "RX_LED":"#d8a6ef", "TX_GPIO3":"#f69787",
                            "TX_LED":"#b3d58f", "TX_COL":"#ffc197", "TX_OUT":"#a7c7f7"}.get(net, tone)
                path(d,"#1d372e",7.5)
                path(d,tone,4.3)
            for pad in pad_map:
                px,py=point(pad,True)
                circle(px,py,5.3,"#c4d2cc","#4f6960")
                circle(px-1,py-1,1.7,"#e9f1eb")
        for pad in shared_pads:
            px, py = point(pad, rear)
            shape.append(f'<circle cx="{px}" cy="{py}" r="10.8" fill="none" stroke="#ffc04d" stroke-width="2.6"/>')
        wiring_note = (f"Salda ogni filo solo ai due fori indicati in {wiring_filename}." if wire_routes is not None
                       else "Cablaggio numerato in wiring.md.")
        text(x-52,735,pill_note if not rear else wiring_note,17,weight=700)
        if not rear:
            text(x+165,735,connector_note,17)
    if show_resistor_values:
        resistors = [(ref, value) for ref, (value, _, kind, _, _) in parts.items() if kind == "resistor"]
        spacing = 758 / len(resistors)
        for index, (ref, value) in enumerate(resistors):
            x = 58 + index * spacing
            rect(x, 756, spacing-8, 39, "#f3e7d0", 7, "#d8c6a4")
            text(x+(spacing-8)/2, 783, f"{ref} · {value}", 22, "#2b251a", 750, "middle")
    text(48,793+footer_offset,"Colonne I e J senza rame. Morsetti a passo 5,08 mm su entrambi i cablaggi.",19,weight=700)
    text(48,825+footer_offset,assembly_note,18)
    shape.append("</g></svg>")
    return "\n".join(shape)+"\n"


if __name__ == "__main__":
    notes = [
        (20,16,3,"Micronova N100 · Interfaccia compatta isolata"),
        (20,23,1.6,"Rev B · RX passiva · montaggio di banco da qualificare sulla porta reale"),
        (143,31,1.6,"PILL / USB"),
        (219,31,1.6,"STUFA / DB9"),
        (218,158,1.6,"DB9.7 riferimento, DB9.8 DATA da confermare."),
        (218,166,1.6,"Pin 3, pin 5 e guscio del breakout liberi."),
        (218,182,1.6,"JP1 aperto fino alle verifiche sulla porta e al collaudo del simulatore."),
        (218,198,1.6,"GPIO6: 3,3 V per il pull-up RX e fronte di apertura della finestra."),
        (218,206,1.6,"Solo la barriera ottica collega i domini."),
    ]
    write_kicad(parts=parts,output_dir=ROOT,revision="B",notes=notes)
    (ROOT/"perfboard.svg").write_text(render(),encoding="utf-8",newline="\n")
    write_tables()
    print(f"Rev B: {len(parts)} riferimenti, {len(by_net)} reti, {len(wires)} fili sul retro")
