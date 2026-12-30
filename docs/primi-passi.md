# Dal banco alla prima lettura

[← Wi-Fire](../README.md) · [Tabella dei ponti](../hardware/tre-fili/wiring.md) · [Profili firmware](../firmware/README.md)

La prova di banco richiede soltanto il Pill, il simulatore e un computer. La prima lettura reale richiede una porta qualificata, con piedinatura e caratteristiche elettriche confermate sul proprio esemplare. Per seguire la prova in Home Assistant serve una connessione API attiva.

## 1. Prepara il computer

Usa una copia completa del progetto. Il file YAML include altri profili e due header C++ tramite percorsi relativi. I comandi partono dalla cartella principale. Versione usata per la verifica di questa copia: ESPHome 2026.11.0.

```sh
python -m venv .venv
```

Attiva l’ambiente con `.venv\Scripts\Activate.ps1` in PowerShell oppure `source .venv/bin/activate` in Bash. Poi esegui:

```sh
python -m pip install "esphome==2026.11.0"
cd firmware
python -c "import base64, secrets; print(base64.b64encode(secrets.token_bytes(32)).decode())"
```

Copia [secrets.example.yaml](../firmware/secrets.example.yaml) in `firmware/secrets.yaml` una sola volta. Sostituisci i tre segnaposto. Usa la chiave appena generata come `micronova_api_key` e conservala per l’integrazione ESPHome. I dati Wi-Fi scritti nel file servono al profilo di banco. I profili di esercizio a tre fili usano Improv Serial per ricevere le credenziali via USB. La chiave API protegge anche gli aggiornamenti OTA nella configurazione inclusa.

## 2. Simulatore isolato dalla stufa

Con la DB9 staccata dalla stufa, verifica le resistenze e prepara il simulatore secondo il [collaudo della millefori](../hardware/tre-fili/wiring.md#primo-collaudo-della-scheda-saldata). Collega via USB solo il Pill. Se monta ancora il firmware originale, segui la procedura di accesso al bootloader specifica del [Pill](https://devices.esphome.io/devices/shelly-the-pill/). Conserva prima il backup del firmware originale.

```sh
esphome config banco-rx-tre-fili.yaml
esphome run banco-rx-tre-fili.yaml
```

Scegli la porta USB. Aggiungi temporaneamente il nodo di banco a HA con la chiave API. Premi **Invia sequenza di banco** e verifica nel log l’eco esatta di `55 AA 00 FF 31 CE`. Il simulatore verifica il percorso di trasmissione e ricezione. [Traccia del prototipo](banco-rx-tre-fili-basetta-eco.log)

Se manca un byte o arrivano dati a riposo, fermati al banco. Con alimentazioni staccate ricontrolla JP1, il verso di U2, le resistenze in parallelo e l’assenza di W08, W09 e W10. Rimuovi **tutti** i cavetti del simulatore, compresi massa e 5 V, e togli JP1 prima della fase passiva.

## 3. Diagnostica di sola lettura

Sempre con DB9 scollegata, carica il profilo senza comandi utente:

```sh
esphome config stufa-micronova-tre-fili.yaml
esphome run stufa-micronova-tre-fili.yaml
```

Seleziona USB e configura il Wi-Fi via Improv Serial con [ESPHome Web](https://web.esphome.io/) in un browser compatibile, se necessario. Chiudi il monitor seriale prima di aprire la porta nel browser. Su una rete senza accesso Internet puoi predisporre SSID e password direttamente tramite il pacchetto base eliminando il blocco `wifi:` con i due `!remove` da `stufa-micronova-tre-fili.yaml` nella tua copia. La configurazione userà i valori di `secrets.yaml`. Ripeti la validazione dopo la modifica.

Verifica il nodo `stufa-micronova` nell’integrazione ESPHome con la stessa chiave. Scollega l’USB del PC prima del collegamento reale. Il controller si alimenta da USB separata.

1. Applica la [verifica passiva](../hardware/tre-fili/wiring.md#prima-verifica-sulla-porta-della-stufa) con JP1 aperto. Il display deve funzionare normalmente. I valori sul prototipo sono riferimenti per quel campione.
2. Solo dopo aver qualificato la TX, con la stufa fredda, scollegata dalla rete e Pill spento, inserisci JP1 tra **M14 e Q14**. La diagnostica invia richieste di lettura. Un ricevitore passivo da solo non genera risposte della centralina.
3. Con stufa in standby e API connessa, premi **Avvia diagnostica base** nelle entità diagnostiche. Verifica stato e temperature. Se i risultati sono coerenti, prova **Avvia diagnostica estesa** e confronta potenza e setpoint con il pannello. [Esempio delle cinque risposte](tre-fili-setpoint-lettura.log)
4. Se la risposta è assente, il checksum fallisce o i valori non coincidono, premi **Ferma diagnostica**. Annota modello, versione e sintomo. Evita prove di scrittura per identificare un registro.

## 4. Controllo manuale facoltativo

La mappa dei comandi va validata separatamente sul firmware della stufa. Una temperatura plausibile da sola non la identifica. Leggi i [limiti del protocollo](protocol.md) prima di scegliere il profilo con scritture. Per restare in diagnostica fermati al punto 3.

Per riprodurre la configurazione del prototipo con comandi, a DB9 scollegata e in presenza:

```sh
esphome config wi-fire.yaml
esphome compile wi-fire.yaml
```

Questi due comandi controllano e compilano i sorgenti. Il caricamento USB è un passaggio separato, con `esphome run wi-fire.yaml`. Verifica sul banco che le entità abbiano i nomi attesi, quindi segui la [guida Home Assistant](../homeassistant/README.md). Il profilo completo avvia il monitoraggio con un client API sottoscritto. Le protezioni del pannello e l’intero ciclo di raffreddamento restano affidati alla stufa.

In caso di errore o esito incerto controlla il pannello prima di qualsiasi altra richiesta. Lascia concludere il normale spegnimento e il raffreddamento. Nessuna automazione di riaccensione o riarmo è inclusa.
