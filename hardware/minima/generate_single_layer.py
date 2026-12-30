"""Rev C assembly with all interconnects on the solder side, without crossings."""

from collections import defaultdict
from itertools import combinations
from math import hypot

from generate_shared_layout import ROOT, parts as electrical_parts, render
from generate_minima import coordinate


resistor_pads = {
    "R1": ("D9", "H11"),
    "R2": ("D10", "D14"),
    "R3": ("D6", "H7"),
    "R4": ("O10", "K7"),
    "R5": ("K11", "Q11"),
}

parts = dict(electrical_parts)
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

# Each route lists the two solder terminals with the exact bends in between.
routes = [tuple(route.split()) for route in [
    "A11 G11 G10 H10",
    "H10 H8",
    "D14 C14 C12 A12 A11",
    "A9 D9",
    "D9 D10",
    "A7 H7",
    "A5 D5 D6",
    "O10 M10 M14",
    "K10 K8",
    "K8 P8 P14 O14",
    "Q11 Q14",
]]

wires = [(route[0], route[-1], terminals[route[0]][0][2]) for route in routes]
wire_routes = {(route[0], route[-1]): [coordinate(pad) for pad in route[1:-1]] for route in routes}
shared_pads = tuple(pad for pad, pins in terminals.items() if len(pins) > 1)


def segment_bounds(a, b):
    ax, ay = coordinate(a)
    bx, by = coordinate(b)
    assert (ax == bx) != (ay == by), (a, b)
    return min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)


def verify_layout():
    pad_nets = {pad: pins[0][2] for pad, pins in terminals.items()}
    for pad, pins in terminals.items():
        assert all(pin[2] == pad_nets[pad] for pin in pins)
    occupied_by_net = defaultdict(set)
    for pad, net in pad_nets.items():
        if net:
            occupied_by_net[net].add(pad)

    segments = []
    connected = defaultdict(list)
    for route, (start, end, net) in zip(routes, wires, strict=True):
        assert net and net == pad_nets[end]
        assert all(coordinate(pad)[0] <= 8 for pad in route) or all(coordinate(pad)[0] >= 11 for pad in route)
        connected[net].append({start, end})
        for a, b in zip(route, route[1:]):
            x0, y0, x1, y1 = segment_bounds(a, b)
            segments.append(((x0, y0, x1, y1), {coordinate(a), coordinate(b)}, net))
            for pad, pad_net in pad_nets.items():
                if pad_net != net or pad not in (start, end):
                    x, y = coordinate(pad)
                    gap = hypot(max(x0-x, x-x1, 0), max(y0-y, y-y1, 0))
                    assert gap >= 1, (route, pad)

    for ((a0, b0, a1, b1), a_ends, a_net), ((c0, d0, c1, d1), b_ends, b_net) in combinations(segments, 2):
        lo_x, hi_x = max(a0,c0), min(a1,c1)
        lo_y, hi_y = max(b0,d0), min(b1,d1)
        if lo_x <= hi_x and lo_y <= hi_y:
            assert a_net == b_net and lo_x == hi_x and lo_y == hi_y and (lo_x,lo_y) in a_ends & b_ends
        if a_net != b_net:
            assert hypot(max(lo_x-hi_x,0), max(lo_y-hi_y,0)) >= 1

    for net, pads in occupied_by_net.items():
        seen = {next(iter(pads))}
        joins = connected[net].copy()
        while joins:
            edge = next(edge for edge in joins if seen & edge)
            seen |= edge
            joins.remove(edge)
        assert seen == pads, net


def label(pad):
    return " + ".join(f"{ref}.{number}" for ref, number, _ in terminals[pad])


