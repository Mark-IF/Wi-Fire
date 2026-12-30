# Wi-Fire · Guscio separato per il DB9

Guscio per il breakout **DB9 maschio a 4+5 morsetti** della foto. Internamente riserva l’intero ingombro dichiarato di **45 × 31 × 18 mm** dietro al frontale e lascia spazio sul retro per i fili. Il guscio chiuso misura **57 × 36 × 28,15 mm** (lunghezza × larghezza × altezza), esclusi connettore sporgente e cavo. Il naso metallico, la flangia e i fissaggi originali del DB9 restano accessibili. Il volume dei due STL è **15,5 cm³**, circa **20 g** di PETG a pieno volume, esclusa la viteria. [Densità PETG Prusament](https://prusament.com/wp-content/uploads/2022/10/PETG_Prusament_TDS_2021_10_IT.pdf#page=2)

- [Base STL](base.stl) e [coperchio STL](coperchio.stl)
- [Sorgente OpenSCAD](controller.scad) e [anteprima](anteprima.png)

## Fissaggi e montaggio

1. Stampa in **PETG**, con pareti da **1,6 mm**, ugello **0,4 mm**, layer da **0,20 mm** e **4 perimetri**. Gli STL sono già orientati per il piatto. Come per il case principale, usa **due inserti termici M3 × 5,7 mm**, Ø esterno **4,6 mm**, e **due viti M3 × 8 mm** a testa bombata. Le sedi sono **Ø4 × 7,2 mm**. Puoi usare lo stesso [provino per l’inserto](../wi-fire/prova-inserto-m3.stl). Metti gli inserti con la base vuota. [Disegno quotato CNC Kitchen](https://www.3dmensionals.de/web/content/53767?download=true#page=1)
2. Con il breakout staccato dalla stufa, appoggialo nel guscio sui supporti. Lascia la flangia davanti al bordo della plastica. Usa i fori reali del breakout per marcare il pad rettangolare nella parte posteriore della base. Togli il breakout e fora il solo PETG con punta **Ø2,0–2,1 mm**, fino a **2,8 mm** di profondità. Maschia M2,5 e usa **due viti M2,5 × 4 mm in nylon** quando le teste appoggiano sui fori di fissaggio e le viti entrano per circa 2–2,6 mm nel pad. Conserva l’isolante originale sotto il PCB. Il passo nominale da 6 mm del prodotto non determina la posizione dei fori rispetto ai bordi, quindi il pad viene stampato pieno.
3. Porta la guaina nel passacavo posteriore **8,5 × 9 mm**. Ferma la guaina sul ponticello con una fascetta di nylon larga fino a **3 mm** e instrada i tre fili verso i morsetti **1, 7 e 8**. Usa i numeri serigrafati sul breakout e il [cablaggio di Wi-Fire](../../hardware/tre-fili/wiring.md). Il pin 3 rimane libero.
4. Appoggia il coperchio spostato di circa **8 mm verso il cavo**, poi fallo scorrere verso il DB9 fino a battuta sotto le due guide rigide. Stringi le due M3 sul retro. Il coperchio si riapre togliendo le viti e facendolo scorrere verso il cavo.
5. Prima di collegarlo, verifica a mano che il breakout sia fermo, che il cavo non tiri sui morsetti e che il DB9 entri fino in battuta senza che il guscio tocchi il pannello della stufa. Sostieni il cavo vicino alla stufa così il suo peso resta distribuito. Fai il collegamento a stufa fredda e scollegata dalla rete.

Gli STL sono mesh chiuse. Il controllo CAD verifica la chiusura, lo scorrimento del coperchio nelle guide e l’ingombro nominale di breakout e cavo. La sporgenza della flangia, il diametro della guaina e l’accesso ai fissaggi vanno verificati sul pezzo reale. Le asole del guscio principale e il lato DB9 del progetto restano due montaggi separati.

```powershell
openscad -o base.stl -D 'part="base"' controller.scad
openscad -o coperchio.stl -D 'part="lid"' controller.scad
```
