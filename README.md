# Wi-Fire

Wi-Fire collega una **Horus Vertigo 12.0** con Micronova N100 e display a tre tasti a Home Assistant. Il controller usa **Shelly The Pill**, ESPHome e una millefori con due optoisolatori. La comunicazione avviene sulla seriale della stufa, nella rete locale.

[Cablaggio a tre fili](hardware/tre-fili/wiring.md) · [Firmware ESPHome](firmware/wi-fire.yaml) · [Dashboard Home Assistant](homeassistant/README.md) · [Case da stampare](enclosure/wi-fire/README.md) · [Registri e misure](docs/cheat-sheet-vertigo.md)

<a href="docs/foto/controller.jpg"><img src="docs/foto/controller.jpg" width="31%" alt="Controller Wi-Fire e DB9 separata"></a>
<a href="docs/foto/interno.jpg"><img src="docs/foto/interno.jpg" width="31%" alt="Millefori e morsettiera del Pill nel contenitore"></a>
<a href="docs/foto/installazione.jpg"><img src="docs/foto/installazione.jpg" width="31%" alt="Controller montato sul retro della stufa"></a>

[Dettaglio della millefori saldata](docs/foto/millefori.jpg) · [Pill esterno](docs/foto/pill.jpg) · [Anteprima del progetto 3D](enclosure/wi-fire/anteprima.png)

## Versioni e collaudi

| Parte | Risultato sul prototipo |
| --- | --- |
| Wi-Fire 1.2.0 | Installato sul Pill. Telemetria, comandi manuali e dashboard con quattro viste. [Riscontro OTA](docs/wi-fire-1.2-ota.log) · [Verifica HA](docs/wi-fire-1.2-ha.log) |
| Wi-Fire 1.2.1 | Compilato in prova. Gli stati di allarme usano descrizioni generiche. Il Pill osservato durante AL6 montava la 1.2.0. |
| Accensione e spegnimento | Verificati in presenza fino a Lavoro e Spenta. [Ciclo completo](docs/collaudo-ciclo-nativo.md) |
| Potenza e setpoint | Regolazioni manuali con controllo dello stato e rilettura. [Protocollo](docs/protocol.md) |
| Allarmi | AL6 confermato sul display con registro allarmi pari a 16. Osservati il riarmo da P3, la pulizia finale e lo spegnimento. [Traccia](docs/allarme-al6.md) |
| Notifiche | Automazione HA e dashboard provate localmente. Installazione e consegna sul telefono da verificare. Il pulsante di lettura chiude l’avviso in HA. Il riarmo della stufa avviene sul pannello. |

## Montaggio del controller

1. Identifica la revisione della tua scheda e verifica il pinout della porta. Sulla Vertigo in prova il collegamento finale usa tre fili. La guida più recente specifica le connessioni e la separazione fra lato stufa e lato USB. [Rischi elettrici](docs/risks.md) · [Cablaggio finale](hardware/tre-fili/wiring.md)
2. Per riprodurre la millefori 60 × 40 mm parti dalla [Rev C](docs/rev-c-minima.md). Scegli una disposizione di base e applica le [modifiche RX a tre fili](hardware/tre-fili/wiring.md) prima del collaudo. [Schema Rev C](hardware/minima/schematic.pdf) · [Distinta di base](hardware/minima/bom.csv)
3. Esegui le prove a banco con il simulatore staccato dalla stufa. Verifica prima il profilo di [sola lettura](firmware/stufa-micronova-tre-fili.yaml). Le misure e i cablaggi si eseguono secondo la guida della revisione montata.
4. Per il montaggio definitivo stampa [base](enclosure/wi-fire/base.stl) e [coperchio](enclosure/wi-fire/coperchio.stl). Il [guscio DB9](enclosure/db9/README.md) resta separato dal controller. I sorgenti OpenSCAD permettono di adattare le quote.

![Layout della basetta a tre fili e collegamenti DB9](hardware/tre-fili/perfboard.png)

## Configurazione locale

Usa ESPHome con ESP-IDF e una chiave API personale. Per la prima configurazione con USB segui la [guida Home Assistant](homeassistant/README.md) a seriale stufa scollegata. Qui sotto trovi i comandi PowerShell per preparare la configurazione.

```powershell
Set-Location firmware
Copy-Item secrets.example.yaml secrets.yaml
```

Inserisci in `secrets.yaml` una chiave API ESPHome di 32 byte in Base64 e i valori Wi-Fi locali. I profili con Improv configurano il Wi-Fi via USB. Controlla il profilo prima della compilazione.

```powershell
esphome config wi-fire.yaml
esphome compile wi-fire.yaml
```

I profili di banco, mappatura e regolazione tecnica in `firmware/` documentano prove specifiche. Alcuni scrivono in EEPROM. Per l’uso quotidiano il punto di ingresso è [wi-fire.yaml](firmware/wi-fire.yaml).

## Archivio di sviluppo

Le sezioni seguenti conservano il progetto iniziale e le decisioni prese nelle revisioni precedenti. Le istruzioni su connettori, ponticelli, alimentazione e segnali dipendono dalla revisione. Per il prototipo in uso fanno fede i riferimenti in alto. I log conservano gli esiti delle prove con dati locali e percorsi personali oscurati. La configurazione privata ESPHome resta sul PC di installazione.

**Horus Vertigo 12.0 · release 1.2.0.** Usare [firmware/wi-fire.yaml](firmware/wi-fire.yaml) con la [millefori a tre fili](hardware/tre-fili/wiring.md). Home Assistant mostra stato, temperature, potenza impostata e setpoint. Le schede diagnostiche aggiungono giri estrattore, tempo coclea, crono e tarature in sola lettura. Le azioni manuali comprendono ON da *Spenta*, OFF da *Lavoro* e regolazione di potenza e setpoint da *Spenta* o *Lavoro*, con rilettura di riscontro. [Dashboard e installazione](homeassistant/README.md) · [Mappa registri](docs/protocol.md) · [Collaudo ON/OFF](docs/collaudo-ciclo-nativo.md)

