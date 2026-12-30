# Case slim per The Pill e la millefori

**99 × 75 × 25 mm** a coperchio chiuso. Pareti, fondo e pelle del coperchio da **1,6 mm**. La millefori da **60 × 40 mm** entra intera, con i quattro morsetti J1–J4 della [variante a tre fili](../../hardware/tre-fili/wiring.md). Il vano a sinistra ospita il **5-Terminal Add-on Shelly**, con le viti verso l’alto. **The Pill** si inserisce nell’alloggiamento in fondo a destra, con USB-C verso la parete. Il breakout DB9 rimane all’altro capo del cavo della stufa.

- [Base STL](base.stl) e [coperchio con bordo a pressione](coperchio.stl)
- [Anello di prova STL](anello-prova.stl) con lo stesso profilo perimetrale del coperchio
- [Sorgente OpenSCAD](controller.scad) e [anteprima di montaggio](anteprima.png)

Il coperchio si abbina alla base da **99 × 75 mm** già stampata. La chiusura è un bordo interno continuo alto **4,2 mm**. La punta rastremata guida l’inserimento e la fascia più vicina al piano del coperchio fa presa per attrito. Per verificare la tolleranza della tua stampante puoi stampare l’anello e provarlo sulla base vuota, orientando i due risalti verso i rispettivi passacavi. Deve scendere in battuta con una pressione uniforme e sfilarsi dall’incavo sul lato sinistro.

## Stampa e montaggio

1. Importa i due STL così come sono. Sono già orientati con la base sul fondo e il coperchio con la faccia esterna sul piatto. Come punto di partenza usa **PETG**, ugello **0,4 mm**, layer **0,20 mm**, larghezza linea **0,40 mm** e **4 perimetri**. Il modello è pensato per la stampa senza supporti.
2. Metti la millefori sulle quattro battute, con **J2 verso il passacavo anteriore** e J1/J4 verso l’add-on. Passa il cavo della stufa dal taglio anteriore e ferma la guaina con una fascetta stretta nel ponte stampato. Porta il fascio a J2 e J3 sul lato stufa.
3. Appoggia l’add-on con gli imbocchi verso il fronte. Fai uscire i quattro fili **flessibili e isolati** (GND, IO1, IO2, IO3), poi falli girare a destra nel corridoio verso J1/J4. Il morsetto **5V** dell’add-on è riservato al simulatore da banco. Il modello lascia **12,4 mm davanti all’add-on** e **11,3 mm fra i corpi dei morsetti**. Disponi i fili a ventaglio e stringi i morsetti con i pezzi ancora sollevati, così puoi appoggiarli senza tirare sui capi. Alloggia il Pill con USB-C a destra, innesta il connettore micro-USB dell’add-on a sinistra e ripiega il cavo originale nel vano posteriore con curve ampie. Il taglio USB-C consente di inserire o sfilare il cavo di alimentazione a case chiuso.
4. Appoggia il coperchio in piano e premi lungo i lati fino alla battuta. Per riaprire, sollevalo dall’incavo sul lato sinistro. I morsetti restano raggiungibili dall’alto a coperchio rimosso.

## Quote da confrontare a banco

- **Millefori**. Il modello lascia **4,5 mm sotto** la scheda per saldature e fili. Le buste dei morsetti assumono **passo 5,08 mm**, profondità **10 mm** e altezza **14 mm** sopra una basetta spessa 1,6 mm. Verifica anche le viti, gli zoccoli e la piega dei tre fili verso J2/J3 con il coperchio appoggiato.
- **Moduli e cavi**. I corpi misurano **26 × 19,95 × 8,5 mm** per il Pill e **44 × 23 × 10 mm** per il 5-Terminal Add-on. Per il connettore interno è riservato un ingombro di **21 × 11 × 9 mm**. A case chiuso i passaggi misurano almeno **15,5 × 11,7 mm** per l’USB-C e **8 × 9,8 mm** per il cavo della stufa. [Shelly The Pill](https://us.shelly.com/blogs/documentation/the-pill-by-shelly) · [Shelly 5-Terminal Add-on](https://www.shelly.com/blogs/documentation/5-terminal-add-on)

Il coperchio e l’anello sono mesh chiuse verificate. La base ricompilata ha la stessa geometria di quella già esportata. In CAD la fascia di attrito ingrana nell’ultimo **1,4 mm** di inserimento. Il controllo con gli ingombri nominali dei moduli e dei fili, compreso quello facoltativo di banco, non ha rilevato interferenze. L’accoppiamento fisico resta da verificare.

Se l’anello è troppo stretto, prova `lid_fit=0.15` nel sorgente per guadagnare **0,15 mm per lato**. Con troppo gioco puoi provare `lid_fit=-0.10`. Esporta l’anello e il coperchio con lo stesso valore.

```powershell
openscad -o base.stl -D 'part="base"' controller.scad
openscad -o coperchio.stl -D 'part="lid"' controller.scad
openscad -o anello-prova.stl -D 'part="gauge"' controller.scad
```
