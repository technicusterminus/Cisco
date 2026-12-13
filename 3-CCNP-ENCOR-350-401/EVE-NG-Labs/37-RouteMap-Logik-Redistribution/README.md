# Lab 37 – Route-Maps: Match-Logik, Sequenzen und Prefix-Listen bei der Redistribution

**Plattform:** EVE-NG · **Dauer:** 100 min · **Niveau:** mittel

Route-Maps kommen in den Labs 03, 26, 27, 29 und 34 vor, dort aber immer als Mittel zum Zweck. Hier ist die Route-Map selbst das Thema: wie IOS die Sequenzen abarbeitet, wann zwei `match`-Bedingungen UND und wann ODER bedeuten, was das stille `deny` am Ende bewirkt und wie `ge`/`le` in einer Prefix-Liste zählen. Als Spielfeld dient die Redistribution von Connected- und statischen Routen nach OSPF, weil man jedes Ergebnis direkt in der Routing-Tabelle des Nachbarn ablesen kann.

**Lernziele:** Nach diesem Lab kannst du …

- Die Abarbeitung einer Route-Map vorhersagen: Sequenzen in Reihenfolge, erster Treffer gewinnt, am Ende stilles `deny`.
- UND (mehrere `match`-Zeilen) und ODER (mehrere Werte in einer `match`-Zeile) gezielt einsetzen.
- Prefix-Listen mit `ge` und `le` so schreiben, dass genau die gewünschten Präfixlängen passen.
- Mit `set metric`, `set metric-type` und `set tag` die Eigenschaften externer OSPF-Routen steuern.
- Einen Route-Tag weiter hinten im Netz mit `distribute-list route-map … in` auswerten und die Wirkung auf RIB und LSDB unterscheiden.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.2.b` | OSPFv2 und OSPFv3 | 86 |
| `Ziel::3.2.a` | EIGRP und OSPF vergleichen | 45 |

**So arbeitest du:** Importiere [`EVE-Import.zip`](EVE-Import.zip) in EVE-NG (siehe [Import in EVE-NG](../README.md#import-in-eve-ng)). Das Lab *Bauen* ist Teil A, das Lab *Reparieren* ist Teil B, Teil C = Üben. Ohne Import liegen die Konfigurationen als Textdateien vor (`build/`, `repair/`, `solutions/`), die du per Konsole einfügst (siehe [Manuell aufbauen](../README.md#manuell-aufbauen-ohne-import)). Die Interface-Namen sind **identisch zu CML**; die Aufgabentexte und Konfigurationen gelten unverändert.

## Aufbau in EVE-NG

### Nodes

| Node | EVE-Template | Hinweis | RAM (Richtwert, MB) |
|---|---|---|---|
| R1 | Cisco vIOS Router |  | 512 |
| R2 | Cisco vIOS Router |  | 512 |
| R3 | Cisco vIOS Router |  | 512 |

Summe (alle Nodes als vIOS/…): ca. **1.5 GB RAM**.

### Verkabelung

| Von | Interface | Nach | Interface |
|---|---|---|---|
| R1 | Gi0/0 | R2 | Gi0/0 |
| R2 | Gi0/1 | R3 | Gi0/0 |

## Topologie

```
  R1 (ASBR) ──────────────── R2 ──────────────── R3
       Gi0/0          Gi0/0     Gi0/1      Gi0/0
  Lo1–Lo3 172.16.1–3.0/24                    Beobachter
  statisch auf Null0: 10.50.0.0/16, 10.50.1.0/24 (Tag 7),
  10.50.2.0/25, 10.50.3.0/26, 192.168.100.0/24 (Tag 7)
