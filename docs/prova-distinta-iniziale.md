# Prova con la distinta iniziale

**Prima di acquistare altri componenti, verificare se un PC817C legge la DATA usando la sola energia del segnale.** Questa prova si fa a banco con DB9 scollegata. Il firmware dedicato genera una sequenza sul simulatore, senza caricare sul Pill il firmware della revisione A per questa prova.

Il firmware di banco è stato validato e compilato con ESPHome 2026.11.0. [Log della build](banco-rx-build.log).

Per passare alla prova UART dopo quella con il multimetro, usa la [tavola dedicata per la millefori da 4 × 6 cm](../hardware/banco-uart/perfboard.png) e il relativo [cablaggio numerato](../hardware/banco-uart/wiring.md). La tavola usa i valori già disponibili e comprende il secondo PC817C che genera i dati di prova.

## Prima prova con il solo multimetro

La [tavola della millefori](../hardware/banco-pc817-millefori.png) mostra la prova con il firmware attuale del Pill. Usa un PC817C e tre resistenze da 5,6 kΩ, 56 kΩ e 330 kΩ. Usa solo 5V e GND dell’add-on per alimentarla. Sono indicati entrambi i lati della basetta, i nove fili e i punti A e B. Puoi realizzare i due punti di misura con un corto occhiello di filo saldato nei fori C5 e G10. Assembla a USB staccata e tieni la stufa scollegata.

Con il nero fisso su GND, in V DC cerca almeno 4,5 V su A e 0,55 V o meno su B. B può salire a 5 V, quindi è riservato al multimetro. La prova UART descritta più avanti usa un pull-up diverso per collegare GPIO4.

Il 25 novembre 2026 la prova in aria con **5,1 kΩ, 51 kΩ e 300 kΩ** ha dato **A = 4,55 V e B = 0,21 V a LED acceso**, e **B = 4,7 V a LED spento** scollegando il ramo della 51 kΩ dal pin 1. Il PC817C ha superato la verifica statica sul simulatore. Ripeti le misure dopo la saldatura sulla millefori e prosegui poi con la prova UART.

## Cosa decide la prova

Il dispositivo completo richiede che la ricezione passiva risulti affidabile senza caricare troppo la porta e che la TX si rilasci correttamente in caso di guasto. Oggi sono disponibili solo i valori a vuoto rilevati sulla stufa. Il THM della revisione A è una scelta per alimentare un ricevitore attivo flottante da un solo USB. Per una porta confermata a bassissima tensione, il grado medicale di quel componente non è un requisito di progetto.

## Preparazione della prova con GPIO e firmware di banco

### Adattamento della millefori con le resistenze disponibili

1. Parti dalla tavola statica già verificata. Usa **R1 da 5,1 kΩ, R2 da 51 kΩ e R3 da 300 kΩ**, con le sigle della tavola. A è `SIM_DATA` e B è `RX`. Lavora senza stufa collegata.
2. A USB staccata, rimuovi il filo **B2 → H2** che porta 5 V a R3. Verifica in continuità che H2 sia scollegato dal morsetto 5V. Aggiungi un filo **IO3 → H2** e lascia IO1 libero.
3. Carica via USB [banco-rx-passiva.yaml](../firmware/banco-rx-passiva.yaml). A firmware avviato, con il nero su GND, H2 deve essere circa 3,3 V. B deve restare ≤0,55 V con A alta e salire tra 2,75 e 3,3 V circa quando colleghi brevemente **A del simulatore** a GND. Rimuovi il collegamento di prova. Se B arriva vicino a 5 V, verifica il filo di alimentazione di R3.
4. Stacca di nuovo USB. Collega **B (G10) → IO1** e aggiungi U2 come nella prova UART qui sotto. Come R4 usa la **330R da 330 Ω**. Il collettore U2.4 va ad **A (C5)**. Entrambi i riferimenti del simulatore tornano a GND dell’add-on.

### Montaggio alternativo da zero

Usare un PC817C, R1 = 56 kΩ, R2 = 220 kΩ e R3 = 5,6 kΩ. Sono valori di partenza da banco. Se il kit non contiene 56 kΩ, 47 kΩ e 8,2 kΩ in serie danno 55,2 kΩ. Tutte le resistenze possono essere da ¼ W. Le designazioni qui sotto appartengono a questa prova.

| Origine | Destinazione | Funzione |
|---|---|---|
| Add-on 5V | R3.1 | Alimentazione del simulatore a banco |
| R3.2 | R1.1 | Nodo `SIM_DATA` |
| R1.2 | U1.1, anodo | Corrente dal simulatore al LED |
| U1.2, catodo | `SIM_GND` | Riferimento del simulatore |
| Add-on GND | `SIM_GND` mediante un ponticello provvisorio | Consente di usare il solo USB del Pill durante questa prova |
| Add-on IO3 (GPIO6) | R2.1 | Uscita a 3,3 V alta a firmware avviato |
| R2.2 | U1.4, collettore, e add-on IO1 (GPIO4) | Nodo `RX`, pull-up esterno |
| U1.3, emettitore | Add-on GND | Riferimento lato Pill |

