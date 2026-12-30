"""Generate the schematic, assembly drawing, wiring list and BOM from one pin map."""

import csv
import html
import math
import re
from collections import defaultdict
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5


ROOT = Path(__file__).resolve().parent
PARTS = {}


def add(ref, value, spec, kind, at, pins):
    PARTS[ref] = (value, spec, kind, at, pins)


def two(ref, value, spec, kind, at, pads, nets):
    add(ref, value, spec, kind, at, {
        str(i + 1): (("A", "K")[i] if kind == "diode" else
                     ("+", "-")[i] if kind == "polar" else "", pad, net)
        for i, (pad, net) in enumerate(zip(pads.split(), nets.split(), strict=True))
    })


def multi(ref, value, spec, kind, at, numbers, names, pads, nets):
    add(ref, value, spec, kind, at, {
        str(n): (name, None if pad == "-" else pad, None if net == "-" else net)
        for n, name, pad, net in zip(numbers.split(), names.split(), pads.split(), nets.split(), strict=True)
    })


# External connectors. J5/J6 are a 5 V power-only branch; the USB-C cable is standard.
multi("J1", "DB9 maschio", "Breakout a morsetti, esterno", "connector", (366, 158),
      "1 2 3 4 5 6 7 8 9 S", "NC NC 16V_NC NC NC NC GND DATA NC Schermo",
      "- - - - - - - - - -", "- - - - - - GND_S DATA - -")
multi("J2", "STUFA", "Morsetto 2 poli 5.08 mm", "connector", (366, 135),
      "1 2", "DATA GND", "J30 J32", "DATA GND_S")
multi("J3", "SHELLY", "Morsetto 4 poli 5.08 mm", "connector", (48, 62),
      "1 2 3 4", "GND RX TX TRIG", "A3 A5 A7 A9", "GND_P RX_GPIO4 TX_GPIO3 TRIG_GPIO6")
multi("J4", "INGRESSO 5 V", "Morsetto 2 poli 5.08 mm", "connector", (44, 218),
      "1 2", "+5V GND", "D1 F1", "VBUS GND_P")
multi("J5", "USB-A maschio", "Pigtail alimentazione, pin 1/4", "connector", (43, 239),
      "1 2 3 4 S", "VBUS D- D+ GND Schermo", "- - - - -", "VBUS - - GND_P -")
multi("J6", "USB-A femmina", "Pigtail presa per cavo A–C del Pill", "connector", (116, 239),
      "1 2 3 4 S", "VBUS D- D+ GND Schermo", "- - - - -", "VBUS - - GND_P -")
multi("J7", "5-Terminal Add-on", "Shelly, serigrafia; 5V lasciato libero", "connector", (48, 40),
      "GND IO1 IO2 IO3 5V", "GND GPIO4_RX GPIO3_TX GPIO6_TRIG 5V",
      "- - - - -", "GND_P RX_GPIO4 TX_GPIO3 TRIG_GPIO6 -")

multi("U1", "PC817C TX", "Sharp rank C, DIP-4, zoccolo", "opto_tx", (202, 47),
      "1 2 3 4", "A K E C", "C14 D14 D17 C17", "TX_LED_A TX_LED_K TX_STACK TX_COL")
multi("U2", "PC817C RX", "Sharp rank C, DIP-4, zoccolo", "opto_rx", (202, 100),
      "1 2 3 4", "A K E C", "H17 G17 G14 H14", "RX_LED_A RX_LED_K GND_P RX_GPIO4")
multi("U3", "PC817C GATE", "Sharp rank C, DIP-4, zoccolo", "opto_tx", (202, 151),
      "1 2 3 4", "A K E C", "J14 K14 K17 J17", "GATE_LED_A GATE_LED_K GND_S TX_STACK")
