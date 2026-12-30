# Banco UART con i pezzi disponibili

**Questa basetta è il simulatore. DB9 e stufa restano scollegate.**

[Tavola fronte e retro](perfboard.png) · [SVG](perfboard.svg) · [Firmware di banco](../../firmware/banco-rx-passiva.yaml)

## Componenti sopra

La basetta è la 60 × 40 mm. Tieni A1 in alto a sinistra. Usa il riferimento del pin 1 sul corpo dei PC817C per allinearlo a J5 e J10. La tacca disegnata indica il lato del pin 1.

| Componente | Fori |
|---|---|
| R1 · 5,1 kΩ | D2, H2 |
| R2 · 51 kΩ | I3, M3 |
| R3 · 300 kΩ | D8, H8 |
| R4 · 330 Ω | D5, H5 |
| U1 · PC817C | 1 = J5, 2 = J6, 3 = M6, 4 = M5 |
| U2 · PC817C | 1 = J10, 2 = J11, 3 = M11, 4 = M10 |
| Punto A | O3 |
| Punto B | O7 |

## Fili isolati sotto

| Filo | Da | A | Segnale |
|---|---|---|---|
| W01 | A2 | D2 | 5V |
| W02 | A4 | J6 | GND |
| W03 | J6 | M6 | GND |
| W04 | J6 | J11 | GND |
| W05 | J11 | M11 | GND |
| W06 | H2 | I3 | A · DATA simulata |
| W07 | I3 | O3 | A · DATA simulata |
| W08 | O3 | M10 | A · DATA simulata |
| W09 | M3 | J5 | LED U1 |
| W10 | A8 | H8 | B · RX |
| W11 | H8 | M5 | B · RX |
| W12 | M5 | O7 | B · RX |
| W13 | A10 | D8 | IO3 · 3,3 V |
| W14 | A6 | D5 | IO2 · TX |
| W15 | H5 | J10 | LED U2 |

## Collegamento al Pill

| Morsetto add-on | Polo J1 sulla millefori | Foro |
|---|---|---|
| 5V | J1.1 | A2 |
| GND | J1.2 | A4 |
| IO2 | J1.3 | A6 |
| IO1 | J1.4 | A8 |
| IO3 | J1.5 | A10 |

La tavola mostra **J1**, un morsetto a vite da 5 poli (oppure 2 + 3 affiancati) a **passo 5,08 mm**, con l’ingresso dei fili sul bordo sinistro. Appoggia i tuoi morsetti sui fori prima di saldare. Il passo previsto occupa un foro sì e uno no. I fili del Pill arrivano alle viti di J1. Il banco genera la DATA internamente e la DB9 resta scollegata.

1. Carica via USB il firmware di banco con i tuoi segreti Wi-Fi. Attendi l’avvio e controlla che IO3 sia circa 3,3 V rispetto a GND.
2. A USB scollegata collega tutti i fili tranne IO1 → A8. Riaccendi e misura in V DC con il nero su GND. A deve essere almeno 4,5 V e B al massimo 0,55 V. Solo sul simulatore, unisci per un istante A a GND. B deve salire fra 2,75 e circa 3,3 V. R1 limita la corrente a circa 1 mA. Se le letture sono diverse, stacca USB e ricontrolla il cablaggio prima di collegare IO1.
3. Rimuovi il ponte. Stacca USB, collega IO1 → A8 e riaccendi. In Home Assistant premi **Invia sequenza di banco**. Nel log a 1200 baud, 8N2, devi leggere **55 AA 00 FF 31 CE**. [Guida della prova](../../docs/prova-distinta-iniziale.md).

U1 è il ricevitore. U2 genera la DATA simulata. Il banco alimenta il pull-up di B da IO3 a 3,3 V. Questi risultati valgono sul simulatore.
