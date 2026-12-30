# Rischi e punti aperti

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](../hardware/tre-fili/wiring.md).

| Condizione | Effetto previsto e limite |
|---|---|
| Porta verso rete o modo comune sconosciuto | Un PC817 e un convertitore isolati non certificano una scheda millefori e un contenitore PETG come barriera di rete. Questo modulo richiede una porta a bassissima tensione classificata. Finché manca la conferma resta un progetto da banco. |
| Differenza di potenziale fra le masse | La revisione A interrompe il percorso galvanico fra GND_P e GND_S. Restano accoppiamento capacitivo, distanze e qualità dei componenti, connettori e cablaggio. Nessun ponte tramite schermo o carcassa. |
| USB collegata al PC | La massa del PC può essere a terra. Un cavo aggiuntivo, un analizzatore o un oscilloscopio possono cortocircuitare la barriera. Flash iniziale e debug USB si fanno senza stufa. Nell’impianto usare l’alimentatore USB previsto. |
| Stufa accesa, modulo spento | U1 e U3 senza LED rimangono aperti in condizioni ordinarie. R11–R13 costituiscono un piccolo carico anche a modulo spento. Verificare tensione e console con USB accesa e spenta. |
| Modulo acceso, stufa senza rete | U6 alimenta solo il ricevitore isolato. Il ramo TX può solo assorbire e il comparatore presenta il partitore passivo con piccole correnti di bias. Misurare tensione spuria con fixture. Nessun contributo di +5 V alla porta per alimentarla. |
| Stuck alto di TX, MCU bloccato, U1 C–E corto | U3 delimita la durata dell’abbassamento per singolo trigger. Un abbassamento prolungato può comunque risultare in frame errati. Un MCU che produce ripetutamente fronti validi può aprire altre finestre. |
| U3 C–E corto o U4 Q alto | L’abilitazione temporale è persa. U1 rimane comandato e a riposo dovrebbe essere spento. JP1 rimosso impedisce trasmissione tramite il ramo previsto. |
| U6 spento o RX aperta con Pill e TX alimentati | L’ingresso del Pill può apparire in riposo alto. Se la diagnostica è armata, il nodo può ancora inviare una lettura. La mancanza dell’eco causa errore di comunicazione. |
| Resistenza guasta o ponte di stagno | R11 e R12 ridondano la limitazione del ramo comparatore. Un ponte DATA–GND_S direttamente sul morsetto o sul cavo può incidere sulla comunicazione. La topologia non garantisce tolleranza a ogni guasto singolo del cablaggio. |
| DB9 specchiata, pin 3 cablato, ESD | R1 e partitore limitano alcuni guasti. Un errore può danneggiare la centralina. Verificare il breakout a freddo e proteggere meccanicamente J1 e i collegamenti non usati. |
| OTA, stallo rete, reboot | Boot sempre disarmato. OTA e perdita dell’unico client API sottoscritto disarmano. Connessioni TCP guaste possono essere rilevate con ritardo. La logica nativa della stufa decide l’azione, inclusa la gestione del blackout descritta dall’OEM. |
| RX di sola eco o risposte ambigue | Firmware richiede eco, checksum, lunghezza e finestra. Lo stesso esito può essere prodotto da altre sorgenti del bus. La corrispondenza con display e mappa OEM è necessaria. |
| Avvio remoto e allarmi | Il driver non include scritture. Una revisione con comandi richiederebbe verifica OEM e collaudo su banco. Ricavare l’allarme dallo stato è una funzione diagnostica, con la console come riferimento. |

La revisione A lascia PIN3 e guscio DB9 liberi e non impiega i registri di fabbrica, calibrazione o protezione. La modalità di spegnimento e raffreddamento è gestita dalla stufa. Togliere alimentazione alla stufa durante la combustione non è il metodo per isolare il modulo. Per sospendere il controller durante la combustione togliere soltanto la sua alimentazione USB.