multi("U4", "CD74HCT221E", "TI, PDIP-16, monostabile non retriggerabile", "logic", (118, 166),
      "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16",
      "~1A 1B ~1CLR ~1Q 2Q 2CX 2RC GND ~2A 2B ~2CLR ~2Q 1Q 1CX 1RC VCC",
      "C4 D4 E4 F4 G4 H4 I4 J4 J7 I7 H7 G7 F7 E7 D7 C7",
      "GND_P TRIG_HCT RESET_N - - - - GND_P GND_P GND_P GND_P - WINDOW_Q TIMING_CX TIMING_RCX V5_IF")
multi("U5", "LM393P", "TI, PDIP-8", "comparator", (311, 104),
      "1 2 3 4 5 6 7 8", "OUT1 IN1- IN1+ GND IN2+ IN2- OUT2 VCC",
      "B27 C27 D27 E27 E30 D30 C30 B30", "CMP_OUT SENSE REF GND_S GND_S REF - V5_ISO")
multi("U6", "THM 3-0511", "Traco, DIP-24 largo 15.24 mm, pin sparsi", "dcdc", (202, 222),
      "1 12 13 23 24", "VIN+ VOUT- VOUT+ VIN- VIN-",
      "S10 S21 M21 M11 M10", "V5_IF GND_S V5_ISO GND_P GND_P")
multi("U7", "MCP130-475DI/TO", "Microchip, TO-92 bondout D", "supervisor", (49, 174),
      "1 2 3", "RST_N VDD VSS", "K2 K3 K4", "RESET_N V5_IF GND_P")

multi("Q1", "2N3904", "onsemi TO-92, E-B-C", "npn", (134, 55),
      "1 2 3", "E B C", "C9 C10 C11", "GND_P TX_BASE TX_LED_K")
multi("Q2", "2N3904", "onsemi TO-92, E-B-C", "npn", (146, 120),
      "1 2 3", "E B C", "L5 L6 L7", "GND_P GATE_BASE GATE_LED_K")
multi("Q3", "2N3904", "onsemi TO-92, E-B-C", "npn", (350, 53),
      "1 2 3", "E B C", "K22 K23 K24", "GND_S RX_BASE RX_LED_K")

two("JP1", "APERTO", "Header 1x2 2.54 mm, shunt removibile", "jumper",
    (268, 47), "B17 B18", "DATA TX_SER")
two("F1", "T1.6 A", "Littelfuse 39211600000, radiale 5.08 mm, ritardato", "fuse",
    (113, 216), "M3 O3", "VBUS V5_IF")
two("D1", "1N4148", "Vishay DO-35, banda sul catodo", "diode",
    (303, 74), "H19 H22", "CMP_OUT RX_DIODE_K")

RESISTORS = [
    (390,  "1 W, assiale", (343, 38), "B20 B25", "TX_SER TX_COL"),
    (560,  "", (135, 35), "E9 E13", "V5_IF TX_LED_A"),
    (1300, "", (99, 76), "B9 B13", "TX_GPIO3 TX_BASE"),
    (47000, "", (151, 76), "D9 D13", "TX_BASE GND_P"),
    (560, "", (146, 101), "I9 I13", "V5_IF GATE_LED_A"),
    (2200, "", (146, 138), "N5 N9", "WINDOW_Q GATE_BASE"),
    (47000, "", (146, 88), "K9 K13", "GATE_BASE GND_P"),
    (2200, "", (47, 95), "F8 F12", "TRIG_GPIO6 GND_P"),
    (22000, "", (47, 111), "G8 G12", "TRIG_GPIO6 TRIG_HCT"),
    (100000, "", (47, 127), "H8 H12", "V5_IF TIMING_RCX"),
    (100000, "", (253, 77), "C19 C23", "DATA SENSE_MID"),
    (100000, "", (253, 89), "D19 D23", "SENSE_MID SENSE"),
    (100000, "", (253, 101), "E19 E23", "SENSE GND_S"),
    (47000, "", (253, 113), "F19 F23", "V5_ISO REF"),
    (10000, "", (253, 125), "G19 G23", "REF GND_S"),
    (220000, "", (253, 137), "F26 F30", "CMP_OUT REF"),
    (1500, "", (253, 162), "G25 G29", "V5_ISO CMP_OUT"),
    (1200, "", (253, 174), "H25 H29", "RX_DIODE_K RX_BASE"),
    (47000, "", (253, 186), "I25 I29", "RX_BASE GND_S"),
    (560, "", (253, 198), "J19 J23", "V5_ISO RX_LED_A"),
    (4700, "", (109, 203), "P4 P8", "V5_IF GND_P"),
]

