# Dimensionamento elettrico

## Scelta d’architettura

| Soluzione | Conseguenza elettrica | Decisione |
|---|---|---|
| A, massa comune | Un filo fra DB9.7 e Shelly GND consente correnti fra stufa, adattatore USB e PC. Una resistenza e gli opto possono limitare i segnali, ma la corrente fra riferimenti non viene interrotta. Il ricevitore Moretti, collegato a 5 V tramite LED e 1 kΩ, attivamente carica DATA bassa. | Scartata. Richiederebbe conoscenza e qualifica delle masse e della porta in tutte le configurazioni. |
| B, isolamento funzionale | U1/U2/U3 attraversano la barriera ottica. Il THM 3-0511 ha ingresso e uscita isolati e alimenta un comparatore ad alta impedenza. Il percorso TX è un collettore aperto senza collegamento positivo verso DATA. Il 5V del breakout Shelly e DB9.3 sono liberi. | Scelta. Qualificabile come accessorio a bassissima tensione quando la natura della porta è confermata. |

U6 ha 4,5–9 V d’ingresso, uscita nominale 5 V / 600 mA, isolamento del componente di 5 kV AC come da datasheet e nessun carico minimo richiesto. F1 T1,6 A segue il valore suggerito da Traco a 5 V nominali. C4 e C5 sono riserve locali da 10 µF e C1/C3 disaccoppiano gli IC a 100 nF. Sono componenti funzionali e non sostituiscono la qualifica EMC del sistema. Richiedere **4,80–5,25 V** per V5_IF a regime, con carico e burst Wi-Fi. Accettare **4,75–5,25 V** sul secondario. Il limite inferiore locale garantisce margine sulla soglia di rilascio massima di U7. Il valore tipico a vuoto di U6 è 20 mA in ingresso, con ulteriori pochi mA di carico a riposo. Misurare l’assorbimento e l’eventuale spunto, perché il dato tipico non è un limite garantito. J5/J6 derivano la potenza a monte, con un unico alimentatore regolato 5 V / 2 A.

## GPIO e pilotaggio dei LED

| Add-on | GPIO | Funzione e regime a riposo |
|---|---|---|
| IO2 | 3 | TX invertita nel driver UART. A riposo fisico basso, Q1 spento. |
| IO1 | 4 | RX non invertita, ingresso con pull-up interno all’ESP32-C3. A riposo alto lato Pill se la DATA è alta. |
| IO3 | 6 | Trigger attivo alto sul fronte di salita, riposo basso. R8 tiene basso il pin con GPIO aperto. |
| GND | — | GND_P, comune al ramo USB. |
| 5V | — | Libero. |

GPIO3, GPIO4 e GPIO6 sono utilizzabili tramite GPIO matrix. Gli strap ESP32-C3 sono GPIO2, GPIO8 e GPIO9. GPIO4/6 hanno funzioni JTAG alternative MTMS/MTCK. La ROM UART0 usa i pin predefiniti GPIO20/21. Nella revisione A la UART viene instradata da ESPHome dopo l’impostazione di inversione e del pull-up RX, mentre il log viaggia via API. La tabella del silicio e la documentazione dell’add-on non attestano da sole la forma d’onda del moduli assemblati durante il boot. Serve l’acquisizione con JP1 sul simulatore.

Da Espressif, livelli DC a 25 °C con VDD nominale, `VIH ≥ 0,75·VDD`, `VIL ≤ 0,25·VDD`, uscita indicata `VOH ≥ 0,8·VDD` a carico ad alta impedenza. A 3,3 V risultano 2,475 V e 0,825 V come soglie d’ingresso. Su campioni e nel range VDD 3,0–3,6 V richiedere come margine RX alta **≥2,75 V** e RX bassa **≤0,55 V**. Trattare come valori tipici al drive massimo 40 mA source e 28 mA sink, con le condizioni specifiche della tabella Espressif. Il drive predefinito di GPIO3 è 10 mA e quello di GPIO6 è 20 mA. Shelly dichiara 20 mA come corrente massima di commutazione sulle uscite a 3,3 V. Il carico previsto è circa 1,2–2,8 mA sul TX e 1,5 mA sul trigger. Il pull-up di GPIO4 è interno al Pill, 45 kΩ tipici, e U2.4 è un’uscita a collettore aperto.

Per U1, U2 e U3, `R_LED = 560 Ω ±1%`, con transistor 2N3904 per comandare il LED da 5 V. Usando 4,75–5,25 V, Vf massimo 1,4 V da Sharp a IF = 20 mA, e 0,25 V di margine per il transistor:

- `IF_min = (4,75 − 1,4 − 0,25) / 565,6 = 5,48 mA`.
- `IF_max ≤ 5,25 / 554,4 = 9,47 mA`, usando Vf = 0 soltanto per limitare conservativamente corrente e dissipazione. `P_R ≤ 0,050 W`, con resistori da ¼ W.
- Q1, con 2,40 V verificati sotto carico, `IB ≥ (2,40 − 0,85) / 1,313 kΩ − 0,85/46,53 kΩ = 1,16 mA`. A 3,6 V il GPIO eroga al massimo circa 2,8 mA. R4 spegne Q1 con IO2 flottante.
- Q2, usando 3,7 V come limite conservativo da verificare su U4 Q, `IB ≥ (3,7 − 0,85) / 2,222 kΩ − 0,85/46,53 kΩ = 1,26 mA`. R7 scarica la base.
- Q3 con uscita del comparatore aperta, `IB ≥ (4,75 − 1,0 − 0,85) / (1,515 kΩ + 1,212 kΩ) − 0,85/46,53 kΩ`, meno circa 0,01 mA per la retroazione, ossia **circa 1,04 mA**. D1 riduce il pilotaggio residuo quando CMP_OUT è basso. Con uscita bassa U5 assorbe al più 5,25/1,485 kΩ ≈ 3,54 mA più la retroazione <0,005 mA. Verificare lo spegnimento effettivo del LED al livello alto di DATA.
- Le ipotesi usano `VBE(sat) ≤ 0,85 V` e la caratteristica onsemi a 10 mA / 1 mA. Il margine sulla commutazione e i livelli reali sono criteri di banco.

