# Lab 06 – Spanning Tree, MST und Schutzfunktionen

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 06` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte SW1 bis SW4 und die Hosts; SW5 bleibt bis zum Schutztest aus. Prüfe auf SW3 mit `show vlan brief`, dass Gi1/0 in VLAN 10 liegt. Sende dann von H1 einen Ping zu H2 gemäß Adresstabelle.

**Dauer:** 90 min · **Niveau:** mittel bis schwer · **Nodes:** 2× iosv, 5× iosvl2

Vier Switches im Dreiecksverbund plus „Rogue“-Switch: Rapid-PVST, Root-Platzierung und Lastverteilung, Umstieg auf MST, PortFast, BPDU Guard, Root Guard, Loop Guard und typische STP-Fehler.

**Lernziele:** Nach diesem Lab kannst du …

- Die STP-Root-Wahl vorhersagen und gezielt steuern.
- MST mit Region, Instanzen und Prioritäten konfigurieren.
- PortFast, BPDU Guard und Root Guard sinnvoll einsetzen.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.1.c` | RSTP, MST und Schutzfunktionen | 65 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
        SW1 ───── SW2          Distribution (Root-Kandidaten)
        │ ╲     ╱ │
        │   ╲ ╱   │
        │   ╱ ╲   │
        SW3 ───── SW4          Access
        │         │
   H1 ──┤         └── H2      (beide VLAN 10)
   SW5 (Rogue, BPDU-Quelle) am Port Gi1/1 von SW3