for i, (value, spec, at, pads, nets) in enumerate(RESISTORS, 1):
    label = str(value) if value < 1000 else f"{value / 1000:g} k"
    two(f"R{i}", label, f"1%, {spec or '1/4 W, assiale'}", "resistor", at, pads, nets)

two("C1", "100 nF", "ceramico X7R 25 V, passo 2.54 mm, vicino a U4", "capacitor",
    (49, 199), "C8 D8", "V5_IF GND_P")
two("C2", "470 nF", "film ±10% 50 V, passo 5.08 mm", "capacitor",
    (47, 143), "H2 J2", "TIMING_RCX TIMING_CX")
two("C3", "100 nF", "ceramico X7R 25 V, vicino a U5", "capacitor",
    (365, 117), "F31 H31", "V5_ISO GND_S")
two("C4", "10 µF", "elettrolitico 16 V, passo 5.08 mm o reofori formati", "polar",
    (109, 190), "R3 R5", "V5_IF GND_P")
two("C5", "10 µF", "elettrolitico 16 V, passo 5.08 mm o reofori formati", "polar",
    (260, 222), "M25 M27", "V5_ISO GND_S")


def pin(ref, number):
    return PARTS[ref][4][str(number)]


def coord(pad):
    return int(pad[1:]), ord(pad[0]) - ord("A") + 1


def node(ref, number):
    return (ref, str(number))


def uid(key):
    return str(uuid5(NAMESPACE_URL, "micronova-n100/rev-a/" + key))


def quoted(value):
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def save(name, content):
    (ROOT / name).write_text(content, encoding="utf-8", newline="\n")


def node_label(endpoint):
    ref, number = endpoint
    name, pad, _ = pin(*endpoint)
    label = f"`{ref}.{number}`"
    if name:
        label += f" ({name})"
    if pad:
        label += f" · **{pad}**"
    return label


# These harness wires are not mounted on the millefori.
external = [
    (node("J1", 8), node("J2", 1)), (node("J1", 7), node("J2", 2)),
    (node("J7", "GND"), node("J3", 1)), (node("J7", "IO1"), node("J3", 2)),
    (node("J7", "IO2"), node("J3", 3)), (node("J7", "IO3"), node("J3", 4)),
    (node("J5", 1), node("J6", 1)), (node("J5", 4), node("J6", 4)),
    (node("J5", 1), node("J4", 1)), (node("J5", 4), node("J4", 2)),
]

nets = defaultdict(list)
pads_used = {}
for ref, part in PARTS.items():
    for number, (_, pad, net) in part[4].items():
        endpoint = node(ref, number)
        if net:
            nets[net].append(endpoint)
        if pad:
            x, y = coord(pad)
            assert pad not in pads_used and 1 <= x <= 32 and 1 <= y <= 19, (endpoint, pad)
            assert x not in (15, 16), (endpoint, pad)
            pads_used[pad] = endpoint


def distance(a, b):
    return math.dist(coord(pin(*a)[1]), coord(pin(*b)[1]))


def board_chain(endpoints):
    """Connect nearby pads, avoiding multiway splices at a single pad."""
    pending = sorted((e for e in endpoints if pin(*e)[1]), key=lambda e: coord(pin(*e)[1]))
    if not pending:
        return []
    chain = [pending.pop(0)]
    while pending:
        next_pin = min(pending, key=lambda candidate: (distance(chain[-1], candidate), candidate))
        pending.remove(next_pin)
        chain.append(next_pin)
    return list(zip(chain[:-1], chain[1:]))


board_wires = [pair for net in sorted(nets) for pair in board_chain(nets[net])]
wires = external + board_wires
for a, b in wires:
    assert pin(*a)[2] == pin(*b)[2]
