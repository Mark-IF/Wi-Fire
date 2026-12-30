# Collaudo ON e OFF seriale della Horus Vertigo 12.0

Il profilo [collaudo-ciclo-nativo.yaml](../firmware/collaudo-ciclo-nativo.yaml) usa il Pill e la millefori a tre fili già collaudati. I due comandi sono azioni manuali della Native API ESPHome cifrata.

| Azione API | Stato iniziale richiesto | Scrittura RAM | Trama UART | Esito osservato dal Pill |
|---|---|---|---|---|
| `collauda_on_nativo` | `0` (*Spenta*) e `0xE8 = 0x08` | `0xE8 = 0x55` | `80 E8 55 BD` | Almeno una fase di avvio (`1`, `2` o `3`), poi `4` (*Lavoro*) |
| `collauda_off_nativo` | `4` (*Lavoro*) e una lettura valida di `0xE8` senza comando pendente | `0xE8 = 0xAA` | `80 E8 AA 12` | `6` (*Pulizia finale*), poi `0` (*Spenta*) |

La lettura dello stato deve risalire a meno di 300 ms al momento dell’invio. Il profilo trasmette al massimo una volta per direzione per ogni avvio del Pill. Un rifiuto prima dell’invio lascia disponibile l’azione manuale. Dopo il comando il Pill legge lo stato in RAM `0x21`, il registro comandi `0xE8` e la temperatura fumi in RAM `0x5A`. Il monitoraggio si chiude al raggiungimento dello stato atteso, in caso di errore, dopo circa 30 secondi senza la transizione iniziale o al massimo dopo 45 minuti dall’invio. La perdita di Wi‑Fi o API disarma la prova. Al ritorno della connessione il firmware attende una nuova richiesta manuale.

## Ordine della prova in presenza

1. Con la stufa spenta, raffreddata e scollegata dalla rete, ricollega il Pill alla millefori e il cavo della millefori alla DB9 come da [cablaggio collaudato](../hardware/tre-fili/wiring.md). Alimenta il Pill da un alimentatore USB da 5 V e rialimenta la stufa.
2. Verifica che il display riporti *Spenta* e che il Pill sia raggiungibile. Avvia la sola azione ON. Controlla che il display e la traccia passino per le fasi normali di avvio e arrivino a *Lavoro*.
3. Quando la stufa è stabilmente in *Lavoro*, avvia la sola azione OFF. Controlla sul display *Pulizia finale* e l’arresto della coclea. Segui la discesa della temperatura fumi e attendi *Spenta* e l’arresto delle ventole. Lascia alimentata la stufa fino alla conclusione del raffreddamento.
4. Se la traccia si interrompe o mostra uno stato inatteso, verifica il display e usa il comando originale del pannello se serve spegnere la stufa. Ogni azione emette una sola richiesta. Il Pill si limita a osservare il ciclo gestito dalla centralina.

Il [client di collaudo](../firmware/collaudo-ciclo-nativo.py) usa `MICRONOVA_API_KEY` e verifica identità e build del Pill prima dell’azione. `--action verifica` è il comportamento predefinito. `--action on` e `--action off` avviano una sola fase ciascuno e mantengono aperta la sottoscrizione allo stato fino all’esito.

Il 3 dicembre 2026 la Vertigo in *Lavoro* ha ricevuto un unico OFF seriale. Il Pill ha ricevuto l’eco valida di quattro byte e registrato la sequenza **Lavoro → Pulizia finale → Spenta**. La temperatura fumi è passata da 139 °C al primo campione a 47 °C allo stato *Spenta*, raggiunto dopo circa 16 minuti. L’utente ha confermato sul posto lo spegnimento dopo la fase di raffreddamento. Il Pill ha quindi lasciato la diagnostica disarmata. [Traccia dello spegnimento da Lavoro](collaudo-off-nativo-lavoro.log)

Il 3 dicembre 2026 la Vertigo in *Spenta* ha ricevuto un unico ON seriale. Il Pill ha ricevuto l’eco valida di quattro byte e registrato la sequenza **Spenta → Avvio → Caricamento pellet → Accensione → Lavoro**. L’utente ha osservato la fiamma e confermato l’accensione sul posto. Alla rilevazione di *Lavoro*, dopo circa 15 minuti, i fumi erano a 94 °C. La diagnostica si è disarmata al termine della prova. [Traccia dell’accensione da Spenta](collaudo-on-nativo-spenta.log)

La precedente prova OFF con la stufa già in *Spenta* aveva confermato l’accettazione della scrittura. [Risposta della Vertigo nella prova da Spenta](collaudo-off-nativo-letture.log) · [Analisi del comando nativo](https://www.isno.fr/en/projects/protocole-micronova-registres-extraflame#switching-on-and-off-not-the-way-we-thought) · [Manuale Vertigo 12.0, §45](https://www.manualslib.fr/manual/1241304/Horus-Vertigo-12-0.html?page=17)

## Verifiche eseguite

La configurazione è stata validata e compilata con **ESPHome 2026.11.0** per ESP32-C3 con flash da 8 MB, build `2026-12-03 01:03:24 +0100`. `esptool` ha verificato tipo di immagine, checksum e hash di validazione OTA. I test simulati hanno verificato l’invio singolo, la sequenza di stati, il blocco con stato incompatibile, i timeout e la disconnessione. Le immagini OTA e factory sono conservate nella cartella privata `Micronova/Installazione/collaudo-ciclo-nativo` in AppData. Il Pill ha avviato questa build via OTA cifrata e ha confermato la diagnostica disarmata prima della prova OFF. [Build](collaudo-ciclo-nativo-build.log) · [Simulazione seriale](collaudo-ciclo-nativo-host.log) · [Simulazione client API](collaudo-ciclo-nativo-client.log)