```

| Link | Ports |
|---|---|
| SW1–SW2 | Gi0/0 ↔ Gi0/0 |
| SW1–SW3 | Gi0/1 ↔ Gi0/0 |
| SW1–SW4 | Gi0/2 ↔ Gi0/0 |
| SW2–SW3 | Gi0/1 ↔ Gi0/1 |
| SW2–SW4 | Gi0/2 ↔ Gi0/1 |
| SW3–SW4 | Gi0/2 ↔ Gi0/2 |
| H1 / H2 | SW3 Gi1/0 / SW4 Gi1/0 (VLAN 10) |
| SW5 | SW3 Gi1/1 ↔ SW5 Gi0/0 (im Aufbaulab zunächst abgeschaltet, im Reparaturlab aktiv) |

VLANs 10 und 20 sind angelegt, die sechs Verbindungen zwischen SW1 bis SW4 sind als Trunks vorkonfiguriert. Hosts: H1 10.10.10.11, H2 10.10.10.12 (/24).

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **Ausgangslage prüfen.** Kontrolliere auf SW1 bis SW4 mit `show interfaces trunk` die erlaubten VLANs 10 und 20 sowie das Native VLAN 99. Halte fest, welcher der redundanten Ports bereits blockiert.
   - **Prüfen:** H1 pingt H2. Prüfe auf SW3 und SW4 Gi1/0 in VLAN 10 und die gelernten Host-MACs mit `show mac address-table dynamic vlan 10`.
2. **Rapid-PVST lesen.** Führe auf SW3 `show spanning-tree vlan 10` aus.
   - **Prüfen:** Finde die Root (niedrigste Bridge-ID) und die Rolle jedes Ports: Root, Designated oder Alternate.
   - **Denkfrage:** Warum kann ein Alternate-Port in RSTP sofort übernehmen?
3. **Root festlegen.** Mache SW1 zur Root für VLAN 10 und SW2 zur Root für VLAN 20, jeweils mit dem anderen als Ersatz: `spanning-tree vlan X root primary` bzw. `secondary`.
   - **Prüfen:** `show spanning-tree root` zeigt für VLAN 10 SW1, für VLAN 20 SW2.
   - **Denkfrage:** Welche Priorität setzen `primary` und `secondary`? Wie kannst du mit `spanning-tree cost` die Pfadwahl beeinflussen?
4. **Auf MST umstellen.** Setze auf SW1 bis SW4 `spanning-tree mode mst` mit Region `ENCOR`, Revision 1, Instanz 1 = VLAN 10, Instanz 2 = VLAN 20. Prioritäten: Instanz 0 und 1 SW1 4096, Instanz 2 SW2 4096, der jeweils andere 8192.
   - **Prüfen:** `show spanning-tree mst configuration` ist auf SW1 bis SW4 gleich. Auf diesen sechs Links zeigt `show spanning-tree mst` keine Boundary-Ports.
   - **Denkfrage:** Warum müssen Name, Revision und VLAN-Zuordnung überall gleich sein, und was passiert sonst?
5. **Edge-Ports schützen.** Setze an den Ports von H1, H2 und an Gi1/1 (SW5) `spanning-tree portfast` und `spanning-tree bpduguard enable`. Schalte SW5 mit `no shutdown` ein.
   - **Erst vorhersagen:** Was geschieht mit dem Port zu SW5, sobald SW5 BPDUs sendet, und wer bleibt Root?
   - **Prüfen:** Der Port zu SW5 geht in den Zustand err-disabled, die Root bleibt SW1. Danach `errdisable recovery cause bpduguard` mit `errdisable recovery interval 60` setzen.
   - **Denkfrage:** Was ist der Unterschied zwischen BPDU Guard und BPDU Filter?
6. **Root Guard.** Setze `spanning-tree guard root` an den Ports der Distribution-Switches Richtung Access (SW1 Gi0/1, Gi0/2, SW2 Gi0/1, Gi0/2).
   - **Prüfen:** `show spanning-tree inconsistentports` ist leer, solange niemand eine bessere BPDU schickt.
   - **Denkfrage:** Was macht Root Guard, wenn doch eine bessere BPDU kommt, und warum blockiert er normale Nachbarn nicht?
7. **Loop Guard und UDLD.** Aktiviere Loop Guard auf den Uplinks der Access-Switches (`spanning-tree guard loop` oder global `spanning-tree loopguard default`) und `udld aggressive`.
   - **Prüfen:** `show spanning-tree summary` meldet `Loopguard Default is enabled` (oder `show spanning-tree interface <Port> detail` zeigt Loop Guard am Port). `show udld <Port>` meldet den Port als bidirektional, sofern das Image UDLD unterstützt.
   - **Denkfrage:** Welcher Fehler entsteht ohne die beiden, wenn ein Link nur noch in eine Richtung überträgt?
8. **Konvergenz messen.** Starte auf H1 `ping 10.10.10.12 repeat 1000` und schalte den Link zur Root ab.
   - **Erst vorhersagen:** Gehen bei Rapid-PVST nur wenige Pings verloren oder so viele wie bei klassischem STP mit 30 bis 50 Sekunden?
   - **Prüfen:** Zähle die verlorenen Pings. Bei Rapid-PVST und MST sind es nur wenige.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** RSTP hält den Alternate-Port als fertigen Ersatz für den Root-Port bereit. Fällt der Root-Port aus, wechselt der Alternate-Port direkt auf Forwarding, ohne Listening und Learning.
- **Zu 3:** `primary` setzt 24576 oder, falls nötig, einen Wert 4096 unter der aktuellen Root. `secondary` setzt 28672. Mit `spanning-tree cost` machst du einen Port teurer oder günstiger. Der Switch nimmt den Weg mit den geringsten Gesamtkosten zur Root (Standard kurz: 1 Gbit/s = 4, 100 Mbit/s = 19, lang: 1 Gbit/s = 20 000).
- **Zu 4:** Name, Revision und Digest müssen übereinstimmen. Der Digest bildet die VLAN-Instanz-Zuordnung ab. Weicht ein Wert ab, bildet der Switch eine eigene Region. Die Ports dazwischen werden Boundary-Ports, und dort laufen alle VLANs über die IST. Die Lastverteilung nach Instanz geht verloren.
- **Zu 5:** BPDU Guard schaltet den Port ab, sobald eine BPDU ankommt. Das ist laut und sicher. BPDU Filter am Interface unterdrückt BPDUs einfach. Hängt dort ein Switch, merkt STP nichts, und es kann eine Schleife entstehen.
- **Zu 6:** Kommt eine bessere BPDU, setzt Root Guard den Port auf root-inconsistent und blockiert ihn. Hören die besseren BPDUs auf, gibt er den Port von selbst wieder frei. Normale Nachbarn senden schlechtere BPDUs, die lässt Root Guard durch.
- **Zu 7:** Kommen auf einem Port keine BPDUs mehr an, hält STP den Weg für frei und schaltet einen blockierten Port auf Forwarding. Die Folge ist eine Schleife. Loop Guard setzt den Port in diesem Fall auf loop-inconsistent. UDLD erkennt die einseitige Verbindung und schaltet den Port ab.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **3 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

Arbeitsfolge für den gemeinsamen Startstand: 3 → 1 → 2. Behalte die Reparaturen bei. Starte SW5 mit, er spielt den fremden Switch aus Ticket 3.

**Ticket 1:** SW4 folgt der Lastverteilung je MST-Instanz nicht. **Soll:** SW4 hat keine Boundary-Ports zu den anderen Switches des Campus.

**Ticket 2:** Die Lastverteilung fehlt, Instanz 1 und Instanz 2 nutzen denselben Weg. **Soll:** SW2 ist Root für Instanz 2, SW1 bleibt Root für Instanz 1.

**Ticket 3:** Seit der fremde Switch SW5 an SW3 hängt, hat sich die Root verschoben. **Soll:** Die Root entspricht wieder dem Plan, und ein fremder Switch an diesem Port kann sie nicht mehr beeinflussen.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Im Reparaturlab zuerst 3, dann 1 und 2. SW4 meldet an den Uplinks `Bound(RSTP)`, obwohl alle vier Switches in dieselbe MST-Region gehören. Vergleiche Name einschließlich Großschreibung, Revision und VLAN-Zuordnung auf SW1 und SW4. Prüfe nach der Korrektur die Regionsgrenze und erst dann die Root-IDs.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Instanz 2 hat dieselbe Root wie Instanz 1 (SW1), die VLAN-Lastverteilung fehlt.

Falls `show spanning-tree mst 1` oder `2` keine Instanzinformationen liefert, prüfe auf SW1 und SW2 zuerst `show vlan brief` und die Zeile „Vlans allowed and active in management domain“ in `show interfaces trunk`. Die aktuellen Importdateien legen die VLANs lokal im VTP-Transparentmodus an. Bei einer älteren Instanz können VLAN 10 und 20 trotz korrektem Mapping fehlen. Lege in diesem Fall die VLANs gemäß Plan an und vergleiche dann die Root- und Bridge-Prioritäten beider Instanzen. Belege nach der Korrektur die geänderte Root von MST2 und die bestehende Root von MST1 auf beiden Switches.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Im Reparaturstand ist SW5 die fremde BPDU-Quelle. Starte ihn mit. Prüfe auf SW3 mit `show spanning-tree root` den Root-Port von MST0 und mit `show spanning-tree inconsistentports` die Auswirkungen auf die Uplinks. Falls Gi1/1 noch keine BPDUs empfängt, prüfe den Link zu SW5. Schütze den Edge-Port so, dass fremde BPDUs zur Abschaltung führen. Belege den Grund mit `show interfaces status err-disabled` und prüfe die Root-ID erneut.

</details>

## Verifikation
```
show spanning-tree
show spanning-tree mst configuration
show spanning-tree mst 1
show spanning-tree inconsistentports
show spanning-tree summary
show errdisable recovery
show udld neighbors
```

| Befehl | Das solltest du sehen |
|---|---|
| `show spanning-tree mst` | SW1 Root für Instanz 0 und 1, SW2 Root für Instanz 2 |
| `show spanning-tree mst 1` auf SW3 und SW4 | mindestens ein Alternate-Port, keine Boundary-Ports |
| `show interfaces status err-disabled` auf SW3 | der Port zu SW5, ausgelöst durch BPDU Guard |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Welcher Switch wird Root, wenn alle Prioritäten gleich sind?
<details><summary>Antwort</summary>

**Der Switch mit der niedrigsten MAC-Adresse.** Die Bridge-ID besteht aus Priorität und MAC. Bei gleicher Priorität entscheidet die MAC. Bei PVST+ ist die VLAN-ID in der Priorität enthalten (Extended System ID).

</details>

2. Ein Switch hat Port-Zustand `BKN*`. Was bedeutet das?
<details><summary>Antwort</summary>

**Der Port ist durch eine Schutzfunktion blockiert (Broken).** Ursachen sind Root Guard (`ROOT_Inc`), Loop Guard (`LOOP_Inc`) oder eine Type- bzw. PVID-Inkonsistenz. Welche es ist, zeigt `show spanning-tree inconsistentports`.

</details>

3. Warum PortFast **und** BPDU Guard?
<details><summary>Antwort</summary>

**PortFast spart die Wartezeit, BPDU Guard sichert sie ab.** PortFast schaltet einen Edge-Port sofort auf Forwarding. Hängt dort doch ein Switch, könnte eine Schleife entstehen. BPDU Guard schaltet den Port ab, sobald eine BPDU ankommt.

</details>

4. Wie setzt sich die Bridge-ID bei Rapid-PVST zusammen, und warum lässt sich die Priorität nur in Schritten von 4096 einstellen?
<details><summary>Antwort</summary>

**Priorität plus VLAN-Nummer, dahinter die MAC-Adresse.** Von den 16 Bit der Priorität sind 12 Bit für die VLAN-Nummer reserviert (Extended System ID). Für die eigentliche Priorität bleiben 4 Bit, also Vielfache von 4096. VLAN 10 mit Priorität 24576 erscheint als 24586.

</details>

## Teil D – Ausbau

[**Aufgaben zu Teil D**](AUSBAU.md) · 70 min · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml), Teil A ist darin fertig konfiguriert.

Drei Stufen ohne Befehlsliste: Kosten je MST-Instanz, Portpriorität bei parallelen Kabeln, BPDU Filter gegen BPDU Guard. Beginne erst, wenn du Teil A und B ohne Lösung schaffst.

## Prüfungsbezug
- Rapid-PVST hat eine Instanz pro VLAN, MST fasst VLANs zu Instanzen zusammen.
- Port-Rollen: Root, Designated, Alternate, Backup. Zustände: Discarding, Learning, Forwarding.
- Root Guard an Ports Richtung Access, BPDU Guard an Edge-Ports, Loop Guard an blockierenden Ports.
- Standardkosten 1 Gbit/s: 4 (kurz) bzw. 20 000 (lang). Priorität in Schritten von 4096, bei PVST plus VLAN-ID.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
- `solutions/AUSBAU.md`: Lösung zu Teil D (Spoiler!)