for a, b in board_wires:
    assert (coord(pin(*a)[1])[0] < 15) == (coord(pin(*b)[1])[0] < 15), (a, b)
for net, endpoints in nets.items():
    known = {endpoints[0]}
    for _ in endpoints:
        for a, b in wires:
            if a in known or b in known:
                known.update((a, b))
    assert known == set(endpoints), (net, known, endpoints)


def write_wiring():
    lines = [
        "# Cablaggio punto-punto", "",
        "Coordinate sempre in vista componenti, anche quando si salda dal lato opposto. I morsetti sono numerati nell'ordine riportato qui, a prescindere dalla loro serigrafia. Consultare [montaggio](../docs/assembly.md) e [tavola](perfboard.svg).",
        "",
        "| Filo | Origine | Destinazione | Segnale |", "|---|---|---|---|",
    ]
    for i, (a, b) in enumerate(wires, 1):
        prefix = "E" if i <= len(external) else "W"
        number = i if prefix == "E" else i - len(external)
        lines.append(f"| {prefix}{number:02} | {node_label(a)} | {node_label(b)} | `{pin(*a)[2]}` |")
    lines.extend((
        "", "E01–E02 sono il doppino stufa. E03–E06 vanno all’add-on. E07–E10 sono le due derivazioni di potenza USB. Usare due giunzioni isolate a tre vie, una per ciascun conduttore di J5. Il cavo USB-A–USB-C commerciale collega J6 al Pill. J7.5V è libero.",
        "", "JP1.1–JP1.2 è uno shunt rimovibile, aperto all’assemblaggio. F1 e tutti i passivi sono componenti fra le proprie piazzole, senza ponti in parallelo. J1 pin 1–6 e 9 e guscio liberi, incluso il pin 3 (~16 V misurati). J5/J6 D−, D+ e schermo liberi e isolati singolarmente. I piedini U4.4/.5/.6/.7/.12 e U5.7 rimangono saldati solo alla loro piazzola.",
        "", "## Coordinate dei terminali", "", "| Componente | Piedini e piazzole |", "|---|---|",
    ))
    for ref, (_, _, _, _, pins) in PARTS.items():
        positions = ", ".join(f"{number} = **{pad}**" for number, (_, pad, _) in pins.items() if pad)
        if positions:
            lines.append(f"| {ref} | {positions} |")
    save("wiring.md", "\n".join(lines) + "\n")


def write_bom():
    with (ROOT / "bom.csv").open("w", newline="", encoding="utf-8") as bom:
        writer = csv.writer(bom)
        writer.writerow(("Riferimenti", "Qta", "Valore", "Specifica"))
        for ref, (value, spec, _, _, _) in PARTS.items():
            writer.writerow((ref, 1, value, spec))
        writer.writerows((
            ("Z1-Z3", 3, "Contatti femmina DIP-4", "2 strisce da 2 contatti passo 2.54 mm per opto"),
            ("PCB1", 1, "Millefori 88 × 55 mm minimo", "32 × 19 fori utili, passo 2.54 mm, pad individuali su due facce"),
            ("PS1", 1, "USB-A 5 V / 2 A", "Regolato, protetto in corrente, alimentatore di sicurezza isolato"),
            ("CB1", 1, "Cavo USB-A / USB-C", "Cavo commerciale conforme, lunghezza secondo installazione"),
            ("CB2", 1, "Doppino isolato", "DATA e GND_S, circa 22–26 AWG, preferire lunghezza ≤0.5 m"),
            ("CB3", 1, "Kit cablaggio e isolamento", "26–28 AWG isolato per segnali, almeno 24 AWG per rail PCB, 22 AWG derivazione USB, guaina o morsetti isolati"),
            ("CB4", 2, "Giunzione isolata a tre vie", "Un nodo VBUS, un nodo GND_P, portata almeno 2 A"),
            ("M1", 1, "Shelly The Pill", "ESP32-C3, USB-C, 8 MB"),
        ))


