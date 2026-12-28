# Lab 04 – Policy-Based Routing mit IP SLA

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 04` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Von H1 mit `ping 192.168.1.1` das Gateway prüfen. Halte Quellhost und Ziel fest, bevor du verschiedene Pfade vergleichst.

**Dauer:** 75 min · **Niveau:** mittel · **Nodes:** 1× unmanaged_switch, 6× iosv

Branch-Router mit zwei Providern: bestimmte Quelle per PBR über ISP2, Rest über ISP1. Der PBR-Next-Hop wird per IP SLA und Track überwacht. Dazu Local-PBR für routereigenen Verkehr.

**Lernziele:** Nach diesem Lab kannst du …

- Policy-Based Routing für eine Quelle einrichten und an das richtige Interface binden.
- Mit IP SLA und Tracking einen Next-Hop überwachen.
- Mit `show route-map` und `show track` nachweisen, welchen Weg ein Paket nimmt.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.2.d` | Policy-based Routing | 16 |
| `Ziel::4.4` | IP SLA | 22 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
 H1 .11 ─┐                 ┌─ R2 (ISP1) ─┐
         SW ── R1 (Branch) ┤             ├─ R4 (Internet: 8.8.8.8, 9.9.9.9)
 H2 .12 ─┘   192.168.1.0/24└─ R3 (ISP2) ─┘
