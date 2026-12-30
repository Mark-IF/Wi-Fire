# Wi-Fire in Home Assistant

[Primo avvio e lettura](../docs/primi-passi.md) · [Firmware 1.2.1](../firmware/wi-fire.yaml) · [Configurazione delle viste](dashboard.yaml)

## Installazione su un’altra istanza

1. In `firmware/`, copia `secrets.example.yaml` in `secrets.yaml` e inserisci la chiave ESPHome da 32 byte in Base64. Il profilo a tre fili usa Improv via USB per la prima configurazione Wi-Fi. Esegui il primo flash a DB9 scollegata con `esphome run wi-fire.yaml`. Gli aggiornamenti OTA richiedono un Pill già configurato e raggiungibile in LAN.
2. Aggiungi l’integrazione ESPHome con indirizzo del Pill, porta TCP 6053 e chiave API. [Integrazione ESPHome](https://www.home-assistant.io/integrations/esphome/)
3. Crea una dashboard separata con titolo **Wi-Fire** e percorso `stufa-micronova`. Incolla [dashboard.yaml](dashboard.yaml) nell’editor di configurazione grezza. Verifica gli ID effettivi delle entità ESPHome e adattali se l’istanza genera nomi diversi. [Dashboard Home Assistant](https://www.home-assistant.io/dashboards/dashboards/)

La dashboard completa richiede il profilo con comandi. Proteggi l’accesso agli utenti autorizzati. Le conferme grafiche riguardano i pulsanti nella vista. Una chiamata diretta al servizio HA può raggiungere il dispositivo senza quella finestra. Controlla prima gli ID delle entità, soprattutto se hai più stufe. Evita automazioni che ripetano i comandi dopo un errore o un riavvio.

La vista principale è raggiungibile in `/stufa-micronova/stufa` con il percorso suggerito.

La dashboard aggiorna automaticamente stato, temperature, potenza impostata, setpoint e stato del collegamento. Le tessere **Potenza** e **Setpoint** sono modificabili. I grafici coprono 12 ore. «Allarmi da stato» è ricavato dallo stato operativo della centralina. Il display originale mostra il codice di allarme completo.

- **Combustione** mostra lo storico dei giri estrattore e del tempo coclea, la seconda lettura dei fumi e i registri grezzi `00:33`, `00:37` e `00:A5`.
- **Programmi stufa** mostra il crono nativo giornaliero, settimanale e weekend con gli orari, i flag e i giorni attivi. Mostra inoltre l’orologio memorizzato e le letture candidate di cicalino, stand-by e contatori.
- **Tarature** mostra 37 valori di M8 e la stima della soglia ore service. Le tabelle riportano i valori della centralina con le relative unità.

Le tre schede sono di sola lettura. I sensori live vengono aggiornati tra le letture ordinarie. I tre blocchi EEPROM compaiono progressivamente dopo il collegamento e vengono riletti ogni cinque minuti dalla fine della scansione precedente. In caso di perdita della seriale i valori vengono invalidati. [Indirizzi e conversioni della Vertigo](../docs/cheat-sheet-vertigo.md)

Verifiche della 1.2.0 del 4 dicembre 2026. [Compilazione](../docs/wi-fire-1.2-build.log) · [Prove host](../docs/wi-fire-1.2-host.log) · [Verifica dei template con il dump](../docs/wi-fire-1.2-dashboard-test.log) · [Wi-Fire con letture reali](../docs/wi-fire-1.2-ota.log) · [Verifica dashboard su Home Assistant](../docs/wi-fire-1.2-ha.log)

| Comando | Condizione del firmware |
|---|---|
| Accendi | Stato seriale *Spenta* e registro di comando a riposo |
| Spegni | Stato seriale *Lavoro* e registro di comando a riposo |
| Imposta potenza | Livelli 1–5, in *Spenta* o *Lavoro* |
| Imposta setpoint | Intervallo configurato 7–40 °C in passi di 0,5 °C, in *Spenta* o *Lavoro* |

I pulsanti ON e OFF chiedono conferma. Il Pill verifica lo stato con una nuova lettura prima di scrivere e pubblica l’esito. Le regolazioni rileggono lo stato subito prima della scrittura e verificano il valore seriale dopo. Ogni richiesta può produrre una sola scrittura e una richiesta uguale al valore corrente non scrive. Al ritorno della connessione riprendono le letture. Un comando interrotto rimane annullato, oppure con esito indeterminato se la trasmissione era già iniziata. La centralina gestisce il ciclo, il raffreddamento e le protezioni.

Le prove sulla stufa reale sono documentate nelle tracce [ON/OFF](../docs/collaudo-ciclo-nativo.md) e [potenza/setpoint a stufa spenta](../docs/collaudo-impostazioni-live.log). Per la release 1.1.0 sono stati verificati [le scritture in simulazione](../docs/wi-fire-1.1-host.log), [l’installazione OTA](../docs/wi-fire-1.1-ota.log) e [i due controlli numerici in Home Assistant](../docs/wi-fire-1.1-ha.log). La verifica in *Lavoro* ha coperto il flusso di scrittura in simulazione e i valori effettivi in lettura dal vivo.

## Allarmi e notifiche

Per iniziare usa la procedura manuale. L’installer opzionale richiede una dashboard già esistente e la struttura standard del progetto.

In alternativa, in **Impostazioni → Automazioni e scenari → Crea automazione → Nuova automazione → Modifica in YAML** incolla [allarmi.yaml](allarmi.yaml). In `variables.telefono` indica l'azione `notify.mobile_app_…` del tuo telefono, disponibile in **Strumenti per sviluppatori → Azioni**. Salva e usa **Esegui azioni** per rileggere un allarme già presente. Con il campo vuoto l'avviso viene pubblicato solo nella campanella di HA. Per la scheda aggiornata usa [dashboard.yaml](dashboard.yaml) sulla dashboard dedicata.

**Ho letto** sulla notifica dell'app chiude solo l'avviso di quell'episodio. La vista Wi-Fire mostra ancora il guasto se la stufa è in allarme. La chiusura automatica richiede *Spenta* e registro a zero per 30 secondi con seriale valida. Il pulsante sul telefono non invia comandi alla scheda. [Notifiche con pulsanti](https://companion.home-assistant.io/docs/notifications/actionable-notifications/)

Lo stato di allarme o un registro 0x33 positivo genera un avviso con ora, dettaglio e temperatura fumi. Su Wi-Fire 1.2.0 la dicitura «Mancata accensione» insieme al valore **16** identifica il caso AL6 confermato sul pannello. Per altre combinazioni controlla il display. Puoi chiudere l'avviso manualmente nella campanella di HA. Dopo 30 secondi consecutivi in *Spenta* con registro zero e comunicazione seriale valida, HA chiude automaticamente l'avviso e chiede all'app di rimuovere la notifica con lo stesso tag. La rimozione sul telefono dipende dalle autorizzazioni della Companion App. L'automazione esegue soltanto azioni di notifica. Il riarmo della centralina richiede P3 dopo aver verificato la causa. [Traccia reale](../docs/allarme-al6.md) · [Notifiche Companion](https://companion.home-assistant.io/docs/notifications/notifications-basic/)

### Installazione facoltativa da Python

Usa Python 3.11 o successivo da questa cartella con un ambiente virtuale attivo. Imposta `HA_URL` sull’indirizzo verificato del tuo server con HTTPS prima di inserire credenziali o token. Per HA in HTTP usa il metodo manuale da una rete fidata. Il programma cerca le entità del prototipo e aggiorna la dashboard dedicata e l’automazione. Salva prima una copia locale dei dati interessati fuori dalla repository.

```sh
python -m pip install requests PyYAML "websockets>=15"
python installa-allarmi.py
```

Su Windows puoi usare [Installa avvisi Wi-Fire.cmd](<Installa avvisi Wi-Fire.cmd>) dallo stesso ambiente. Imposta `HA_URL` nella stessa shell. L’installer usa un token fornito nella variabile `HA_TOKEN` oppure chiede l’accesso interattivo. La verifica locale copre la sintassi e la modifica della vista in memoria. Verifica gli avvisi nella tua istanza prima di farvi affidamento.
