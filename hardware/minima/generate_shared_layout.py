"""Rev C assembly with five same-net resistor and optocoupler pairs in one hole."""

from collections import defaultdict

from generate_short_layout import ROOT, parts as short_parts, render, wire_routes as short_routes


resistor_pads = {
    "R1": ("D14", "H11"),
    "R2": ("C10", "H10"),
    "R3": ("D6", "H7"),
    "R4": ("O9", "K7"),
    "R5": ("K11", "P11"),
}

parts = dict(short_parts)
for ref, coordinates in resistor_pads.items():
    value, spec, kind, at, pins = parts[ref]
    new_pins = {number: (label, pad, net)
                for (number, (label, _, net)), pad in zip(pins.items(), coordinates, strict=True)}
    parts[ref] = (value, spec, kind, at, new_pins)

terminals = defaultdict(list)
for ref, (*_, pins) in parts.items():
    for number, (_, pad, net) in pins.items():
        if pad:
            terminals[pad].append((ref, number, net))

shared_pads = tuple(pad for pad, pins in terminals.items() if len(pins) > 1)
assert len(shared_pads) == 5
for pad in shared_pads:
    (ref_a, _, net_a), (ref_b, _, net_b) = terminals[pad]
    assert ref_a.startswith("U") and ref_b.startswith("R") and net_a == net_b, pad

# Keep the wire numbers from the short-link layout for easy comparison.
revised_routes = {
    1: ("A11", "H8", [(1.5, 11), (1.5, 8.5), (8, 8.5)]),
    5: ("C10", "D14", [(3.5, 10), (3.5, 13.5), (4, 13.5)]),
    9: ("O9", "M14", [(15.5, 9), (15.5, 12.5), (13.5, 12.5), (13.5, 13.5), (13, 13.5)]),
}
wire_routes = {}
wires = []
for index, ((start, end), route) in enumerate(short_routes.items(), 1):
    if route:
        start, end, route = revised_routes.get(index, (start, end, route))
        net = terminals[start][0][2]
        assert net and net == terminals[end][0][2], index
        wire_routes[start,end] = route
        wires.append((index, start, end, net))


def label(pad):
    return " + ".join(f"{ref}.{number}" for ref, number, _ in terminals[pad])


def write_wiring():
    lines = [
        "# Rev C · Disposizione con fori condivisi", "",
        "[Tavola fronte e retro](perfboard-fori-condivisi.png) · [Schema elettrico Rev C](schematic.pdf)", "",
        "Riga 14 in alto in entrambe le viste. A è a sinistra dal lato componenti e a destra dal lato saldature. "
        "Usa la millefori da 60 × 40 mm intera e la fascia I–J prevista dalla [guida Rev C](../../docs/rev-c-minima.md).", "",
        "## Dove mettere i pezzi", "", "| Riferimento | Valore | Piedini |", "|---|---|---|",
    ]
    for ref, (value, _, _, _, pins) in parts.items():
        pads = ", ".join(f"{number} = **{pad}**" for number, (_, pad, _) in pins.items() if pad)
        if pads:
            lines.append(f"| {ref} | {value} | {pads} |")
    lines += [
        "", "I resistori stanno tutti in piano. R1, R3 e R4 sono leggermente inclinati nel piano della basetta. "
        "Il pin 1 di U1 è H11, verso la riga 14. Il pin 1 di U2 è K7, verso la riga 1.", "",
        "## Cinque fori con due piedini", "", "| Foro | Parti da inserire insieme | Rete |", "|---|---|---|",
    ]
    for pad in shared_pads:
        lines.append(f"| **{pad}** | {label(pad)} | `{terminals[pad][0][2]}` |")
    lines += [
        "", "Prova a secco ogni coppia con il piedino che monterai davvero. Se usi lo zoccolo, prova con il suo piedino. "
        "I due reofori devono entrare senza forzare e sporgere abbastanza sul lato saldature da essere bagnati entrambi. "
        "Tienili dentro il contorno della piazzola durante la saldatura. Fissa i fili che arrivano a H10 e H7 sul retro delle rispettive piazzole. "
        "Se una coppia non entra, "
        "usa la [disposizione con ponti corti](wiring-ponti-corti.md) con le sue coordinate.", "",
        "Verifica anche che C10 rimanga accessibile accanto al morsetto. Gli ingombri di riferimento sono "
        "7 × 3 mm per i corpi dei resistori e 10 mm di profondità per i morsetti.", "",
        "## Dieci fili isolati sul retro", "", "| Filo | Da | A | Rete |", "|---|---|---|---|",
    ]
    for index, start, end, net in wires:
        lines.append(f"| W{index:02} | **{start}** ({label(start)}) | **{end}** ({label(end)}) | `{net}` |")
    lines += [
        "", "I cinque fori condivisi sostituiscono W02, W07, W13, W14 e W15. "
        "Salda ciascun filo solo ai due fori elencati. I due collegamenti ai capi di R4 sono O9 verso DATA "
        "e K7 condiviso con U2.1.", "",
        "## Morsetti e collaudo", "",
        "Lato Pill, J1 da A13 ad A11 riceve 5 V e GND. J4 da A9 ad A5 riceve IO2, IO1 e IO3. "
        "Lato DB9, J2 ha M14 per il pin 8 (DATA candidata) e O14 per il pin 7 (riferimento candidato). "
        "Q14 è TX_OUT, inizialmente libero. Per il cavetto di banco e le misure segui il "
        "[protocollo Rev C](../../docs/rev-c-minima.md#collaudo-con-il-multimetro-e-una-prova-uart).", "",
    ]
    (ROOT / "wiring-fori-condivisi.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    svg = render(parts, [(a,b,net) for _,a,b,net in wires], terminals, revision="C · fori condivisi",
                 warning="JP1 APERTO AL MONTAGGIO", connector_note="J2 M14 = DATA, O14 = GND_S, Q14 = TX_OUT",
                 assembly_note="Anello giallo: due piedini nello stesso foro. Dieci fili isolati sul retro.",
                 orientation="A14 in alto a sinistra. U1 verso riga 14, U2 verso riga 1.",
                 top_row=14, left_connectors=("J1", "J4"), pill_note="J1 e J4 → Pill",
                 wire_routes=wire_routes, resistor_size=(7, 3), wiring_filename="wiring-fori-condivisi.md",
                 shared_pads=shared_pads)
    (ROOT / "perfboard-fori-condivisi.svg").write_text(svg, encoding="utf-8", newline="\n")
    write_wiring()
