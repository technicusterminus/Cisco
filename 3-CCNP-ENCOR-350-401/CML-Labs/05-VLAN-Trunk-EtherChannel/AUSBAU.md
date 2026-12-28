# Lab 05 · Teil D – Ausbau: Reserveport, Mindestbandbreite, Layer 3

**Ziel 3.1.b** · 70 min · mittel bis schwer · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml) (Teil A ist fertig konfiguriert)

Teil A bringt Bündel zum Laufen. Hier bestimmst du, **welche** Ports arbeiten, **wann** ein Bündel noch als brauchbar gilt, und baust eines ohne VLANs.

**Neu in dieser Topologie:** drei weitere Kabel zwischen SW1 und SW2. Alle sechs Ports sind zu Beginn abgeschaltet.

| Kabel | SW1 | SW2 | Verwendung |
|---|---|---|---|
| 3 | Gi1/1 | Gi0/2 | dritter Port für Po1 |
| 4 | Gi1/2 | Gi0/3 | Po3, Layer 3 |
| 5 | Gi1/3 | Gi1/1 | Po3, Layer 3 |

**Image prüfen:** Stufe 1 und 2 brauchen `lacp max-bundle` und `port-channel min-links` unter `interface Port-channel1`. Fehlt ein Befehl in der Hilfe (`?`), löse die Stufe auf Papier.

**Ausfälle** immer auf **beiden** Seiten eines Kabels auslösen. Ein virtueller Link meldet einen einseitigen Ausfall verzögert.

## Stufe 1 · Zwei arbeiten, einer wartet

**Auftrag:** Nimm Kabel 3 in Po1 auf. Es sollen immer genau zwei Kabel arbeiten. Im Normalbetrieb sind das Kabel 1 (Gi0/0) und Kabel 3. **Kabel 2 (Gi0/1) ist die Reserve.** SW1 trifft diese Entscheidung, unabhängig von den MAC-Adressen der Switches.

**Vorhersagen**

- Welcher Port würde ohne weitere Vorgabe warten, und warum?
- Du setzt die Portpriorität nur auf SW2. Was ändert sich?
- Kabel 1 fällt aus und kommt zurück. Welche Ports arbeiten jeweils?

**Abnahme:** `show etherchannel summary` zeigt zwei Ports mit `(P)` und Gi0/1 mit `(H)`. H1 erreicht sein Gateway in jedem Zustand.

## Stufe 2 · Wann ist ein Bündel zu dünn?

**Auftrag:** Po1 soll abschalten, sobald weniger als zwei Kabel arbeiten.

| Zustand | Arbeitende Ports | Po1 | H1 erreicht H3 |
|---|---|---|---|
| alle Kabel in Ordnung | ? | ? | ? |
| Kabel 1 aus | ? | ? | ? |
| Kabel 1 und 2 aus | ? | ? | ? |

Fülle die Tabelle **vor** dem Test aus. Beantworte danach: Warum schadet diese Einstellung im vorliegenden Netz, und welche Voraussetzung müsste erfüllt sein, damit sie hilft?

## Stufe 3 · Bündel ohne VLAN

**Auftrag:** Baue aus Kabel 4 und 5 ein geroutetes Bündel Po3 mit 10.0.0.0/30, SW1 .1 und SW2 .2, ausgehandelt per LACP. Spanning Tree darf dort nicht mitreden.

**Vorhersagen**

- Wo steht die IP-Adresse, und was passiert, wenn du die Ports erst bündelst und danach auf Layer 3 umstellst?
- Nimmt Verkehr von H1 zu H3 künftig Po3?
- Ein Dauerping von SW1 zu 10.0.0.2 läuft. Wie viele der beiden Kabel nutzt er?

**Abnahme:** `show etherchannel summary` zeigt `Po3(RU)`. Der Ping zu 10.0.0.2 überlebt den Ausfall eines Kabels. `show spanning-tree interface Port-channel3` liefert keine Instanz.

## Diagnose ohne Konfiguration

Bestimme für jeden Fall die Ursache, die Seite, auf der du änderst, und eine Beobachtung, die deine Annahme widerlegen würde.

```text
Fall 1   SW1: Po1(SU)  LACP   Gi0/0(P)  Gi0/1(s)
         Log SW1: Gi0/1 is not compatible with Gi0/0 and will be suspended (vlan mask is different)

Fall 2   SW1: Po1(SU)   -     Gi0/0(P)  Gi0/1(P)
         SW2: Po1(SD)  LACP   Gi0/0(I)  Gi0/1(I)

Fall 3   SW1: Po1(SD)  LACP   Gi0/0(I)  Gi0/1(I)     show lacp internal: Flags SP
         SW2: Po1(SD)  LACP   Gi0/0(I)  Gi0/1(I)     show lacp internal: Flags SP
```

<details><summary>Hinweis zu Stufe 1</summary>

Es gibt zwei Prioritäten: eine für den Switch und eine für den Port. Bei beiden gewinnt der niedrigere Wert.

</details>

<details><summary>Hinweis zu Stufe 3</summary>

Stelle zuerst die Eigenschaft der physischen Ports um, dann bündle sie.

</details>

[Lösung](solutions/AUSBAU.md) · [Zurück zu Lab 05](README.md)
