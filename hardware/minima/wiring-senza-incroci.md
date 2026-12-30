# Rev C · Millefori con ponti rigidi senza incroci

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](../tre-fili/wiring.md).

[Tavola fronte e retro](perfboard-senza-incroci.png) · [Schema elettrico Rev C](schematic.pdf)

Usa la basetta 60 × 40 mm intera. Riga 14 in alto in entrambe le viste. A è a sinistra dal lato componenti e a destra sul retro. Prepara la fascia I–J come nella [guida Rev C](../../docs/rev-c-minima.md).

## Preparazione e prova dei morsetti

1. Con la basetta nuova senza componenti e i morsetti sciolti, metti il Lexman su **20 MΩ**. Controlla **A7–A9**, **A7–A11** e **H7–H8** sulla basetta. Prova anche fra le viti dei morsetti da riutilizzare, soprattutto quella che andrà in A7 e le sue vicine. Atteso **OL**. Tieni i puntali dalla plastica e la scheda su una superficie asciutta.
2. Misura le resistenze scollegate prima di montarle. R3 vale **100 kΩ** e R4 **25,5 kΩ**. Se monti i paralleli, controlla i singoli pezzi da **300 kΩ** e **51 kΩ**.
3. Appoggia i componenti a secco. U1 ha il **pin 1 in H11**. U2 ha il **pin 1 in K7**. Lascia spazio ai corpi, in particolare fra R5 e J2. Il disegno usa resistori da 7 × 3 mm e morsetti profondi 10 mm.
4. Salda i morsetti, pulisci e ripeti **A7–A9** e **A7–A11** prima di aggiungere W06. Così controlli subito il ramo che aveva dato dispersione. Sulla scheda precedente quel ramo abbassava RX anche a U2 smontato. La causa fisica è ancora da confermare.