def write_wiring():
    lines = [
        "# Rev C · Millefori con ponti rigidi senza incroci", "",
        "[Tavola fronte e retro](perfboard-senza-incroci.png) · [Schema elettrico Rev C](schematic.pdf)", "",
        "Usa la basetta 60 × 40 mm intera. Riga 14 in alto in entrambe le viste. A è a sinistra dal lato componenti "
        "e a destra sul retro. Prepara la fascia I–J come nella [guida Rev C](../../docs/rev-c-minima.md).", "",
        "## Preparazione e prova dei morsetti", "",
        "1. Con la basetta nuova senza componenti e i morsetti sciolti, metti il Lexman su **20 MΩ**. "
        "Controlla **A7–A9**, **A7–A11** e **H7–H8** sulla basetta. Prova anche fra le viti dei morsetti da riutilizzare, "
        "soprattutto quella che andrà in A7 e le sue vicine. Atteso **OL**. Tieni i puntali dalla plastica e la scheda su una superficie asciutta.",
        "2. Misura le resistenze scollegate prima di montarle. R3 vale **100 kΩ** e R4 **25,5 kΩ**. "
        "Se monti i paralleli, controlla i singoli pezzi da **300 kΩ** e **51 kΩ**.",
        "3. Appoggia i componenti a secco. U1 ha il **pin 1 in H11**. U2 ha il **pin 1 in K7**. "
        "Lascia spazio ai corpi, in particolare fra R5 e J2. Il disegno usa resistori da 7 × 3 mm e morsetti profondi 10 mm.",
        "4. Salda i morsetti, pulisci e ripeti **A7–A9** e **A7–A11** prima di aggiungere W06. Così controlli subito il ramo che aveva dato dispersione. "
        "Sulla scheda precedente quel ramo abbassava RX anche a U2 smontato. La causa fisica è ancora da confermare.", "",
        "Pulisci a circuito scollegato con il solvente adatto al flussante. Con l’isopropilico, aiutati con un pennellino morbido, "
        "raccogli il residuo sciolto con un panno senza pelucchi e sciacqua la zona con solvente pulito. Lascia asciugare prima di misurare. "
        "[Procedura di pulizia Chemtronics](https://www.chemtronics.com/how-do-you-clean-excess-flux).", "",
        "## Componenti", "", "| Riferimento | Valore | Piedini |", "|---|---|---|",
    ]
    for ref, (value, _, _, _, pins) in parts.items():
        pads = ", ".join(f"{number} = **{pad}**" for number, (_, pad, _) in pins.items() if pad)
        if pads:
            lines.append(f"| {ref} | {value} | {pads} |")
    lines += [
        "", "## Fissare i paralleli della prova", "",
        "- **R3.** La scheda con la R3 originale da 300 kΩ usa altri due resistori da 300 kΩ, ciascuno fra **A5 e A7**. "
        "Salda le aggiunte ai pad di J4 sul retro. Isola i tratti di reoforo sopra le altre piazzole e lascia libero A6. "
        "Tieni i corpi fermi a lato dei pad e verifica lo spazio sotto la basetta nel case.",
        "- **R4.** La scheda con la R4 originale da 51 kΩ usa un altro resistore da 51 kΩ fra **O10 e K7**. "
        "Isola il reoforo sopra le altre piazzole e tieni il resistore sul lato DB9 della fascia I–J.", "",
        "Fai la saldatura con USB e DB9 scollegate. Misura la continuità fra ciascun reoforo aggiunto e il pad a cui va saldato, "
        "pulisci, controlla le distanze e ripeti il collaudo a banco. Se monti da zero con un singolo resistore per posizione, "
        "usa i valori della tabella e collauda i nuovi pezzi.", "",
        "**Fori condivisi**", "", "| Foro | Parti da inserire insieme |", "|---|---|",
    ]
    for pad in shared_pads:
        lines.append(f"| **{pad}** | {label(pad)} |")
    lines += [
        "", "Metti entrambi i piedini nei fori condivisi prima di saldarli. Se una coppia entra stretta, "
        "usa un corto reoforo con guaina verso un foro libero vicino e controlla che il nuovo tratto rispetti le distanze. "
        "I quattro fori condivisi sono cerchiati in giallo nella tavola.", "",
        "## Undici ponti rigidi sul retro", "",
        "| Ponte | Da | Pieghe lungo il percorso | A | Rete |", "|---|---|---|---|---|",
    ]
    for index, (route, (start,end,net)) in enumerate(zip(routes,wires,strict=True), 1):
        bends = " → ".join(route[1:-1]) or "Dritto"
        lines.append(f"| W{index:02} | **{start}** ({label(start)}) | {bends} | **{end}** ({label(end)}) | `{net}` |")
    lines += [
        "", "Piega filo rigido stagnato o reofori diritti, indicativamente fino a **0,6 mm** di diametro. "
        "I passaggi sopra le piazzole vuote sono riservati alla rete del ponte. Lascia quelle piazzole senza componenti. "
        "Piega le due estremità per tenerlo in posizione e salda ai due capi. "
        "Controlla che sbavature e fili piegati restino entro la propria corsia. "
        "Sul lato componenti tieni i tratti orizzontali dei reofori sollevati dalle piazzole che sorvolano. "
        "Usa fili isolati dall’add-on, "
        "al cavetto del simulatore e verso la DB9.", "",
        "Le corsie di reti diverse hanno almeno **2,54 mm** fra gli assi. Fra i due domini ci sono **7,62 mm** fra gli assi più vicini. "
        "Controlla le distanze effettive dal bordo delle saldature. La guida richiede almeno **5 mm fra i metalli dei due domini**.", "",
        "## Controlli prima di alimentare", "",
        "Controlla la continuità di ogni ponte con USB e DB9 scollegate. Poi ripeti in **20 MΩ** il controllo fra **A7–A11**, "
        "**A11–O14**, **A13–M14** e **M14–Q14**, con JP1 assente e senza cavetto di banco. "
        "In presenza di una resistenza stabile dell’ordine dei megaohm su **A7–A11**, fai prima il controllo DC con U2 rimosso "
        "o isola il ramo sospetto. I collaudi successivi sono nella [guida Rev C](../../docs/rev-c-minima.md#collaudo-con-il-multimetro-e-una-prova-uart).", "",
        "## Cavi esterni", "",
        "J1 da A13 ad A11 riceve 5 V e GND. J4 da A9 ad A5 riceve IO2, IO1 e IO3. "
        "J2 da sinistra ha M14 = DATA (DB9 pin 8), O14 = riferimento (DB9 pin 7) e Q14 = TX_OUT. "
        "Il ponticello isolato JP1 da M14 a Q14 si mette solo nelle prove che lo chiedono. "
        "I primi cavetti e i puntali sono nel [disegno di banco](banco-prima-misura.png).", "",
    ]
    (ROOT / "wiring-senza-incroci.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    verify_layout()
    svg = render(parts, wires, terminals, revision="C · senza incroci", warning="JP1 APERTO AL MONTAGGIO",
                 connector_note="J2 M14 = DATA, O14 = GND_S, Q14 = TX_OUT",
                 assembly_note="Anello giallo: due piedini nello stesso foro. Undici ponti rigidi sul retro.",
                 orientation="A14 in alto a sinistra. U1 verso riga 14, U2 verso riga 1.",
                 top_row=14, left_connectors=("J1", "J4"), pill_note="J1 e J4 → Pill",
                 wire_routes=wire_routes, resistor_size=(7, 3), wiring_filename="wiring-senza-incroci.md",
                 shared_pads=shared_pads, rear_caption="Riga 14 in alto, colonna A a destra. Ponti rigidi senza incroci.",
                 show_resistor_values=True)
    (ROOT / "perfboard-senza-incroci.svg").write_text(svg, encoding="utf-8", newline="\n")
    write_wiring()
