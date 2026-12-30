# Millefori N100 con RX a tre fili

[Tavola completa](perfboard.png) · [SVG vettoriale](perfboard.svg)

Questa tavola adatta la millefori da **60 × 40 mm** con ponti rigidi. A **1200 baud, 8N2**, l’eco è riuscita **10 volte su 10** anche sulla basetta saldata con U2 e R4 a bordo, attraverso cavo e breakout DB9. Il log non ha mostrato byte a riposo. La successiva [prova di lettura](../../docs/tre-fili-setpoint-lettura.log) riguarda solo l’esemplare descritto. [Log della basetta saldata](../../docs/banco-rx-tre-fili-basetta-eco.log)

## Prima di saldare

Questa è la versione del prototipo in foto. La [tavola](perfboard.png) mostra anche come trasformare una Rev C esistente. Per partire da zero usa le posizioni qui sotto e la tabella completa dei ponti in questa pagina. Il PDF della Rev C descrive il vecchio ricevitore a due fili. Nel circuito a tre fili il LED di U2 riceve corrente dal pin 1 della DB9 attraverso R4 e il suo catodo va a DATA.

**Limiti elettrici.** Il prototipo presuppone una porta a bassissima tensione con separazione dalla rete verificata e linea compatibile con un’uscita a collettore aperto. Il pinout vale per l’esemplare in prova. Il pin 3 ha mostrato una tensione molto superiore a 5 V e deve rimanere libero. Servono ancora conferme sull’isolamento della porta, sulla protezione del filo a +5 V da cortocircuiti e sul comportamento del bus con TX bloccata. Il multimetro in OL rileva l’assenza di continuità in prova, senza qualificare la barriera per la rete. Finché restano dubbi, fermati al simulatore.

