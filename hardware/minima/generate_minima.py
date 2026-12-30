"""Generate the Rev C assembly drawing, wire list and editable circuit."""

from collections import defaultdict
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "compatta"))
from generate_compact import coordinate, make_wires, render, write_kicad

parts = {}


def add(ref, value, spec, kind, at, names, pads, nets):
    pins = {}
    for number, (name, pad, net) in enumerate(zip(names.split(), pads.split(), nets.split(), strict=True), 1):
        pins[str(number)] = ("" if name == "-" else name, None if pad == "-" else pad,
                             None if net == "-" else net)
    parts[ref] = (value, spec, kind, at, pins)


add("J1", "Pill / alimentazione", "2 poli a vite, passo 5,08 mm", "connector", (52, 50),
    "5V GND", "A13 A11", "- GND_P")
add("J4", "Pill / segnali", "3 poli a vite, passo 5,08 mm", "connector", (52, 80),
    "IO2 IO1 IO3", "A9 A7 A5", "TX_GPIO3 RX_GPIO4 BIAS_GPIO6")
add("J2", "N100 / simulatore", "3 poli a vite, passo 5,08 mm", "connector", (325, 55),
    "DATA GND_S TX_OUT", "M14 O14 Q14", "DATA GND_S TX_OUT")
add("J3", "Breakout DB9", "Pin 3 e 5 e guscio liberi", "connector", (325, 115),
    "NC NC NC NC NC NC GND_S DATA NC", "- - - - - - - - -", "- - - - - - GND_S DATA -")
add("U1", "PC817C TX", "DIP-4, riferimento verso la riga 14", "opto_tx", (202, 60),
    "A K E C", "H12 H11 K11 K12", "TX_LED GND_P GND_S TX_COL")
add("U2", "PC817C RX", "DIP-4, riferimento verso la riga 1", "opto_rx", (202, 117),
    "A K E C", "K7 K8 H8 H7", "RX_LED GND_S GND_P RX_GPIO4")

for ref, value, pads, nets, at in [
    ("R1", "330 Ω", "D14 H14", "TX_GPIO3 TX_LED", (125, 50)),
    ("R2", "10 kΩ", "D10 H10", "TX_GPIO3 GND_P", (125, 73)),
    ("R3", "100 kΩ", "D5 H5", "BIAS_GPIO6 RX_GPIO4", (125, 117)),
    ("R4", "25,5 kΩ", "L7 P7", "DATA RX_LED", (267, 117)),
    ("R5", "330 Ω", "L11 P11", "TX_COL TX_OUT", (267, 57)),
]:
    add(ref, value, "¼ W, in piano", "resistor", at, "- -", pads, nets)

pad_map = {}
by_net = defaultdict(list)
for ref, (_, _, _, _, pins) in parts.items():
    for number, (_, pad, net) in pins.items():
        if pad:
            column, row = coordinate(pad)
            assert column not in {9, 10} and column <= 20 and row <= 14
            assert pad not in pad_map, pad
            pad_map[pad] = (ref, number)
        if net:
            by_net[net].append((ref, number, pad))

wires = make_wires(by_net)

# Waypoints on the rear view. Column numbers count from A, and row numbers match the board.
# Half steps keep the insulated wires between pads. Only the two endpoints are soldered.
wire_routes = {
    ("A11", "H11"): [(1, 11.5), (8, 11.5)],
    ("H11", "H10"): [],
    ("H10", "H8"): [(7.5, 10), (7.5, 8)],
    ("A9", "D10"): [(1, 9.5), (4, 9.5)],
    ("D10", "D14"): [(4.5, 10), (4.5, 14)],
    ("A7", "H7"): [(1, 7.5), (8, 7.5)],
    ("H7", "H5"): [(7.5, 7), (7.5, 5)],
    ("A5", "D5"): [(1, 4.5), (4, 4.5)],
    ("L7", "M14"): [(12.5, 7), (12.5, 13.5), (13, 13.5)],
    ("K8", "K11"): [(11.5, 8), (11.5, 11)],
    ("K11", "O14"): [(11, 11.5), (14.5, 11.5), (14.5, 13.5), (15, 13.5)],
    ("P11", "Q14"): [(16.5, 11), (16.5, 13.5), (17, 13.5)],
    ("H12", "H14"): [(7.5, 12), (7.5, 14)],
    ("K12", "L11"): [],
    ("K7", "P7"): [(11, 6.5), (16, 6.5)],
}


