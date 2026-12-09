# Lab 37 – Routenfilter: Prefix-Lists, AS-Path-Filter, Route-Maps und Distribute-Lists an einem Standort mit zwei Providern

**Plattform:** EVE-NG · **Dauer:** 110 min · **Niveau:** schwer

Ein Standort-Router hängt an zwei Providern und an einem internen EIGRP-Router. Jedes Filterwerkzeug sitzt dort, wo es im Betrieb hingehört: Prefix-Lists gegen Bogons und zu lange Präfixe, AS-Path-Filter mit regulären Ausdrücken, Route-Maps, die nach AS-Pfad Attribute setzen, ein Filter gegen Transit und Distribute-Lists, die festlegen, was in EIGRP hinein und hinaus darf. Lab 03, 27 und 34 zeigen einzelne dieser Werkzeuge, hier arbeiten sie zusammen.

**Lernziele:** Nach diesem Lab kannst du …

- Eingehende BGP-Routen mit einer Prefix-List nach Präfix und Länge filtern (`ge`/`le`).
- AS-Pfade mit regulären Ausdrücken (`^`, `$`, `_`, `[0-9]+`) beschreiben und mit `filter-list` filtern.
- Mit einer Route-Map nach AS-Pfad auswählen und Local Preference setzen, ohne andere Routen zu verlieren.
- Mit `^$` verhindern, dass der eigene Standort zum Transit wird, und Prepending nach außen setzen.
- In EIGRP mit `distribute-list` steuern, was ein Nachbar bekommt und was der Router selbst übernimmt.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.2.c` | Direktes eBGP | 61 |
| `Ziel::3.2.a` | EIGRP und OSPF vergleichen | 45 |

**So arbeitest du:** Importiere [`EVE-Import.zip`](EVE-Import.zip) in EVE-NG (siehe [Import in EVE-NG](../README.md#import-in-eve-ng)). Das Lab *Bauen* ist Teil A, das Lab *Reparieren* ist Teil B, Teil C = Üben. Ohne Import liegen die Konfigurationen als Textdateien vor (`build/`, `repair/`, `solutions/`), die du per Konsole einfügst (siehe [Manuell aufbauen](../README.md#manuell-aufbauen-ohne-import)). Die Interface-Namen sind **identisch zu CML**; die Aufgabentexte und Konfigurationen gelten unverändert.

## Aufbau in EVE-NG

### Nodes

| Node | EVE-Template | Hinweis | RAM (Richtwert, MB) |
|---|---|---|---|
| R1 | Cisco vIOS Router |  | 512 |
| R2 | Cisco vIOS Router |  | 512 |
| R3 | Cisco vIOS Router |  | 512 |
| R4 | Cisco vIOS Router |  | 512 |

Summe (alle Nodes als vIOS/…): ca. **2.0 GB RAM**.

### Verkabelung

| Von | Interface | Nach | Interface |
|---|---|---|---|
| R1 | Gi0/0 | R2 | Gi0/0 |
| R1 | Gi0/1 | R3 | Gi0/0 |
| R1 | Gi0/2 | R4 | Gi0/0 |

## Topologie

```
            ISP-A (R2, AS 65100)                 ISP-B (R3, AS 65200)
   100.1.0.0/24, 100.1.1-2.0/24 (AS 65300)   200.2.0.0/24, 200.2.1.0/24 (AS 65201)
   192.168.50.0/24, 100.1.128.0/25, Default   203.0.113.0/24 (AS 65201 65202)
                    Gi0/0 \                     / Gi0/0
              10.0.12.0/30 \                   / 10.0.13.0/30
                      Gi0/0  R1 (AS 65001)  Gi0/1
                               Gi0/2 | 10.0.14.0/30, EIGRP 100
                               Gi0/0 | R4 (intern)
                     10.4.0.0/24 bis 10.4.3.0/24, Management 10.4.10.0/24
