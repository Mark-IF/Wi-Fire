# Cablaggio millefori compatta Rev B

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](../tre-fili/wiring.md).

Fili isolati sul retro. Coordinate della serigrafia reale, con A1 in alto a sinistra dal lato componenti.
Sul retro lascia la riga 1 in alto. La colonna A è a destra. Rimuovi il rame delle colonne I e J e tieni i fili fuori dalla fascia.

| Filo | Da | A | Rete |
|---|---|---|---|
| W01 | **A2** (J1.1) | **G2** (C2.1) | `V5_USB` |
| W02 | **G2** (C2.1) | **G4** (U4.16) | `V5_USB` |
| W03 | **G4** (U4.16) | **H5** (R9.1) | `V5_USB` |
| W04 | **H5** (R9.1) | **G12** (R6.1) | `V5_USB` |
| W05 | **G12** (R6.1) | **B12** (U5.2) | `V5_USB` |
| W06 | **A4** (J1.2) | **D4** (U4.1) | `GND_P` |
| W07 | **D4** (U4.1) | **G3** (C2.2) | `GND_P` |
| W08 | **G3** (C2.2) | **H4** (U1.2) | `GND_P` |
| W09 | **H4** (U1.2) | **H7** (U2.3) | `GND_P` |
| W10 | **H7** (U2.3) | **G9** (U4.11) | `GND_P` |
| W11 | **G9** (U4.11) | **G10** (U4.10) | `GND_P` |
| W12 | **G10** (U4.10) | **G11** (U4.9) | `GND_P` |
| W13 | **G11** (U4.9) | **H13** (R8.2) | `GND_P` |
| W14 | **H13** (R8.2) | **D11** (U4.8) | `GND_P` |
| W15 | **D11** (U4.8) | **C12** (U5.3) | `GND_P` |
| W16 | **C12** (U5.3) | **C14** (R2.2) | `GND_P` |
| W17 | **A6** (J1.3) | **D1** (R1.1) | `TX_GPIO3` |
| W18 | **D1** (R1.1) | **B14** (R2.1) | `TX_GPIO3` |
| W19 | **A8** (J1.4) | **H8** (U2.4) | `RX_GPIO4` |
| W20 | **H8** (U2.4) | **E14** (R3.2) | `RX_GPIO4` |
| W21 | **A10** (J1.5) | **E12** (R3.1) | `BIAS_GPIO6` |
| W22 | **E12** (R3.1) | **F13** (R8.1) | `BIAS_GPIO6` |
| W23 | **F13** (R8.1) | **E2** (R7.1) | `BIAS_GPIO6` |
| W24 | **K6** (R4.1) | **M4** (JP1.1) | `DATA` |
| W25 | **M4** (JP1.1) | **M1** (J2.1) | `DATA` |
| W26 | **K7** (U2.2) | **K12** (U3.3) | `GND_S` |
| W27 | **K12** (U3.3) | **O1** (J2.2) | `GND_S` |
| W28 | **H1** (R1.2) | **H3** (U1.1) | `TX_LED` |
| W29 | **K4** (U1.3) | **K11** (U3.4) | `TX_STACK` |
| W30 | **K3** (U1.4) | **O5** (R5.2) | `TX_COL` |
| W31 | **K8** (U2.1) | **O6** (R4.2) | `RX_LED` |
| W32 | **G14** (R6.2) | **H11** (U3.1) | `GATE_LED` |
| W33 | **D7** (U4.4) | **H12** (U3.2) | `GATE_N` |
| W34 | **D5** (U4.2) | **E3** (R7.2) | `TRIG_HCT` |
| W35 | **A12** (U5.1) | **D6** (U4.3) | `RESET_N` |
| W36 | **D14** (C1.2) | **G6** (U4.14) | `TIMING_CX` |
| W37 | **D12** (C1.1) | **H6** (R9.2) | `TIMING_RCX` |
| W38 | **H6** (R9.2) | **G5** (U4.15) | `TIMING_RCX` |
| W39 | **L5** (R5.1) | **N4** (JP1.2) | `TX_SER` |

## Cavetti esterni

| Dall’esterno | Alla scheda |
|---|---|
| Add-on 5V | J1.1 / A2 |
| Add-on GND | J1.2 / A4 |
| Add-on IO2 | J1.3 / A6 |
| Add-on IO1 | J1.4 / A8 |
| Add-on IO3 | J1.5 / A10 |
| DB9 **pin 8**, morsetto marcato CTS | J2.1 / M1 |
| DB9 **pin 7**, morsetto marcato RTS | J2.2 / O1 |

J1 e J2 sono morsetti a vite a passo 5,08 mm, cioè un foro occupato, uno libero, poi il successivo. I fori per ingresso dei fili guardano a sinistra su J1 e verso il bordo della riga 1 su J2. J1 può essere composto da un blocco da 2 e uno da 3 poli affiancati. Appoggiali a secco per controllare passo, corpo e diametro dei piedini. Sostieni la plastica quando stringi le viti.

I ruoli DATA e massa dipendono dalla conferma sulla porta N100. Il morsetto del breakout marcato GND è il **pin 5**, libero. Il pin 3 e il guscio restano liberi. Misura prima la continuità fra contatto e morsetto a DB9 scollegata.

## Posizioni dei componenti

| Riferimento | Piedini da sinistra verso destra o secondo numero |
|---|---|
| J1 | 1 = **A2**, 2 = **A4**, 3 = **A6**, 4 = **A8**, 5 = **A10** |
| J2 | 1 = **M1**, 2 = **O1** |
| U1 | 1 = **H3**, 2 = **H4**, 3 = **K4**, 4 = **K3** |
| U2 | 1 = **K8**, 2 = **K7**, 3 = **H7**, 4 = **H8** |
| U3 | 1 = **H11**, 2 = **H12**, 3 = **K12**, 4 = **K11** |
| U4 | 1 = **D4**, 2 = **D5**, 3 = **D6**, 4 = **D7**, 5 = **D8**, 6 = **D9**, 7 = **D10**, 8 = **D11**, 9 = **G11**, 10 = **G10**, 11 = **G9**, 12 = **G8**, 13 = **G7**, 14 = **G6**, 15 = **G5**, 16 = **G4** |
| U5 | 1 = **A12**, 2 = **B12**, 3 = **C12** |
| JP1 | 1 = **M4**, 2 = **N4** |
| R1 | 1 = **D1**, 2 = **H1** |
| R2 | 1 = **B14**, 2 = **C14** |
| R3 | 1 = **E12**, 2 = **E14** |
| R4 | 1 = **K6**, 2 = **O6** |
| R5 | 1 = **L5**, 2 = **O5** |
| R6 | 1 = **G12**, 2 = **G14** |
| R7 | 1 = **E2**, 2 = **E3** |
| R8 | 1 = **F13**, 2 = **H13** |
| R9 | 1 = **H5**, 2 = **H6** |
| C1 | 1 = **D12**, 2 = **D14** |
| C2 | 1 = **G2**, 2 = **G3** |

U4.13/G7 è misurabile con la sonda per leggere la durata della finestra Q. U4.4/D7 è la sua uscita complementare e alimenta il LED di U3. JP1 parte senza shunt.
