# Profili ESPHome

[Guida al primo avvio](../docs/primi-passi.md) · [Protocollo](../docs/protocol.md)

| File di ingresso | Collegamento | Cosa fa |
| --- | --- | --- |
| [banco-rx-tre-fili.yaml](banco-rx-tre-fili.yaml) | Solo simulatore | Trasmette una sequenza di prova con un pulsante. Usa il Wi-Fi del file segreti. |
| [stufa-micronova-tre-fili.yaml](stufa-micronova-tre-fili.yaml) | Porta qualificata | Avvia su richiesta una diagnostica base o estesa. Invia interrogazioni seriali di lettura. |
| [wi-fire.yaml](wi-fire.yaml) | Vertigo in prova | Si arma con la sottoscrizione API. Espone anche ON, OFF, potenza e setpoint. |

La prima fase usa il profilo di banco. Nel profilo a tre fili, il livello alto su GPIO6 mantiene il pull-up di ricezione. La UART usa TX invertita e RX non invertita. Il [driver condiviso](micronova_readonly.h) contiene anche le routine di scrittura usate dai profili che le espongono. Il nome storico dell’header da solo non identifica le capacità della configurazione.

## Archivio di prove

I file con prefisso `collaudo-` e i relativi client Python conservano esperimenti sul singolo apparecchio. Alcuni inviano comandi reali o cambiano impostazioni persistenti. Il profilo di regolazione tecnica è conservato come testo storico con estensione `.yaml.txt`. Evita di importare tutta la directory nel pannello ESPHome come elenco di dispositivi. Le varianti con lo stesso nome nodo possono aggiornare lo stesso Pill.

Le versioni `minima`, `compatta`, `passiva` e la base `stufa-micronova.yaml` descrivono anche revisioni precedenti con polarità diverse. Conserva la struttura della directory per gli include. [Archivio delle revisioni](../docs/archivio.md)