```

| Link | Netz |
|---|---|
| R1 Gi0/0 – R2 Gi0/0 | 10.0.12.0/30 (.1/.2), eBGP 65001–65100 |
| R1 Gi0/1 – R3 Gi0/0 | 10.0.13.0/30 (.1/.2), eBGP 65001–65200 |
| R1 Gi0/2 – R4 Gi0/0 | 10.0.14.0/30 (.1/.2), EIGRP 100 |
| R1 eigenes Präfix | 10.4.0.0/22, statisch auf Null0 verankert |
| R4 Loopbacks | 10.4.0.1/24 bis 10.4.3.1/24, Management 10.4.10.1/24 |
| Loopback0 | R1 10.255.0.1 bis R4 10.255.0.4 (/32), Router-IDs |

R2, R3 und R4 sind fertig konfiguriert. R2 schickt eine Default-Route, eigene Netze, zwei Netze mit Ursprung AS 65300, ein privates Netz und ein /25. R3 schickt eigene Netze, ein Kundennetz und ein Netz, das zwei AS weiter entfernt liegt. R1 hat nur Adressen und die statische Route für das eigene Präfix, die Richtlinien baust du selbst.

**Vorgaben, die am Ende gelten sollen:**

1. Von ISP-A kommen keine privaten Netze (10/8, 192.168/16) und nichts Längeres als /24.
2. Von ISP-B nimmt R1 nur Netze an, die ISP-B selbst oder ein direkter Kunde von ISP-B erzeugt.
3. Netze mit Ursprung AS 65300 bevorzugt R1 über ISP-A (Local Preference 200), alle anderen Netze von ISP-A bleiben erhalten.
4. R1 ist kein Transit: Beide Provider bekommen nur 10.4.0.0/22, ISP-B mit zweifachem Prepending.
5. R4 bekommt aus BGP nur die Default-Route.
6. Das Management-Netz 10.4.10.0/24 übernimmt R1 nicht in seine Routing-Tabelle.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Lag die Vorhersage daneben, hast du genau die Stelle gefunden, an der dein Modell noch nicht stimmt. Die Auflösung steht ebenfalls bei den Antworten.

1. **Grundlage aufbauen.** Konfiguriere auf R1 `router bgp 65001` mit Router-ID 10.255.0.1, den beiden eBGP-Nachbarn 10.0.12.2 (AS 65100) und 10.0.13.2 (AS 65200) und `network 10.4.0.0 mask 255.255.252.0`. Starte `router eigrp 100` mit `network 10.0.14.0 0.0.0.3`.
   - **Prüfen:** `show ip bgp summary` zeigt beide Nachbarn mit einer Präfixzahl. `show ip eigrp neighbors` zeigt R4. `show ip route eigrp` enthält 10.4.0.0/24 bis 10.4.3.0/24 und 10.4.10.0/24.
2. **Ungefiltert lesen.** Sieh dir auf R1 `show ip bgp` an. Lies auf R2 `show ip bgp` und suche nach Netzen von ISP-B.
   - **Erst vorhersagen:** Welche der Netze in R1s Tabelle verstoßen gegen die Vorgaben 1 und 2? Und warum sieht R2 Netze von ISP-B?
   - **Prüfen:** R1 führt 192.168.50.0/24, 100.1.128.0/25 und 203.0.113.0/24 mit dem Pfad `65200 65201 65202`. R2 kennt 200.2.0.0/24 über `65001 65200`: R1 ist Transit.
   - **Denkfrage:** Warum ist ein Kundennetz als Transit gefährlich, selbst wenn wenig Verkehr fließt?
3. **Prefix-List eingehend.** Vorgabe 1. Lege `ip prefix-list BOGON-IN` an: `seq 5 deny 10.0.0.0/8 le 32`, `seq 10 deny 192.168.0.0/16 le 32`, `seq 15 permit 0.0.0.0/0 le 24`. Binde sie mit `neighbor 10.0.12.2 prefix-list BOGON-IN in` und wende sie mit `clear ip bgp 10.0.12.2 soft in` an.
   - **Erst vorhersagen:** Bleibt die Default-Route von ISP-A erhalten? Was geschieht mit 100.1.128.0/25?
   - **Prüfen:** `show ip bgp` enthält weder 192.168.50.0/24 noch 100.1.128.0/25, die Default-Route und 100.1.0.0/24 sind da. `show ip prefix-list detail BOGON-IN` zählt Treffer je Zeile.
   - **Denkfrage:** Was bedeutet `0.0.0.0/0 le 24`, und warum passt die Default-Route darauf?
4. **AS-Path-Filter eingehend.** Vorgabe 2. Lege `ip as-path access-list 10 permit ^65200$` und `ip as-path access-list 10 permit ^65200_[0-9]+$` an. Binde sie mit `neighbor 10.0.13.2 filter-list 10 in` und wende sie an. Teste vorher mit `show ip bgp regexp ^65200_[0-9]+$`.
   - **Erst vorhersagen:** Welche der drei Netze von ISP-B bleiben, und welcher Pfad fällt heraus?
   - **Prüfen:** 200.2.0.0/24 (Pfad `65200`) und 200.2.1.0/24 (Pfad `65200 65201`) bleiben, 203.0.113.0/24 fehlt. `show ip bgp filter-list 10` zeigt genau die beiden erlaubten Netze.
   - **Denkfrage:** Was bedeuten `^`, `$`, `_` und `[0-9]+`? Warum passt `^65200$` allein nicht auf das Kundennetz?
5. **Route-Map nach AS-Pfad.** Vorgabe 3. Lege `ip as-path access-list 20 permit _65300$` an. Baue `route-map ISPA-IN permit 10` mit `match as-path 20` und `set local-preference 200`, dazu `route-map ISPA-IN permit 20` ohne Bedingung. Binde sie mit `neighbor 10.0.12.2 route-map ISPA-IN in` und wende sie an.
   - **Erst vorhersagen:** Was würde passieren, wenn die Sequenz 20 fehlte?
   - **Prüfen:** `show ip bgp 100.1.1.0` zeigt `localpref 200`, `show ip bgp 100.1.0.0` die Standardvorgabe 100. `show route-map ISPA-IN` zählt Treffer in beiden Sequenzen.
   - **Denkfrage:** Prefix-List und Route-Map hängen jetzt beide am selben Nachbarn. Muss eine Route beide bestehen?
6. **Kein Transit, Prepending nach außen.** Vorgabe 4. Lege `ip as-path access-list 1 permit ^$` an und binde sie an beide Nachbarn mit `filter-list 1 out`. Baue `route-map ISPB-OUT permit 10` mit `set as-path prepend 65001 65001` und binde sie an ISP-B ausgehend. Wende alles mit `clear ip bgp * soft out` an.
   - **Erst vorhersagen:** Wie lang ist der AS-Pfad zu 10.4.0.0/22, den R3 sieht?
   - **Prüfen:** R2 kennt nur noch 10.4.0.0/22 von R1, `show ip bgp 200.2.0.0` meldet dort `Network not in table`. R3 zeigt für 10.4.0.0/22 den Pfad `65001 65001 65001`.
   - **Denkfrage:** Warum steht `^$` für „selbst erzeugt“? In welchem Moment fügt R1 seine eigene AS-Nummer ein?
7. **Default-Route nach innen.** Vorgabe 5. Setze unter `router eigrp 100` `redistribute bgp 65001 metric 10000 100 255 1 1500`. Lege `ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0` an und binde sie mit `distribute-list prefix DEFAULT-ONLY out GigabitEthernet0/2`.
   - **Erst vorhersagen:** Wie viele externe EIGRP-Routen sieht R4 vor und nach der Distribute-List?
   - **Prüfen:** `show ip route eigrp` auf R4 zeigt nur noch `D*EX 0.0.0.0/0`. `show ip route 100.1.0.0` auf R4 meldet `Network not in table`.
   - **Denkfrage:** Warum filtert die Distribute-List hier nach der Redistribution, und was wäre der Unterschied zu einer Route-Map an `redistribute`?
8. **Ein Netz lokal ausblenden.** Vorgabe 6. Lege `ip prefix-list NO-MGMT seq 5 deny 10.4.10.0/24` und `seq 10 permit 0.0.0.0/0 le 32` an. Binde sie mit `distribute-list prefix NO-MGMT in GigabitEthernet0/2`.
   - **Erst vorhersagen:** Kennt R1 danach noch 10.4.10.0/24? Kennt R4 es noch?
   - **Prüfen:** `show ip route 10.4.10.0` auf R1 meldet `Network not in table`, 10.4.1.0/24 ist weiter da. R4 hat 10.4.10.0/24 als `C`.
   - **Denkfrage:** EIGRP ist ein Distanzvektor-Protokoll. Warum wirkt `distribute-list in` hier anders als bei OSPF in Lab 34?
9. **Werkzeuge zuordnen.** Ordne Prefix-List, AS-Path-Access-List mit `filter-list`, Route-Map und Distribute-List jeweils zu: Wonach wählt das Werkzeug aus? Kann es Attribute ändern? Wo hast du es in diesem Lab eingesetzt?
   - **Prüfen:** Für alle vier Werkzeuge stehen Auswahlkriterium, Attributänderung ja oder nein und der Einsatzort aus diesem Lab fest.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** R1 nimmt ohne Filter alles an, was die Provider schicken, und gibt alles weiter. Wird R1 Transit, kann ein Provider Verkehr anderer Kunden über deine Leitungen schicken. Das kostet Bandbreite, und eine Störung bei dir wird zur Störung im Internet.
- **Zu 3:** `0.0.0.0/0 le 24` heißt: irgendein Präfix mit einer Länge von 0 bis 24. Die Default-Route hat die Länge 0 und passt deshalb. Ohne `le` würde die Zeile nur die Default-Route selbst treffen.
- **Zu 4:** `^` ist der Anfang, `$` das Ende des Pfads. `_` steht für einen Trenner: Leerzeichen, Anfang, Ende, Komma oder Klammer. `[0-9]+` ist mindestens eine Ziffer. `^65200$` passt nur auf den Pfad aus genau einer AS. Das Kundennetz hat den Pfad `65200 65201` und braucht deshalb die zweite Zeile.
- **Zu 5:** Ohne die Sequenz 20 greift am Ende der Route-Map das stille `deny`. Von ISP-A kämen nur noch die Netze aus AS 65300 an, auch die Default-Route fiele weg. Prefix-List und Route-Map wirken nacheinander, eine Route muss beide bestehen.
- **Zu 6:** Selbst erzeugte Routen haben in der eigenen Tabelle einen leeren AS-Pfad. Die eigene AS-Nummer fügt R1 erst beim Senden an einen eBGP-Nachbarn ein, nach der Prüfung des Filters. Deshalb passt `^$` genau auf die eigenen Netze.
- **Zu 7:** Die Distribute-List wirkt auf die Updates, die R1 über Gi0/2 schickt, also nach der Redistribution. Eine Route-Map an `redistribute` entscheidet schon beim Übernehmen in EIGRP und könnte dabei auch Metrik oder Tag setzen. Für reines Ausblenden reichen beide, die Route-Map kann mehr.
- **Zu 8:** EIGRP verschickt Routen, keine LSAs. `distribute-list in` verwirft die Route beim Empfang, R1 gibt sie deshalb auch nicht weiter. Bei OSPF bleibt das LSA in der Datenbank und wird weiter verteilt, nur die eigene Routing-Tabelle bleibt leer.
- **Zu 9:** **Prefix-List:** Präfix und Länge, ändert nichts, hier BOGON-IN, DEFAULT-ONLY, NO-MGMT. **AS-Path-Access-List mit `filter-list`:** AS-Pfad, ändert nichts, hier Liste 10 und 1. **Route-Map:** beliebige Kriterien, kann Attribute setzen, hier ISPA-IN und ISPB-OUT. **Distribute-List:** bindet eine Prefix-List oder ACL an ein Routing-Protokoll und eine Richtung, hier in EIGRP.

</details>

## Teil B – Reparieren

Öffne das importierte Lab *Reparieren* und starte alle Nodes. Ohne Import: Nodes zurücksetzen (Rechtsklick → *Wipe*) und `repair/<Node>.cfg` einspielen. Alle Geräte sind vollständig konfiguriert, aber es stecken **6 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** Die Session zu ISP-A ist Established, aber R1 lernt von ISP-A kein einziges Präfix, auch keine Default-Route.

**Ticket 2:** Das Kundennetz 200.2.1.0/24 hinter ISP-B fehlt auf R1, 200.2.0.0/24 von ISP-B ist vorhanden.

**Ticket 3:** Nach der Reparatur von Ticket 1 kommen von ISP-A nur zwei Netze an, beide mit Ursprung AS 65300. Die Default-Route fehlt weiter.

**Ticket 4:** ISP-A meldet, dass dein AS ihm Netze von ISP-B anbietet.

**Ticket 5:** R4 kennt neben der Default-Route plötzlich zahlreiche externe Netze aus dem Internet.

**Ticket 6:** Die EIGRP-Nachbarschaft zu R4 steht, trotzdem kennt R1 keine einzige Route mehr zu den Netzen hinter R4.

## Verifikation
```
show ip bgp summary
show ip bgp
show ip bgp regexp ^65200_[0-9]+$
show ip bgp filter-list 10
show ip prefix-list detail
show route-map
show ip bgp neighbors 10.0.12.2 advertised-routes
show ip route eigrp                         ! auf R4
show ip route 10.4.10.0
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ip bgp` auf R1 | kein 192.168.50.0/24, kein 100.1.128.0/25, kein 203.0.113.0/24; Default, 100.1.0.0/24, 200.2.0.0/24, 200.2.1.0/24 vorhanden |
| `show ip bgp 100.1.1.0` auf R1 | `localpref 200` |
| `show ip bgp` auf R2 | von R1 nur 10.4.0.0/22 |
| `show ip bgp 10.4.0.0` auf R3 | Pfad `65001 65001 65001` |
| `show ip route eigrp` auf R4 | nur `D*EX 0.0.0.0/0` |
| `show ip route 10.4.10.0` auf R1 | `Network not in table`, 10.4.1.0/24 vorhanden |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Warum ist `ip as-path access-list 5 permit 65200` ohne `^`, `$` oder `_` gefährlich?
<details><summary>Antwort</summary>

**Weil es auf jede Zeichenfolge passt, die 65200 enthält.** Der Ausdruck trifft auch 165200, 65200x oder einen Pfad, in dem 65200 irgendwo in der Mitte steht. Mit `_65200_` passt er nur auf die ganze AS-Nummer an beliebiger Stelle, mit `^65200` nur auf den direkten Nachbarn.

</details>

2. Was kann eine Prefix-List, was eine Standard-ACL in einer Distribute-List nicht kann?
<details><summary>Antwort</summary>

**Sie prüft die Präfixlänge.** Mit `ge` und `le` unterscheidet sie 10.0.0.0/8 von 10.0.0.0/24. Eine Standard-ACL vergleicht nur die Netzadresse mit einer Wildcard und sieht die Maske der Route nicht.

</details>

3. Du änderst eine eingehende Route-Map. Warum ändert sich in `show ip bgp` zunächst nichts?
<details><summary>Antwort</summary>

**Weil BGP die Richtlinie nur auf neue Updates anwendet.** Bereits gelernte Routen bleiben, bis du sie mit `clear ip bgp <Nachbar> soft in` neu bewerten lässt. Ein hartes `clear ip bgp` würde die Session abbauen.

</details>

4. Wann nimmst du eine Route-Map statt einer `filter-list`?
<details><summary>Antwort</summary>

**Wenn du nicht nur annehmen oder ablehnen, sondern auch Attribute setzen willst.** Eine `filter-list` entscheidet nur nach dem AS-Pfad. Eine Route-Map kann AS-Pfad, Präfix, Community und anderes kombinieren und dabei Local Preference, MED, Community oder Prepending setzen.

</details>

## Prüfungsbezug
- Prefix-List: Präfix und Länge, `ge`/`le`, Reihenfolge nach `seq`, am Ende stilles `deny`.
- AS-Path-Regex: `^` Anfang, `$` Ende, `_` Trenner, `.` beliebiges Zeichen, `*`/`+` Wiederholung, `[0-9]` Ziffer. `^$` = selbst erzeugt.
- BGP-Filter am Nachbarn: `prefix-list`, `filter-list` (AS-Pfad), `route-map`, `distribute-list`. Eine Route muss alle bestehen.
- Route-Map: Sequenzen von oben, erste passende gewinnt, `permit` ohne `match` passt immer, am Ende stilles `deny`.
- Änderungen an Richtlinien mit `clear ip bgp … soft in|out` anwenden.
- Distribute-List in EIGRP: `in` verhindert Übernahme und Weitergabe, `out` filtert Updates, auch redistribuierte Routen.

## Lösungen

- `solutions/<Node>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)

Die gleiche Topologie gibt es als CML-Import: [`../../CML-Labs/37-Routenfilter-RouteMap-ASPath/`](../../CML-Labs/37-Routenfilter-RouteMap-ASPath/).