```

| Link | Netz | Seiten |
|---|---|---|
| LAN | 192.168.1.0/24 | R1 .1, H1 .11, H2 .12 |
| R1–R2 (ISP1) | 10.0.12.0/30 | R1 .1 / R2 .2 |
| R1–R3 (ISP2) | 10.0.13.0/30 | R1 .1 / R3 .2 |
| R2–R4 | 10.0.24.0/30 | R2 .1 / R4 .2 |
| R3–R4 | 10.0.34.0/30 | R3 .1 / R4 .2 |

Statisches Routing ist vorgegeben: R1 hat Default via ISP1; R2/R3 haben Default zu R4 und Rückroute ins LAN; R4 kennt 192.168.1.11/32 via R3, den Rest des LANs via R2. R4 hat Lo0 8.8.8.8/32 und Lo1 9.9.9.9/32.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **Ausgangslage prüfen.** Führe auf H1 und H2 `traceroute 8.8.8.8` aus.
   - **Erst vorhersagen:** Über welchen Provider laufen beide Traceroutes, solange es kein PBR gibt?
   - **Prüfen:** Beide laufen über ISP1, der zweite Hop ist 10.0.12.2 (R2).
2. **PBR für H1.** H1 (192.168.1.11) soll über ISP2 (R3, 10.0.13.2) laufen, H2 weiter über ISP1. Baue dafür auf R1:
   - eine ACL `H1-ONLY`, die nur 192.168.1.11 erlaubt,
   - eine Route-Map `PBR` mit `match ip address H1-ONLY` und `set ip next-hop 10.0.13.2`,
   - die Bindung mit `ip policy route-map PBR` am LAN-Interface, also dort, wo die Pakete von H1 ankommen.
   - **Prüfen:** `traceroute 8.8.8.8` auf H1 geht über 10.0.13.2, auf H2 weiter über 10.0.12.2. `show route-map PBR` zählt Treffer.
3. **Verhalten ohne Treffer.** Überlege, bevor du testest:
   - **Prüfen:** Schreibe deine drei Antworten auf, bevor du weitermachst. In Schritt 4 vergleichst du sie mit `show route-map` und einem `traceroute` von H1.
   - **Denkfrage:** Was passiert mit einem Paket, das keine Sequenz der Route-Map trifft? Was mit einem, das zwar `match`, aber kein `set` hat? Und worin unterscheidet sich `set ip default next-hop` von `set ip next-hop`?
4. **Next-Hop überwachen.** Baue `ip sla 1` mit `icmp-echo 10.0.13.2 source-interface Gi0/2` und `frequency 5`. Starte die Messung mit `ip sla schedule 1 life forever start-time now`. Lege `track 1 ip sla 1 reachability` an und ändere die Route-Map auf `set ip next-hop verify-availability 10.0.13.2 10 track 1`.
   - **Erst vorhersagen:** Was zeigt `show track 1`, wenn du Gi0/2 abschaltest, und wie schnell ändert es sich?
   - **Prüfen:** `show track 1` ist Up. Schalte dann Gi0/2 auf R1 ab: `show track 1` geht nach einigen Sekunden auf Down.
   - **Gegenprobe:** Wiederhole den Traceroute auf H1 und H2, während Track 1 Down ist. Aktiviere Gi0/2 danach wieder. Warte auf Track Up und vergleiche erneut die zweiten Hops. Für Schritt 5 muss ISP2 wieder erreichbar sein.
   - **Denkfrage:** Welchen Weg nimmt H1 jetzt, und warum?
5. **Verkehr des Routers selbst.** Pings, die R1 selbst nach 9.9.9.9 schickt, sollen über ISP2 laufen.
   - **Prüfen:** `show ip local policy` nennt die Route-Map, und `traceroute 9.9.9.9` von R1 läuft über den Next-Hop von ISP2.
   - **Denkfrage:** Warum greift `ip policy` am LAN-Interface hier nicht, und welcher Befehl ist stattdessen nötig?
6. **Fehlersuche.** Schalte kurz `debug ip policy` ein, sende einen Ping von H1 und lies die Meldungen. Danach `undebug all`.
   - **Prüfen:** Die Meldung zeigt „policy match“ und den gewählten Next-Hop.
   - **Denkfrage:** Warum kann PBR die Leistung kosten, wenn eine Plattform es nicht in Hardware erledigt?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 3:** Ein Paket ohne Treffer wird ganz normal nach der Routing-Tabelle weitergeleitet, nicht verworfen. Dasselbe gilt für einen Treffer ohne `set`. `set ip next-hop` hat Vorrang vor der Routing-Tabelle. `set ip default next-hop` greift nur, wenn die Tabelle für das Ziel keine spezifischere Route als die Default kennt.
- **Zu 4:** H1 läuft wieder über ISP1. `verify-availability` nutzt den Next-Hop nur, solange Track 1 Up ist. Ist er Down, wird das Paket normal geroutet, und die Default-Route zeigt auf ISP1.
- **Zu 5:** `ip policy` prüft nur Pakete, die an diesem Interface ankommen. Pakete, die R1 selbst erzeugt, kommen an keinem Interface an. Für sie gibt es `ip local policy route-map`.
- **Zu 6:** Ohne Hardware-Unterstützung muss die CPU jedes Paket selbst prüfen statt der schnellen Weiterleitung per CEF oder Hardware. Moderne Router und Switches erledigen PBR meist in CEF bzw. in der TCAM.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **4 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

Arbeitsfolge für den gemeinsamen Startstand: 1 → 2 → 3 → 4. Behalte die Reparaturen bei.

**Ticket 1:** H1 soll per Route-Map über ISP2 laufen, nimmt aber ISP1. **Soll:** R1 wendet die Route-Map auf den Verkehr der Hosts an. Den Weg über ISP2 siehst du erst nach den Folgetickets.

**Ticket 2:** R1 wendet die Route-Map an, sie zählt für H1 aber keine Treffer. **Soll:** Ein Ping von H1 erhöht den Zähler.

**Ticket 3:** Die Route-Map zählt Treffer, trotzdem bleibt H1 auf ISP1. **Soll:** H1 wird zu ISP2 geschickt.

**Ticket 4:** H1 läuft jetzt über ISP2 und erreicht 8.8.8.8 nicht, H2 funktioniert. **Soll:** H1 kommt über ISP2 ans Ziel, H2 über ISP1.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Bearbeite 1 → 2 → 3 → 4. H1 läuft über ISP1. Vergleiche LAN-Eingang und `show ip policy` auf R1. Prüfe die korrigierte Bindung separat. Wegen Ticket 2 kann `show route-map PBR` noch null Treffer melden.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

PBR ist am LAN aktiv. Welche Quelladresse sendet H1, welche wählt die Route-Map aus? Prüfe nach deiner Änderung den Trefferzähler. Solange Track 1 Down meldet, ist ISP1 trotz passender Quelle möglich.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Auf R1 ist `show track 1` Down. Bearbeite diesen Befund unabhängig von der ACL und der Policy-Bindung. Vergleiche den Ping zum SLA-Ziel mit derselben Quelle, `show ip sla configuration 1` und `show ip sla statistics 1`. Unterscheide einen ausgebliebenen Messlauf von einem fehlgeschlagenen. Prüfe nach der Korrektur den nächsten Messlauf, Track und den Status des Next Hops in der Route-Map.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

Erst bei aktivem Track und passenden PBR-Treffern scheitert H1 zu 8.8.8.8 hinter dem zweiten Hop 10.0.13.2. Vergleiche auf R3 Hinweg und Rückroute. Belege zum Schluss per Ping und Traceroute, dass H1 über ISP2 und H2 über ISP1 ans Ziel gelangen.

</details>

## Verifikation
```
traceroute 8.8.8.8               ! auf H1 und H2
show route-map PBR
show ip policy
show ip sla statistics 1
show track 1
show ip route 8.8.8.8
```

| Befehl | Das solltest du sehen |
|---|---|
| `traceroute` auf H1 / H2 | H1 über 10.0.13.2, H2 über 10.0.12.2 |
| `show track 1` | State Up |
| `show ip sla statistics 1` | steigende Zahl erfolgreicher Messungen, Rückgabe OK |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Wie beeinflusst `set ip next-hop verify-availability` das Routing?
<details><summary>Antwort</summary>

**Der Next-Hop wird nur benutzt, solange das zugehörige Track-Objekt Up ist.** Fällt es auf Down, prüft der Router die nächste Sequenz der Route-Map oder routet normal nach der Routing-Tabelle.

</details>

2. Ein IP-SLA-Echo gelingt nicht, obwohl Ping manuell geht. Was prüfst du?
<details><summary>Antwort</summary>

**Ob die Operation überhaupt läuft und mit welchen Werten.** `show ip sla configuration` zeigt Quelladresse, Quell-Interface, Frequenz und Timeout, `show ip sla statistics` die Ergebnisse. Fehlt `ip sla schedule`, wird nie gemessen. Danach ACL oder CoPP auf dem Weg prüfen.

</details>

3. Wieso nutzt man PBR statt statischer Route mit Zeit-/AD-Spielereien?
<details><summary>Antwort</summary>

**Weil PBR nach Quelle, Protokoll oder Port entscheiden kann.** Normales Routing schaut nur auf die Zieladresse. Mit statischen Routen und AD-Tricks lässt sich nicht sagen: „Nur H1 über ISP2.“

</details>

4. Was unterscheidet `track 1 ip sla 1 reachability` von `track 1 ip sla 1 state`?
<details><summary>Antwort</summary>

**`state` ist strenger.** Mit `state` ist der Track nur Up, wenn die Messung den Rückgabecode OK liefert. Mit `reachability` bleibt er auch bei `Over threshold` Up, also solange überhaupt eine Antwort kommt, selbst wenn sie zu spät ist.

</details>

## Prüfungsbezug
- PBR wirkt nur auf Pakete, die am Interface ankommen. Für Pakete des Routers selbst gibt es `ip local policy`.
- Ohne `ip sla schedule` misst IP SLA nie, der Track bleibt Down.
- `set ip next-hop` überstimmt die Routing-Tabelle. `set ip default next-hop` greift nur, wenn es keine spezifische Route gibt.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
