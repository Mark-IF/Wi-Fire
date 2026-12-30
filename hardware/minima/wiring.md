# Rev C · cablaggio della millefori

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](../tre-fili/wiring.md).

Dal lato componenti A14 è in alto a sinistra. Sul retro tieni la riga 14 in alto e la colonna A a destra.
Colonne I e J prive di rame, incluse le pareti metallizzate dei fori. I fili restano nel proprio dominio.

[Tavola fronte/retro](perfboard.png) · [Schema PDF](schematic.pdf) · [Guida](../../docs/rev-c-minima.md)

## Componenti e piedini

| Riferimento | Valore | Fori |
|---|---|---|
| J1 | Pill / alimentazione | 1 = **A13**, 2 = **A11** |
| J4 | Pill / segnali | 1 = **A9**, 2 = **A7**, 3 = **A5** |
| J2 | N100 / simulatore | 1 = **M14**, 2 = **O14**, 3 = **Q14** |
| U1 | PC817C TX | 1 = **H12**, 2 = **H11**, 3 = **K11**, 4 = **K12** |
| U2 | PC817C RX | 1 = **K7**, 2 = **K8**, 3 = **H8**, 4 = **H7** |
| R1 | 330 Ω | 1 = **D14**, 2 = **H14** |
| R2 | 10 kΩ | 1 = **D10**, 2 = **H10** |
| R3 | 100 kΩ | 1 = **D5**, 2 = **H5** |
| R4 | 25,5 kΩ | 1 = **L7**, 2 = **P7** |
| R5 | 330 Ω | 1 = **L11**, 2 = **P11** |

## Fili del retro

| Filo | Da | A | Segnale |
|---|---|---|---|
| W01 | A11 (J1.2) | H11 (U1.2) | `GND_P` |
| W02 | H11 (U1.2) | H10 (R2.2) | `GND_P` |
| W03 | H10 (R2.2) | H8 (U2.3) | `GND_P` |
| W04 | A9 (J4.1) | D10 (R2.1) | `TX_GPIO3` |
| W05 | D10 (R2.1) | D14 (R1.1) | `TX_GPIO3` |
| W06 | A7 (J4.2) | H7 (U2.4) | `RX_GPIO4` |
| W07 | H7 (U2.4) | H5 (R3.2) | `RX_GPIO4` |
| W08 | A5 (J4.3) | D5 (R3.1) | `BIAS_GPIO6` |
| W09 | L7 (R4.1) | M14 (J2.1) | `DATA` |
| W10 | K8 (U2.2) | K11 (U1.3) | `GND_S` |
| W11 | K11 (U1.3) | O14 (J2.2) | `GND_S` |
| W12 | P11 (R5.2) | Q14 (J2.3) | `TX_OUT` |
| W13 | H12 (U1.1) | H14 (R1.2) | `TX_LED` |
| W14 | K12 (U1.4) | L11 (R5.1) | `TX_COL` |
| W15 | K7 (U2.1) | P7 (R4.2) | `RX_LED` |

Ogni filo si salda solo ai due fori della sua riga. I fili passano fra le piazzole. Quando due fili si incrociano nel disegno, lascia entrambi isolati.

R4 ha un filo per capo. W09 unisce **L7 a M14** e W15 unisce **P7 a K7**. Posa W15 come il filo viola nel disegno, passando fra le righe 7 e 6 e lasciando libera L7.

## Cavi esterni

| Da | A | Segnale |
|---|---|---|
| Add-on 5V | J1.1 / A13 | Solo prelievo per il simulatore da banco |
| Add-on GND | J1.2 / A11 | GND_P |
| Add-on IO2 | J4.1 / A9 | TX GPIO3 |
| Add-on IO1 | J4.2 / A7 | RX GPIO4 |
| Add-on IO3 | J4.3 / A5 | Pull-up da GPIO6, circa 3,3 V |
| Breakout DB9 pin 8 (CTS) | J2.1 / M14 | DATA candidata |
| Breakout DB9 pin 7 (RTS) | J2.2 / O14 | GND_S candidato |
| J2.3 / Q14 | J2.1 / M14 | JP1, abilita TX quando montato |

Gli ingressi dei fili di J1 e J4 guardano il bordo sinistro, quelli di J2 il bordo riga 14. Lascia inizialmente libero J2.3 e monta JP1 solo per le fasi previste dalla guida. Sul breakout i pin 3 e 5 e il guscio restano liberi.
