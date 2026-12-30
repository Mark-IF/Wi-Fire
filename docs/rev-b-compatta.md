# Rev B · Millefori 4 × 6 cm, DB9 su cavo

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](../hardware/tre-fili/wiring.md).

**Esito già ottenuto**. Sul simulatore a 5 V, con il lotto in uso e le resistenze reali da 5,1 kΩ, 51 kΩ, 300 kΩ, A = 4,55 V e B = 0,21 V a LED acceso. B = 4,7 V a LED spento. L’add-on senza carico esterno è stato misurato a 4,8–4,9 V alimentando da USB PC. Il margine statico della DATA rispetto al criterio di banco è 50 mV. La prova non misura i tempi UART né la resistenza equivalente della porta reale. [Prova originale](prova-distinta-iniziale.md).

**Realizzazione**. La Rev B usa i tre PC817C, i resistori e una finestra TX hardware. Elimina il DC/DC THM e l’alimentazione lato stufa. Il LED di U2 assorbe una piccola corrente dalla DATA. Sul lato Pill la resistenza da 300 kΩ è alimentata dall’IO3 a 3,3 V durante il monitoraggio. Il pin 3 DB9 resta libero. Le due masse sono separate nella scheda e nel cavo. Il case è indipendente dal breakout. I cablaggi entrano su due morsetti a vite da PCB.

## File da usare

- [Millefori fronte e retro](../hardware/compatta/perfboard.png) · [SVG](../hardware/compatta/perfboard.svg) · [cablaggio e fori](../hardware/compatta/wiring.md)
- [Schema KiCad](../hardware/compatta/schematic.kicad_sch) · [schema PDF](../hardware/compatta/schematic.pdf) · [distinta](../hardware/compatta/bom.csv)
- [Firmware ESPHome Rev B](../firmware/stufa-micronova-compatta.yaml) · [dashboard](../homeassistant/dashboard.yaml)
- [Case indipendente, STL e OpenSCAD](../enclosure/compatta/README.md)

## Morsetti sulla millefori

| Morsetto | Poli e lato di ingresso dei fili | Collegamenti in ordine |
|---|---|---|
| **J1 · Shelly** | 5 poli (o 2 + 3), ingresso dal bordo sinistro | A2 = 5V, A4 = GND del Pill, A6 = IO2, A8 = IO1, A10 = IO3 |
| **J2 · Cavo DB9** | 2 poli, ingresso dal bordo riga 1 | M1 = DB9 pin 8 (CTS, DATA candidata), O1 = DB9 pin 7 (RTS, riferimento candidato) |

Entrambi sono disegnati a **passo 5,08 mm**. Sulla tua basetta da 2,54 mm i piedini occupano un foro sì e uno no. Appoggia i morsetti a secco per verificare passo e diametro dei piedini. La tavola usa A1 in alto a sinistra dal lato componenti.

Sul breakout in foto il morsetto serigrafato **GND è il pin 5** e rimane libero insieme al pin 3 e al guscio. Identifica 7 e 8 con la continuità sul connettore scollegato. Il breakout sta fuori dal case. Il doppino corto, indicativamente 25–50 cm per il primo collaudo, entra nel case su J2 ed è ancorato sulla guaina.

Per il [simulatore UART di banco](../hardware/banco-uart/wiring.md) puoi riutilizzare la posizione di J1. Il simulatore ha un cablaggio interno dedicato e si prova con DB9 scollegata.

## Montaggio

1. Tieni la **millefori 60 × 40 mm intera** e orientala con **A1 in alto a sinistra** nella vista componenti. Le colonne P–T restano libere. Verifica a basetta spenta che le piazzole siano indipendenti. Rimuovi rame e metallizzazione su entrambi i lati nelle colonne **I e J**, comprese le pareti metallizzate dei fori. Verifica visivamente almeno 5 mm tra metalli esposti dei due domini, incluse le saldature.
2. Monta le resistenze e i condensatori secondo tavola. R1, R4 e R5 stanno in piano. Le altre resistenze sono verticali. Isola il reoforo lungo di ritorno con un tubetto o guaina. C1 è un 470 nF a film non polarizzato. C2 è un 100 nF ceramico. Monta U4 con pin 1 **D4**. U5 è la variante con bondout D, con piedini RST, VDD, VSS. Controlla il datasheet del componente acquistato.
3. Monta gli zoccoli. Il pin 1 di U1 è **H3**, quello di U2 è **K8**, quello di U3 è **H11**. U2 è ruotato con tacca verso la riga 14. J1 ha 5 poli (oppure 2 + 3) in **A2, A4, A6, A8 e A10**. J2 ha 2 poli in **M1 e O1**. Entrambi sono a passo 5,08 mm. Salda i fili W01 e seguenti dal lato posteriore. Tieni la riga 1 in alto e leggi la colonna A a destra. Lascia JP1 aperto.
4. Con stufa e USB scollegate, verifica ogni filo punto-punto e l’assenza di corto tra i riferimenti J1.2 e J2.2, in entrambe le polarità. Usa l’alimentazione USB e il simulatore solo dopo questi controlli.

## Dimensionamento e stati

