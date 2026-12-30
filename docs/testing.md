# Collaudo

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](../hardware/tre-fili/wiring.md).

Queste soglie sono criteri di accettazione della revisione A. Esegui le prove sul tuo esemplare e registra gli esiti. Una soglia mancata interrompe la sequenza. Le misure in Ω, diodo o continuità richiedono **tutte** le sorgenti disconnesse. Verifica prima 0 V sui rail in DC e attendi la scarica. Per inserire o estrarre DB9, connettori, opto o JP1, lascia terminare il raffreddamento della stufa, stacca la spina e scollega USB.

## 1. A banco, senza alimentazione e senza stufa

| Prova | Strumento | Nero | Rosso | Esito e correzione |
|---|---|---|---|---|
| Fili E/W, uno per riga | Ω/continuità | Origine della riga | Destinazione della riga | ≤1 Ω oltre la resistenza dei puntali. Rifare il filo se aperto. |
| Pad adiacenti di reti diverse | Ω | Primo pad secondo schema | Secondo pad | Nessun corto inatteso. Alcune coppie hanno percorsi tramite resistenze o semiconduttori. Uno 0 Ω inatteso richiede ricerca del ponte. |
| Separazione dei riferimenti | Ω, entrambe le polarità | J3.1 | J2.2 | OL con strumento ≥10 MΩ, dopo assestamento. Ripetere fra J4.1/J2.1, J4.1/J2.2 e J4.2/J2.1. Se differisce, controllare pulizia, rame e strumenti esterni. |
| Isolamento meccanico DB9 | Ω | J1.3 e poi J1.S | J2.1 e J2.2 | OL. Verificare pin 1, 2, 4, 5, 6, 9 allo stesso modo. Controllare numerazione, fili e residui. |
| JP1 | Ω | JP1.1 | JP1.2 | Shunt assente, nessun collegamento a bassa resistenza. Se indicazione prossima a zero, togliere il ponte di stagno. |
| LED PC817 estratto | Diodo | PC817.2 | PC817.1 | 0,9–1,4 V indicativi, OL invertendo. Se discordante verificare pinout, strumento e lotto. |
| Pigtail USB | Ω | J5.1 e poi J5.4 | J6.1/J6.4, stessa numerazione | ≤1 Ω. Verifica J5.1→J4.1 e J5.4→J4.2. Fra J5.1 e J5.4 nessun corto. Sganciare J4 e ricontrollare il pigtail in caso di dubbio. |

## 2. Alimentazione e stadi statici a banco

J1 resta separato dalla stufa e il Pill inizialmente scollegato. Per la prima accensione alimenta J4 da sorgente 5 V da banco con limite indicativo iniziale 0,15 A. Aumenta il limite solo se necessario a superare lo spunto e dopo aver escluso un corto. Misura la corrente esclusivamente in serie.

| Prova | Alimentazione · strumento | Nero | Rosso | Esito e correzione |
|---|---|---|---|---|
| Sorgente prima della scheda | Solo pigtail USB · V DC | J4.2 dal pigtail | J4.1 dal pigtail | Positivo, 4,80–5,25 V. Se differisce, correggere cablaggio o sorgente. |
| Rail locale | Interfaccia accesa · V DC | J4.2 | U4.16 | 4,80–5,25 V. Se assente verificare F1, J4 ed eventuale corto. Con Pill alimentato osservare anche i minimi durante burst Wi-Fi. |
| Rail flottante | Interfaccia accesa · V DC | U6.12 | U6.13 | 4,75–5,25 V. Fermarsi se fuori soglia e verificare U6/carico. |
| Uscita spuria | Interfaccia accesa · V DC | J2.2 | J2.1, con 100 kΩ di prova fra i due | −0,10…+0,10 V con simulatore scollegato. Prova prima con JP1 aperto, poi con JP1 chiuso a banco. Se fuori range, cercare iniezione o cablaggio errato. Rimuovere la resistenza di prova. |
| Trigger e reset a riposo | Interfaccia accesa · V DC | J4.2 | U4.2, U4.3 e U4.13 singolarmente | Dopo 1 s U4.2 e U4.13 ≤0,30 V, U4.3 vicino a V5_IF. Altrimenti verifica R8/R9, U7 e C2. |
| Foto-RX, DATA alta | Tutto acceso, JP1 aperto, simulatore alza DATA tramite 5,6 kΩ · V DC | J3.1 | J3.2 | 2,75–3,60 V. Se bassa, controlla D1, Q3, U2 e pull-up. Con nero su J2.2 misura SENSE, circa 1,65 V. |
| Foto-RX, DATA bassa | Tutto acceso, JP1 aperto. Driver open-drain sul **solo simulatore** · V DC | J3.1 | J3.2 | 0–0,55 V. Se alta controlla Q3, U2 e R20. Misura la caduta di R20 con nero su R20.2 e rosso su R20.1. Attesi 5,48–9,47 mA dividendo la caduta per R20. |
| Soglie di RX | Tutto acceso, simulatore regolabile e limitato · V DC/scope | J2.2 | J2.1, osserva RX con strumento isolato | Entrambe le soglie fra 2,25 e 3,25 V. Soglia in salita maggiore di quella in discesa. Altrimenti verifica R11–R16 e U5. |

