# Rev C · Disposizione con ponti corti

[Tavola fronte e retro](perfboard-ponti-corti.png) · [Schema elettrico Rev C](schematic.pdf)

Riga 14 in alto in entrambe le viste. La colonna A è a sinistra dal lato componenti e a destra dal lato saldature. Usa la basetta 60 × 40 mm intera. Le colonne I e J separano i domini Pill e stufa. Prepara la fascia e verifica le distanze dai metalli come nella [guida Rev C](../../docs/rev-c-minima.md).

## Componenti

| Riferimento | Valore | Piedini |
|---|---|---|
| J1 | Pill / alimentazione | 1 = **A13**, 2 = **A11** |
| J4 | Pill / segnali | 1 = **A9**, 2 = **A7**, 3 = **A5** |
| J2 | N100 / simulatore | 1 = **M14**, 2 = **O14**, 3 = **Q14** |
| U1 | PC817C TX | 1 = **H11**, 2 = **H10**, 3 = **K10**, 4 = **K11** |
| U2 | PC817C RX | 1 = **K7**, 2 = **K8**, 3 = **H8**, 4 = **H7** |
| R1 | 330 Ω | 1 = **D12**, 2 = **H12** |
| R2 | 10 kΩ | 1 = **C10**, 2 = **G10** |
| R3 | 100 kΩ | 1 = **D6**, 2 = **H6** |
| R4 | 25,5 kΩ | 1 = **L10**, 2 = **L6** |
| R5 | 330 Ω | 1 = **L11**, 2 = **P11** |

Tutti i resistori in piano. R4 si estende in verticale nel disegno, in colonna L. Il pin 1 di U1 è H11 e guarda verso la riga 14. Il pin 1 di U2 è K7 e guarda verso la riga 1. Gli imbocchi di J1 e J4 guardano il bordo sinistro. Quelli di J2 puntano verso il bordo alto.

Prima di saldare, appoggia morsetti, resistenze e zoccoli reali. La tavola usa corpi dei resistori di 7 × 3 mm e morsetti profondi circa 10 mm. Controlla in particolare che il corpo del morsetto lasci passare il reoforo in C10 e che i piedini escano liberi sul retro. [Ingombro PC817](https://en.panda-bg.com/resources/prod_2503_1697-094335-optocoupler-pc817-sharp.pdf) · [Esempio di morsetto a passo 5,08 mm](https://www.phoenixcontact.com/en-pc/products/pcb-terminal-block-mkds-15-2-508-1715721).

## Retro

| Filo | Da | A | Rete | Montaggio |
|---|---|---|---|---|
| W01 | **A11** (J1.2) | **G10** (R2.2) | `GND_P` | Filo isolato |
| W02 | **G10** (R2.2) | **H10** (U1.2) | `GND_P` | Ponte corto, 2,54 mm fra i fori |
| W03 | **H10** (U1.2) | **H8** (U2.3) | `GND_P` | Filo isolato |
| W04 | **A9** (J4.1) | **C10** (R2.1) | `TX_GPIO3` | Filo isolato |
| W05 | **C10** (R2.1) | **D12** (R1.1) | `TX_GPIO3` | Filo isolato |
| W06 | **A7** (J4.2) | **H7** (U2.4) | `RX_GPIO4` | Filo isolato |
| W07 | **H7** (U2.4) | **H6** (R3.2) | `RX_GPIO4` | Ponte corto, 2,54 mm fra i fori |
| W08 | **A5** (J4.3) | **D6** (R3.1) | `BIAS_GPIO6` | Filo isolato |
| W09 | **L10** (R4.1) | **M14** (J2.1) | `DATA` | Filo isolato |
| W10 | **K8** (U2.2) | **K10** (U1.3) | `GND_S` | Filo isolato |
| W11 | **K10** (U1.3) | **O14** (J2.2) | `GND_S` | Filo isolato |
| W12 | **P11** (R5.2) | **Q14** (J2.3) | `TX_OUT` | Filo isolato |
| W13 | **H12** (R1.2) | **H11** (U1.1) | `TX_LED` | Ponte corto, 2,54 mm fra i fori |
| W14 | **K11** (U1.4) | **L11** (R5.1) | `TX_COL` | Ponte corto, 2,54 mm fra i fori |
| W15 | **K7** (U2.1) | **L6** (R4.2) | `RX_LED` | Ponte corto, 3,59 mm fra i fori |

I cinque ponti corti collegano un reoforo del resistore alla piazzola vicina dell’optoisolatore. Se il reoforo è lungo a sufficienza, piega sul retro solo il tratto finale e isolalo con un tubetto se può muoversi verso altri pad. In alternativa usa un pezzetto di filo isolato. Mantieni ogni ponte nel proprio dominio. Salda ogni collegamento soltanto ai due fori elencati.

**R4.** L10 va a M14 via W09. L6 va a K7 via W15. L10 e L6 sono i due capi della resistenza.

## Cablaggio esterno

J1 da A13 a A11 riceve 5 V e GND. J4 da A9 ad A5 riceve IO2, IO1 e IO3. Sul J2, M14 riceve il pin 8 DB9 (DATA candidata) e O14 il pin 7 (riferimento candidato). Q14 è TX_OUT, inizialmente libero. Prepara il simulatore e verifica i livelli usando il [protocollo Rev C](../../docs/rev-c-minima.md#collaudo-con-il-multimetro-e-una-prova-uart).
