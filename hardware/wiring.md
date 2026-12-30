# Cablaggio punto-punto

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](tre-fili/wiring.md).

Coordinate sempre in vista componenti, anche quando si salda dal lato opposto. I morsetti sono numerati nell'ordine riportato qui, a prescindere dalla loro serigrafia. Consultare [montaggio](../docs/assembly.md) e [tavola](perfboard.svg).

| Filo | Origine | Destinazione | Segnale |
|---|---|---|---|
| E01 | `J1.8` (DATA) | `J2.1` (DATA) · **J30** | `DATA` |
| E02 | `J1.7` (GND) | `J2.2` (GND) · **J32** | `GND_S` |
| E03 | `J7.GND` (GND) | `J3.1` (GND) · **A3** | `GND_P` |
| E04 | `J7.IO1` (GPIO4_RX) | `J3.2` (RX) · **A5** | `RX_GPIO4` |
| E05 | `J7.IO2` (GPIO3_TX) | `J3.3` (TX) · **A7** | `TX_GPIO3` |
| E06 | `J7.IO3` (GPIO6_TRIG) | `J3.4` (TRIG) · **A9** | `TRIG_GPIO6` |
| E07 | `J5.1` (VBUS) | `J6.1` (VBUS) | `VBUS` |
| E08 | `J5.4` (GND) | `J6.4` (GND) | `GND_P` |
| E09 | `J5.1` (VBUS) | `J4.1` (+5V) · **D1** | `VBUS` |
| E10 | `J5.4` (GND) | `J4.2` (GND) · **F1** | `GND_P` |
| W01 | `D1.1` (A) · **H19** | `R16.1` · **F26** | `CMP_OUT` |
| W02 | `R16.1` · **F26** | `R17.2` · **G29** | `CMP_OUT` |
| W03 | `R17.2` · **G29** | `U5.1` (OUT1) · **B27** | `CMP_OUT` |
| W04 | `JP1.1` · **B17** | `R11.1` · **C19** | `DATA` |
| W05 | `R11.1` · **C19** | `J2.1` (DATA) · **J30** | `DATA` |
| W06 | `Q2.2` (B) · **L6** | `R7.1` · **K9** | `GATE_BASE` |
| W07 | `R7.1` · **K9** | `R6.2` · **N9** | `GATE_BASE` |
| W08 | `R5.2` · **I13** | `U3.1` (A) · **J14** | `GATE_LED_A` |
| W09 | `Q2.3` (C) · **L7** | `U3.2` (K) · **K14** | `GATE_LED_K` |
| W10 | `J4.2` (GND) · **F1** | `U4.1` (~1A) · **C4** | `GND_P` |
| W11 | `U4.1` (~1A) · **C4** | `J3.1` (GND) · **A3** | `GND_P` |
| W12 | `J3.1` (GND) · **A3** | `C1.2` · **D8** | `GND_P` |
| W13 | `C1.2` · **D8** | `Q1.1` (E) · **C9** | `GND_P` |
| W14 | `Q1.1` (E) · **C9** | `R4.2` · **D13** | `GND_P` |
| W15 | `R4.2` · **D13** | `R8.2` · **F12** | `GND_P` |
| W16 | `R8.2` · **F12** | `U2.3` (E) · **G14** | `GND_P` |
| W17 | `U2.3` (E) · **G14** | `R7.2` · **K13** | `GND_P` |
| W18 | `R7.2` · **K13** | `U6.23` (VIN-) · **M11** | `GND_P` |
| W19 | `U6.23` (VIN-) · **M11** | `U6.24` (VIN-) · **M10** | `GND_P` |
| W20 | `U6.24` (VIN-) · **M10** | `R21.2` · **P8** | `GND_P` |
| W21 | `R21.2` · **P8** | `C4.2` (-) · **R5** | `GND_P` |
| W22 | `C4.2` (-) · **R5** | `Q2.1` (E) · **L5** | `GND_P` |
| W23 | `Q2.1` (E) · **L5** | `U7.3` (VSS) · **K4** | `GND_P` |
| W24 | `U7.3` (VSS) · **K4** | `U4.8` (GND) · **J4** | `GND_P` |
| W25 | `U4.8` (GND) · **J4** | `U4.9` (~2A) · **J7** | `GND_P` |
| W26 | `U4.9` (~2A) · **J7** | `U4.10` (2B) · **I7** | `GND_P` |
| W27 | `U4.10` (2B) · **I7** | `U4.11` (~2CLR) · **H7** | `GND_P` |
| W28 | `U3.3` (E) · **K17** | `Q3.1` (E) · **K22** | `GND_S` |
| W29 | `Q3.1` (E) · **K22** | `R15.2` · **G23** | `GND_S` |
| W30 | `R15.2` · **G23** | `R13.2` · **E23** | `GND_S` |
| W31 | `R13.2` · **E23** | `U5.4` (GND) · **E27** | `GND_S` |
| W32 | `U5.4` (GND) · **E27** | `U5.5` (IN2+) · **E30** | `GND_S` |
| W33 | `U5.5` (IN2+) · **E30** | `C3.2` · **H31** | `GND_S` |
| W34 | `C3.2` · **H31** | `J2.2` (GND) · **J32** | `GND_S` |
| W35 | `J2.2` (GND) · **J32** | `R19.2` · **I29** | `GND_S` |
| W36 | `R19.2` · **I29** | `C5.2` (-) · **M27** | `GND_S` |
| W37 | `C5.2` (-) · **M27** | `U6.12` (VOUT-) · **S21** | `GND_S` |
| W38 | `R15.1` · **G19** | `R14.2` · **F23** | `REF` |
| W39 | `R14.2` · **F23** | `U5.3` (IN1+) · **D27** | `REF` |
| W40 | `U5.3` (IN1+) · **D27** | `U5.6` (IN2-) · **D30** | `REF` |
| W41 | `U5.6` (IN2-) · **D30** | `R16.2` · **F30** | `REF` |
| W42 | `U7.1` (RST_N) · **K2** | `U4.3` (~1CLR) · **E4** | `RESET_N` |
| W43 | `Q3.2` (B) · **K23** | `R19.1` · **I25** | `RX_BASE` |
| W44 | `R19.1` · **I25** | `R18.2` · **H29** | `RX_BASE` |
| W45 | `D1.2` (K) · **H22** | `R18.1` · **H25** | `RX_DIODE_K` |
| W46 | `J3.2` (RX) · **A5** | `U2.4` (C) · **H14** | `RX_GPIO4` |
| W47 | `U2.1` (A) · **H17** | `R20.2` · **J23** | `RX_LED_A` |
| W48 | `U2.2` (K) · **G17** | `Q3.3` (C) · **K24** | `RX_LED_K` |
| W49 | `R13.1` · **E19** | `R12.2` · **D23** | `SENSE` |
| W50 | `R12.2` · **D23** | `U5.2` (IN1-) · **C27** | `SENSE` |
| W51 | `R12.1` · **D19** | `R11.2` · **C23** | `SENSE_MID` |
| W52 | `C2.2` · **J2** | `U4.14` (1CX) · **E7** | `TIMING_CX` |
| W53 | `C2.1` · **H2** | `U4.15` (1RC) · **D7** | `TIMING_RCX` |
| W54 | `U4.15` (1RC) · **D7** | `R10.2` · **H12** | `TIMING_RCX` |
| W55 | `R8.1` · **F8** | `R9.1` · **G8** | `TRIG_GPIO6` |
| W56 | `R9.1` · **G8** | `J3.4` (TRIG) · **A9** | `TRIG_GPIO6` |
| W57 | `U4.2` (1B) · **D4** | `R9.2` · **G12** | `TRIG_HCT` |
| W58 | `R4.1` · **D9** | `Q1.2` (B) · **C10** | `TX_BASE` |
| W59 | `Q1.2` (B) · **C10** | `R3.2` · **B13** | `TX_BASE` |
| W60 | `U1.4` (C) · **C17** | `R1.2` · **B25** | `TX_COL` |
| W61 | `J3.3` (TX) · **A7** | `R3.1` · **B9** | `TX_GPIO3` |
| W62 | `R2.2` · **E13** | `U1.1` (A) · **C14** | `TX_LED_A` |
| W63 | `Q1.3` (C) · **C11** | `U1.2` (K) · **D14** | `TX_LED_K` |
| W64 | `JP1.2` · **B18** | `R1.1` · **B20** | `TX_SER` |
| W65 | `U1.3` (E) · **D17** | `U3.4` (C) · **J17** | `TX_STACK` |
| W66 | `U7.2` (VDD) · **K3** | `F1.2` · **O3** | `V5_IF` |
| W67 | `F1.2` · **O3** | `R21.1` · **P4** | `V5_IF` |
| W68 | `R21.1` · **P4** | `C4.1` (+) · **R3** | `V5_IF` |
| W69 | `C4.1` (+) · **R3** | `U6.1` (VIN+) · **S10** | `V5_IF` |
| W70 | `U6.1` (VIN+) · **S10** | `R5.1` · **I9** | `V5_IF` |
| W71 | `R5.1` · **I9** | `R10.1` · **H8** | `V5_IF` |
| W72 | `R10.1` · **H8** | `R2.1` · **E9** | `V5_IF` |
| W73 | `R2.1` · **E9** | `C1.1` · **C8** | `V5_IF` |
| W74 | `C1.1` · **C8** | `U4.16` (VCC) · **C7** | `V5_IF` |
| W75 | `R14.1` · **F19** | `R20.1` · **J19** | `V5_ISO` |
| W76 | `R20.1` · **J19** | `U6.13` (VOUT+) · **M21** | `V5_ISO` |
| W77 | `U6.13` (VOUT+) · **M21** | `C5.1` (+) · **M25** | `V5_ISO` |
| W78 | `C5.1` (+) · **M25** | `R17.1` · **G25** | `V5_ISO` |
| W79 | `R17.1` · **G25** | `C3.1` · **F31** | `V5_ISO` |
| W80 | `C3.1` · **F31** | `U5.8` (VCC) · **B30** | `V5_ISO` |
| W81 | `J4.1` (+5V) · **D1** | `F1.1` · **M3** | `VBUS` |
| W82 | `R6.1` · **N5** | `U4.13` (1Q) · **F7** | `WINDOW_Q` |

