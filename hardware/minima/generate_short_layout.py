"""Rev C alternative assembly with one short link at each resistor."""

from math import hypot

from generate_minima import ROOT, coordinate, parts as electrical_parts, render


new_pads = {
    "U1": "H11 H10 K10 K11",
    "U2": "K7 K8 H8 H7",
    "R1": "D12 H12",
    "R2": "C10 G10",
    "R3": "D6 H6",
    "R4": "L10 L6",
    "R5": "L11 P11",
}

parts = dict(electrical_parts)
for ref, coordinates in new_pads.items():
    value, spec, kind, at, pins = parts[ref]
    new_pins = {number: (label, pad, net)
                for (number, (label, _, net)), pad in zip(pins.items(), coordinates.split(), strict=True)}
    parts[ref] = (value, spec, kind, at, new_pins)

pad_map = {pad: (ref, number) for ref, (*_, pins) in parts.items()
           for number, (_, pad, _) in pins.items() if pad}

# Waypoints in component-side column numbers and the actual silkscreen row numbers.
# An empty route is a local link directly between its two pads.
wire_routes = {
    ("A11", "G10"): [(1, 10.5), (7, 10.5)],
    ("G10", "H10"): [],
    ("H10", "H8"): [(8, 9.5), (7.5, 9.5), (7.5, 8)],
    ("A9", "C10"): [(1, 9.5), (3, 9.5)],
    ("C10", "D12"): [(3.5, 10), (3.5, 11.5), (4, 11.5)],
    ("A7", "H7"): [(1, 7.5), (8, 7.5)],
    ("H7", "H6"): [],
    ("A5", "D6"): [(1, 5.5), (4, 5.5)],
    ("L10", "M14"): [(12.5, 10), (12.5, 13.5), (13, 13.5)],
    ("K8", "K10"): [(11.5, 8), (11.5, 10)],
    ("K10", "O14"): [(11, 10.5), (14.5, 10.5), (14.5, 13.5), (15, 13.5)],
    ("P11", "Q14"): [(16.5, 11), (16.5, 13.5), (17, 13.5)],
    ("H12", "H11"): [],
    ("K11", "L11"): [],
    ("K7", "L6"): [],
}


def pad_net(pad):
    ref, number = pad_map[pad]
    return parts[ref][-1][number][2]


def marked_pad(pad):
    ref, number = pad_map[pad]
    return f"**{pad}** ({ref}.{number})"


def write_wiring(wires):
    lines = [
        "# Rev C · Disposizione con ponti corti", "",
        "[Tavola fronte e retro](perfboard-ponti-corti.png) · [Schema elettrico Rev C](schematic.pdf)", "",
        "Riga 14 in alto in entrambe le viste. La colonna A è a sinistra dal lato componenti e a destra dal lato saldature. "
        "Usa la basetta 60 × 40 mm intera. Le colonne I e J separano i domini Pill e stufa. "
        "Prepara la fascia e verifica le distanze dai metalli come nella [guida Rev C](../../docs/rev-c-minima.md).", "",
        "## Componenti", "", "| Riferimento | Valore | Piedini |", "|---|---|---|",
    ]
    for ref, (value, _, _, _, pins) in parts.items():
        coordinates = ", ".join(f"{number} = **{pad}**" for number, (_, pad, _) in pins.items() if pad)
        if coordinates:
            lines.append(f"| {ref} | {value} | {coordinates} |")
    lines += [
        "", "Tutti i resistori in piano. R4 si estende in verticale nel disegno, in colonna L. "
        "Il pin 1 di U1 è H11 e guarda verso la riga 14. Il pin 1 di U2 è K7 e guarda verso la riga 1. "
        "Gli imbocchi di J1 e J4 guardano il bordo sinistro. Quelli di J2 puntano verso il bordo alto.", "",
        "Prima di saldare, appoggia morsetti, resistenze e zoccoli reali. La tavola usa corpi dei resistori "
        "di 7 × 3 mm e morsetti profondi circa 10 mm. Controlla in particolare che il corpo del morsetto "
        "lasci passare il reoforo in C10 e che i piedini escano liberi sul retro. "
        "[Ingombro PC817](https://en.panda-bg.com/resources/prod_2503_1697-094335-optocoupler-pc817-sharp.pdf) · "
        "[Esempio di morsetto a passo 5,08 mm](https://www.phoenixcontact.com/en-pc/products/pcb-terminal-block-mkds-15-2-508-1715721).", "",
        "## Retro", "", "| Filo | Da | A | Rete | Montaggio |", "|---|---|---|---|---|",
    ]
    for i, (start, end, net) in enumerate(wires, 1):
        local = not wire_routes[start,end]
        spacing = hypot(*(i-j for i,j in zip(coordinate(start),coordinate(end),strict=True))) * 2.54
        method = f"Ponte corto, {spacing:.2f} mm fra i fori".replace(".", ",") if local else "Filo isolato"
        lines.append(f"| W{i:02} | {marked_pad(start)} | {marked_pad(end)} | `{net}` | {method} |")
    lines += [
        "", "I cinque ponti corti collegano un reoforo del resistore alla piazzola vicina dell’optoisolatore. "
        "Se il reoforo è lungo a sufficienza, piega sul retro solo il tratto finale e isolalo con un tubetto "
        "se può muoversi verso altri pad. In alternativa usa un pezzetto di filo isolato. "
        "Mantieni ogni ponte nel proprio dominio. Salda ogni collegamento soltanto ai due fori elencati.", "",
        "**R4.** L10 va a M14 via W09. L6 va a K7 via W15. L10 e L6 sono i due capi della resistenza.", "",
        "## Cablaggio esterno", "",
        "J1 da A13 a A11 riceve 5 V e GND. J4 da A9 ad A5 riceve IO2, IO1 e IO3. "
        "Sul J2, M14 riceve il pin 8 DB9 (DATA candidata) e O14 il pin 7 (riferimento candidato). "
        "Q14 è TX_OUT, inizialmente libero. Prepara il simulatore e verifica i livelli usando il "
        "[protocollo Rev C](../../docs/rev-c-minima.md#collaudo-con-il-multimetro-e-una-prova-uart).",
        "",
    ]
    (ROOT / "wiring-ponti-corti.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    wires = [(a, b, pad_net(a)) for a, b in wire_routes]
    assert all(net and net == pad_net(b) for _, b, net in wires)
    svg = render(parts, wires, pad_map, revision="C · ponti corti", warning="JP1 APERTO AL MONTAGGIO",
                 connector_note="J2 M14 = DATA, O14 = GND_S, Q14 = TX_OUT",
                 assembly_note="Cinque ponti corti vicino ai PC817C. Resistenze tutte in piano.",
                 orientation="A14 in alto a sinistra. U1 verso riga 14, U2 verso riga 1.",
                 top_row=14, left_connectors=("J1", "J4"), pill_note="J1 e J4 → Pill",
                 wire_routes=wire_routes, resistor_size=(7, 3), wiring_filename="wiring-ponti-corti.md")
    (ROOT / "perfboard-ponti-corti.svg").write_text(svg, encoding="utf-8", newline="\n")
    write_wiring(wires)
