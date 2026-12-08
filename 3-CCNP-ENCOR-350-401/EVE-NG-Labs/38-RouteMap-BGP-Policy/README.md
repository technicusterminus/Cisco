# Lab 38 – Route-Maps als BGP-Policy: Communities, continue und Filter in beide Richtungen

**Plattform:** EVE-NG · **Dauer:** 110 min · **Niveau:** schwer

Lab 03 zeigt AS-Path-Prepending und Local Preference, Lab 26 reicht Communities über einen Route Reflector weiter. Hier baust du am Rand eines Dual-Homed-Standorts eine vollständige Policy aus Route-Maps: Eingehend werten Communities des Ziel-AS die Pfadwahl, zu lange Präfixe werden verworfen und jede Route bekommt eine Herkunftsmarke. Ausgehend verhindert eine AS-Path-Liste, dass der Standort zum Transit wird. Dabei lernst du `continue`, `set community … additive` und warum eine halb fertige Route-Map sofort alles abschneidet.

**Lernziele:** Nach diesem Lab kannst du …

- Eine BGP-Route-Map eingehend und ausgehend an einen Nachbarn binden und mit Soft Reset wirksam machen.
- Mit `match community` auf Communities eines fremden AS reagieren und die Local Preference setzen.
- Mit `continue` nach einem Treffer eine weitere Sequenz auswerten lassen und `additive` bei `set community` begründen.
- Mit `ip as-path access-list … ^$` nur eigene Netze ankündigen und einen Transit-Leck erkennen.
- Vorhersagen, was eine Route-Map tut, die nur aus einer `deny`-Sequenz besteht.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.2.c` | Direktes eBGP | 61 |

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
| R2 | Gi0/1 | R4 | Gi0/0 |
| R3 | Gi0/1 | R4 | Gi0/1 |

## Topologie

```
                      ISP-A  R2 (AS 65100)
                Gi0/0 /                    \ Gi0/1
         Gi0/0       /                      \       Gi0/0
  R1 (AS 65001)                               R4 (AS 65300)
  Lo1 192.0.2.0/24                            Lo1 100.64.10.0/24  (65300:10)
  Lo2 198.51.100.0/24                         Lo2 100.64.20.0/24  (65300:20)
         Gi0/1       \                      /       Gi0/1     Lo3 100.64.30.128/25
                Gi0/0 \                    / Gi0/1             Lo4 203.0.113.0/24
                      ISP-B  R3 (AS 65200)