- **Ricezione**. Con DATA a 5 V e Vf indicativa 1 V, R4 = 51 kΩ assorbe circa 78 µA. Con 5,1 kΩ di pull-up del simulatore, la stima diventa circa 71 µA. Per portare IO1 sotto 0,55 V con 3,3 V e 300 kΩ, servono circa 9,2 µA di collettore. Il PC817 commuta in prova DC e il suo tempo di rilascio con 300 kΩ è ancora da misurare. Accettazione iniziale **RX ≤0,55 V con DATA alta** e **RX ≥2,75 V con DATA bassa**. A riposo la RX fisica è bassa e il driver UART la inverte.
- **Trasmissione**. L’uscita fisica IO2 a riposo è bassa. R1 = 330 Ω pilota U1 quando IO2 diventa alta. Con 3,3 V e Vf indicativa 1,2 V il LED assorbe circa 6,4 mA. R5 = 330 Ω sul lato stufa limita il ramo a circa 17 mA massimi a 5,25 V nel caso limite di fototransistor cortocircuitati e sorgente rigida. Il pin da circa 16 V è escluso dal progetto. Su porta approvata per collettore aperto il collaudo usa **≤1 mA** di corrente TX e DATA bassa **≤0,75 V**.
- **Finestra**. Una salita su IO3 innesca U4. La sua uscita complementare pin 4 assorbe corrente attraverso il LED di U3 e R6 = 1,5 kΩ. Su VBUS 4,75–5,25 V la stima conservativa è da circa 1,9 a 3,7 mA, da qualificare con il PC817 reale. U1 e U3 in serie possono abbassare DATA solo con JP1 inserito. R9 = 100 kΩ e C1 = 470 nF danno circa 33 ms tipici. Misurare **27–42 ms** e rilascio entro 45 ms con trigger mantenuto. Lo stadio HCT lavora sul 5 V del Pill. U5 lo mantiene in reset sotto la soglia di 4,50–4,75 V e per il suo ritardo di avvio. Richiedere almeno **4,80 V al chip a carico**, misura da ripetere anche quando trasmette il Wi-Fi.
- **Guasti**. A Pill spento la RX lato stufa resta un ramo passivo e i LED di TX/GATE sono spenti. Se il micro si arresta con un trigger mantenuto, il monostabile chiude la finestra da solo. Più fronti validi possono aprirne altre. Un cortocircuito diretto del cavo o di entrambi i fototransistor resta un rischio. Il progetto richiede porta a bassissima tensione qualificata, montaggio senza ponti fra riferimenti e strozzatura meccanica del doppino.

[Datasheet TI CD74HCT221](https://www.ti.com/product/CD74HCT221) · [Microchip MCP130](https://ww1.microchip.com/downloads/jp/DeviceDoc/11184d.pdf) · [Sharp PC817X](https://en.panda-bg.com/resources/prod_2503_1697-094335-optocoupler-pc817-sharp.pdf) · [Specifiche Shelly](https://kb.shelly.cloud/knowledge-base/the-pill-by-shelly).

## Verifiche digitali

- KiCad ha riportato 0 errori e 0 avvisi. Le 18 reti e 59 terminali dello schema coincidono con la netlist usata per produrre i 39 fili sul retro della millefori. [ERC](rev-b-kicad-erc.log).
- Configurazione ESPHome 2026.11.0 validata e compilata per ESP32-C3. La simulazione del driver ha verificato il fronte di innesco, il monitoraggio e il disarmo. Rieseguiti anche i 9 scenari del driver Rev A. [Validazione ESPHome](rev-b-esphome-config.log) · [Build](rev-b-esphome-build.log) · [Test del driver](rev-b-firmware-host.log).
- Gli STL rappresentano gli ingombri nominali. Le tolleranze di stampa, la posizione dei cavi e la presa fisica vanno provate sul montaggio.

## Collaudo in ordine

1. Finisci il [test UART sulla basetta di banco](prova-distinta-iniziale.md) con la sequenza sintetica e senza stufa. Verifica che la lettura passiva segua i bit quando l’uscita è portata a 3,3 V.
2. Sulla Rev B montata, alimenta da USB e misura con JP1 aperto. Misura VBUS fra J1.2 e U4.16, IO3 fra J1.2 e J1.5, e la finestra di U4.13/G7. Le masse sono separate, quindi la massa dello strumento non deve unirle. Per la RX del lato N100 collega a J2 solo il simulatore prima di qualsiasi prova sulla stufa.
3. Sul simulatore, dopo aver disalimentato, chiudi JP1 e prova i due livelli e la finestra TX. Verifica durata, avvio senza emissioni e rilascio a trigger mantenuto. Controlla i tempi di commutazione effettivi. Limita il pull-up del simulatore come in [protocollo di collaudo](testing.md). Per un guasto simulato su un singolo opto usa il solo banco e scollega l’USB quando inserisci o rimuovi un ponte.
4. Il firmware da compilare con questa scheda è `stufa-micronova-compatta.yaml`. Conserva nello stesso percorso i file inclusi. Il nodo parte disarmato. Dopo un’abilitazione manuale, IO3 sta alto durante il monitoraggio e genera un fronte prima di ciascuna richiesta. Letture soltanto. Una perdita dell’API o un aggiornamento disarma.
5. Per la stufa reale servono conferma OEM o tecnica su sicurezza e livelli della porta e poi verifica **con JP1 aperto** che la RX passiva non carichi troppo la DATA. Allaccia il cavo con stufa raffreddata, spina e USB staccate. Passa a letture attive soltanto dopo qualifica del bus e del banco.
