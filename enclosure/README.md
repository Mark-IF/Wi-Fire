# Contenitore PETG

> **Archivio di sviluppo.** Questa pagina riguarda una revisione precedente. Per replicare il prototipo fotografato segui il [montaggio a tre fili](../hardware/tre-fili/wiring.md).

Per la millefori da 60 × 40 mm a tre fili, il Pill esterno e il 5-Terminal Add-on vedi il [case Wi-Fire con inserti M3](wi-fire/README.md). Il [guscio separato del DB9](db9/README.md) protegge i morsetti lato stufa. Il precedente [case slim a pressione](slim/README.md) resta disponibile per la sua base.

`controller.scad` contiene base con coperchio a viti, supporti per la millefori, passaggio pensato per un cavo USB-C, fasce per fermare Pill e add-on, e vano separato dalla zona di assemblaggio USB per il breakout DB9. L’apertura DB9 in versione predefinita è di servizio per un cavo. La configurazione da pannello si abilita con `db9_cutout` e, se misurato sul supporto, `db9_panel_bolt_pitch`. Le asole del coperchio ventilano le zone laterali. Usa fissaggi non conduttivi in prossimità della basetta.

Quote ufficiali dei corpi usate nel modello. Pill 26 × 19,95 × 8,5 mm. Add-on 44 × 23 × 10 mm, cavo circa 24 cm. La base predefinita misura 140,6 × 108,6 × 34,8 mm, il coperchio è alto 3 mm. Queste sono quote di progetto del contenitore, con tolleranze da controllare sulla stampante. [Shelly The Pill](https://kb.shelly.cloud/knowledge-base/the-pill-by-shelly) · [5-Terminal Add-on](https://kb.shelly.cloud/knowledge-base/5-terminal-add-on).

## Da misurare

- Breakout DB9 completo di morsetti, viti, cavo e qualsiasi controconnettore. Rilevare altezza e sporgenza mate/unmate, posizione di eventuali fissaggi e spazio per l’utensile. Impostare `db9_measured` e il passaggio. Per montaggio a pannello controllare anche altezza del centro connettore.
- Ingombro del plug USB-C, dei due pigtail e delle giunzioni E07–E10. Misurare raggio di curvatura e vano reale con coperchio appoggiato. Cambiare `usb_c_slot` e `inner_height` se necessario.
- Altezza dei componenti e delle viti dei morsetti, sporgenza dei fili inferiori, e fori della millefori. I post si riferiscono a fori negli angoli con inset 2,5 mm. Se la basetta è più grande, modifica `pcb` e verifica i margini prima di forare. Non forare un pad cablato.

Stampa PETG con la base e il coperchio appoggiati in piano. Usa almeno tre perimetri e prova serraggio e piega dei cavi prima della chiusura. Verifica a mano l’accesso ai morsetti con coperchio rimosso, le fascette antistrappo, la resistenza dei fissaggi e la separazione fra i due fasci. Evita appoggi sul corpo caldo della stufa. La scocca serve per contenimento meccanico e protezione dai contatti accidentali, in un’applicazione a bassissima tensione.

Gli STL Rev A sono prototipi da verificare con parti reali. Per rigenerarli:

```powershell
openscad -o base-rA.stl -D 'part="base"' controller.scad
openscad -o coperchio-rA.stl -D 'part="lid"' controller.scad
```