```

| Link | Netz |
|---|---|
| R1 Gi0/0 – R2 Gi0/0 | 10.0.12.0/30 (.1/.2), OSPF Area 0 |
| R2 Gi0/1 – R3 Gi0/0 | 10.0.23.0/30 (.1/.2), OSPF Area 0 |
| R1 Loopback1 bis 3 | 172.16.1.1/24 bis 172.16.3.1/24, nicht im OSPF |
| R1 statisch auf Null0 | 10.50.0.0/16, 10.50.1.0/24 Tag 7, 10.50.2.0/25, 10.50.3.0/26, 192.168.100.0/24 Tag 7 |

Loopback0: R1 10.255.0.1 bis R3 10.255.0.3 (/32), alle in Area 0. Adressen, OSPF und die statischen Routen sind vorhanden. Du baust nur die Prefix-Liste und die Route-Maps.

**Vorgaben, die am Ende gelten sollen:**

1. Von den Loopbacks auf R1 gelangen nur Loopback1 und Loopback2 ins OSPF, als `O E2` mit Metrik 50 und Tag 100.
2. Aus dem Block 10.50.0.0/16 gelangen nur Präfixe mit der Länge /24 oder /25 ins OSPF, alle als `O E1` mit Tag 200.
3. Trägt eine solche statische Route den Tag 7, bekommt sie die Startmetrik 10, sonst 30.
4. 192.168.100.0/24 verlässt R1 nicht, obwohl die Route ebenfalls Tag 7 trägt.
5. R3 trägt keine Route mit Tag 100 in seine Routing-Tabelle ein. R2 behält sie.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Lag die Vorhersage daneben, hast du genau die Stelle gefunden, an der dein Modell noch nicht stimmt. Die Auflösung steht ebenfalls bei den Antworten.

1. **Ausgangslage erfassen.** Prüfe auf R1 `show ip route static` und `show ip route connected`, auf R2 und R3 `show ip route ospf`.
   - **Prüfen:** R2 und R3 kennen nur die Transitnetze und Loopback0-Adressen. Auf R1 tragen 10.50.1.0/24 und 192.168.100.0/24 in `show ip route 10.50.1.0` den Tag 7.
   - **Denkfrage:** Woran siehst du in der Routing-Tabelle, dass eine Route einen Tag hat?
2. **Redistribution ohne Route-Map.** Setze auf R1 unter `router ospf 1` testweise `redistribute connected subnets`.
   - **Erst vorhersagen:** Welche Netze erscheinen auf R3 als `O E2`? Nur die drei Loopbacks oder mehr?
   - **Prüfen:** R3 sieht 172.16.1.0/24 bis 172.16.3.0/24 als `O E2` mit Metrik 20. Das Transitnetz 10.0.12.0/30 erscheint nicht als E2, weil es bereits intern bekannt ist. Entferne die Zeile wieder.
   - **Denkfrage:** Warum ist eine Redistribution ohne Route-Map im Betrieb fast immer ein Fehler?
3. **ODER in einer Zeile.** Vorgabe 1. Lege die Route-Map `CONN-TO-OSPF` an: Sequenz 10 `permit` mit `match interface Loopback1 Loopback2`, `set metric 50` und `set tag 100`. Verteile mit `redistribute connected subnets route-map CONN-TO-OSPF`.
   - **Erst vorhersagen:** Was passiert mit Loopback3, für die es keine Sequenz gibt?
   - **Prüfen:** R3 zeigt 172.16.1.0/24 und 172.16.2.0/24 als `O E2` mit `[110/50]`. `show ip route 172.16.1.0` nennt `Tag 100`. 172.16.3.0/24 fehlt.
   - **Denkfrage:** Zwei Werte in *einer* `match`-Zeile: Muss die Route beide erfüllen oder einen davon?
4. **Prefix-Liste mit Längenbereich.** Vorgabe 2. Lege `ip prefix-list P50 seq 5 permit 10.50.0.0/16 ge 24 le 25` an. Prüfe mit `show ip prefix-list P50`.
   - **Erst vorhersagen:** Welche der vier statischen Routen aus 10.50.0.0/16 passen: /16, /24, /25, /26?
   - **Denkfrage:** Was würde `permit 10.50.0.0/16 le 25` (ohne `ge`) zusätzlich erlauben, und was `permit 10.50.0.0/16` ganz ohne `ge`/`le`?
5. **UND über zwei Zeilen.** Vorgabe 3 und 4. Lege die Route-Map `STATIC-TO-OSPF` an. Sequenz 10 `permit`: `match ip address prefix-list P50` und in einer **zweiten Zeile** `match tag 7`, dazu `set metric 10`, `set metric-type type-1` und `set tag 200`. Verteile mit `redistribute static subnets route-map STATIC-TO-OSPF`.
   - **Erst vorhersagen:** Welche statischen Routen erscheinen jetzt auf R3? Denk an 192.168.100.0/24 mit Tag 7 und an 10.50.2.0/25 ohne Tag.
   - **Prüfen:** R3 zeigt nur `O E1 10.50.1.0/24 [110/12]` mit Tag 200. 192.168.100.0/24 und 10.50.2.0/25 fehlen.
   - **Denkfrage:** Warum ist die Metrik auf R3 12 und nicht 10?
6. **Zweite Sequenz.** Ergänze Sequenz 20 `permit` mit `match ip address prefix-list P50`, `set metric 30`, `set metric-type type-1` und `set tag 200`.
   - **Erst vorhersagen:** Bekommt 10.50.1.0/24 jetzt Metrik 10 oder 30? Es passt ja auf beide Sequenzen.
   - **Prüfen:** R3: `O E1 10.50.1.0/24 [110/12]` und `O E1 10.50.2.0/25 [110/32]`, beide mit Tag 200. 10.50.0.0/16, 10.50.3.0/26 und 192.168.100.0/24 fehlen.
   - **Denkfrage:** Was würde passieren, wenn du die beiden Sequenzen vertauschst (Nummern 10 und 20 tauschen)?
7. **Das stille `deny` sichtbar machen.** Lies `show route-map STATIC-TO-OSPF` und `show ip ospf database external` auf R1.
   - **Prüfen:** Es gibt genau vier Type-5-LSAs von R1: zwei 172.16-Netze und zwei 10.50-Netze. 192.168.100.0/24 hat kein LSA, obwohl keine Zeile es ausdrücklich verbietet. `show route-map` zeigt dir die Sequenzen, zählt bei der Redistribution aber keine Treffer. Den Beweis liefert die LSDB.
   - **Denkfrage:** Wie würdest du eine Route-Map schreiben, die *nur* 192.168.100.0/24 verbietet und alles andere unverändert durchlässt?
8. **Tag weiter hinten auswerten.** Vorgabe 5. Lege auf R3 die Route-Map `R3-IN` an: Sequenz 10 `deny` mit `match tag 100`, Sequenz 20 `permit` ohne `match`. Setze unter `router ospf 1` den Befehl `distribute-list route-map R3-IN in`.
   - **Erst vorhersagen:** Verschwinden die Netze 172.16.1.0/24 und 172.16.2.0/24 nur auf R3 oder auch auf R2? Und aus der LSDB von R3?
   - **Prüfen:** R3: keine 172.16-Routen mehr in `show ip route`, die Type-5-LSAs stehen weiter in `show ip ospf database external`. R2: beide Routen vorhanden. Die 10.50-Netze sind auf R3 weiter da.
   - **Denkfrage:** Was wäre ohne Sequenz 20 passiert?
9. **Zuordnen.** Schreibe aus dem Gedächtnis für jede Zeile auf, ob sie UND, ODER oder keines von beiden bedeutet: zwei `match`-Zeilen in einer Sequenz, zwei Werte in einer `match`-Zeile, zwei Sequenzen mit je einer `match`-Zeile, eine Sequenz ohne `match`.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** `show ip route 10.50.1.0` nennt unter `Known via "static"` die Zeile `Tag 7`. In der Kurzansicht von `show ip route` stehen Tags nicht.
- **Zu 2:** Alle drei Loopbacks erscheinen als E2 mit Metrik 20, und jedes weitere Interface, das man später anlegt, ebenfalls, ohne dass es jemand merkt. Die Transitnetze sind schon intern in OSPF, deshalb bevorzugt OSPF die interne Route. Ohne Route-Map gibt es keine Auswahl, keine Metrik und keinen Tag.
- **Zu 3:** **Einen davon (ODER).** Loopback3 passt auf keine Sequenz und fällt durch das stille `deny` am Ende. Eine Route-Map, die nur `permit`-Sequenzen hat, ist deshalb immer zugleich ein Filter.
- **Zu 4:** Passen: **/24 und /25**, also 10.50.1.0/24 und 10.50.2.0/25. Nicht passen: /16 (kürzer als `ge 24`) und /26 (länger als `le 25`). `le 25` ohne `ge` erlaubt alle Längen von 16 bis 25, also auch das /16. Ganz ohne `ge`/`le` passt nur exakt 10.50.0.0/16.
- **Zu 5:** Nur **10.50.1.0/24**. Zwei `match`-Zeilen in einer Sequenz sind UND: 192.168.100.0/24 hat Tag 7, liegt aber nicht in P50. 10.50.2.0/25 liegt in P50, hat aber keinen Tag. Metrik 12: Bei E1 addiert OSPF die internen Kosten bis zum ASBR, hier zwei Gigabit-Links mit je Kosten 1.
- **Zu 6:** **Metrik 10.** IOS prüft die Sequenzen in aufsteigender Reihenfolge und hört beim ersten Treffer auf. Vertauscht man die Nummern, trifft die allgemeine Sequenz zuerst: Beide Netze bekämen Metrik 30, die speziellere Sequenz würde nie erreicht. Spezielles gehört nach vorn.
- **Zu 7:** Vier Type-5-LSAs: 172.16.1.0, 172.16.2.0, 10.50.1.0, 10.50.2.0. Jede Route-Map endet mit einem stillen `deny`. Um *nur* ein Netz zu verbieten: Sequenz 10 `deny` mit `match ip address prefix-list` für dieses Netz, Sequenz 20 `permit` ohne `match` (passt auf alles).
- **Zu 8:** Nur auf **R3**, und nur in der Routing-Tabelle. `distribute-list … in` filtert in OSPF nach der SPF-Berechnung, die LSDB bleibt auf allen Routern der Area gleich. Ohne Sequenz 20 hätte das stille `deny` alle OSPF-Routen aus der Routing-Tabelle von R3 entfernt, auch die internen.
- **Zu 9:** **UND:** zwei `match`-Zeilen in einer Sequenz. **ODER:** zwei Werte in einer `match`-Zeile, ebenso zwei Sequenzen (die erste passende gewinnt). **Keines:** eine Sequenz ohne `match` passt auf alles. Bei `permit` ist sie ein „Rest erlauben“, bei `deny` ein „Rest verbieten“.

</details>

## Teil B – Reparieren

Öffne das importierte Lab *Reparieren* und starte alle Nodes. Ohne Import: Nodes zurücksetzen (Rechtsklick → *Wipe*) und `repair/<Node>.cfg` einspielen. Alle Geräte sind vollständig konfiguriert, aber es stecken **5 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

Manche Symptome zeigen sich erst, wenn ein anderer Fehler behoben ist. Das ist gewollt: Arbeite von unten nach oben (Underlay, Control Plane, Daten).

**Ticket 1:** R2 kennt 10.50.0.0/16 als externe OSPF-Route. Laut Vorgabe 2 dürfen aus diesem Block nur /24 und /25 ins OSPF.

**Ticket 2:** R2 kennt 192.168.100.0/24 als `O E1` mit Metrik 11. Das Netz soll R1 nicht verlassen.

**Ticket 3:** Weder R2 noch R3 kennen 172.16.1.0/24 und 172.16.2.0/24. Auf R1 sind Loopback1 und Loopback2 `up/up`.

Prüfe auf R1, welche Route-Maps es gibt und welche an der Redistribution hängt. Belege die Reparatur mit `show ip ospf database external 172.16.1.0` auf R2.

**Ticket 4:** Auf R2 erscheint 10.50.2.0/25 als `O E2` mit Metrik 30, 10.50.1.0/24 dagegen als `O E1`. Beide sollen E1 sein.

**Ticket 5:** R3 hat keine 10.50-Netze in der Routing-Tabelle, dafür 172.16.1.0/24 und 172.16.2.0/24. Auf R2 ist alles wie vorgesehen.

## Verifikation
```
show ip prefix-list P50
show route-map                 ! Sequenzen, match und set
show ip route ospf
show ip route 10.50.1.0         ! Tag, Metrik, Typ
show ip ospf database external
show ip ospf database external 10.50.2.0   ! Metric Type
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ip route ospf` auf R2 | `O E2` 172.16.1.0/24 und 172.16.2.0/24 `[110/50]`, `O E1` 10.50.1.0/24 `[110/11]` und 10.50.2.0/25 `[110/31]` |
| `show ip route ospf` auf R3 | `O E1` 10.50.1.0/24 `[110/12]` und 10.50.2.0/25 `[110/32]`, keine 172.16-Netze |
| `show ip route 10.50.1.0` auf R3 | `Tag 200`, `type extern 1` |
| `show ip ospf database external` auf R1 | vier Type-5-LSAs, keines für 10.50.0.0/16, 10.50.3.0/26, 172.16.3.0/24 oder 192.168.100.0/24 |
| `show ip ospf database external` auf R3 | dieselben vier LSAs wie auf R1 |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Eine Sequenz lautet `route-map X deny 10` mit `match ip address 10`. Die ACL 10 enthält `deny 10.1.1.0 0.0.0.255`. Was passiert mit 10.1.1.0/24?
<details><summary>Antwort</summary>

**Die Sequenz passt nicht, die Route geht zur nächsten Sequenz.** Das `deny` in der ACL heißt nur „kein Treffer“. Ob die Route verworfen oder übernommen wird, entscheidet allein `permit` oder `deny` der Route-Map-Sequenz. Eine doppelte Verneinung lässt die Route also nicht durch, sondern einfach weiterlaufen. Folgt keine passende Sequenz mehr, greift das stille `deny`.

</details>

2. Unter `router ospf 1` steht `redistribute static subnets route-map RM`, aber `RM` existiert nicht. Was wird verteilt?
<details><summary>Antwort</summary>

**Nichts.** Bei der Redistribution gilt eine nicht vorhandene Route-Map wie eine, die alles verbietet. Bei einem BGP-Nachbarn mit nicht vorhandener Route-Map ist es genauso. Bei PBR ist es anders: Fehlt die Route-Map, wird normal geroutet. Deshalb nach jeder Änderung `show route-map` lesen.

</details>

3. Kann man in einer Route-Map für die Redistribution `continue` verwenden, um nach einem Treffer eine weitere Sequenz auszuwerten?
<details><summary>Antwort</summary>

**Nein, `continue` gibt es nur in BGP-Route-Maps.** Bei der Redistribution endet die Auswertung immer beim ersten Treffer. Wer zwei Eigenschaften kombinieren will, schreibt alle `set`-Befehle in jede passende Sequenz (siehe Ticket 4). Lab 38 zeigt `continue` bei BGP.

</details>

4. Was ist der Unterschied zwischen `match ip address prefix-list P` und `match ip address P`?
<details><summary>Antwort</summary>

**Ohne `prefix-list` erwartet IOS eine ACL mit diesem Namen oder dieser Nummer.** Mit einer Standard-ACL prüft man nur die Netzadresse, nicht die Präfixlänge: `permit 10.50.0.0 0.0.255.255` trifft das /16, das /24 und das /26 gleichermaßen. Für Routenfilter ist die Prefix-Liste das genauere Werkzeug.

</details>

## Prüfungsbezug
- Route-Map: Sequenzen aufsteigend, erster Treffer gewinnt, am Ende stilles `deny`.
- Mehrere `match`-Zeilen in einer Sequenz = UND. Mehrere Werte in einer `match`-Zeile = ODER.
- Sequenz ohne `match` passt auf alles. `permit` ohne `match` am Ende = Rest erlauben.
- `deny` in der ACL oder Prefix-Liste bedeutet „kein Treffer“, nicht „verwerfen“.
- Prefix-Liste: ohne `ge`/`le` exakte Länge. `ge` setzt die Untergrenze, `le` die Obergrenze, beide nur für Präfixe innerhalb des Netzes.
- `set`-Befehle wirken nur in ihrer Sequenz. Bei OSPF-Redistribution: `set metric`, `set metric-type type-1|type-2`, `set tag`.
- Nicht vorhandene Route-Map: Redistribution und BGP verteilen nichts, PBR routet normal.

## Lösungen

- `solutions/<Node>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)

Die gleiche Topologie gibt es als CML-Import: [`../../CML-Labs/37-RouteMap-Logik-Redistribution/`](../../CML-Labs/37-RouteMap-Logik-Redistribution/).