E01–E02 sono il doppino stufa. E03–E06 vanno all’add-on. E07–E10 sono le due derivazioni di potenza USB. Usare due giunzioni isolate a tre vie, una per ciascun conduttore di J5. Il cavo USB-A–USB-C commerciale collega J6 al Pill. J7.5V è libero.

JP1.1–JP1.2 è uno shunt rimovibile, aperto all’assemblaggio. F1 e tutti i passivi sono componenti fra le proprie piazzole, senza ponti in parallelo. J1 pin 1–6 e 9 e guscio liberi, incluso il pin 3 (~16 V misurati). J5/J6 D−, D+ e schermo liberi e isolati singolarmente. I piedini U4.4/.5/.6/.7/.12 e U5.7 rimangono saldati solo alla loro piazzola.

## Coordinate dei terminali

| Componente | Piedini e piazzole |
|---|---|
| J2 | 1 = **J30**, 2 = **J32** |
| J3 | 1 = **A3**, 2 = **A5**, 3 = **A7**, 4 = **A9** |
| J4 | 1 = **D1**, 2 = **F1** |
| U1 | 1 = **C14**, 2 = **D14**, 3 = **D17**, 4 = **C17** |
| U2 | 1 = **H17**, 2 = **G17**, 3 = **G14**, 4 = **H14** |
| U3 | 1 = **J14**, 2 = **K14**, 3 = **K17**, 4 = **J17** |
| U4 | 1 = **C4**, 2 = **D4**, 3 = **E4**, 4 = **F4**, 5 = **G4**, 6 = **H4**, 7 = **I4**, 8 = **J4**, 9 = **J7**, 10 = **I7**, 11 = **H7**, 12 = **G7**, 13 = **F7**, 14 = **E7**, 15 = **D7**, 16 = **C7** |
| U5 | 1 = **B27**, 2 = **C27**, 3 = **D27**, 4 = **E27**, 5 = **E30**, 6 = **D30**, 7 = **C30**, 8 = **B30** |
| U6 | 1 = **S10**, 12 = **S21**, 13 = **M21**, 23 = **M11**, 24 = **M10** |
| U7 | 1 = **K2**, 2 = **K3**, 3 = **K4** |
| Q1 | 1 = **C9**, 2 = **C10**, 3 = **C11** |
| Q2 | 1 = **L5**, 2 = **L6**, 3 = **L7** |
| Q3 | 1 = **K22**, 2 = **K23**, 3 = **K24** |
| JP1 | 1 = **B17**, 2 = **B18** |
| F1 | 1 = **M3**, 2 = **O3** |
| D1 | 1 = **H19**, 2 = **H22** |
| R1 | 1 = **B20**, 2 = **B25** |
| R2 | 1 = **E9**, 2 = **E13** |
| R3 | 1 = **B9**, 2 = **B13** |
| R4 | 1 = **D9**, 2 = **D13** |
| R5 | 1 = **I9**, 2 = **I13** |
| R6 | 1 = **N5**, 2 = **N9** |
| R7 | 1 = **K9**, 2 = **K13** |
| R8 | 1 = **F8**, 2 = **F12** |
| R9 | 1 = **G8**, 2 = **G12** |
| R10 | 1 = **H8**, 2 = **H12** |
| R11 | 1 = **C19**, 2 = **C23** |
| R12 | 1 = **D19**, 2 = **D23** |
| R13 | 1 = **E19**, 2 = **E23** |
| R14 | 1 = **F19**, 2 = **F23** |
| R15 | 1 = **G19**, 2 = **G23** |
| R16 | 1 = **F26**, 2 = **F30** |
| R17 | 1 = **G25**, 2 = **G29** |
| R18 | 1 = **H25**, 2 = **H29** |
| R19 | 1 = **I25**, 2 = **I29** |
| R20 | 1 = **J19**, 2 = **J23** |
| R21 | 1 = **P4**, 2 = **P8** |
| C1 | 1 = **C8**, 2 = **D8** |
| C2 | 1 = **H2**, 2 = **J2** |
| C3 | 1 = **F31**, 2 = **H31** |
| C4 | 1 = **R3**, 2 = **R5** |
| C5 | 1 = **M25**, 2 = **M27** |
