# Millefori N100 con RX a tre fili

[Tavola completa](perfboard.png) · [SVG vettoriale](perfboard.svg)

Questa tavola adatta la millefori da **60 × 40 mm** con ponti rigidi. A **1200 baud, 8N2**, l’eco è riuscita **10 volte su 10** anche sulla basetta saldata con U2 e R4 a bordo, attraverso cavo e breakout DB9. Il log non ha mostrato byte a riposo. Resta la prova sulla porta reale. [Log della basetta saldata](../../docs/banco-rx-tre-fili-basetta-eco.log)

## Montaggio

1. Stacca USB e DB9. Rimuovi tutto il simulatore provvisorio, l’opto di scorta e JP1.
2. Sul retro togli **W08 O10–M14**, **W09 K10–K8** e **W10 K8–O14**. **Conserva i due resistori da 51 kΩ in parallelo fra O10 e K7.** Formano R4 = **25,5 kΩ**. Libera O10 dal vecchio ponte DATA lasciando saldati i reofori delle due resistenze.
3. Appoggia a secco un morsetto **da 2 poli, passo 5,08 mm**, sui fori **P5 e R5**. È J3. Orienta l’imbocco dei fili verso la riga 14. Usa la vite **P5** per il filo dal pin 1 DB9. La vite sul foro **R5** rimane libera. Controlla prima lo spazio per il corpo e la curva del filo nel contenitore.
4. Inserisci il morsetto, saldalo e aggiungi i tre fili isolati della tabella. Il lato componenti ha **A a sinistra** e **14 in alto**. Girando la scheda di lato, la riga 14 rimane in alto e **A passa a destra**.
5. Cabla la DB9 con tre conduttori in un cavo con guaina. Il **pin 1** va direttamente a **P5**, che porta il +5 V lato stufa a **O10**. R4 limita la corrente nel LED di U2 dopo O10. Il filo tra pin 1 e P5 è a monte di R4 e la protezione del +5 V originale contro un corto sul cavo è ancora da confermare. Fissa la guaina a entrambe le estremità e proteggi le viti del breakout.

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
| JP1 per collaudo | J2 M14 → J2 Q14 | Collegamento removibile TX–DATA |

In uso servono quattro fili dall’add-on. **Add-on 5V → J1 A13** serve al simulatore da banco e si può lasciare scollegato quando si usa la DB9 reale. A13 è una piazzola di servizio isolata. I 5 V della stufa entrano invece in **J3 P5** e alimentano il LED di U2 attraverso R4.

Sul breakout visto come in foto, con il metallo in alto, il **pin 1** è l’ultima vite della fila sinistra. **7 e 8** sono la seconda e la terza vite della fila destra. Identifica i morsetti con i numeri stampati. Lascia liberi il pin 3, il guscio e i contatti estranei. Il Pill si alimenta via USB e i due GND restano separati in uso sulla stufa.

## Primo collaudo della scheda saldata

1. A circuito spento e senza cavo DB9, controlla il bip su **K8–M14**, **K10–O14**, **P5–O10** e **Q11–Q14**. Misura **circa 25,5 kΩ fra O10 e K7**, sulla portata **200 kΩ**. A JP1 aperto, sulla portata **200 Ω** l’atteso è OL su **K8–O14**, **M14–Q14**, **P5–M14** e **P5–O14**. Controlla in **20 MΩ** che **A11–O14**, **A11–M14** e **A11–P5** risultino OL con i puntali in entrambi i versi.
2. Con il **breakout fisicamente staccato dalla stufa**, collega **5V dell’add-on a J1 A13** per alimentare il simulatore. Collega **A13 al pin 1** del breakout, **A13 al pin 8 attraverso 10 kΩ + 5,1 kΩ in serie** e **A11 al pin 7**. Metti JP1 tra **M14 e Q14**. Il simulatore alimenta il ramo RX attraverso la R4 sulla basetta e prova anche cavo e breakout.
3. Alimenta il Pill con il firmware di banco. A riposo, misura in **20 V⎓**, nero **A11** e rosso **A7**. Attesi circa **3,3 V**. Lancia l’eco a 1200 baud e confronta la risposta con `55 AA 00 FF 31 CE`.
4. Stacca USB, rimuovi JP1 e tutti i fili di simulazione dal breakout e da J1. Con DB9 ancora staccata, carica il [firmware di sola lettura per l’RX a tre fili](../../firmware/stufa-micronova-tre-fili.yaml), con **RX non invertita**. La prima verifica sulla stufa parte in standby e con JP1 aperto.

## Prima verifica sulla porta della stufa

A stufa fredda e con spina staccata collega il breakout. Usa per il Pill il suo alimentatore USB separato. Lascia **JP1 aperto** e la diagnostica disarmata. Rialimenta la stufa in standby e misura sulla portata **20 V⎓**, nero su **O14** e rosso su **M14**. DATA a riposo deve restare vicina ai **5,1 V a vuoto** e comunque sopra **4,5 V**. Controlla che il display si comporti normalmente. Se il valore cala sensibilmente o compaiono anomalie, disalimenta la stufa e scollega il breakout. Questa misura verifica il carico della RX a riposo. La lettura attiva richiede la qualifica del ramo TX sulla porta reale.