Servono una sorgente 5 V da banco, un resistore 5,6 kΩ 1%, un oscilloscopio per ampiezze e tempi e una cattura UART 8N2. Per acquisire simultaneamente i due domini usa ingressi realmente isolati o una sonda differenziale idonea. Due sonde convenzionali sullo stesso oscilloscopio solitamente condividono la massa. A banco puoi misurare un dominio per volta. Sulla stufa reale usa soltanto strumentazione idonea allo scenario concordato con il tecnico.

## 3. Simulatore e UART

1. Installa il firmware via USB mentre J1 è staccato e JP1 aperto. Poi alimenta J4 e Pill tramite il pigtail e integra Home Assistant. Da ESPHome CLI, `esphome run stufa-micronova.yaml --device COMx` carica la configurazione con segreti reali. Usa la procedura bootloader indicata nella [scheda ESPHome del Pill](https://devices.esphome.io/devices/shelly-the-pill/). Conserva il firmware originale se ti serve ripristinarlo.
2. Allestisci la DATA simulata su J2 senza stufa: negativo della sorgente flottante a J2.2, positivo a J2.1 attraverso 5,6 kΩ 1%. Per simulare le risposte usa UART open-drain, oppure USB-TTL a livelli 5 V con RX tollerante a 5 V, TX alto prossimo a 5 V e diodo BAT46 con anodo a J2.1 e catodo verso TX dell’adattatore. RX va a J2.1, GND a J2.2. Se il PC è sul lato J2, alimenta Pill via adattatore separato e disconnetti altri strumenti che uniscono le masse. Usa 1200 8N2, senza eco software.
3. Spegni tutte le sorgenti e inserisci JP1 per il test TX. Riaccendi solo il banco. A 5,25 V e pull-up 5,6 kΩ, controlla con nero/massa J2.2 e rosso/sonda J2.1. DATA alta ≥4,5 V, bassa ≤0,75 V, picco di corrente `(Vopen−Vlow)/Rpull ≤1 mA`, tutta la forma d’onda entro −0,3…5,5 V. Con nero su J3.1 e sonda su J3.2 verifica RX alta ≥2,75 V, bassa ≤0,55 V e attraversamento della soglia entro 150 µs. Decodifica 8N2 pulita e periodo bit 833 µs ±2% su DATA. Fermati se una soglia fallisce.
4. Prova almeno dieci avvii fra accensione, scollegamenti USB, reset, bootloader, OTA, disarmo e caduta Wi-Fi/API. A diagnostica disarmata, massa J2.2 e sonda J2.1 devono evidenziare DATA sempre alta, senza impulsi sotto 3,25 V. Massa J4.2 e sonda U4.13 devono misurare la finestra **27–42 ms** durante il trigger esplicito. Un frame già in trasmissione al disarmo può finire. Verifica assenza di nuovi frame dopo riconnessione senza riarmo.
5. Solo sul simulatore, simula un corto C–E di U1 inserendo a circuito spento un ponte fra U1.3/D17 e U1.4/C17. Con JP1 chiuso, massa J2.2 e sonda J2.1, un trigger può portare DATA bassa per una sola finestra e deve rilasciarla entro 45 ms anche tenendo il trigger alto. Se forzi gli ingressi con un generatore, scollega Pill e resta entro 0–3,3 V rispetto a GND_P. Rimuovi il ponte di U1 a circuito spento e ripeti con un ponte fra U3.3/K17 e U3.4/J17. Con U1 normale e TX inattiva la linea resta alta. Ripristina il cablaggio e ricontrolla. Con JP1 aperto verifica che ciascuno dei due corti simulati separatamente lasci DATA alta.
6. Avvia la diagnostica base. La prima richiesta è `00 21`. Immetti dopo il frame, per esempio dopo 40–80 ms, `21 00` e verifica «Spenta» e «Risposta valida». Con `25 04` atteso «Lavoro». Ripeti con checksum errato, nessuna risposta, dati tardivi, byte extra, eco corrotta e bus occupato. Il dato va a sconosciuto, il bus basso non produce frame. In profilo esteso verifica anche valori nei limiti e fuori range.

## 4. Stufa reale, prima passiva

Serve una conferma OEM/tecnico che la DB9 sia una porta esterna a bassissima tensione, adeguatamente isolata dalla rete, con 7 riferimento, 8 linea bidirezionale e TX a collettore aperto ammessa. La tensione DC fra 8 e 7 non dimostra isolamento da rete, carcassa o terra. Natura della porta, modo comune e misure verso terra si valutano con il tecnico e strumentazione adatta. Evita misure interne con rete presente.

| Prova | Alimentazione · strumento | Nero | Rosso | Esito e correzione |
|---|---|---|---|---|
| Mappa breakout | Stufa fredda e disalimentata, breakout separato · Ω | Terminale J1.7, poi J1.8 e J1.3 | Contatto omonimo sul frontale maschio | Continuità verso il pin esatto, circuito aperto verso gli altri. Fermarsi se serigrafia e numeri non concordano. |
| Pinout e riposo | Stufa in standby, nessun controller, breakout protetto · V DC ad alta impedenza | DB9.7 | DB9.8 e poi DB9.3 | 8 stabile a 4,5–5,25 V a riposo. 3 circa 16 V come riscontro, lasciato libero. Se diverso, verificare numeri e revisione. |
| Carico equivalente, solo se consentito dall’OEM | Stufa in standby, nessun controller · V DC ad alta impedenza | DB9.7 | DB9.8 | Con carico 100 kΩ 1% fra 8/7 misura Vload. Cambia configurazione solo a stufa fredda, spina staccata. Stima `Rth ≈ (100 kΩ ∥ R_DMM)·(Vopen/Vload−1)`. Per questo progetto serve `Rth ≥5,6 kΩ` o specifica equivalente che dimostri ≤1 mA e compatibilità del LOW. Considera l’incertezza dello strumento vicino al limite. Una DATA push-pull esclude la TX di questo progetto. |
| Carico passivo del modulo | Stufa in standby, modulo con **JP1 aperto**, prove USB off/on · V DC | J2.2 | J2.1 | Confronta con Vopen. Calo stimato `Vopen·Rth/(Rth+300 kΩ)`, circa 0,09 V a 5,6 kΩ. Riposo operativo ≥4,5 V. Console funzionante. Fermarsi se il calo o il comportamento sono inattesi. |

## 5. Stufa reale, letture sorvegliate

1. Dopo i test passivi spegni normalmente, aspetta il raffreddamento e stacca rete e USB. Inserisci JP1. Predisponi un modo per spegnere il modulo USB senza toccare la DB9 o interrompere la rete alla stufa.
2. Accendi stufa in standby e poi modulo. Verifica assenza di attività a diagnostica disarmata. Avvia la diagnostica base, verifica eco, checksum, livelli e stato 0 con stufa spenta. Usa solo strumentazione flottante/differenziale ammessa dal tecnico.
3. Sorveglia un ciclo comandato a mano e uno spegnimento normale. Confronta transizioni, raffreddamento, console e comunicazione. In caso di anomalia disarma la diagnostica e spegni l’alimentazione USB. Lascia finire il raffreddamento prima di staccare il cablaggio o rimuovere JP1.
4. In profilo esteso confronta ambiente e fumi con le indicazioni della stufa e un riferimento esterno se disponibile. Cambia **una sola** regolazione per volta dalla console e verifica potenza/setpoint, poi ripristina il valore a mano. Non indurre allarmi.
5. Misura la temperatura dell’aria interna al contenitore durante un normale ciclo. Richiesti 0–40 °C per Pill/add-on, con margine pratico preferibilmente sotto 35 °C. Verifica tenuta dei cavi e segnale Wi-Fi.

Registra data, esemplare, strumenti, V5_IF, V5_ISO, Vopen, Vload, condizioni di riposo, livelli, tempi e pacchetti. Nessuna misura del protocollo è stata eseguita sul dispositivo reale durante la preparazione di questo progetto.
