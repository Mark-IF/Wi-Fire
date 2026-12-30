# Rev C · Disposizione con fori condivisi

[Tavola fronte e retro](perfboard-fori-condivisi.png) · [Schema elettrico Rev C](schematic.pdf)

Riga 14 in alto in entrambe le viste. A è a sinistra dal lato componenti e a destra dal lato saldature. Usa la millefori da 60 × 40 mm intera e la fascia I–J prevista dalla [guida Rev C](../../docs/rev-c-minima.md).

## Dove mettere i pezzi

| Riferimento | Valore | Piedini |
|---|---|---|
| J1 | Pill / alimentazione | 1 = **A13**, 2 = **A11** |
| J4 | Pill / segnali | 1 = **A9**, 2 = **A7**, 3 = **A5** |
| J2 | N100 / simulatore | 1 = **M14**, 2 = **O14**, 3 = **Q14** |
| U1 | PC817C TX | 1 = **H11**, 2 = **H10**, 3 = **K10**, 4 = **K11** |
| U2 | PC817C RX | 1 = **K7**, 2 = **K8**, 3 = **H8**, 4 = **H7** |
| R1 | 330 Ω | 1 = **D14**, 2 = **H11** |
| R2 | 10 kΩ | 1 = **C10**, 2 = **H10** |
| R3 | 100 kΩ | 1 = **D6**, 2 = **H7** |
| R4 | 25,5 kΩ | 1 = **O9**, 2 = **K7** |
| R5 | 330 Ω | 1 = **K11**, 2 = **P11** |

I resistori stanno tutti in piano. R1, R3 e R4 sono leggermente inclinati nel piano della basetta. Il pin 1 di U1 è H11, verso la riga 14. Il pin 1 di U2 è K7, verso la riga 1.

## Cinque fori con due piedini

| Foro | Parti da inserire insieme | Rete |
|---|---|---|
| **H11** | U1.1 + R1.2 | `TX_LED` |
| **H10** | U1.2 + R2.2 | `GND_P` |
| **K11** | U1.4 + R5.1 | `TX_COL` |
| **K7** | U2.1 + R4.2 | `RX_LED` |
| **H7** | U2.4 + R3.2 | `RX_GPIO4` |

Prova a secco ogni coppia con il piedino che monterai davvero. Se usi lo zoccolo, prova con il suo piedino. I due reofori devono entrare senza forzare e sporgere abbastanza sul lato saldature da essere bagnati entrambi. Tienili dentro il contorno della piazzola durante la saldatura. Fissa i fili che arrivano a H10 e H7 sul retro delle rispettive piazzole. Se una coppia non entra, usa la [disposizione con ponti corti](wiring-ponti-corti.md) con le sue coordinate.

Verifica anche che C10 rimanga accessibile accanto al morsetto. Gli ingombri di riferimento sono 7 × 3 mm per i corpi dei resistori e 10 mm di profondità per i morsetti.

## Dieci fili isolati sul retro

| Filo | Da | A | Rete |
|---|---|---|---|
| W01 | **A11** (J1.2) | **H8** (U2.3) | `GND_P` |
| W03 | **H10** (U1.2 + R2.2) | **H8** (U2.3) | `GND_P` |
| W04 | **A9** (J4.1) | **C10** (R2.1) | `TX_GPIO3` |
| W05 | **C10** (R2.1) | **D14** (R1.1) | `TX_GPIO3` |
| W06 | **A7** (J4.2) | **H7** (U2.4 + R3.2) | `RX_GPIO4` |
| W08 | **A5** (J4.3) | **D6** (R3.1) | `BIAS_GPIO6` |
| W09 | **O9** (R4.1) | **M14** (J2.1) | `DATA` |
| W10 | **K8** (U2.2) | **K10** (U1.3) | `GND_S` |
| W11 | **K10** (U1.3) | **O14** (J2.2) | `GND_S` |
| W12 | **P11** (R5.2) | **Q14** (J2.3) | `TX_OUT` |

I cinque fori condivisi sostituiscono W02, W07, W13, W14 e W15. Salda ciascun filo solo ai due fori elencati. I due collegamenti ai capi di R4 sono O9 verso DATA e K7 condiviso con U2.1.

## Morsetti e collaudo

Lato Pill, J1 da A13 ad A11 riceve 5 V e GND. J4 da A9 ad A5 riceve IO2, IO1 e IO3. Lato DB9, J2 ha M14 per il pin 8 (DATA candidata) e O14 per il pin 7 (riferimento candidato). Q14 è TX_OUT, inizialmente libero. Per il cavetto di banco e le misure segui il [protocollo Rev C](../../docs/rev-c-minima.md#collaudo-con-il-multimetro-e-una-prova-uart).
