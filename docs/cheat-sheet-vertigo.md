# Cheat sheet Wi-Fire · Horus Vertigo 12.0

Centralina **Micronova N100 PN100_A01**, display a tre pulsanti, firmware Wi-Fire **1.1.1**. Le osservazioni del 4 dicembre 2026 provengono dal display della stufa e da una sessione seriale in sola lettura. `00:xx` indica l’area RAM e `20:xx` l’area EEPROM. Tutti gli indirizzi sono esadecimali. `PRxx` identifica una voce del menu tecnico Micronova. [Mappa Wi-Fire e riscontri precedenti](protocol.md)

La sessione ha letto **256/256 celle EEPROM da `20:00` a `20:FF`**, con risposte valide, e ha prodotto **11 campioni RAM** a P4 impostata. Il profilo EEPROM temporaneo è stato caricato sul Pill durante la pulizia finale, dopo autorizzazione. Il primo tentativo ha ricevuto 15/16 valori via API della prima pagina perché l’ultima cella e il messaggio di fine arrivavano nella stessa pubblicazione ESPHome. La build corretta li invia insieme nello stesso messaggio. Al termine è stato ripristinato Wi-Fire 1.1.1 e verificato il ritorno della telemetria seriale. Le richieste sulla stufa sono state di sola lettura. [Dump EEPROM](vertigo-eeprom-lettura.log) · [Profilo diagnostico](../firmware/collaudo-mappa-eeprom.yaml) · [Compilazione](collaudo-mappa-eeprom-build.log) · [Prova su bus simulato](collaudo-mappa-eeprom-host.log) · [Acquisizione reale e ripristino](collaudo-mappa-eeprom-live.log)

## Registri verificati sulla Vertigo

| Voce | Registro | Conversione o riscontro |
|---|---|---|
| Stato operativo | RAM `00:21` | `0` spenta, `1` avvio, `2` carica pellet, `3` accensione, `4` lavoro, `5` pulizia braciere, `6` pulizia finale. Il ciclo P4 ha restituito `4` durante il lavoro. |
| Accensione e spegnimento | RAM `00:E8` | Comandi nativi `0x55` e `0xAA` già collaudati con un ciclo per ciascun comando. A riposo `0x08` nei cicli osservati. |
| Potenza impostata | EEPROM `20:7F` | Valore 1–5. `4` durante l’acquisizione e P4 sul display. |
| Setpoint ambiente | EEPROM `20:7D` | Byte ÷ 2. `46` = 23 °C. |
| Temperatura ambiente | RAM `00:01` | Byte ÷ 2. `45–46` = 22,5–23 °C nell’acquisizione. |
| Temperatura fumi | RAM `00:5A` | 1 °C per unità. M7 e seriale nello stesso periodo hanno mostrato sia 157 °C sia 147 °C. |
| Temperatura fumi secondaria | RAM `00:02` | Byte + 30 °C nella fascia osservata. Le richieste sequenziali spiegano possibili differenze durante la discesa della temperatura. |
| Potenza effettiva | RAM `00:34` | Riscontri stabili `4` a P2, `8` a P3 e `12` a P4. Con P4 impostata sono apparsi anche valori intermedi. La conversione e la relazione con la modulazione fra i livelli restano da precisare. |
| Allarme attivo | RAM `00:33` | `16` (0x10) con stato 9 e display **AL6 – Mancano pellet**. Dopo P3 il registro torna a zero prima che lo stato diventi 6. [Traccia del riarmo](allarme-al6.md) |

## M7 · Stato dinamico

| Voce del display | Primo riscontro | Secondo riscontro | Registro sulla Vertigo |
|---|---:|---:|---|
| Coclea | 1,2 s | 0,9 s | RAM `00:0D`, **probabile** in decimi di secondo. `9` e `10` nel nuovo log. Nelle prove stabili precedenti `8` a P2 e `10` a P3. |
| Velocità estrattore | 2.240 giri/min | 2.110 giri/min | RAM `00:42`, **riscontro positivo** con `10 × byte + 250`. `00:37` varia insieme a `00:42`, con ruolo da identificare. |
| Timer M7 | 22 min | `0.2′` come trascritto | Registro e dettaglio del formato da identificare. Il contatore CPU `00:00` descritto su altre schede ha una funzione diversa. |
| Temperatura fumi | 157 °C | 147 °C | RAM `00:5A`, riscontrata. |
| Stato termostato | `tOff` | — | Registro da identificare. `00:A5` è rimasto a `32` nella fase di lavoro osservata. |