Il ramo TX può tenere DATA bassa se U1 va in corto o il GPIO rimane alto. R5 limita la corrente, ma manca un circuito indipendente che interrompa il guasto. Prima dell’uso continuativo va verificato l’effetto sulla centralina. [Analisi TX e limiti della Rev C](../../docs/rev-c-minima.md#elettronica-e-limiti)

### Distinta del prototipo a tre fili

| Quantità | Parte | Uso |
| --- | --- | --- |
| 1 + 1 | Shelly The Pill con add-on a 5 morsetti e alimentazione USB-C separata | [Piedinatura](https://devices.esphome.io/devices/shelly-the-pill/) · [Alimentazione](https://kb.shelly.cloud/knowledge-base/the-pill-by-shelly) |
| 1 | Millefori 60 × 40 mm, passo 2,54 mm, pad singoli | Riferimenti A–T, righe 1–14 |
| 2 | PC817C DIP-4 | U1 TX, U2 RX. Controlla la marcatura. La corrente RX è molto inferiore a quella di classificazione del CTR, quindi ripeti l’eco su ogni esemplare. |
| 2 + 1 | 330 Ω e 10 kΩ, ¼ W | R1, R5 e R2 |
| 3 + 2 | 300 kΩ e 51 kΩ, ¼ W | R3 = 3 × 300 kΩ in parallelo e R4 = 2 × 51 kΩ in parallelo. I valori equivalenti sono 100 kΩ e 25,5 kΩ. |
| 2 + 2 | Morsetti da due e da tre poli, passo 5,08 mm | J1 e J3 da due, J2 e J4 da tre |
| 1 | DB9 maschio a morsetti, cavo tripolare isolato, fermacavi | Verifica la numerazione sul connettore. La porta usa il protocollo Micronova, con livelli diversi dalla RS-232. |
| 1 serie | Filo per gli otto ponti W, tre fili isolati, JP1 rimovibile e quattro collegamenti al Pill | Due zoccoli DIP-4 facoltativi |
| Solo banco | 10 kΩ e 5,1 kΩ aggiuntive in serie, ¼ W, cavetti provvisori | Simulatore senza stufa |

### Partenza da una basetta vuota

1. Stacca alimentazioni e cavi. Fai riferimento alla [tabella dei componenti con coordinate](../minima/wiring-senza-incroci.md) per R1–R5, U1–U2, J1, J2 e J4. Sul fronte A14 è in alto a sinistra. Prepara la fascia I–J secondo la [guida della Rev C](../../docs/rev-c-minima.md). Elimina il rame residuo anche sul retro e verifica la separazione fra le due zone.
2. Prova gli ingombri di **J3 in P5 e R5** e degli altri morsetti. Mantieni i riferimenti U1.1 in H11 e U2.1 in K7. Predisponi insieme i terminali condivisi in H11, K11, K7 e H7. Salda resistenze, zoccoli e morsetti. Per i paralleli usa la [disposizione dei reofori](../minima/wiring-senza-incroci.md#fissare-i-paralleli-della-prova).
3. Realizza **solo W01–W07, W11 e i tre fili isolati** della tabella sotto. Salta W08, W09 e W10 fin dall’inizio. Lascia libero R5 del morsetto J3, cioè il foro R5 accanto a P5. Il resistore R5 da 330 Ω va invece fra K11 e Q11.
4. A scheda fredda, pulita e asciutta, esegui le prove nella sezione di collaudo con JP1 inizialmente aperto e la DB9 lontana dalla stufa.

## Modifica di una Rev C già saldata

1. Stacca USB e DB9. Rimuovi tutto il simulatore provvisorio, l’opto di scorta e JP1.
2. Sul retro togli **W08 O10–M14**, **W09 K10–K8** e **W10 K8–O14**. **Conserva i due resistori da 51 kΩ in parallelo fra O10 e K7.** Formano R4 = **25,5 kΩ**. Libera O10 dal vecchio ponte DATA lasciando saldati i reofori delle due resistenze.
3. Appoggia a secco un morsetto **da 2 poli, passo 5,08 mm**, sui fori **P5 e R5**. È J3. Orienta l’imbocco dei fili verso la riga 14. Usa la vite **P5** per il filo dal pin 1 DB9. La vite sul foro **R5** rimane libera. Controlla prima lo spazio per il corpo e la curva del filo nel contenitore.
4. Inserisci il morsetto, saldalo e aggiungi i tre fili isolati della tabella. Il lato componenti ha **A a sinistra** e **14 in alto**. Girando la scheda di lato, la riga 14 rimane in alto e **A passa a destra**.
5. Cabla la DB9 con tre conduttori in un cavo con guaina. Il **pin 1** va direttamente a **P5**, che porta il +5 V lato stufa a **O10**. R4 limita la corrente nel LED di U2 dopo O10. Il filo tra pin 1 e P5 è a monte di R4 e la protezione del +5 V originale contro un corto sul cavo è ancora da confermare. Fissa la guaina a entrambe le estremità e proteggi le viti del breakout.

## Schema della revisione a tre fili

Schema funzionale ricavato dalle coordinate. I contatti U1 e U2 si leggono nel [disegno fronte e retro](perfboard.svg). La tabella riporta ogni percorso tra i terminali. I segnali attraversano i due optoisolatori. Il Pill riceve alimentazione dall’USB e le masse rimangono separate.

| Lato | Percorso elettrico |
| --- | --- |
| Pill TX | IO2 → A9 → D9 → R1 → H11 (U1 anodo). H10 (catodo) → A11. D9 → D10 → R2 → D14 → A11. |
| Stufa TX | J2.1 DATA → JP1 → Q14 → Q11 → R5 → K11 (U1 collettore). K10 (emettitore) → O14. |
| Stufa RX | P5 → O10 → R4 → K7 (U2 anodo). K8 (catodo) → M14 DATA. |
| Pill RX | IO3 → A5 → D6 → R3 → H7 (U2 collettore) → A7 → IO1. H8 (emettitore) → H10 → A11. |

## Retro della basetta

Le coordinate tra gli estremi sono pieghe dei fili. Salda soltanto i due capi. Il filo DATA passa **tra J e K**, senza occupare piazzole nella fascia di separazione. Mantieni almeno **5 mm fra i metalli esposti dei due lati**. Se il passaggio è stretto, solleva il tratto isolato dalle piazzole e controlla la distanza dagli estremi spellati e dalle saldature. Su questo tracciato i tre nuovi fili non si incrociano.

| Filo | Origine | Pieghe | Destinazione | Segnale |
|---|---|---|---|---|
| W01 | A11 | G11 → G10 | H10 | GND Pill |
| W02 | H10 | — | H8 | GND Pill |
| W03 | D14 | C14 → C12 → A12 | A11 | GND Pill |
| W04 | A9 | — | D9 | TX GPIO3 |
| W05 | D9 | — | D10 | TX GPIO3 |
| W06 | A7 | — | H7 | RX GPIO4 |
| W07 | A5 | D5 | D6 | Pull-up GPIO6 |
| W11 | Q11 | — | Q14 | TX_OUT |
| Nuovo 1 | K8 (U2.2) | Fra J e K in riga 9 → fra J e K in riga 12 → L13 | M14 (J2.1) | DATA |
| Nuovo 2 | K10 (U1.3) | N10 → N12 → P13 | O14 (J2.2) | GND stufa |
| Nuovo 3 | P5 (J3.1) | O6 | O10 (R4.1) | +5 V lato stufa |

U1 resta con il pin 1 in **H11**. U2 resta con il pin 1 in **K7**, il pin 2 in **K8**, il pin 3 in **H8** e il pin 4 in **H7**. R1 = **330 Ω**, R2 = **10 kΩ**, R3 ≈ **100 kΩ** e R5 = **330 Ω** occupano le stesse piazzole della [scheda di partenza](../minima/wiring-senza-incroci.md). Se R3 è realizzata con i tre resistori da **300 kΩ**, conserva anche i due in parallelo fra **A5 e A7**.

## Cablaggio esterno

| Origine | Destinazione | Segnale |
|---|---|---|
| Add-on GND | J1 A11 | GND Pill |
| Add-on IO2 | J4 A9 | TX GPIO3 |
| Add-on IO1 | J4 A7 | RX GPIO4 |
| Add-on IO3 | J4 A5 | Pull-up GPIO6 |
| DB9 pin 1 | J3 P5 | +5 V lato stufa, prima di R4 |
| DB9 pin 7 | J2 O14 | GND stufa |
| DB9 pin 8 | J2 M14 | DATA |
| JP1 removibile | J2 M14 → J2 Q14 | Collegamento removibile TX–DATA |

In uso servono quattro fili dall’add-on. **Add-on 5V → J1 A13** serve al simulatore da banco e va scollegato prima di usare la DB9 reale. A13 è una piazzola di servizio isolata. I 5 V della stufa entrano invece in **J3 P5** e alimentano il LED di U2 attraverso R4.

Sul breakout visto come in foto, con il metallo in alto, il **pin 1** è l’ultima vite della fila sinistra. **7 e 8** sono la seconda e la terza vite della fila destra. Identifica i morsetti con i numeri stampati. Lascia liberi il pin 3, il guscio e i contatti estranei. Il Pill si alimenta via USB e i due GND restano separati in uso sulla stufa.

### JP1 nelle diverse fasi

Il riquadro di banco nella tavola termina alla prova passiva. **JP1 unisce M14 e Q14**. Senza questo ponte il Pill non può inviare neppure una domanda di lettura. Non usare O14 per il ponte.

| Fase | JP1 | Simulatore |
| --- | --- | --- |
| Controlli senza alimentazione e carico RX a riposo | Aperto | Assente |
| Eco su breakout separato dalla stufa | Inserito | Presente, DB9 staccata dalla stufa |
| Interrogazioni seriali su porta qualificata, anche in sola lettura | Inserito | Completamente rimosso, inclusi i collegamenti provvisori a GND e 5 V |

Modifica JP1 e il cavo solo a stufa fredda, con la spina staccata e il Pill disalimentato. Se il controller è in uso attendi la fine del raffreddamento prima di disalimentare la stufa.

## Primo collaudo della scheda saldata

1. A circuito spento e senza cavo DB9, controlla il bip su **K8–M14**, **K10–O14**, **P5–O10** e **Q11–Q14**. Misura **circa 25,5 kΩ fra O10 e K7**, sulla portata **200 kΩ**. A JP1 aperto, sulla portata **200 Ω** l’atteso è OL su **K8–O14**, **M14–Q14**, **P5–M14** e **P5–O14**. Controlla in **20 MΩ** che **A11–O14**, **A11–M14** e **A11–P5** risultino OL con i puntali in entrambi i versi.
2. Con il **breakout fisicamente staccato dalla stufa**, collega **5V dell’add-on a J1 A13** per alimentare il simulatore. Collega **A13 al pin 1** del breakout, **A13 al pin 8 attraverso 10 kΩ + 5,1 kΩ in serie** e **A11 al pin 7**. Metti JP1 tra **M14 e Q14**. Il simulatore alimenta il ramo RX attraverso la R4 sulla basetta e prova anche cavo e breakout.
3. Alimenta il Pill con il firmware di banco. A riposo, misura in **20 V⎓**, nero **A11** e rosso **A7**. Attesi circa **3,3 V**. Lancia l’eco a 1200 baud e confronta la risposta con `55 AA 00 FF 31 CE`.
4. Stacca USB, rimuovi JP1 e tutti i fili di simulazione dal breakout e da J1. Con DB9 ancora staccata, carica il [firmware di sola lettura per l’RX a tre fili](../../firmware/stufa-micronova-tre-fili.yaml), con **RX non invertita**. La prima verifica sulla stufa parte in standby e con JP1 aperto.

## Prima verifica sulla porta della stufa

Solo su porta già qualificata e con il simulatore completamente rimosso, collega il breakout a stufa fredda e con spina staccata. Usa per il Pill il suo alimentatore USB separato. Lascia **JP1 aperto** e la diagnostica disarmata. Rialimenta la stufa in standby e misura sulla portata **20 V⎓**, nero su **O14** e rosso su **M14**. DATA a riposo deve restare vicina ai **5,1 V a vuoto** e comunque sopra **4,5 V**. Controlla che il display si comporti normalmente. Se il valore cala sensibilmente o compaiono anomalie, interrompi la verifica. Segui la procedura del costruttore sul pannello e attendi il raffreddamento completo prima di togliere la spina e scollegare. Questa misura verifica il carico della RX a riposo. La lettura attiva richiede la qualifica del ramo TX sulla porta reale.

[Passaggio al profilo di lettura](../../docs/primi-passi.md) · [Mappa dei comandi e limiti di validazione](../../docs/protocol.md)
