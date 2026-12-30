# Wi-Fire · Riarmo locale osservato sulla Vertigo 12.0

Il display mostrava **AL6** secondo la lettura del proprietario. Wi-Fire 1.2.0 ha pubblicato per diversi minuti «Mancata accensione», stringa che il firmware assegnava allo stato 9. Il manuale distingue AL5 (mancata accensione) da AL6 (mancano pellet in lavoro). La combinazione osservata sulla Vertigo è stato 9 e RAM `00:33` pari a 16 decimale. Un solo caso confermato. I codici diversi vengono segnalati senza attribuire loro una causa.

| Secondi dal primo campione della seconda sottoscrizione | Stato Wi-Fire | RAM 00:33 | Estrattore (giri/min) |
|---:|---|---:|---:|
| 1 | 9, allarme memorizzato | 16 | valore numerico indisponibile, grezzo 0 |
| 3 | 9, allarme memorizzato | 0 | valore numerico indisponibile, grezzo 0 |
| 12 | 6, pulizia finale | 0 | lettura precedente |
| 17 | 6, pulizia finale | 0 | 2720 |
| 33 | 6, pulizia finale | 0 | 2770 |
| 80 | 6, pulizia finale | 0 | 2780 |
| 103 | 6, pulizia finale | 0 | 2020 |
| 121 | 0, spenta | 0 | 2020 |
| 126 | 0, spenta | 0 | 0 |
| 181, 211 | 0, spenta | 0 | 0 |

Fumi 20 °C, coclea 0 s. Il proprietario ha premuto P3 sul pannello e ha confermato pulizia finale e spegnimento. Le letture ESPHome arrivano in sequenza. Questi tempi misurano la ricezione dei campioni, con il primo al secondo 1. La DB9 ha restituito le letture periodiche del Pill. Il traffico tra pannello e scheda e il registro comandi al momento della pressione restano fuori da questa acquisizione.

## Verifica delle notifiche

Riproduzione locale della sequenza nello YAML e nella dashboard con PyYAML e Jinja. I 12 casi includono il campione reale con il vecchio testo ESPHome e con la descrizione aggiornata, il passaggio a zero con allarme ancora in memoria, la pulizia finale, lo stato Spenta, una lettura sconosciuta e codici diversi da 16. Verificati anche la perdita del collegamento, il controllo dell'identificativo del pulsante di presa visione e l'elenco delle azioni. La chiusura dell'avviso richiede 30 s consecutivi in Spenta con seriale valida e registro nullo.

Applicata due volte la modifica alla copia della dashboard Wi-Fire 1.2.0 con API simulate. Verificata la conservazione delle altre tre viste. Compilazione di prova ESPHome 1.2.1 completata con chiave di test, senza aggiornamento del Pill. I test sul server HA e la consegna al telefono richiedono l'accesso locale. [Installazione](../homeassistant/README.md#allarmi-e-notifiche)

## Confronto delle mappe Agua

Verificati 28 [profili Agua](https://github.com/vincentwolsink/home_assistant_micronova_agua_iot/tree/8801244b4575eeea9b97fb38de00a7f24c5a33c6/fixtures). Otto hanno in comune stato, allarmi, comando gestito, ambiente, fumi, potenza effettiva, setpoint e potenza impostata. Sono Alfaplam, Bronpi, Eva Calòr e cinque profili Piazzetta. In tutti e otto gli stati abilitati al comando OFF gestito sono 1, 2, 3, 4, 5 e 7. Nessuno degli otto profili espone un comando dedicato di riarmo.

La [mappa Bronpi](https://github.com/vincentwolsink/home_assistant_micronova_agua_iot/blob/master/fixtures/bronpi.json) associa 9 alla memoria allarme e 16 ad AL6. Nel gruppo dei 28, solo le due mappe Jolly Mec riportano direttamente `allarm_reset_set`, con stati ammessi 12 e 13 e registro allarmi diverso. Il progetto aggiunge eccezioni specifiche per Nobis. [Prova su Botero 2](https://github.com/vincentwolsink/home_assistant_micronova_agua_iot/issues/321) · [Eccezioni Nobis](https://github.com/vincentwolsink/home_assistant_micronova_agua_iot/blob/master/custom_components/aguaiot/register_overrides.py)

La traccia reale identifica il rientro. Il comando equivalente a P3 a distanza resta da validare con una fonte specifica per il firmware della Vertigo. Il manuale assegna al pannello il riarmo e descrive la sequenza di arresto. Il crono nativo può richiedere l'accensione a un orario successivo. [Horus §59](https://www.manualslib.fr/manual/1241304/Horus-Vertigo-12-0.html?page=21) · [Horus AL6](https://www.manualslib.fr/manual/1241304/Horus-Vertigo-12-0.html?page=22)
