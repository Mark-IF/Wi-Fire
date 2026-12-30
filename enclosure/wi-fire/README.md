# Wi-Fire con coperchio avvitato

Corpo **106 × 70 × 26,5 mm**, con coperchio. La culla esterna del Pill porta la profondità complessiva a **95 mm**, senza contare spinotti e cavi. Pareti da **2 mm**, fondo pieno da **2,2 mm** e coperchio da **2 mm**. Dentro vanno la millefori da **60 × 40 mm** e lo Shelly **5-Terminal Add-on**. Il Pill sta nella culla sul retro, con USB-C a destra e connettore dell’add-on a sinistra. Il DB9 resta sulla stufa. [Quote The Pill](https://us.shelly.com/blogs/documentation/the-pill-by-shelly) · [Quote 5-Terminal Add-on](https://www.shelly.com/blogs/documentation/5-terminal-add-on)

- [Base STL](base.stl) e [coperchio STL](coperchio.stl)
- [Sorgente OpenSCAD](controller.scad) e [anteprima](anteprima.png)
- [Provino per un inserto M3](prova-inserto-m3.stl)

## Fissaggi

| Quantità | Componente | Dettagli |
|---|---|---|
| 4 | Inserti termici **M3 × 5,7 mm** in ottone | Tipo standard **Ø esterno 4,6 mm**, per esempio CNC Kitchen M3 × 5,7 o ruthex RX-M3x5.7. Sedi nominali **Ø4 × 7,2 mm** con imbocco smussato. Colonnine **Ø9,2 mm**. |
| 4 | Viti **M3 × 8 mm** a testa bombata o cilindrica | Foro passante nel coperchio **Ø3,5 mm**. |
| 2 | Viti **M2,5 × 6 mm** a testa larga, preferibilmente in nylon | Nei due fori esistenti della millefori, su diagonale. Filetto direttamente nel PETG dei supporti. |
| 2 | Fascette di nylon, larghezza fino a **3 mm** | Una per il Pill nella culla. Una per fermare la guaina del cavo della stufa al ponticello sul fondo. |

[Disegno quotato degli inserti CNC Kitchen](https://www.3dmensionals.de/web/content/53767?download=true#page=1) · [Inserto ruthex RX-M3x5.7](https://www.ruthex.de/products/ruthex-gewindeeinsatz-m3-100-stuck-rx-m3x5-7-messing-gewindebuchsen)

## Stampa e montaggio

1. Importa base e coperchio così come sono. Stampa in **PETG** con ugello **0,4 mm**, layer da **0,20 mm** e **4 perimetri**. Il modello è pensato per la stampa senza supporti. Il provino ha la stessa colonnina del case e consente di provare l’inserto prima di scaldare la base.
2. A case vuoto, inserisci l’ottone a caldo a filo delle quattro colonnine. Lascia raffreddare, poi prova il coperchio e le quattro M3.
3. Appoggia la millefori con **J2 verso il passacavo anteriore** e **J1/J4 verso l’add-on**. Marca con i fori reali gli angoli **anteriore destro e posteriore sinistro**. Togli la scheda e fai due fori ciechi **Ø2,0–2,1 mm**, profondi **4,7 mm** dalla cima degli appoggi. Usa un fermo di profondità. Maschia M2,5 nella plastica prima di avvitare le viti in nylon. Gli appoggi tengono la millefori **5 mm sopra il fondo**, con spazio per saldature e fili. Le due teste devono poggiare sui bordi dei fori di fissaggio esistenti, lontano dai conduttori.
4. Serra i due angoli e controlla che la scheda sia stabile anche capovolgendo a mano la base. Il cablaggio resta quello della [variante a tre fili](../../hardware/tre-fili/wiring.md). Il passacavo anteriore offre **9 × 9,3 mm** a coperchio chiuso. Stringi la fascetta sulla guaina prima del collegamento a J2 e J3.
5. Posa l’add-on con le viti verso l’alto e lascia uscire il suo cavo diritto dal retro. Il passaggio utile è **13 × 9,2 mm** da chiuso e si apre dall’alto togliendo il coperchio. I **30 cm di cavo** fanno un’ansa larga all’esterno. Il piano della culla ha un canale inferiore per la fascetta, quindi puoi fermare il Pill con le due porte accessibili. Tieni il case e il cavo lontani dalla lamiera calda della stufa.
6. Controlla che il coperchio appoggi sui quattro montanti e sul bordo. Avvita le M3 con un serraggio leggero.

## Quote da verificare sulla tua stampa

- **Millefori**. Gli STL standard hanno gli appoggi pieni per poter marcare la posizione con i tuoi fori. Se misuri l’arretramento dei fori dai bordi puoi impostare `pcb_hole_inset` e `pcb_pilots=true` e stampare i piloti già aperti. Il predefinito da 2,5 mm su entrambi gli assi è indicativo.
- **Inserti e cavi**. Verifica il diametro stampato del provino, il diametro della guaina e la sporgenza del cavo sul retro dell’add-on. L’ingombro nominale dei morsetti della millefori è 10 mm di profondità e 14 mm di altezza sopra il PCB.

I tre STL e la variante della base con piloti sono stati esportati e verificati come mesh chiuse. OpenSCAD non ha rilevato interferenze fra base, coperchio e gli ingombri nominali dei moduli e dei fili. Prima dell’installazione resta da verificare la tenuta meccanica con pezzi stampati e montati.

```powershell
openscad -o base.stl -D 'part="base"' controller.scad
openscad -o coperchio.stl -D 'part="lid"' controller.scad
openscad -o prova-inserto-m3.stl -D 'part="gauge"' controller.scad
```
