# Come contribuire

Per una lettura discordante apri una segnalazione con il modello, la revisione della scheda, il firmware del display se noto, il profilo YAML e la versione ESPHome. Indica stato sul pannello, valore grezzo, valore mostrato e fase del ciclo. Per sensori che oscillano servono campioni ravvicinati con l’orario relativo. Un valore singolo non basta a confermare una conversione.

Per una nuova variante tieni separati i dati del modello e le ipotesi. Indica fonte, area RAM o EEPROM, indirizzo, conversione e limiti. Parti da tracce di lettura. Non proporre prove di scrittura su registri privi di riscontro. Per un guasto con impatto sulla sicurezza usa il [canale riservato](SECURITY.md).

## Controlli prima di una pull request

Installa la [versione ESPHome usata dal progetto](docs/primi-passi.md) in un ambiente virtuale. Dalla radice del progetto:

```sh
python tools/check.py
python tools/check.py --compile
```

Il primo comando controlla i riferimenti locali, Python, SVG, i file HA e i tre profili ESPHome. Il secondo aggiunge la compilazione di Wi-Fire in una cartella temporanea con una chiave generata per la prova. Il toolchain può scaricare dipendenze al primo utilizzo. Nessun comando effettua il flash. I controlli YAML verificano la struttura, mentre la prova in Home Assistant e il collaudo a banco richiedono un ambiente separato.

Includi nel contributo le modifiche, i risultati riproducibili e le parti rimaste da verificare. Per una modifica hardware aggiungi sorgenti editabili, vista del retro e tabella delle connessioni. Per le foto rimuovi metadati, etichette personali e matricole. Evita dump completi del dispositivo, build e file di backup.

Contribuisci solo con materiale che puoi condividere secondo le [licenze del progetto](LICENSE). Conserva i riferimenti alle fonti e segnala eventuali contenuti di terze parti.