```

| Link | Netz |
|---|---|
| R1 Gi0/0 – R2 Gi0/0 | 10.0.12.0/30 (.1/.2), eBGP 65001–65100 |
| R1 Gi0/1 – R3 Gi0/0 | 10.0.13.0/30 (.1/.2), eBGP 65001–65200 |
| R2 Gi0/1 – R4 Gi0/0 | 10.0.24.0/30 (.1/.2), eBGP 65100–65300 |
| R3 Gi0/1 – R4 Gi0/1 | 10.0.34.0/30 (.1/.2), eBGP 65200–65300 |
| R1 Loopback1, 2 | 192.0.2.1/24, 198.51.100.1/24 (eigene Netze) |
| R4 Loopback1 bis 4 | 100.64.10.1/24, 100.64.20.1/24, 100.64.30.129/25, 203.0.113.1/24 |

Loopback0: R1 10.255.0.1 bis R4 10.255.0.4. Alle vier eBGP-Sitzungen laufen bereits, alle Router senden Communities. R4 markiert 100.64.10.0/24 mit `65300:10` („bitte über AS 65100“) und 100.64.20.0/24 mit `65300:20` („bitte über AS 65200“). Du konfigurierst nur R1.

**Vorgaben, die am Ende gelten sollen:**

1. R1 kündigt beiden Providern nur 192.0.2.0/24 und 198.51.100.0/24 an, niemals fremde Netze.
2. 198.51.100.0/24 wird bei ISP-B zweimal zusätzlich mit 65001 verlängert und kommt deshalb bevorzugt über ISP-A herein.
3. R1 nimmt von beiden Providern keine Präfixe an, die länger als /24 sind.
4. Trägt eine Route von ISP-A die Community 65300:10, bekommt sie Local Preference 200. Dasselbe gilt für 65300:20 von ISP-B.
5. Jede angenommene Route trägt zusätzlich die Herkunftsmarke `65001:100` (ISP-A) oder `65001:200` (ISP-B). Vorhandene Communities bleiben erhalten.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Lag die Vorhersage daneben, hast du genau die Stelle gefunden, an der dein Modell noch nicht stimmt. Die Auflösung steht ebenfalls bei den Antworten.

1. **Ausgangslage erfassen.** Prüfe auf R1 `show ip bgp summary` und `show ip bgp`. Lies `show ip bgp 100.64.10.0`.
   - **Prüfen:** Beide Sitzungen sind `Established`. Jedes Netz von R4 steht zweimal in der Tabelle, auch 100.64.30.128/25. Beim Pfad zu 100.64.10.0/24 steht `Community: 65300:10`, die Local Preference ist 100.
   - **Denkfrage:** Woran entscheidet R1 im Moment, welcher der beiden Pfade gleicher Länge der beste ist?
2. **Das Transit-Leck finden.** Lies auf R2 und auf R3 `show ip bgp regexp ^65001_[0-9]`.
   - **Erst vorhersagen:** Sieht mindestens einer der Provider Netze von R4 mit dem Pfad über R1?
   - **Prüfen:** Ja. Mindestens ein Provider zeigt Netze aus 100.64.0.0/16 oder 203.0.113.0/24 mit einem Pfad wie `65001 65100 65300`. R1 verhält sich wie ein Transit-AS.
   - **Denkfrage:** Warum ist das für einen Kundenstandort gefährlich, auch wenn die Provider den längeren Pfad vermutlich nicht nutzen?
3. **Nur eigene Netze ankündigen.** Vorgabe 1. Lege `ip as-path access-list 1 permit ^$` an. Lege die Route-Map `TO-A` mit Sequenz 10 `permit` und `match as-path 1` an, ebenso `TO-B` mit Sequenz **20** `permit` und `match as-path 1`. Binde sie mit `neighbor 10.0.12.2 route-map TO-A out` und `neighbor 10.0.13.2 route-map TO-B out` an und führe `clear ip bgp * soft out` aus.
   - **Prüfen:** `show ip bgp neighbors 10.0.12.2 advertised-routes` und dasselbe für 10.0.13.2 nennen nur 192.0.2.0/24 und 198.51.100.0/24. Auf R2 und R3 liefert `show ip bgp regexp ^65001_[0-9]` nichts mehr.
   - **Denkfrage:** Was bedeutet der reguläre Ausdruck `^$`, und warum passt er genau auf die eigenen Netze?
4. **Ausgehend verlängern.** Vorgabe 2. Lege `ip prefix-list OWN-198 seq 5 permit 198.51.100.0/24` an und ergänze in `TO-B` die Sequenz 10 `permit` mit `match ip address prefix-list OWN-198` und `set as-path prepend 65001 65001`. Danach `clear ip bgp 10.0.13.2 soft out`.
   - **Erst vorhersagen:** Über welchen Provider erreicht R4 jetzt 198.51.100.0/24, und über welchen 192.0.2.0/24?
   - **Prüfen:** R4: `show ip bgp 198.51.100.0` nennt als besten Pfad `65100 65001`, der zweite Pfad lautet `65200 65001 65001 65001`. Für 192.0.2.0/24 sind beide Pfade zwei AS lang.
   - **Denkfrage:** Sequenz 10 prüft nur die Prefix-Liste, nicht die AS-Path-Liste. Wann könnte das zu einem Leck führen?
5. **Eine Route-Map, die nur verbietet.** Vorgabe 3. Lege `ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 25` an. Lege `FROM-A` **nur** mit Sequenz 5 `deny` und `match ip address prefix-list TOO-LONG` an. Binde sie mit `neighbor 10.0.12.2 route-map FROM-A in` an und führe `clear ip bgp 10.0.12.2 soft in` aus.
   - **Erst vorhersagen:** Wie viele Präfixe nimmt R1 jetzt noch von ISP-A an?
   - **Prüfen:** `show ip bgp neighbors 10.0.12.2 routes` meldet `Total number of prefixes 0`. Die Sitzung bleibt `Established`. Alle Netze von R4 stehen nur noch über ISP-B in der Tabelle.
   - **Denkfrage:** In der Route-Map steht nirgends „alles andere verbieten“. Warum verschwindet trotzdem alles?
6. **Den Rest erlauben und markieren.** Vorgabe 5 für ISP-A. Ergänze `FROM-A` Sequenz 20 `permit` **ohne** `match` mit `set community 65001:100 additive`. Danach `clear ip bgp 10.0.12.2 soft in`.
   - **Prüfen:** Von ISP-A kommen wieder alle Netze außer 100.64.30.128/25. `show ip bgp 100.64.10.0` zeigt beim Pfad über 10.0.12.2 `Community: 65001:100 65300:10`.
   - **Denkfrage:** Was stünde ohne `additive` in der Community-Zeile, und welche Information wäre dann verloren?
7. **Local Preference ohne `continue`.** Vorgabe 4 für ISP-A. Lege `ip community-list standard C10 permit 65300:10` an. Ergänze `FROM-A` Sequenz 10 `permit` mit `match community C10` und `set local-preference 200`. Danach `clear ip bgp 10.0.12.2 soft in`.
   - **Erst vorhersagen:** Welche Communities trägt der Pfad zu 100.64.10.0/24 über ISP-A jetzt?
   - **Prüfen:** Der Pfad über 10.0.12.2 hat `localpref 200` und ist `best`. Die Marke 65001:100 fehlt, es steht nur `Community: 65300:10`. Bei 100.64.20.0/24 und 203.0.113.0/24 ist die Marke vorhanden.
   - **Denkfrage:** Warum erreicht 100.64.10.0/24 die Sequenz 20 nicht mehr?
8. **`continue` ergänzen.** Setze in `FROM-A` Sequenz 10 den Befehl `continue 20`. Danach `clear ip bgp 10.0.12.2 soft in`.
   - **Prüfen:** Der Pfad zu 100.64.10.0/24 über ISP-A trägt `localpref 200` und `Community: 65001:100 65300:10`.
   - **Denkfrage:** Warum darf `continue` nur auf eine höhere Sequenznummer zeigen?
9. **ISP-B spiegeln.** Vorgaben 3 bis 5 für ISP-B: `ip community-list standard C20 permit 65300:20` und die Route-Map `FROM-B` mit Sequenz 5 (`deny`, TOO-LONG), Sequenz 10 (`match community C20`, `set local-preference 200`, `continue 20`) und Sequenz 20 (`set community 65001:200 additive`). Binde sie eingehend an 10.0.13.2 und führe `clear ip bgp 10.0.13.2 soft in` aus.
   - **Prüfen:** 100.64.10.0/24: bester Pfad über 10.0.12.2 mit LP 200. 100.64.20.0/24: bester Pfad über 10.0.13.2 mit LP 200 und `Community: 65001:200 65300:20`. 100.64.30.128/25 fehlt ganz. 203.0.113.0/24 hat zwei Pfade mit LP 100.
10. **Zuordnen.** Schreibe aus dem Gedächtnis auf, in welche Richtung jedes Attribut wirkt und wo man es setzt: **Weight**, **Local Preference**, **AS-Path-Prepend**, **MED**, **Community**. Welche zwei beeinflussen eingehenden Verkehr in dein AS, welche zwei ausgehenden?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** Beide Pfade haben Weight 0, LP 100, gleich lange AS-Pfade, Origin IGP und keinen MED. Bei eBGP entscheidet dann der ältere Pfad (der zuerst gelernte), danach die niedrigere Router-ID des Nachbarn. Das ist Zufall aus Sicht des Betreibers.
- **Zu 2:** R1 kündigt seinen besten Pfad zu jedem Netz an jeden eBGP-Nachbarn an, auch fremde Netze. Fällt beim Provider der direkte Weg aus oder ist sein Pfad über R1 kürzer, schickt er fremden Verkehr über den Kundenanschluss. Das ist der klassische Route Leak. Die Provider filtern idealerweise selbst, verlassen sollte man sich darauf nicht.
- **Zu 3:** `^` ist der Anfang, `$` das Ende des AS-Pfads. `^$` passt auf einen leeren AS-Pfad, und den haben nur Netze, die im eigenen AS entstehen (per `network` oder Redistribution). Sobald eine Route von einem eBGP-Nachbarn kommt, steht dessen AS darin.
- **Zu 4:** Über **ISP-A** (`65100 65001`, zwei AS statt vier). 192.0.2.0/24 ist auf beiden Wegen gleich lang, R4 entscheidet per Tie-Breaker. Leck-Gefahr: Lernt R1 irgendwann 198.51.100.0/24 von ISP-A (etwa durch eine fremde, fehlerhafte Ankündigung), passt Sequenz 10 auch auf diese Route, und R1 reicht sie an ISP-B weiter. Sicherer ist es, in Sequenz 10 zusätzlich `match as-path 1` zu setzen. Zwei `match`-Zeilen sind UND.
- **Zu 5:** **Null.** Jede Route-Map endet mit einem stillen `deny`. Eine Route-Map, die nur aus einer `deny`-Sequenz besteht, verbietet deshalb alles: die passenden Präfixe ausdrücklich, alle anderen still. Die Sitzung bleibt bestehen, nur die Präfixe fehlen. Darum baut man neue eingehende Route-Maps vollständig, bevor man sie bindet.
- **Zu 6:** Ohne `additive` ersetzt `set community` alle vorhandenen Communities. Dann stünde nur noch `65001:100` da. Die Absicht von R4 (`65300:10`) wäre für jede weitere Policy und für alle iBGP-Nachbarn im eigenen AS verloren.
- **Zu 7:** Weil IOS nach dem ersten Treffer aufhört. 100.64.10.0/24 passt auf Sequenz 10, bekommt LP 200, und die Auswertung endet. Sequenz 20 mit der Marke wird nie erreicht.
- **Zu 8:** Ein Sprung zurück könnte eine Schleife bilden. Deshalb lehnt IOS `continue` auf eine gleiche oder kleinere Sequenznummer ab. `continue` ohne Nummer springt zur nächsten Sequenz. Hat eine Sequenz `match`-Zeilen, wird `continue` nur ausgeführt, wenn sie getroffen hat.
- **Zu 10:** **Weight:** nur lokal auf dem Router, ausgehender Verkehr. **Local Preference:** im ganzen eigenen AS, ausgehender Verkehr. **AS-Path-Prepend:** wird beim Nachbarn ausgewertet, eingehender Verkehr. **MED:** wird im Nachbar-AS ausgewertet, eingehender Verkehr, nur zwischen Pfaden aus demselben Nachbar-AS verlässlich. **Community:** keine eigene Wirkung, nur eine Markierung, auf die man selbst oder ein anderes AS mit einer Route-Map reagiert, wie hier R1 auf `65300:10`.

</details>

## Teil B – Reparieren

Öffne das importierte Lab *Reparieren* und starte alle Nodes. Ohne Import: Nodes zurücksetzen (Rechtsklick → *Wipe*) und `repair/<Node>.cfg` einspielen. Alle Geräte sind vollständig konfiguriert, aber es stecken **5 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

Manche Symptome zeigen sich erst, wenn ein anderer Fehler behoben ist. Das ist gewollt: Arbeite von unten nach oben (Underlay, Control Plane, Daten).

**Ticket 1:** R1 bevorzugt 100.64.10.0/24 nicht über ISP-A. In `show ip bgp 100.64.10.0` auf R1 hat der Pfad über 10.0.12.2 Local Preference 100 und keine Community 65300:10. `FROM-A` auf R1 entspricht der Musterlösung.

Vergleiche die Communities dieses Präfixes auf R2 und auf R1. Belege die Reparatur mit `localpref 200` auf dem Pfad über 10.0.12.2.

**Ticket 2:** 100.64.10.0/24 hat auf R1 über ISP-A korrekt Local Preference 200, trägt dort aber nicht die Herkunftsmarke 65001:100. Alle anderen Netze von ISP-A haben die Marke.

**Ticket 3:** R1 hat 100.64.30.128/25 in der BGP-Tabelle, über beide Provider.

**Ticket 4:** ISP-B beschwert sich: R1 kündige fremde Netze an. Auf R3 meldet `show ip bgp neighbors 10.0.13.1 routes` mehr als die zwei Netze des Kunden.

**Ticket 5:** 100.64.20.0/24 läuft über ISP-A statt über ISP-B. 100.64.10.0/24 hat auf beiden Pfaden Local Preference 200.

## Verifikation
```
show ip bgp summary
show ip bgp 100.64.10.0             ! localpref, Community, best
show ip bgp neighbors 10.0.12.2 routes
show ip bgp neighbors 10.0.13.2 advertised-routes
show route-map
show ip community-list
show ip as-path-access-list
show ip bgp regexp ^65001_[0-9]       ! auf R2/R3: Transit-Leck?
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ip bgp 100.64.10.0` auf R1 | bester Pfad über 10.0.12.2, `localpref 200`, `Community: 65001:100 65300:10` |
| `show ip bgp 100.64.20.0` auf R1 | bester Pfad über 10.0.13.2, `localpref 200`, `Community: 65001:200 65300:20` |
| `show ip bgp 100.64.30.128/25` auf R1 | `% Network not in table` |
| `show ip bgp neighbors 10.0.13.1 routes` auf R3 | nur 192.0.2.0/24 und 198.51.100.0/24, Pfad `65001 65001 65001` bei 198.51.100.0/24 |
| `show ip bgp 198.51.100.0` auf R4 | bester Pfad `65100 65001`, zweiter Pfad `65200 65001 65001 65001` |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Du änderst auf R1 eine Zeile in `FROM-A`. In `show ip bgp` ändert sich nichts. Warum, und was tust du?
<details><summary>Antwort</summary>

**Eine geänderte Route-Map wirkt bei BGP erst auf neu empfangene Updates.** Die bereits gelernten Präfixe werden nicht automatisch neu bewertet. `clear ip bgp 10.0.12.2 soft in` fordert per Route Refresh alle Präfixe neu an, ohne die Sitzung abzubauen. Ein hartes `clear ip bgp *` funktioniert auch, unterbricht aber den Verkehr.

</details>

2. Unter `router bgp 65001` steht `neighbor 10.0.13.2 route-map FROM-b in`, eine Route-Map dieses Namens gibt es nicht. Was nimmt R1 von ISP-B an?
<details><summary>Antwort</summary>

**Nichts.** Bei BGP wirkt eine nicht vorhandene Route-Map wie eine, die alles verbietet. Namen unterscheiden Groß- und Kleinschreibung. `show ip bgp neighbors 10.0.13.2 | include Route map` zeigt den gebundenen Namen, `show route-map` die vorhandenen.

</details>

3. Warum hat R1 für die Pfadwahl Local Preference gesetzt und nicht Weight?
<details><summary>Antwort</summary>

**Weight gilt nur auf dem Router, der es setzt.** Hätte der Standort einen zweiten Router mit iBGP zu R1, würde er Weight nicht sehen. Local Preference wird an alle iBGP-Nachbarn weitergegeben, die Entscheidung gilt damit für das ganze AS. Bei nur einem Router wäre Weight technisch gleichwertig.

</details>

4. ISP-B soll 198.51.100.0/24 innerhalb seines eigenen Netzes behalten, aber nicht an seine Peers weitergeben. Welche Route-Map-Zeile auf R1 erreicht das?
<details><summary>Antwort</summary>

**`set community no-export additive` in `TO-B` Sequenz 10.** `no-export` ist eine bekannte Community. Ein Router, der sie empfängt, gibt das Präfix nicht über eBGP weiter, also nicht aus seinem AS hinaus. Voraussetzung: `neighbor 10.0.13.2 send-community`.

</details>

## Prüfungsbezug
- BGP-Route-Map: `neighbor X route-map NAME in|out`. Änderungen wirken nach `clear ip bgp X soft in|out`.
- Erster Treffer gewinnt. `continue [seq]` wertet nach einem Treffer eine höhere Sequenz aus, nur bei BGP.
- `set community X` ersetzt, `set community X additive` ergänzt. Communities gehen nur mit `send-community` weiter.
- `match community LISTE` braucht eine `ip community-list`. Bekannte Communities: `no-export`, `no-advertise`, `internet`, `local-AS`.
- AS-Path-Regex: `^$` eigene Netze, `^65100$` direkt vom Nachbarn, `_65300_` irgendwo im Pfad.
- Nur `deny`-Sequenzen = alles verboten. Nicht vorhandene Route-Map am Nachbarn = alles verboten.
- Ausgehenden Verkehr steuern: Weight (lokal), Local Preference (AS). Eingehenden: AS-Path-Prepend, MED, Communities beim Provider.

## Lösungen

- `solutions/<Node>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)

Die gleiche Topologie gibt es als CML-Import: [`../../CML-Labs/38-RouteMap-BGP-Policy/`](../../CML-Labs/38-RouteMap-BGP-Policy/).