Pulisci a circuito scollegato con il solvente adatto al flussante. Con l’isopropilico, aiutati con un pennellino morbido, raccogli il residuo sciolto con un panno senza pelucchi e sciacqua la zona con solvente pulito. Lascia asciugare prima di misurare. [Procedura di pulizia Chemtronics](https://www.chemtronics.com/how-do-you-clean-excess-flux).

## Componenti

| Riferimento | Valore | Piedini |
|---|---|---|
| J1 | Pill / alimentazione | 1 = **A13**, 2 = **A11** |
| J4 | Pill / segnali | 1 = **A9**, 2 = **A7**, 3 = **A5** |
| J2 | N100 / simulatore | 1 = **M14**, 2 = **O14**, 3 = **Q14** |
| U1 | PC817C TX | 1 = **H11**, 2 = **H10**, 3 = **K10**, 4 = **K11** |
| U2 | PC817C RX | 1 = **K7**, 2 = **K8**, 3 = **H8**, 4 = **H7** |
| R1 | 330 Ω | 1 = **D9**, 2 = **H11** |
| R2 | 10 kΩ | 1 = **D10**, 2 = **D14** |
| R3 | 100 kΩ | 1 = **D6**, 2 = **H7** |
| R4 | 25,5 kΩ | 1 = **O10**, 2 = **K7** |
| R5 | 330 Ω | 1 = **K11**, 2 = **Q11** |

## Fissare i paralleli della prova

- **R3.** La scheda con la R3 originale da 300 kΩ usa altri due resistori da 300 kΩ, ciascuno fra **A5 e A7**. Salda le aggiunte ai pad di J4 sul retro. Isola i tratti di reoforo sopra le altre piazzole e lascia libero A6. Tieni i corpi fermi a lato dei pad e verifica lo spazio sotto la basetta nel case.
- **R4.** La scheda con la R4 originale da 51 kΩ usa un altro resistore da 51 kΩ fra **O10 e K7**. Isola il reoforo sopra le altre piazzole e tieni il resistore sul lato DB9 della fascia I–J.

Fai la saldatura con USB e DB9 scollegate. Misura la continuità fra ciascun reoforo aggiunto e il pad a cui va saldato, pulisci, controlla le distanze e ripeti il collaudo a banco. Se monti da zero con un singolo resistore per posizione, usa i valori della tabella e collauda i nuovi pezzi.

**Fori condivisi**

| Foro | Parti da inserire insieme |
|---|---|
| **H11** | U1.1 + R1.2 |
| **K11** | U1.4 + R5.1 |
| **K7** | U2.1 + R4.2 |
| **H7** | U2.4 + R3.2 |

Metti entrambi i piedini nei fori condivisi prima di saldarli. Se una coppia entra stretta, usa un corto reoforo con guaina verso un foro libero vicino e controlla che il nuovo tratto rispetti le distanze. I quattro fori condivisi sono cerchiati in giallo nella tavola.

## Undici ponti rigidi sul retro

| Ponte | Da | Pieghe lungo il percorso | A | Rete |
|---|---|---|---|---|
| W01 | **A11** (J1.2) | G11 → G10 | **H10** (U1.2) | `GND_P` |
| W02 | **H10** (U1.2) | Dritto | **H8** (U2.3) | `GND_P` |
| W03 | **D14** (R2.2) | C14 → C12 → A12 | **A11** (J1.2) | `GND_P` |
| W04 | **A9** (J4.1) | Dritto | **D9** (R1.1) | `TX_GPIO3` |
| W05 | **D9** (R1.1) | Dritto | **D10** (R2.1) | `TX_GPIO3` |
| W06 | **A7** (J4.2) | Dritto | **H7** (U2.4 + R3.2) | `RX_GPIO4` |
| W07 | **A5** (J4.3) | D5 | **D6** (R3.1) | `BIAS_GPIO6` |
| W08 | **O10** (R4.1) | M10 | **M14** (J2.1) | `DATA` |
| W09 | **K10** (U1.3) | Dritto | **K8** (U2.2) | `GND_S` |
| W10 | **K8** (U2.2) | P8 → P14 | **O14** (J2.2) | `GND_S` |
| W11 | **Q11** (R5.2) | Dritto | **Q14** (J2.3) | `TX_OUT` |

Piega filo rigido stagnato o reofori diritti, indicativamente fino a **0,6 mm** di diametro. I passaggi sopra le piazzole vuote sono riservati alla rete del ponte. Lascia quelle piazzole senza componenti. Piega le due estremità per tenerlo in posizione e salda ai due capi. Controlla che sbavature e fili piegati restino entro la propria corsia. Sul lato componenti tieni i tratti orizzontali dei reofori sollevati dalle piazzole che sorvolano. Usa fili isolati dall’add-on, al cavetto del simulatore e verso la DB9.

Le corsie di reti diverse hanno almeno **2,54 mm** fra gli assi. Fra i due domini ci sono **7,62 mm** fra gli assi più vicini. Controlla le distanze effettive dal bordo delle saldature. La guida richiede almeno **5 mm fra i metalli dei due domini**.

## Controlli prima di alimentare

Controlla la continuità di ogni ponte con USB e DB9 scollegate. Poi ripeti in **20 MΩ** il controllo fra **A7–A11**, **A11–O14**, **A13–M14** e **M14–Q14**, con JP1 assente e senza cavetto di banco. In presenza di una resistenza stabile dell’ordine dei megaohm su **A7–A11**, fai prima il controllo DC con U2 rimosso o isola il ramo sospetto. I collaudi successivi sono nella [guida Rev C](../../docs/rev-c-minima.md#collaudo-con-il-multimetro-e-una-prova-uart).

## Cavi esterni

Per la prova statica con l’opto di scorta usa la [tavola del cablaggio completo a banco](banco-rx-cablaggio-completo.png). Collega tutti e cinque i fili del Pill. Lascia J2 vuoto e rimuovi JP1 e il vecchio simulatore. Con la DB9 staccata e il Pill acceso, premi **Avvia diagnostica base** in Home Assistant prima di misurare. Il firmware Rev C porta IO3 a circa 3,3 V a diagnostica attiva e a 0 V quando è disarmata.

Per la successiva prova UART usa la [tavola del simulatore per RX a tre fili](banco-uart-tre-fili.png) e il [firmware di banco con RX non invertita](../../firmware/banco-rx-tre-fili.yaml). Con USB e DB9 scollegate, rimuovi il collegamento provvisorio fra il pin 2 dell'opto e A11. Metti il pin 2 su Q14. Collega anche A13 a Q14 tramite **10 kΩ + 5,1 kΩ in serie** e A11 direttamente a O14. Lascia M14 libero e JP1 rimosso. Con il firmware di banco avviato, premi **Invia sequenza di banco** sul dispositivo di prova. Il log UART deve mostrare `55 AA 00 FF 31 CE`. Usa il firmware di banco e il simulatore esclusivamente con la DB9 fisicamente scollegata.

Su un Pill già configurato via Improv Serial puoi usare la [variante OTA](../../firmware/banco-rx-tre-fili-ota.yaml), con lo stesso nome, la stessa Wi-Fi memorizzata e l'API cifrata del nodo esistente. Conserva il firmware precedente per poterlo ripristinare al termine del collaudo.

J1 da A13 ad A11 riceve 5 V e GND. J4 da A9 ad A5 riceve IO2, IO1 e IO3. J2 da sinistra ha M14 = DATA (DB9 pin 8), O14 = riferimento (DB9 pin 7) e Q14 = TX_OUT. Il ponticello isolato JP1 da M14 a Q14 si mette solo nelle prove che lo chiedono. I primi cavetti e i puntali sono nel [disegno di banco](banco-prima-misura.png).
