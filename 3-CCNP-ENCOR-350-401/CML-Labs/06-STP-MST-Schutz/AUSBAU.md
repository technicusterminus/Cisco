# Lab 06 · Teil D – Ausbau: Pfade lenken und BPDU Filter beurteilen

**Ziel 3.1.c** · 70 min · schwer · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml) (Teil A ist fertig konfiguriert, SW5 ist abgeschaltet)

Teil A legt die Root fest. Hier lenkst du einzelne Switches, ohne die Root zu ändern, und untersuchst eine Schutzfunktion, die auch schaden kann.

**Neu in dieser Topologie:** ein zweites Kabel SW1 Gi0/3 – SW4 Gi0/3, bereits als Trunk eingerichtet.

**Regeln für alle Stufen:** Region, Instanzen und Root-Prioritäten bleiben unverändert. Root Guard, Loop Guard und BPDU Guard bleiben aktiv, sofern der Auftrag nichts anderes sagt.

## Stufe 1 · Ein Switch, eine Instanz, ein anderer Weg

**Auftrag:** SW3 soll die Root von **Instanz 1** über SW2 erreichen statt über den direkten Link zu SW1. Instanz 2 und alle anderen Switches behalten ihren Weg.

**Vorhersagen**

- Zeichne alle drei Wege von SW3 zu SW1 mit ihren Kosten (Gigabit, Standardwerte bei MST).
- Welcher ist der **kleinste** Wert, der den Wechsel auslöst? Was passiert bei genau einem Punkt weniger?
- Zwei Alternativen sind gleich teuer. Warum gewinnt SW2 und nicht SW4?
- Löst die Änderung irgendwo Root Guard aus?

**Abnahme:** `show spanning-tree mst 1` und `show spanning-tree mst 2` auf SW3 vor und nach der Änderung. H1 erreicht H2 durchgehend.

## Stufe 2 · Zwei Kabel zum selben Nachbarn

**Ausgangslage:** SW4 hat zwei gleich teure Kabel zu SW1.

**Auftrag:** Instanz 1 soll Gi0/2 (SW1) nutzen, Instanz 2 bleibt unberührt. Danach soll Instanz 1 auf das neue Kabel **Gi0/3** wechseln, **ohne** Kosten zu ändern.

**Vorhersagen**

- Welches Kabel gewinnt zu Beginn, und an welchem Kriterium entscheidet sich das?
- Auf welchem Switch muss die Änderung stehen? Was passiert, wenn du sie auf dem anderen vornimmst?
- Würde ein EtherChannel dasselbe Ziel besser erreichen?

**Abnahme:** Belege zuerst, dass die Änderung auf dem falschen Switch wirkungslos bleibt. Nimm sie zurück und belege dann den Wechsel.

## Stufe 3 · BPDU Filter ist nicht BPDU Guard

SW5 möchte mit Priorität 0 Root werden. Er hängt mit **einem** Kabel an SW3 Gi1/1. Prüfe jede Zeile einzeln, schalte SW5 Gi0/0 dafür ein und danach wieder ab. Hole SW3 Gi1/1 nach jedem Versuch in den Ausgangszustand zurück.

| Versuch | SW3 Gi1/1 | Portzustand? | Root in Instanz 0 auf SW1 und auf SW3? |
|---|---|---|---|
| a | BPDU Guard am Port (wie Teil A) | ? | ? |
| b | BPDU Guard am Port **und** BPDU Filter **am Port** | ? | ? |
| c | BPDU Guard am Port, BPDU Filter **global** für PortFast-Ports | ? | ? |
| d | kein Guard, BPDU Filter **global** für PortFast-Ports | ? | ? |

**Vorhersagen** für alle vier Zeilen, bevor du beginnst. Beantworte danach:

- In welcher Zeile bliebe eine echte Schleife unentdeckt, wenn SW5 ein zweites Kabel ins Netz hätte?
- Welche Variante würdest du für Büroanschlüsse wählen?

- Was bewirkt Root Guard aus Teil A in Versuch d, und welche Verbindungen gehen dabei verloren?

**Abbruch:** Sobald du Versuch d dokumentiert hast, schalte SW5 sofort ab und stelle BPDU Guard wieder her. Baue **keine** zweite Verbindung zu SW5.

<details><summary>Hinweis zu Stufe 1</summary>

Pfadkosten werden dort addiert, wo eine BPDU **empfangen** wird. Bei MST lassen sie sich je Instanz setzen.

</details>

<details><summary>Hinweis zu Stufe 2</summary>

Reihenfolge beim Vergleich: Pfadkosten, Bridge-ID des Senders, Port-ID des **Senders**.

</details>

[Lösung](solutions/AUSBAU.md) · [Zurück zu Lab 06](README.md)