**RX a tre fili per la PN100_A01 in prova** · [Tavola fronte/retro e cavo DB9](hardware/tre-fili/perfboard.png) · [Collegamenti e collaudo](hardware/tre-fili/wiring.md) · [Firmware di sola lettura](firmware/stufa-micronova-tre-fili.yaml). La scheda saldata ha superato l’eco a 1200 baud, 8N2, 10 volte su 10. Sulla stufa hanno risposto tutti e cinque i registri del profilo esteso. **Potenza 2** e **setpoint 24,0 °C** corrispondono alla console. [Log del ciclo finale](docs/tre-fili-setpoint-lettura.log)

**Progetto da montare con la distinta minima** · [Rev C, controller e prova UART sulla stessa millefori 4 × 6 cm](docs/rev-c-minima.md). La scheda usa due PC817C. I valori equivalenti collaudati sono R3 = 100 kΩ e R4 = 25,5 kΩ. La millefori ha passato l’eco a 1200 baud sul simulatore e la prova statica TX. Serve ancora qualificare la porta della N100 reale.

**Simulatore precedente dedicato** · [Tavola di banco separata](hardware/banco-uart/wiring.md) e [misure statiche già effettuate](docs/prova-distinta-iniziale.md). Per un unico montaggio usa la guida Rev C.

**Revisione B compatta** · [Millefori, firmware e case con DB9 separato](docs/rev-b-compatta.md). Include un temporizzatore e un supervisore per limitare la trasmissione. Restano la qualifica di TX e la verifica della DB9 reale.

**Revisione A · prototipo diagnostico da qualificare.** Il progetto è assemblabile e collaudabile a banco. Per collegarlo alla PN100_A01 servono la conferma elettrica della porta e le prove di [collaudo](docs/testing.md). La prima prova sulla stufa è passiva, con JP1 aperto. Accensione, spegnimento e regolazioni si eseguono dalla console della stufa.

### Architettura

Il Pill usa una UART hardware a 1200 baud, 8N2. L’interfaccia ha due domini separati, `GND_P` lato USB e `GND_S` lato DB9. U6 alimenta il ricevitore sul lato flottante. U2 riporta la DATA al Pill. U1 e U3 sono in serie per portare DATA a livello basso soltanto durante una finestra hardware di trasmissione. Il ponticello JP1 viene consegnato aperto. Il lato DB9 vede un ingresso da circa 300 kΩ e un’uscita a collettore aperto. Un’unica sorgente USB 5 V alimenta Pill e interfaccia con una derivazione esterna.

Il firmware parte disarmato. La diagnostica base viene avviata a mano e legge solo lo stato. Il profilo esteso aggiunge due temperature, potenza impostata e setpoint. La perdita della connessione API interrogante disarma le letture. I sensori segnalano valori sconosciuti quando il relativo scambio fallisce. La dashboard mostra gli allarmi riconoscibili dallo stato, con la console locale come riferimento.

### File

| Percorso | Contenuto |
|---|---|
| [hardware/schematic.kicad_sch](hardware/schematic.kicad_sch) | Schema KiCad con libreria locale |
| [hardware/schematic.pdf](hardware/schematic.pdf) · [SVG](hardware/schematic.svg) | Esportazioni vettoriali dello schema |
| [hardware/wiring.md](hardware/wiring.md) · [perfboard.svg](hardware/perfboard.svg) | Cablaggio numerato e viste della millefori |
| [hardware/bom.csv](hardware/bom.csv) · [calculations.md](hardware/calculations.md) | Distinta e dimensionamento |
| [firmware/stufa-micronova.yaml](firmware/stufa-micronova.yaml) · [micronova_readonly.h](firmware/micronova_readonly.h) | Configurazione ESPHome e driver di lettura |
| [homeassistant/dashboard.yaml](homeassistant/dashboard.yaml) | Dashboard locale |
| [enclosure/](enclosure/) | Modello parametrico e prototipi di stampa |
| [docs/assembly.md](docs/assembly.md) · [testing.md](docs/testing.md) · [risks.md](docs/risks.md) | Montaggio, collaudo, limiti e rischi |
| [docs/sources.md](docs/sources.md) · [protocol.md](docs/protocol.md) | Ricostruzione delle fonti e mappa dei registri |
| [docs/validation.md](docs/validation.md) | Risultati e log del collaudo digitale |

### Ordine di lavoro

1. Verifica pinout, natura a bassissima tensione della porta e compatibilità con collettore aperto per il modello della stufa e la PN100_A01.
2. Assembla con la DB9 scollegata e JP1 aperto. Supera le verifiche di continuità e alimentazione.
3. Carica ESPHome via USB con stufa scollegata. Verifica UART, finestra TX, guasti simulati e timeout con un simulatore a 5 V isolato.
4. Collega alla DB9 con stufa fredda e staccata dalla rete. Fai prima le misure ad alta impedenza con JP1 aperto.
5. Dopo la validazione passiva e dei livelli, inserisci JP1 a stufa nuovamente fredda e disalimentata. Avvia soltanto la diagnostica base. Confronta gli stati con la console.
6. Abilita il profilo esteso dopo il confronto dei registri. Mantieni il comando della stufa sulla console.

Applica i criteri quantitativi e le condizioni di arresto del [protocollo di collaudo](docs/testing.md). Prima di usare un nuovo dispositivo o firmware ripeti le prove a banco.