Per provare i domini separati con un secondo alimentatore flottante da banco già disponibile, togli il ponticello fra `SIM_GND` e add-on GND e sposta R3.1 dal 5V dell’add-on al positivo del simulatore. Il negativo del simulatore va a `SIM_GND`. Con il ponticello installato il banco usa un riferimento comune. Il ramo RX destinato alla stufa sarebbe composto soltanto da R1 e dal LED U1: le due connessioni provvisorie dal lato USB appartengono al simulatore.

1. Carica [banco-rx-passiva.yaml](../firmware/banco-rx-passiva.yaml) con la DB9 scollegata e gli stessi segreti di rete del progetto. Accendi il Pill e attendi l’avvio. Verifica circa 3,3 V a IO3 con puntale nero su GND dell’add-on.
2. In V DC, con nero su `SIM_GND` misura `SIM_DATA`. Con 5 V lato sorgente, R3 = 5,6 kΩ e Vf ipotetica di 1,0 V, IF ≈ 65 µA e DATA ≈ 4,64 V. Misura la corrente effettiva come tensione ai capi di R1 divisa per 56 kΩ. Con nero su GND del Pill e rosso su IO1, la RX fisica deve risultare **≤0,55 V**. Il pull-up da 220 kΩ richiede circa 12,5 µA di corrente di collettore per quel livello. Lascia disabilitato il pull-up interno.
3. Solo sul simulatore, unisci `SIM_DATA` e `SIM_GND` per simulare il livello basso. La sorgente è limitata da R3 a meno di 1 mA. Il LED si spegne e su IO1 sono attesi **≥2,75 V**. Rimuovi il ponte prima della prova UART. Se DATA alta scende sotto 4,5 V o RX manca uno dei due livelli, il campione non supera questa prova di banco con questi valori.

I valori di 4,5 V e 5,6 kΩ sono condizioni di prova del progetto, da confrontare con il comportamento della vera porta. Se con 56 kΩ il livello basso di RX manca, puoi provare 47 kΩ o 39 kΩ sul simulatore, fermandoti quando DATA alta scende sotto 4,5 V. Il CTR del PC817 rank C è specificato al punto IF = 5 mA, VCE = 5 V, 25 °C. Il margine a decine di microampere e il tempo di rilascio con R2 elevata si misurano sul proprio lotto. R2 deve restare vicina a GPIO4. Un multimetro può alterare leggermente la lettura con un pull-up così debole. [Datasheet Sharp](https://media.digikey.com/pdf/Data%20Sheets/Sharp%20PDFs/PC817X%20Series.pdf).

## Prova UART senza acquistare un generatore

Con il simulatore alimentato dal solo Pill e la DB9 sempre staccata, usa un secondo PC817C come trasmettitore del simulatore. A impianto spento collega:

| Origine | Destinazione |
|---|---|
| Add-on IO2 (GPIO3) | R4.1 (330 Ω, oppure 390 Ω nel montaggio alternativo, ¼ W) |
| R4.2 | U2.1, anodo |
| U2.2, catodo | Add-on GND |
| U2.3, emettitore | `SIM_GND` |
| U2.4, collettore | `SIM_DATA` |

La UART inverte sia TX sia RX. A riposo U2 è spento e U1 acceso. Aggiungi a Home Assistant il nodo di banco `micronova-banco-rx` tramite l’integrazione ESPHome. Il pulsante **Invia sequenza di banco** invia solo al simulatore `55 AA 00 FF 31 CE` a 1200 baud, 8N2. Apri il log Wi-Fi con `esphome logs banco-rx-passiva.yaml`. Deve contenere la sequenza identica, senza byte spuri. Ripeti su ciascun PC817C come U1. Con oscilloscopio, controlla che i livelli siano attraversati entro 150 µs dai fronti di DATA. Varia, se puoi, la tensione e il pull-up del simulatore entro l’involucro della porta reale quando questo è noto.

Un esito positivo giustifica una variante con RX passiva e TX optoisolata. La TX richiederebbe ancora validazione dei livelli, della partenza e del rilascio in caso di blocco. Con soli optoisolatori e resistenze, un’uscita mantenuta nello stato attivo può tenere bassa DATA. Per una versione con limite hardware indipendente dal Pill resta da scegliere un interblocco economico. Se la prova RX fallisce a un carico compatibile con la porta, occorre un ricevitore a più alta impedenza. Ridurre R1 senza conoscere il margine della porta può risolvere la lettura a banco e disturbare la stufa.
