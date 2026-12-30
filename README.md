# Wi-Fire

Wi-Fire collega una **Horus Vertigo 12.0** con Micronova N100 e display a tre tasti a Home Assistant. Il controller usa **Shelly The Pill**, ESPHome e una millefori con due optoisolatori. La comunicazione avviene sulla seriale della stufa, nella rete locale.

[Montaggio a tre fili](hardware/tre-fili/wiring.md) · [Prima lettura](docs/primi-passi.md) · [Home Assistant](homeassistant/README.md) · [Stampa 3D](enclosure/wi-fire/README.md) · [Mappa dei registri](docs/cheat-sheet-vertigo.md)

<a href="docs/foto/controller.jpg"><img src="docs/foto/controller.jpg" width="31%" alt="Controller Wi-Fire e DB9 separata"></a>
<a href="docs/foto/interno.jpg"><img src="docs/foto/interno.jpg" width="31%" alt="Millefori e morsettiera del Pill nel contenitore"></a>
<a href="docs/foto/installazione.jpg"><img src="docs/foto/installazione.jpg" width="31%" alt="Controller montato sul retro della stufa"></a>

[Dettaglio della millefori saldata](docs/foto/millefori.jpg) · [Pill esterno](docs/foto/pill.jpg) · [Anteprima del progetto 3D](enclosure/wi-fire/anteprima.png)

## Il ruolo dell’IA

**L’intelligenza artificiale ha avuto un ruolo decisivo nella realizzazione di Wi-Fire.** Ho lavorato con ChatGPT e Codex dalla scelta del circuito alla prima accensione via seriale. L’IA ha confrontato i progetti esistenti, proposto le revisioni della millefori, sviluppato il firmware ESPHome e la dashboard Home Assistant e preparato i modelli 3D dei contenitori.

Io ho costruito e saldato la scheda, stampato i case ed eseguito le prove sulla stufa. Insieme abbiamo confrontato i dati seriali con il display e corretto le ipotesi che le misure smentivano. Un esempio è la [prova del ricevitore a tre fili](hardware/tre-fili/wiring.md), dal simulatore sul banco alle prime letture reali.

## Cosa puoi fare

| In Home Assistant | Sul prototipo |
| --- | --- |
| Seguire un ciclo | Stato, temperatura ambiente e fumi, tempo coclea, giri dell’estrattore e qualità del collegamento. [Traccia](docs/registri-operativi-live.log) |
| Leggere le impostazioni | Crono, orologio e 37 voci del menu tecnico. La [mappa](docs/cheat-sheet-vertigo.md) distingue i riscontri sul display dalle interpretazioni da confermare. |
| Regolare la stufa | Potenza e setpoint con rilettura. Accensione da *Spenta* e spegnimento da *Lavoro* su richiesta manuale. [Collaudo del ciclo](docs/collaudo-ciclo-nativo.md) · [Protocollo](docs/protocol.md) |
| Seguire gli allarmi | Dashboard e notifiche facoltative. La presa visione chiude l’avviso in HA. Il riarmo avviene sul pannello della stufa. [Caso AL6](docs/allarme-al6.md) |

> [!WARNING]
> **Prototipo per una specifica PN100_A01.** La forma della DB9 e la sigla N100 da sole non identificano la piedinatura né la mappa dei comandi. Prima di collegare la stufa occorre qualificare la porta e il suo isolamento. Fino a quel momento usa il simulatore a banco con la DB9 staccata. [Condizioni e limiti](hardware/tre-fili/wiring.md)

## Da dove partire

1. **Hardware.** Usa la [distinta e la tabella dei ponti a tre fili](hardware/tre-fili/wiring.md) e la [tavola fronte/retro](hardware/tre-fili/perfboard.png). La basetta misura 60 × 40 mm. Il breakout DB9 ha un [guscio separato](enclosure/db9/README.md).
2. **Banco e prima lettura.** Prepara ESPHome su USB, prova l’eco sul simulatore e confronta le letture con il display. [Guida passo per passo](docs/primi-passi.md)
3. **Comandi facoltativi.** Solo dopo aver verificato il profilo della centralina, passa a [wi-fire.yaml](firmware/wi-fire.yaml). Questo profilo espone comandi che possono avviare la combustione. La conferma dei pulsanti è nella dashboard. [Limiti dei profili](firmware/README.md)
4. **Home Assistant.** Configura l’integrazione ESPHome, importa le quattro viste e scegli se abilitare gli avvisi. [Installazione](homeassistant/README.md)

## Cosa è stato verificato

| Versione | Riscontro |
| --- | --- |
| Hardware RX a tre fili | Eco 10/10 a banco a 1200 baud, 8N2. Cinque registri letti sulla stufa, potenza e setpoint confrontati con la console. [Banco](docs/banco-rx-tre-fili-basetta-eco.log) · [Stufa](docs/tre-fili-setpoint-lettura.log) |
| Wi-Fire 1.2.0 | Installato sul prototipo con le quattro viste in HA. [OTA](docs/wi-fire-1.2-ota.log) · [Dashboard](docs/wi-fire-1.2-ha.log) |
| Wi-Fire 1.2.1 in questa repo | Compilato con chiave di test. Descrizioni allarme più prudenti. Prove locali sugli avvisi, consegna al telefono e aggiornamento del Pill da verificare. [Dettagli](docs/allarme-al6.md) |

Il progetto usa l’API locale di ESPHome. Per la dashboard bastano il Pill e Home Assistant in LAN. Gli avvisi sul telefono dipendono dalla configurazione dell’app Companion.

## Licenze

Puoi modificare e ridistribuire le parti originali di Wi-Fire mantenendo le libertà previste dalla relativa licenza. Se condividi una modifica, indica cosa hai cambiato e rendi disponibili i sorgenti nei casi previsti. [Ambiti e condizioni](LICENSE)

| Materiale | Licenza |
| --- | --- |
| Firmware, configurazioni Home Assistant e script | [GPL v3 o successiva](LICENSES/GPL-3.0-or-later.txt) |
| Schemi, tavole, distinta e sorgenti dei case | [CERN OHL v2 Strongly Reciprocal](LICENSES/CERN-OHL-S-2.0.txt) |
| Guide e foto originali | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |

## Per approfondire

- [Sorgenti e riferimenti](docs/sources.md) · [Confronto fra revisioni](docs/archivio.md) · [Modelli OpenSCAD e STL](enclosure/wi-fire/README.md)
- [Verifiche riproducibili e contributi](CONTRIBUTING.md) · [Segnalazioni riservate](SECURITY.md)