def write_perfboard():
    width, height, step = 1160, 1470, 31
    ox, top, bottom = 101, 151, 856
    esc = html.escape
    output = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
              '<rect width="100%" height="100%" fill="#f8fafc"/>',
              '<g font-family="Segoe UI, sans-serif" fill="#142437">']

    def xy(pad, mirrored):
        x, y = coord(pad)
        return ox + (32-x if mirrored else x-1)*step, (bottom if mirrored else top) + (y-1)*step

    def put(x, y, string, size=13, **attrs):
        styles = " ".join(f'{key.replace("_", "-")}="{value}"' for key, value in attrs.items())
        output.append(f'<text x="{x}" y="{y}" font-size="{size}" {styles}>{esc(string)}</text>')

    for mirrored, start in ((False, top), (True, bottom)):
        put(43, start-99, "Lato componenti" if not mirrored else "Lato saldature · specchiato orizzontalmente", 24, font_weight="700")
        put(43, start-67, "Griglia A–S × 1–32 · passo 2,54 mm · basetta minima 88 × 55 mm" if not mirrored
            else "Ogni tratto rappresenta un filo isolato. Gli incroci non sono giunzioni. W01 e seguenti in wiring.md.", 15)
        out_x, out_y = ox-21, start-19
        output.append(f'<rect x="{out_x}" y="{out_y}" width="{31*step+42}" height="{18*step+38}" rx="9" fill="#ffffff" stroke="#9cabb8"/>')
        for col in range(1, 33):
            x, _ = xy(f"A{col}", mirrored)
            put(x, start-26, str(col), 11, text_anchor="middle")
        for row in range(19):
            letter = chr(ord("A")+row)
            _, y = xy(f"{letter}1", mirrored)
            put(65, y+4, letter, 12, text_anchor="middle")
            for col in range(1, 33):
                pad = letter + str(col)
                x, y = xy(pad, mirrored)
                if col in (15, 16):
                    output.append(f'<path d="M{x-3},{y-3}l6,6m-6,0l6,-6" stroke="#c1c9d4"/>')
                else:
                    output.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#aeb9c6"/>')

        if mirrored:
            colors = {"GND_P": "#19729d", "GND_S": "#aaa024", "V5_IF": "#cc414e",
                      "V5_ISO": "#cc414e", "DATA": "#9a32a2", "VBUS": "#d55424"}
            for i, (a, b) in enumerate(board_wires, 1):
                a_pad, b_pad = pin(*a)[1], pin(*b)[1]
                net = pin(*a)[2]
                x, y = xy(a_pad, True)
                x2, y2 = xy(b_pad, True)
                offset = (i % 5 - 2) * 5
                style = 'stroke-dasharray="5 3"' if net not in colors else ""
                output.append(f'<path d="M{x},{y} Q{(x+x2)/2+offset},{(y+y2)/2-offset} {x2},{y2}" fill="none" '
                              f'stroke="{colors.get(net, "#5c738a")}" {style} stroke-width="1.7" opacity=".82">'
                              f'<title>W{i:02} {esc(net)} · {a_pad} → {b_pad}</title></path>')
        else:
            for ref, (_, _, kind, _, pins) in PARTS.items():
                locations = [(number, xy(pad, False)) for number, (_, pad, _) in pins.items() if pad]
                if not locations:
                    continue
                xs, ys = zip(*(point for _, point in locations))
                x, y, x2, y2 = min(xs), min(ys), max(xs), max(ys)
                stroke = "#446782"
                fill = "#dceaf6"
                if kind in ("resistor", "diode", "fuse") and y == y2:
                    middle = (x+x2)/2
                    output.append(f'<path d="M{x},{y}H{x2}" stroke="{stroke}"/>')
                    output.append(f'<rect x="{middle-24}" y="{y-6}" width="48" height="12" rx="3" fill="{fill}" stroke="{stroke}"/>')
                else:
                    pad = 6 if ref != "U6" else 11
                    output.append(f'<rect x="{x-pad}" y="{y-pad}" width="{x2-x+2*pad}" height="{y2-y+2*pad}" rx="5" '
                                  f'fill="{fill}" fill-opacity=".63" stroke="{stroke}"/>')
                if ref.startswith("U") and ref not in {"U7"} and y2-y >= 30:
                    put((x+x2)/2, (y+y2)/2+4, ref, 13, text_anchor="middle", font_weight="700")
                else:
                    put((x+x2)/2, y-10, ref, 11, text_anchor="middle", font_weight="700")

        for pad, (ref, number) in pads_used.items():
            x, y = xy(pad, mirrored)
            dark = "#5b369e" if number == "1" else "#124568"
            output.append(f'<circle cx="{x}" cy="{y}" r="{4.1 if number == "1" else 3.3}" fill="{dark}">'
                          f'<title>{ref}.{esc(number)} · {pad}</title></circle>')
            if not mirrored and ref.startswith("U"):
                put(x+5, y-4, number, 9, font_weight="600")

    put(45, 1455, "Colonne 15 e 16 senza rame su entrambe le facce. Nessun filo attraversa la fascia.", 14)
    output.extend(("</g>", "</svg>"))
    save("perfboard.svg", "\n".join(output) + "\n")