def write_tables():
    with (ROOT / "bom.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("Riferimento", "Quantità", "Valore", "Specifica"))
        parallel_alternatives = {"R3": "equivalente collaudato: 3 × 300 kΩ in parallelo",
                                 "R4": "equivalente collaudato: 2 × 51 kΩ in parallelo"}
        for ref, (value, spec, *_rest) in parts.items():
            alternative = parallel_alternatives.get(ref)
            writer.writerow((ref, 1, value, f"{spec}. {alternative}" if alternative else spec))
        writer.writerows((
            ("PCB1", 1, "Millefori 60 × 40 mm", "Passo 2,54 mm"),
            ("M1", 1, "Shelly The Pill", "Con 5-Terminal Add-on e cavo USB-C"),
            ("Z1–Z2", 2, "Zoccoli DIP-4", "Facoltativi, passo 7,62 mm fra le file"),
            ("JP1", 1, "Ponticello di filo isolato", "Fra le viti J2.1 e J2.3; inizialmente assente"),
            ("CB1", 1, "Doppino isolato", "Fra J2 e breakout J3, pin 8 e 7"),
            ("R_SIM", 1, "5,1 kΩ", "¼ W, nel cavetto temporaneo di banco"),
            ("W01–W%02d" % len(wires), len(wires), "Filo isolato", "Fili corti lato saldature"),
        ))
    lines = ["# Rev C · cablaggio della millefori", "",
             "Dal lato componenti A14 è in alto a sinistra. Sul retro tieni la riga 14 in alto e la colonna A a destra.",
             "Colonne I e J prive di rame, incluse le pareti metallizzate dei fori. I fili restano nel proprio dominio.", "",
             "[Tavola fronte/retro](perfboard.png) · [Schema PDF](schematic.pdf) · [Guida](../../docs/rev-c-minima.md)",
             "", "## Componenti e piedini", "", "| Riferimento | Valore | Fori |", "|---|---|---|"]
    for ref, (value, _, _, _, pins) in parts.items():
        pads = ", ".join(f"{number} = **{pad}**" for number, (_, pad, _) in pins.items() if pad)
        if pads:
            lines.append(f"| {ref} | {value} | {pads} |")
    lines += ["", "## Fili del retro", "", "| Filo | Da | A | Segnale |", "|---|---|---|---|"]
    for i, (a, b, net) in enumerate(wires, 1):
        ref_a, pin_a = pad_map[a]
        ref_b, pin_b = pad_map[b]
        lines.append(f"| W{i:02} | {a} ({ref_a}.{pin_a}) | {b} ({ref_b}.{pin_b}) | `{net}` |")
    lines += ["", "Ogni filo si salda solo ai due fori della sua riga. I fili passano fra le piazzole. "
              "Quando due fili si incrociano nel disegno, lascia entrambi isolati.",
              "", "R4 ha un filo per capo. W09 unisce **L7 a M14** e W15 unisce **P7 a K7**. "
              "Posa W15 come il filo viola nel disegno, passando fra le righe 7 e 6 e lasciando libera L7.",
              "", "## Cavi esterni", "", "| Da | A | Segnale |", "|---|---|---|",
              "| Add-on 5V | J1.1 / A13 | Solo prelievo per il simulatore da banco |",
              "| Add-on GND | J1.2 / A11 | GND_P |",
              "| Add-on IO2 | J4.1 / A9 | TX GPIO3 |",
              "| Add-on IO1 | J4.2 / A7 | RX GPIO4 |",
              "| Add-on IO3 | J4.3 / A5 | Pull-up da GPIO6, circa 3,3 V |",
              "| Breakout DB9 pin 8 (CTS) | J2.1 / M14 | DATA candidata |",
              "| Breakout DB9 pin 7 (RTS) | J2.2 / O14 | GND_S candidato |",
              "| J2.3 / Q14 | J2.1 / M14 | JP1, abilita TX quando montato |", "",
              "Gli ingressi dei fili di J1 e J4 guardano il bordo sinistro, quelli di J2 il bordo riga 14. "
              "Lascia inizialmente libero J2.3 e monta JP1 solo per le fasi previste dalla guida. "
              "Sul breakout i pin 3 e 5 e il guscio restano liberi.", ""]
    (ROOT / "wiring.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    write_kicad(parts=parts, output_dir=ROOT, revision="C", notes=[
        (20, 16, 3, "Micronova N100 · Rev C con due PC817C"),
        (20, 24, 1.6, "UART 1200 / 8N2. Diagnostica di sola lettura, da qualificare sulla porta reale."),
        (142, 33, 1.8, "PILL / USB"),
        (218, 33, 1.8, "STUFA / DB9"),
        (220, 147, 1.6, "JP1: filo rimovibile J2.3 → J2.1, aperto al montaggio."),
        (220, 156, 1.6, "DB9.8 DATA 5 V nominali e DB9.7 riferimento da confermare."),
        (220, 165, 1.6, "I pin 3 e 5 e il guscio del breakout restano liberi."),
        (38, 147, 1.6, "GPIO6 fornisce i 3,3 V del pull-up RX."),
        (38, 156, 1.6, "J1.1 serve al solo cavetto di prova, senza piste sulla scheda."),
        (38, 165, 1.6, "Nessun collegamento fra GND_P e GND_S nel controller."),
        (38, 184, 1.6, "Solo banco: J1.1 → R_SIM 5,1 kΩ → J2.1; J1.2 → J2.2."),
        (38, 193, 1.6, "Scollegare l’intero cavetto del simulatore prima di inserire il cavo DB9."),
    ])
    image = render(parts, wires, pad_map, revision="C", warning="JP1 APERTO AL MONTAGGIO",
                   connector_note="J2 M14 = DATA, O14 = GND_S, Q14 = TX_OUT",
                   assembly_note="Tutte le resistenze in piano. JP1 è un filo rimovibile da J2.3 a J2.1.",
                   orientation="A14 in alto a sinistra. U1 verso riga 14, U2 verso riga 1.",
                   top_row=14, left_connectors=("J1", "J4"), pill_note="J1 e J4 → Pill",
                   wire_routes=wire_routes)
    (ROOT / "perfboard.svg").write_text(image, encoding="utf-8", newline="\n")
    write_tables()
    print(f"Rev C: {len(parts)} riferimenti, {len(by_net)} reti, {len(wires)} fili sul retro")
