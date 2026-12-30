# Archivio delle revisioni

[← Wi-Fire](../README.md) · [Montaggio a tre fili](../hardware/tre-fili/wiring.md)

Le revisioni qui sotto hanno circuiti RX, procedure e profili distinti. Le istruzioni per la porta a due fili e lo schema KiCad iniziale si riferiscono ai prototipi storici. Segui una sola revisione dall’inizio alla fine.


**Horus Vertigo 12.0 · release 1.2.0.** Usare [firmware/wi-fire.yaml](../firmware/wi-fire.yaml) con la [millefori a tre fili](../hardware/tre-fili/wiring.md). Home Assistant mostra stato, temperature, potenza impostata e setpoint. Le schede diagnostiche aggiungono giri estrattore, tempo coclea, crono e tarature in sola lettura. Le azioni manuali comprendono ON da *Spenta*, OFF da *Lavoro* e regolazione di potenza e setpoint da *Spenta* o *Lavoro*, con rilettura di riscontro. [Dashboard e installazione](../homeassistant/README.md) · [Mappa registri](../docs/protocol.md) · [Collaudo ON/OFF](../docs/collaudo-ciclo-nativo.md)

**RX a tre fili per la PN100_A01 in prova** · [Tavola fronte/retro e cavo DB9](../hardware/tre-fili/perfboard.png) · [Collegamenti e collaudo](../hardware/tre-fili/wiring.md) · [Firmware di sola lettura](../firmware/stufa-micronova-tre-fili.yaml). La scheda saldata ha superato l’eco a 1200 baud, 8N2, 10 volte su 10. Sulla stufa hanno risposto tutti e cinque i registri del profilo esteso. **Potenza 2** e **setpoint 24,0 °C** corrispondono alla console. [Log del ciclo finale](../docs/tre-fili-setpoint-lettura.log)

**Progetto da montare con la distinta minima** · [Rev C, controller e prova UART sulla stessa millefori 4 × 6 cm](../docs/rev-c-minima.md). La scheda usa due PC817C. I valori equivalenti collaudati sono R3 = 100 kΩ e R4 = 25,5 kΩ. La millefori ha passato l’eco a 1200 baud sul simulatore e la prova statica TX. Serve ancora qualificare la porta della N100 reale.

**Simulatore precedente dedicato** · [Tavola di banco separata](../hardware/banco-uart/wiring.md) e [misure statiche già effettuate](../docs/prova-distinta-iniziale.md). Per un unico montaggio usa la guida Rev C.

**Revisione B compatta** · [Millefori, firmware e case con DB9 separato](../docs/rev-b-compatta.md). Include un temporizzatore e un supervisore per limitare la trasmissione. Restano la qualifica di TX e la verifica della DB9 reale.

**Revisione A · prototipo diagnostico da qualificare.** Il progetto è assemblabile e collaudabile a banco. Per collegarlo alla PN100_A01 servono la conferma elettrica della porta e le prove di [collaudo](../docs/testing.md). La prima prova sulla stufa è passiva, con JP1 aperto. Accensione, spegnimento e regolazioni si eseguono dalla console della stufa.

### Architettura

Il Pill usa una UART hardware a 1200 baud, 8N2. L’interfaccia ha due domini separati, `GND_P` lato USB e `GND_S` lato DB9. U6 alimenta il ricevitore sul lato flottante. U2 riporta la DATA al Pill. U1 e U3 sono in serie per portare DATA a livello basso soltanto durante una finestra hardware di trasmissione. Il ponticello JP1 viene consegnato aperto. Il lato DB9 vede un ingresso da circa 300 kΩ e un’uscita a collettore aperto. Un’unica sorgente USB 5 V alimenta Pill e interfaccia con una derivazione esterna.

Il firmware parte disarmato. La diagnostica base viene avviata a mano e legge solo lo stato. Il profilo esteso aggiunge due temperature, potenza impostata e setpoint. La perdita della connessione API interrogante disarma le letture. I sensori segnalano valori sconosciuti quando il relativo scambio fallisce. La dashboard mostra gli allarmi riconoscibili dallo stato, con la console locale come riferimento.

### File

| Percorso | Contenuto |
|---|---|
| [hardware/schematic.kicad_sch](../hardware/schematic.kicad_sch) | Schema KiCad con libreria locale |
| [hardware/schematic.pdf](../hardware/schematic.pdf) · [SVG](../hardware/schematic.svg) | Esportazioni vettoriali dello schema |
| [hardware/wiring.md](../hardware/wiring.md) · [perfboard.svg](../hardware/perfboard.svg) | Cablaggio numerato e viste della millefori |
| [hardware/bom.csv](../hardware/bom.csv) · [calculations.md](../hardware/calculations.md) | Distinta e dimensionamento |
| [firmware/stufa-micronova.yaml](../firmware/stufa-micronova.yaml) · [micronova_readonly.h](../firmware/micronova_readonly.h) | Configurazione ESPHome e driver di lettura |
| [homeassistant/dashboard.yaml](../homeassistant/dashboard.yaml) | Dashboard locale |
| [enclosure/](../enclosure/) | Modello parametrico e prototipi di stampa |
| [docs/assembly.md](../docs/assembly.md) · [testing.md](../docs/testing.md) · [risks.md](../docs/risks.md) | Montaggio, collaudo, limiti e rischi |
| [docs/sources.md](../docs/sources.md) · [protocol.md](../docs/protocol.md) | Ricostruzione delle fonti e mappa dei registri |
| [docs/validation.md](../docs/validation.md) | Risultati e log del collaudo digitale |

### Ordine di lavoro

1. Verifica pinout, natura a bassissima tensione della porta e compatibilità con collettore aperto per il modello della stufa e la PN100_A01.
2. Assembla con la DB9 scollegata e JP1 aperto. Supera le verifiche di continuità e alimentazione.
3. Carica ESPHome via USB con stufa scollegata. Verifica UART, finestra TX, guasti simulati e timeout con un simulatore a 5 V isolato.
4. Collega alla DB9 con stufa fredda e staccata dalla rete. Fai prima le misure ad alta impedenza con JP1 aperto.
5. Dopo la validazione passiva e dei livelli, inserisci JP1 a stufa nuovamente fredda e disalimentata. Avvia soltanto la diagnostica base. Confronta gli stati con la console.
6. Abilita il profilo esteso dopo il confronto dei registri. Mantieni il comando della stufa sulla console.

Applica i criteri quantitativi e le condizioni di arresto del [protocollo di collaudo](../docs/testing.md). Prima di usare un nuovo dispositivo o firmware ripeti le prove a banco.