PIN_LENGTH = 3.81


def electrical_symbol(ref, kind, pins):
    """Return symbol drawing and pin endpoints relative to its origin (Y up)."""
    nums = list(pins)
    if kind in {"resistor", "capacitor", "polar", "diode", "fuse", "jumper"}:
        h = 1.45
        if kind in {"resistor", "fuse"}:
            body = f'(rectangle (start -3.81 {h}) (end 3.81 {-h}) (stroke (width 0.22) (type default)) (fill (type none)))'
        elif kind in {"capacitor", "polar"}:
            body = lines([((-3.81, 0), (-0.8, 0)), ((3.81, 0), (0.8, 0)),
                          ((-0.8, -1.8), (-0.8, 1.8)), ((0.8, -1.8), (0.8, 1.8))])
            if kind == "polar":
                body += lines([((-3.3, 1.45), (-2.0, 1.45)), ((-2.65, .8), (-2.65, 2.1))])
        elif kind == "diode":
            body = lines([((-3.81, 0), (-1.55, 0)), ((1.55, 0), (3.81, 0)),
                          ((-1.55, -1.55), (-1.55, 1.55), (1.55, 0), (-1.55, -1.55)),
                          ((1.55, -1.55), (1.55, 1.55))])
        else:
            body = lines([((-3.81, 0), (-1.3, 0)), ((1.3, 0), (3.81, 0)),
                          ((-1.3, 0), (1.0, 1.6))])
        return body, {"1": (-7.62, 0, 0), "2": (7.62, 0, 180)}, 4.8

    if kind in {"opto_tx", "opto_rx"}:
        left, right = (["1", "2"], ["4", "3"]) if kind == "opto_tx" else (["4", "3"], ["1", "2"])
        reach = 10.16
    elif kind == "dcdc":
        left, right, reach = ["1", "23", "24"], ["13", "12"], 12.7
    elif kind == "logic":
        left, right, reach = (["1", "2", "3", "9", "10", "11", "8", "16"],
                              ["4", "13", "14", "15", "5", "6", "7", "12"], 12.7)
    elif kind == "comparator":
        left, right, reach = ["3", "2", "5", "6"], ["1", "7", "4", "8"], 12.7
    elif kind == "connector":
        left, right, reach = nums[:5], nums[5:], 7.62
    elif kind == "npn":
        left, right, reach = ["2", "1"], ["3"], 6.35
    else:
        left, right, reach = ["2", "3"], ["1"], 8.89

    endpoints = {}
    for column, sign in ((left, -1), (right, 1)):
        for i, n in enumerate(column):
            pitch = 3.81 if kind in {"opto_tx", "opto_rx"} else 1.27
            endpoints[n] = (sign*(reach+PIN_LENGTH), (len(column)-1-2*i)*pitch, 0 if sign == -1 else 180)
    h = max(abs(p[1]) for p in endpoints.values()) + 2.0
    body = f'(rectangle (start {-reach} {h:.3f}) (end {reach} {-h:.3f}) (stroke (width 0.22) (type default)) (fill (type background)))'
    if kind in {"opto_tx", "opto_rx", "dcdc"}:
        body += lines([((0, -h+.4), (0, h-.4))], "dash")
    if kind in {"opto_tx", "opto_rx"}:
        direction = 1 if kind == "opto_tx" else -1
        opto_paths = [
            ((-6, 3.81), (-4.7, 3.81), (-4.7, 1.3)),
            ((-6, -3.81), (-4.7, -3.81), (-4.7, -.8)),
            ((-5.9, 1.3), (-3.5, 1.3), (-4.7, -.8), (-5.9, 1.3)),
            ((-5.9, -.8), (-3.5, -.8)),
            ((3.8, 1.7), (3.8, -1.7)),
            ((3.8, .8), (5.5, 2.3), (5.5, 3.81), (6.5, 3.81)),
            ((3.8, -.8), (5.5, -2.3), (5.5, -3.81), (6.5, -3.81)),
            ((5.5, -2.3), (4.3, -1.9), (4.9, -1.2), (5.5, -2.3)),
            ((-2.9, 1.2), (-1.15, 1.6), (-1.7, 1.15)),
            ((-2.9, -.6), (-1.15, -.2), (-1.7, -.65)),
        ]
        body += lines([tuple((direction * x, y) for x, y in path) for path in opto_paths])
    return body, endpoints, h + 1.8