Sharp rank C specifica 200–400% a IF 5 mA, VCE 5 V, 25 °C. Ciò equivale a 10–20 mA nel test lineare, **senza estendere la specifica alla saturazione**. Il limite di VCE(sat) = 0,2 V del datasheet è a IF 20 mA, IC 1 mA. A circa 5,5–9,5 mA e con due transistor in serie serve la misura vera di DATA_LOW. Anche i tempi di commutazione del PC817 dipendono da carico, sovrapilotaggio e temperatura. Il pull-up interno non ha un limite di tolleranza pubblicato nella tabella usata. Un oscilloscopio completa la qualifica. Per i PC817C acquistati verificare produttore e rank, perché la marcatura C di venditori diversi non garantisce il datasheet Sharp.

## RX lato stufa

R11, R12 e R13 sono tutti da 100 kΩ 1%. A 5 V il carico DC è circa 16,7 µA. A 5,25 V e resistenze al minimo arriva a circa 17,7 µA prima delle correnti di bias. Se una delle due resistenze in serie va in corto, l’ingresso presenta ancora almeno 198 kΩ verso GND_S attraverso il partitore. Se R13 va in corto, gli stessi due resistori limitano il carico. In assenza di alimentazione, R11/R12 limitano la corrente anche ipotizzando il corto del nodo SENSE a massa. I due resistori separati limitano la corrente anche con un guasto singolo del comparatore sul ramo SENSE.

U5.2 vede circa un terzo della DATA. A 5,25 V nominali è 1,75 V, dentro il modo comune LM393 a 4,75 V di alimentazione. U5.3 riceve `Vref = (V5_ISO / 47k + CMP_OUT / 220k) / (1/47k + 1/10k + 1/220k)`. Con 5 V, CMP_OUT basso di circa 0,2 V e alto sotto carico di circa 2,9 V, si ottengono soglie DATA di circa **2,55 V in discesa e 2,84 V in salita**. Mantieni come finestra di qualifica indicativa 2,25–3,25 V con isteresi misurabile nella direzione corretta. La retroazione entra in REF, senza una resistenza verso DATA da V5_ISO. Il bias d’ingresso reale è piccolo ma va verificato a stufa scollegata. Quando DATA scende, l’uscita U5 smette di assorbire corrente, Q3 accende U2 e GPIO4 scende. I due stati hanno la stessa polarità elettrica. Il secondo comparatore ha ingressi definiti.

## TX lato stufa

DATA, JP1, R1, U1 C–E, U3 C–E e GND_S formano il ramo di trasmissione in serie. R1 390 Ω 1 W aggiunge una caduta di 0,39 V a 1 mA. Con DATA a 5,25 V, R1 al minimo limita a 13,6 mA anche con entrambi i fototransistor idealmente in corto. A 16 V si arriverebbe a circa 41 mA e 0,66 W, fuori dalla qualifica ammissibile della porta. Una numerazione DB9 errata può danneggiare la stufa. Il valore di R1 limita le conseguenze di alcuni guasti, senza assicurare la tolleranza agli errori di collegamento.

Usare la rete simulata da 5,25 V con pull-up 5,6 kΩ 1% per qualificare la trasmissione. Il punto basso richiesto è ≤0,75 V e la corrente deve rimanere ≤1,0 mA. Il picco normale di corrente si ottiene dalla caduta su R1 con sonda differenziale, oppure come `(Vopen−Vlow)/Rpull` sul simulatore. Su stufa reale servono i limiti OEM di carico/livelli o una caratterizzazione professionale che provi compatibilità con tale involucro. Se richiede più corrente o la soglia bassa è più restrittiva, la revisione A va ridimensionata.

U4 CD74HCT221E ha soglie TTL nominali garantite con alimentazione nel suo range, `VIH ≥ 2,0 V` e `VIL ≤ 0,8 V`. R8 da 2,2 kΩ porta circa 1,5 mA a 3,3 V. R9 da 22 kΩ limita l’eventuale corrente verso l’ingresso a interfaccia spenta a meno di 0,17 mA, per VDD GPIO ≤3,6 V. R21 limita il possibile sollevamento del rail non alimentato a meno di circa 0,8 V in tale ipotesi. U7 forza `RESET_N` bassa per trip a 4,50–4,75 V e attende il rilascio temporizzato dopo la risalita. Con `R10 = 100 kΩ` e `C2 = 470 nF`, `0,7·R·C ≈ 32,9 ms` a 4,5 V. Il coefficiente è tipico e la durata effettiva va misurata. Verificare **27–42 ms** di finestra, e rilascio di DATA entro 45 ms con TX bloccato. Un byte 8N2 richiede 11 bit pari a 9,17 ms. Per due byte servono 18,33 ms. Un fronte di trigger mantenuto alto non rinnova la finestra, mentre una nuova sequenza di fronti può generare altre finestre.

Riferimenti dei datasheet e confronto con gli schemi di partenza in [fonti](../docs/sources.md).