Le due istantanee del display si riferiscono a P4 impostata. La prima precede il campionamento, la seconda è nella fascia in cui Wi-Fire ha registrato **147 °C**. Il display scorre i valori e il firmware interroga gli indirizzi in sequenza. Nelle tre righe con 147 °C, `00:37` vale `181`, `187`, `183`, `00:42` vale `180`, `186`, `186` e `00:0D` vale `10`, `10`, `9`. La corrispondenza del tempo coclea a 0,9 s e del grezzo `9` rafforza l’ipotesi byte ÷ 10. Gli estremi M8 0,6 s e 1,4 s e i campioni a P2/P3 sono coerenti con questa scala. Il valore `12` associato a 1,2 s resta da rilevare in contemporanea. [Traccia P4](analisi-combustione-p4-display.log) · [Confronto P2/P3](protocol.md#confronto-p3--p2--p3)

Per l’estrattore la scala **`10 × byte + 250`** trova riscontro indipendente nelle tarature lette dalla EEPROM Vertigo. A 147 °C, `00:42 = 186` dà **2.110 giri/min**, come sul display. Alla stessa temperatura, i valori di `00:37` danno 2.060, 2.120 e 2.080 giri/min con la stessa scala. Il valore di 2.240 giri/min precede il log e manca il grezzo corrispondente. In **11 campioni a stufa spenta**, `00:42 = 0`, `00:37 = 0` e `00:0D = 0`. In quello stato il firmware mostra 0 giri/min. Rimane da distinguere il ruolo di `00:37` e se `00:42` rappresenti il regime misurato o di riferimento della centralina. [Campioni a stufa spenta](telemetria-vertigo-spenta.log) · [Manuale Vertigo M7](https://www.manualslib.fr/manual/1241304/Horus-Vertigo-12-0.html?page=21) · [Misure sulla Stylefuego N100](https://github.com/fabrizioromanelli/Pellet-Stove-Control/blob/master/docs/other_micronova_boards.md#micronova-n100-with-a-different-register-map)

## M2 e M5 · Crono e cicalino

| Voce | Valore sul display | EEPROM Vertigo e riscontro |
|---|---|---|
| Crono generale | ON | `20:4C` = `1`. L’indirizzo coincide con otto profili pubblici Agua. |
| Crono giorno | ON | `20:47` = `1`, candidato forte immediatamente prima dei quattro orari. |
| Giorno Start 1 | 04:50 | `20:48` = `29` (`0x1D`), byte × 10 minuti. |
| Giorno Stop 1 | 08:20 | `20:49` = `50` (`0x32`), byte × 10 minuti. |
| Giorno Start 2 | 18:30 | `20:4A` = `111` (`0x6F`), byte × 10 minuti. |
| Giorno Stop 2 | 21:30 | `20:4B` = `129` (`0x81`), byte × 10 minuti. |
| Crono settimanale | OFF | `20:50` = `0`. L’indirizzo coincide con otto profili pubblici Agua. |
| Settimanale PRG1 | Tutti i giorni OFF | `20:51–59`: due byte `144` seguiti da sette `0`. Il profilo Agua li associa a start, stop e lunedì–domenica. |
| Settimanale PRG2 | Tutti i giorni OFF | `20:5A–62`: stessa struttura verificata nei profili Agua e nel dump. |
| Settimanale PRG3 | Tutti i giorni OFF | `20:63–6B`: stessa struttura verificata nei profili Agua e nel dump. |
| Settimanale PRG4 | Tutti i giorni OFF | `20:6C–74`: stessa struttura verificata nei profili Agua e nel dump. |
| Crono weekend | OFF | `20:42` = `0`, candidato forte immediatamente prima dei quattro orari. |
| Weekend Start 1, Stop 1, Start 2, Stop 2 | Tutti OFF | `20:43–46` = `144, 144, 144, 144`, blocco candidato. `144` equivale a 24 ore nella scala oraria e corrisponde al valore atteso per OFF. |
| Cicalino | ON | `20:4E` = `1`, candidato debole nel blocco delle opzioni. Una sola istantanea con flag ON lascia più indirizzi compatibili. |

La sequenza `29, 50, 111, 129` corrisponde a tutti e quattro gli orari attivi letti dal display. Il confronto dei 28 JSON pubblici Agua ha trovato otto profili con tutti i **38 indirizzi** del blocco settimanale e dei due flag generale e settimanale. Sono Alfaplam, App Ô Bien, Bronpi, Eva Calòr, Klover, Klover Home Water, Nordic Fire Boiler e Ravelli Canalization. Nel profilo Bronpi coincidono anche RAM `0x01`, `0x02`, `0x21`, `0x33`, `0x34`, `0xE8` ed EEPROM `0x7D`, `0x7F`. Bronpi usa `byte ÷ 2` per il setpoint e `byte + 30` per la seconda lettura dei fumi. I JSON citati non coprono il blocco giornaliero delle due fasce `20:48–4B` o le tarature M8 della Horus. L’assegnazione dei flag giorno e weekend, del cicalino e dei singoli giorni della settimana resta da verificare direttamente sulla Vertigo con valori diversi. [Dump della Vertigo](vertigo-eeprom-lettura.log) · [Fixture Agua](https://github.com/vincentwolsink/home_assistant_micronova_agua_iot/tree/9698ce2c2383cc5288aa26e5a4a00c1cdee08be/fixtures) · [Profilo Bronpi](https://github.com/vincentwolsink/home_assistant_micronova_agua_iot/blob/9698ce2c2383cc5288aa26e5a4a00c1cdee08be/fixtures/bronpi.json) · [Manuale Vertigo](https://www.manualslib.fr/manual/1241304/Horus-Vertigo-12-0.html)

## M1 e contatori · Riscontri aggiuntivi

| Voce | EEPROM Vertigo | Decodifica e riscontro |
|---|---|---|
| Orologio memorizzato | `20:F8–FD` = `05 21 39 04 12 26` in esadecimale | Giorno settimana `5` (venerdì), ore e minuti `21:39`, data `04/12/2026`. Il BCD e gli indirizzi coincidono con L’Asolana. L’ora è coerente con la sessione. Il registro dell’orologio corrente in RAM resta da verificare. |
| Ore totali | `20:EA–EB` = `159,29` | Candidato `7.583 h` in little endian, con indirizzi da Extraflame. Da confrontare con il contatore sul display. |
| Numero avvii | `20:EE–EF` = `2,8` | Candidato `2.050` in little endian, con indirizzi da Extraflame. Da confrontare con la console se disponibile. |

[Dump EEPROM](vertigo-eeprom-lettura.log) · [Orologio su L’Asolana](https://github.com/eni23/micronova-controller#known-locations) · [Contatori Extraflame](https://github.com/Isno-Open/OpenXtraflame/blob/main/docs/REGISTRES.md#registres-eeprom-82)

## M8 · Tarature lette dal display e dalla EEPROM

Codici PR associati per nome e ordine nel manuale N100. Il blocco contiguo `20:00–19` coincide con le prime **26 voci** del display, comprese tutte le cinque voci immediatamente dopo «Aria P5». La mappa EEPROM esterna raccolta da eni23 assegna posizioni e, in alcuni casi, scale diverse. [Dump della Vertigo](vertigo-eeprom-lettura.log) · [Mappa di confronto](https://github.com/eni23/micronova-controller/blob/master/doc/stove-locations.md#eprom-locations) · [N100, parametri principali](https://www.sercatec.com/wp-content/uploads/2021/10/14710009_14710025.pdf#page=72) · [N100, altri parametri](https://www.sercatec.com/wp-content/uploads/2021/10/14710009_14710025.pdf#page=74)

La tabella conserva il rilevamento iniziale. Il 4 dicembre 2026, a stufa spenta e su richiesta dell’utente, **Aria P1 è passata da 220 a 190 V** (`20:13`, da `32` a `26`). **Aria P5 è stata riletta a 225 V** (`20:14 = 33`). L’impostazione iniziale di 220 V è documentata nel dump. La temperatura del getto con il nuovo valore resta da osservare a P2. [Log della scrittura e rilettura](regola-aria-p1-vertigo-live.log) · [Test del profilo temporaneo](regola-aria-p1-vertigo-host.log)

| Display | Valore | Codice di riferimento | EEPROM Vertigo, byte e conversione |
|---|---:|---|---|
| Time out | 18 min | PR01 | `20:00` = 18, diretta |
| Minuti avvio | 4 min | PR02 | `20:01` = 4, diretta |
| Cadenza pulizia | 25 min | PR03 | `20:02` = 25, diretta |
| Coclea accende | 0,8 s | PR04 | `20:03` = 8, ÷ 10 |
| Coclea avvio | 0,8 s | PR05 | `20:04` = 8, ÷ 10 |
| Coclea P1 | 0,6 s | PR06 | `20:05` = 6, ÷ 10 |
| Coclea P5 | 1,4 s | PR07 | `20:06` = 14, ÷ 10 |
| Aspira pulizia finale | 2.800 giri/min | PR08, riscontro per ordine e valore | `20:07` = 255, × 10 + 250 |
| Coclea pulizia | 0,9 s | PR09 | `20:08` = 9, ÷ 10 |
| Soglia off | 50 °C | PR10 | `20:09` = 20, + 30 |
| Ritardo allarmi | 30 s | PR11 | `20:0A` = 30, diretta |
| Durata pulizia | 90 s | PR12 | `20:0B` = 90, diretta |
| Soglia minima | 51 °C | PR13 | `20:0C` = 21, + 30 |
| Soglia massima | 250 °C | PR14 | `20:0D` = 220, + 30 |
| Soglia ventola | 70 °C | PR15 | `20:0E` = 40, + 30 |
| Aspira accende | 1.100 giri/min | PR16 | `20:0F` = 85, × 10 + 250 |
| Aspira avvio | 1.200 giri/min | PR17 | `20:10` = 95, × 10 + 250 |
| Aspira P1 | 1.600 giri/min | PR18 | `20:11` = 135, × 10 + 250 |
| Aspira P5 | 2.400 giri/min | PR19 | `20:12` = 215, × 10 + 250 |
| Aria P1 | 220 V | PR20, ventilatore ambiente | `20:13` = 32, × 5 + 60 |
| Aria P5 | 225 V | PR21, ventilatore ambiente | `20:14` = 33, × 5 + 60 |
| Pulizia iniziale | 40 s | PR33 nella famiglia I023, candidato sulla Vertigo | `20:15` = 40, diretta |
| Tempo preriscaldo | 120 s | PR34 nella famiglia I023, candidato sulla Vertigo | `20:16` = 120, diretta |
| Vel. fumi pulizia iniziale | 2.800 giri/min | PR35 nella famiglia I023, candidato sulla Vertigo | `20:17` = 255, × 10 + 250 |
| Vel. fumi preriscaldo | 850 giri/min | PR36 nella famiglia I023, candidato sulla Vertigo | `20:18` = 60, × 10 + 250 |
| Vel. fumi attesa | 1.200 giri/min | PR37 nella famiglia I023, candidato sulla Vertigo | `20:19` = 95, × 10 + 250 |
| Blocco riaccensione | 2 min | PR38 | `20:25` = 2, diretta |
| Aspiratore min spent | 2 min | PR39 | `20:26` = 2, diretta |
| Precarica accensione | 55 s | PR40. Il manuale N100 stampa minuti, il display e il manuale I023 riportano secondi | `20:27` = 55, diretta |
| Attesa fiamma | 255 s | PR41 | `20:28` = 255, diretta |
| Aspira precarica | 1.300 giri/min | PR42 | `20:29` = 105, × 10 + 250 |
| Delta auto | 2,0 °C | PR43 | `20:2A` = 4, ÷ 2 |
| Ritardo auto | 5 min | PR44 | `20:2B` = 5, diretta |
| Cambio potenza | 3 s | PR45 | `20:2C` = 3, diretta |
| Abilita remoto | ON | PR46 | `20:2D` = 1, ON |
| Abilita blocco tasti | OFF | PR47 | `20:2E` = 0, OFF |
| Black out | 10 s | PR48 | `20:2F` = 10, diretta |
| Ore service | 2.000 h | Voce dopo il blackout anche nel manuale Karmek One | `20:30` = 175, candidato con × 10 + 250. Abbiamo un solo punto per la scala. |

Le 11 voci fra blocco riaccensione e blackout corrispondono al blocco contiguo `20:25–2F`. La cella successiva `20:30` è candidata per la soglia «Ore service», con un riscontro in base all’ordine e a una conversione già osservata altrove nella stessa mappa. Per le cinque voci iniziali successive ad «Aria P5» i codici di riferimento vengono dal [manuale della famiglia I023, PR33–37](https://www.sercatec.com/wp-content/uploads/2021/10/MANUAL-AIRE-LCD.pdf#page=37). Per l’unità della precarica il [manuale I023 idro, PR40](https://www.sercatec.com/wp-content/uploads/2021/10/MANUAL-VERDION-HIDRO.pdf#page=39) è coerente con i secondi trascritti dalla Vertigo. Per il significato della soglia «Ore service» si veda il [manuale tecnico Karmek One](https://www.rodriguezclimason.com/wp-content/uploads/simple-file-list/karmek-one-autolimpieza.pdf#page=50).

Il campione a P4 impostata presenta temperatura ambiente vicina al setpoint di 23 °C. M7 e la RAM mostrano che lo stato *Lavoro* comprende andamenti diversi di coclea ed estrattore a potenza impostata costante. Questo è compatibile con una regolazione in corso, con la causa esatta da verificare. Nel manuale N100 «Tipo pellet» modifica il periodo della coclea mentre il suo tempo ON resta identico, perciò il valore in secondi di M7 da solo non dà la portata di pellet. Per correlare l’annerimento del vetro servono i valori nel momento in cui compare la fiamma lenta. [Manuale N100, Tipo pellet](https://www.sercatec.com/wp-content/uploads/2021/10/14710009_14710025.pdf#page=58)

## Home Assistant

Wi-Fire 1.2.0 espone i giri estrattore, il tempo coclea, i dati diagnostici grezzi e tre blocchi EEPROM di sola lettura per programmi, orologio, contatori e 37 tarature. La dashboard indica espressamente le voci candidate. Il crono nativo esegue le fasce orarie sulla stufa. [Dashboard Wi-Fire](../homeassistant/README.md)
