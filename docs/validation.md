# Verifiche eseguite

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](../hardware/tre-fili/wiring.md).

| Verifica | Risultato |
|---|---|
| ESPHome 2026.11.0, ESP-IDF 5.5.6, ESP32-C3 da 8 MB | Configurazione valida e compilazione completata con segreti di banco. App 803.156 byte, 20,4% della partizione. [Log configurazione](esphome-config.log) · [log build](esphome-build.log). |
| Driver C++ con orologio, UART e GPIO simulati su PC | 9 scenari superati. Risposte valide, checksum, timeout, eco errata, byte extra, DATA occupata, finestra scaduta, profilo esteso con sola lista di lettura, blocco OTA e stato non mappato. [Esito host](firmware-host-test.log). |
| Schema KiCad 10.0.8 | 0 errori e 0 avvisi ERC. I simboli sono definiti con pin passivi, quindi l’ERC e la netlist verificano la connettività. I limiti elettrici del circuito sono in [dimensionamento](../hardware/calculations.md). [Report ERC](kicad-erc.log). |
| Verifica schema e montaggio | Netlist XML esportata da KiCad confrontata con il cablaggio. Coincidono tutte le 31 reti e i 123 terminali collegati. 82 fili interni e 10 esterni. PDF rasterizzato con Poppler e SVG aperti per ispezione. |
| Dashboard Lovelace | YAML leggibile con parser. La scheda accensione e spegnimento ha tutte le azioni impostate a `none`. ID da confermare alla prima importazione nel proprio HA. |
| Contenitore | Due STL renderizzati con OpenSCAD 2021.01. Mesh chiuse. Ingombri esterni base 140,6 × 108,6 × 34,8 mm, coperchio 140,6 × 108,6 × 3 mm. |

I binari generati utilizzano credenziali di prova e restano nell’ambiente di compilazione. Per replicare i log ed effettuare il flash, inserire i segreti reali come in [installazione HA](../homeassistant/README.md) e usare:

```powershell
esphome config stufa-micronova.yaml
esphome compile stufa-micronova.yaml
```

Restano da fare assemblaggio, flash sul Pill, misura dei riferimenti e della porta, test dinamici col simulatore, confronto con la PN100_A01 e prova fisica del contenitore. Seguono l’ordine del [collaudo](testing.md). La compilazione e il test simulato non attestano i tempi effettivi dell’UART, i livelli GPIO o la sicurezza della porta.
