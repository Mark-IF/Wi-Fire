# Case compatto per il controller separato dal DB9

Dimensioni esterne nominali **80,75 × 80,8 × 29 mm** con coperchio. Il case ospita la tua **millefori 60 × 40 mm intera**, Shelly The Pill e 5-Terminal Add-on. Il connettore DB9 rimane alla fine del cavo. La base ha un passacavo sul fronte per il doppino e un’apertura sul retro per l’USB-C. Il modello include fermi per la basetta e asole per le fascette.

- [Base STL](base.stl) · [coperchio STL](coperchio.stl) · [anteprima](anteprima.png)
- [Modello OpenSCAD](controller.scad) con quote per basetta, passacavi e altezza interna.

## Montaggio meccanico

1. Stampa base e coperchio in PETG, distesi sul piano. La base ha asole aperte verso l’alto per la posa dei cavi. Usa 4 viti adatte ai post da 2,7 mm, per esempio M3 in nylon di lunghezza 8 mm con prefilettatura delicata.
2. Inserisci la millefori con il **morsetto J2 verso il passacavo frontale**. Sulla Rev C J2 va sui pad **M14, O14 e Q14**. Sulla Rev B va in M1 e O1. I morsetti del Pill guardano verso la parete sinistra, dove c’è spazio per far curvare i cinque fili verso l’add-on. Le quattro spalle supportano il bordo. Controlla che saldature e fili sotto la basetta rientrino nei 4,5 mm al di sotto. Usa una fascetta non metallica se l’incastro lascia gioco.
3. Disponi il Pill vicino all’uscita USB-C e l’add-on a fianco, con le viti accessibili dall’alto. Ripiega il cavo di serie senza pieghe strette. Fai passare i cinque fili del Pill attorno al lato locale della millefori, lontano dal doppino e dalla fascia di separazione.
4. Ancora la guaina del doppino sull’asola antistrappo. Sul lato stufa la presa DB9 sostiene solo breakout e cavo. Proteggi le viti del breakout con una copertura isolante leggera, in particolare il morsetto 3. Lascia libero il guscio metallico.

Il riquadro USB-C ha 14 mm utili e quello del doppino 8 mm. Prima della stampa definitiva verifica larghezza del plug, raggio di piega e spessore massimo del cablaggio. Le quote nominali dei moduli sono 26 × 19,95 × 8,5 mm per il Pill e 44 × 23 × 10 mm per l’add-on. Il modello è stato verificato geometricamente, con accoppiamento fisico da provare. [Shelly The Pill](https://kb.shelly.cloud/knowledge-base/the-pill-by-shelly) · [5-Terminal Add-on](https://kb.shelly.cloud/knowledge-base/5-terminal-add-on).

L’anteprima assume morsetti con passo 5,08 mm, profondità del corpo fino a 10 mm e altezza fino a 14 mm sopra la basetta. Appoggia i tuoi sui fori senza forzare e controlla l’accesso al cacciavite con il coperchio aperto. [Esempio di quote costruttive Phoenix Contact](https://www.phoenixcontact.com/en-pc/products/pcb-terminal-block-mkds-15-2-508-1715721).

La Rev C usa gli stessi STL. Sul lato Pill usa J1 a 2 poli e J4 a 3 poli. J2 ha un ingombro nominale di 15,24 × 10 × 14 mm e il passacavo è centrato fra M14 e O14. Il modello OpenSCAD mostra questi morsetti con `hardware_revision="C"` e `part="preview"`. Prima di stampare, verifica anche lo spazio per il ponticello da Q14 a M14 e la piega del doppino reale.

Rigenerazione STL:

```powershell
openscad -o base.stl -D 'part="base"' controller.scad
openscad -o coperchio.stl -D 'part="lid"' controller.scad
```