def lines(paths, style="default"):
    return "".join(
        '(polyline (pts ' + " ".join(f"(xy {x:.3f} {y:.3f})" for x, y in path) +
        f') (stroke (width 0.20) (type {style})) (fill (type none)))'
        for path in paths
    )


def fx(size, more=""):
    return f"(effects (font (size {size} {size})) {more})"


def property_(name, value, x, y, size=1.14, hide=False):
    return f"(property {quoted(name)} {quoted(value)} (at {x:.3f} {y:.3f} 0) {fx(size, '(hide yes)' if hide else '')})"


def write_kicad(parts=None, output_dir=ROOT, revision="A", notes=None):
    parts = PARTS if parts is None else parts

    def uid(key):
        return str(uuid5(NAMESPACE_URL, f"micronova-n100/rev-{revision.lower()}/" + key))

    def save(name, content):
        (output_dir / name).write_text(content, encoding="utf-8", newline="\n")

    project_uuid = uid("root")
    embedded, library, instances, jumps = [], [], [], []
    for ref, (value, spec, kind, (x, y), pins) in parts.items():
        x, y = (round(round(v/1.27)*1.27, 2) for v in (x, y))
        body, endpoints, top = electrical_symbol(ref, kind, pins)
        # Pin labels are functional. Electrical rules beyond connectivity are documented and audited separately.
        electrical = []
        for n, (px, py, angle) in endpoints.items():
            signal = pins[n][0] or "~"
            electrical.append(f'(pin passive line (at {px:.3f} {py:.3f} {angle}) (length {PIN_LENGTH})'
                              f'(name {quoted(signal)} {fx(.95)}) (number {quoted(n)} {fx(.9)}))')

        def definition(symbol_name):
            hide_names = "(pin_names (hide yes))" if kind in {
                "resistor", "capacitor", "polar", "diode", "fuse", "jumper"
            } else "(pin_names (offset 0.6))"
            return (f'(symbol {quoted(symbol_name)} {hide_names} (exclude_from_sim no) (in_bom yes) (on_board yes) '
                    + property_("Reference", re.match("[A-Z]+", ref)[0], 0, top)
                    + property_("Value", value, 0, top+1.7)
                    + f'(symbol "{ref}_0_1" {body}) (symbol "{ref}_1_1" {"".join(electrical)}))')

        embedded.append(definition(f"Micronova:{ref}"))
        library.append(definition(ref))

        sheet_pins = "".join(f'(pin {quoted(n)} (uuid "{uid(ref+n)}"))' for n in pins)
        extra = property_("Specifiche", spec, x, y, hide=True)
        instances.append(
            f'(symbol (lib_id "Micronova:{ref}") (at {x} {y} 0) (unit 1) '
            f'(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid(ref)}") '
            + property_("Reference", ref, x, y-top-1.55, 1.1)
            + property_("Value", value, x, y-top, 1.15) + extra + sheet_pins
            + f'(instances (project "schematic" (path "/{project_uuid}" (reference "{ref}") (unit 1)))))'
        )
        for n, (px, py, angle) in endpoints.items():
            signal = pins[n][2]
            pin_x = x + px
            pin_y = y - py
            if not signal:
                jumps.append(f'(no_connect (at {pin_x:.3f} {pin_y:.3f}) (uuid "{uid(ref+n+"-nc")}"))')
                continue
            end = pin_x - 13.97 if angle == 0 else pin_x + 5.08
            jumps.append(f'(wire (pts (xy {pin_x:.3f} {pin_y:.3f}) (xy {end:.3f} {pin_y:.3f})) '
                         f'(stroke (width 0) (type default)) (uuid "{uid(ref+n+"-wire")}"))')
            jumps.append(f'(label {quoted(signal)} (at {end:.3f} {pin_y:.3f} 0) '
                         f'{fx(.92, "(justify left bottom)")} (uuid "{uid(ref+n+"-label")}"))')

    if notes is None:
        notes = [
        (20, 16, 3, "Micronova N100  /  Interfaccia diagnostica isolata"),
        (20, 22, 1.6, "Revisione A · prototipo da qualificare · livelli e pinout DB9 da confermare prima del collegamento"),
        (159, 30, 1.6, "DOMINIO PILL / USB"),
        (218, 30, 1.6, "DOMINIO STUFA / DB9"),
        (20, 269, 1.6, "Pill USB-C alimentato da J6 con cavo A–C. Nessun collegamento a J7.5V."),
        (20, 275, 1.6, "JP1 aperto all'assemblaggio. GND_P e GND_S sono separati."),
        (218, 237, 1.6, "DATA ≈ 5 V a riposo (da verificare). Pin 3 e guscio DB9 liberi."),
        (218, 243, 1.6, "V5_IF = 5 V USB nominali. V5_ISO = 5 V flottanti rispetto a GND_S."),
        (218, 249, 1.6, "Pin Ux/Qx numerati come sui datasheet. Nomi uguali indicano la stessa rete."),
        ]
    graphical = [
        f'(polyline (pts (xy 201.93 27) (xy 201.93 257)) (stroke (width .28) (type dash)) (uuid "{uid("barrier")}"))',
        *(f'(text {quoted(label)} (at {x} {y} 0) {fx(size, "(justify left)")} (uuid "{uid(label)}"))'
          for x, y, size, label in notes),
    ]
    save("schematic.kicad_sch",
         f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{project_uuid}") '
         f'(paper "A3") (title_block (title "Controller Micronova N100") (rev "{revision}") (comment 1 "Solo lettura · prototipo da qualificare"))\n'
         + "(lib_symbols\n" + "\n".join(embedded) + ")\n"
         + "\n".join(graphical + jumps + instances)
         + '\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n')
    save("Micronova.kicad_sym",
         '(kicad_symbol_lib (version 20231120) (generator kicad_symbol_editor)\n' + "\n".join(library) + ")\n")
    save("sym-lib-table", '(sym_lib_table (version 7) (lib (name "Micronova") (type "KiCad") '
                          '(uri "${KIPRJMOD}/Micronova.kicad_sym") (options "") '
                          f'(descr "Micronova Rev {revision}")))\n')


if __name__ == "__main__":
    write_wiring()
    write_bom()
    write_perfboard()
    write_kicad()
    print(f"{len(PARTS)} riferimenti, {len(nets)} reti, {len(board_wires)} fili interni, {len(external)} fili esterni")
