# Automatische Bewertung der 48 ENCOR-Hauptlabs

Prüflauf vom 14. Dezember 2026 · Nachprüfung vom 18. Dezember 2026 · [Anleitung zur eigenen Abgabe](../Bewertung.md)

## Lab 18 · Gesamtbewertung am 18. Dezember 2026

Für den [vollständigen Durchgang](../18-NetFlow-SPAN/README.md) liefen das Grundlab im Reparaturzustand, 18B und 18C als getrennte Kopien in CML. Ein vierter Aufbau mit Ubuntu führte `python3 Labs-Quelle/abnahme.py 18` mit den frisch erfassten Konsolenausgaben aus. Der Test gab die Antworten anhand der jeweils angezeigten Auswahl ein. Die beiden Verständnisfragen sind Wissensfragen. Die übrigen 17 Punkte beruhen auf Geräteausgaben und Paketmitschnitten.

| Durchgang | NetFlow | Fragen | RSPAN | ERSPAN | Gesamt | Exitcode |
|---|---:|---:|---:|---:|---:|---:|
| Vor Reparatur, beide Antworten falsch | 1/3 | 0/2 | 3/7 | 5/7 | 9/19 | 1 |
| Nach Reparatur, beide Antworten richtig | 3/3 | 2/2 | 7/7 | 7/7 | **19/19** | 0 |
| Zweite Antwort falsch, identische reparierte Messdaten | 3/3 | 1/2 | 7/7 | 7/7 | 18/19 | 1 |
| Nur H2 im Flow-Cache, übrige Abgabe korrekt | 2/3 | 2/2 | 7/7 | 7/7 | 18/19 | 1 |

- **NetFlow** · H1 erreichte SRV bereits vor der Reparatur mit 5/5 Antworten. R1 meldete `'MON' has no cache`. Nach Ergänzung der Portfelder und der beiden Monitorbindungen zeigte der Cache fünf ICMP-Pakete je Richtung für H1 und SRV. Der erste Punkt gilt für die vollständige Konfiguration als Mitschnitt.
- **RSPAN** · Mit `both` erfasste ANA2 auch die acht Antworten. Nach der Korrektur auf `rx` blieben acht Requests übrig. Während VLAN 901 am Trunk fehlte, erhielt TX weiterhin vier Antworten und ANA2 keine Kopie der mittleren Serie.
- **ERSPAN** · Die absichtlich falsche ID 11 war in der Session und im GRE-Mitschnitt sichtbar. Mit ID 10 empfing CAP 12 GRE-Pakete, darunter acht Echo Requests. Die vorübergehend deaktivierte Session unterbrach nur die Kopien. TX erhielt in jeder Phase vier Antworten.

**Behobener Bewertungsfehler** · Zwei Einträge ausschließlich für H2 und SRV ergaben mit dem alten Prüfer ebenfalls 19/19. Der Prüfer verlangt nun in einem vollständigen Cache beide Richtungen zwischen H1 und SRV mit IP-Protokoll 1 und positiven Paketzählern. Der lokale Lauf und der Lauf auf Ubuntu in CML ergaben dieselben vier Bewertungen.

## Lab 18C · ERSPAN auf CSR1000v am 18. Dezember 2026

Für [18C](../18-NetFlow-SPAN/ERSPAN/README.md) liefen CSR1000v und zwei Alpine-Hosts in CML. Die lokale Einzelprüfung verarbeitete je Lauf drei Session-Anzeigen, drei Ping-Serien und einen durchgehenden Hexdump. TX erhielt in jeder Phase 4/4 Antworten. Alle Mitschnitte meldeten null Kernel-Drops.

| Einstellung | Innere Echo Requests A / B / C | GRE-Pakete gesamt | Bewertung |
|---|---|---:|---:|
| ID 11 statt 10, Session in B aus | 4 / 0 / 4 | 13 | 5/7 |
| ID 10, Session in B aus und in C wieder an | 4 / 0 / 4 | 14 | 7/7 |
| ID 10, Session durchgehend aktiv | 4 / 4 / 4 | 20 | 5/7 |

Die falsche ID war auf CSR und im Paket erkennbar. Beim letzten Lauf erreichten auch die vier Requests mit ICMP-Länge 60 den Analysator. Die Messung endet am Empfang der GRE-Pakete auf CAP. Eine Entkapselung an einem zweiten Router gehört nicht zu diesem Aufbau.

Die aktuelle Gesamtwertung von Lab 18 umfasst 19 Punkte. Die folgenden Abschnitte dokumentieren frühere Teilprüfungen.

## Lab 18B · RSPAN auf IOL-L2 am 18. Dezember 2026

Die [praktische Abnahme](../18-NetFlow-SPAN/Spiegelung/README.md) ergänzt die fünf bisherigen Punkte von Lab 18 um sieben Punkte. Für diese Nachprüfung liefen zwei IOL-L2-Switches und vier Alpine-Hosts in CML. Die lokale Bewertung nutzte Konsolenausgaben aus der laufenden Topologie.

| SW1 Et0/0 | VLAN 901 am Trunk | Antworten auf TX | Mitschnitt auf ANA2 | Bewertung 18B |
|---|---|---|---|---|
| Beide Richtungen | aktiv → entfernt → aktiv | je 4/4 | 8 Requests und 8 Replies | 3/7 |
| Nur Eingang, Statistik abgeschnitten | aktiv → entfernt → aktiv | je 4/4 | 8 Requests, Abschluss fehlt | 4/7 |
| Nur Eingang, vollständig | aktiv → entfernt → aktiv | je 4/4 | 4 → 0 → 4 Requests, keine Replies, 0 Drops | 7/7 |

Bei korrekter Richtung erschienen ICMP-Längen 59 und 61 mit jeweils vier Sequenzen. Die Serie mit Länge 60 blieb auf SW1. Die drei Phasen liefen mit einem durchgehenden Mitschnitt auf ANA2. Die NetFlow- und Frageergebnisse stehen weiter unten bei den früheren Durchgängen.

## Nachprüfung auf Ubuntu in CML

Am 18. Dezember liefen die zuvor lokal geprüften Teile auf einem isolierten Ubuntu-Knoten in CML 2.9.1. Die Tabelle unten dokumentiert weiterhin den ursprünglichen Lauf vom 14. Dezember.

| Aufgabe | Fehlerhafte Abgabe | Korrekte Abgabe | Was wurde geprüft? |
|---|---:|---:|---|
| 18 · SPAN-Anteil | 0/2 | 2/2 | Zwei Entscheidungsfragen zu VLAN-Transport und Zielport |
| 20 · Python, REST und SD-WAN | 0/19 | 19/19 | Acht Ausgabevorhersagen, vier YANG-Fragen und sieben Testgruppen |
| 21 · Design | 0/10 | 10/10 | Zehn Entscheidungen mit wechselnder Reihenfolge der Antwortoptionen |
| 22 · Security | 0/8 | 8/8 | Acht Entscheidungen mit wechselnder Reihenfolge der Antwortoptionen |

Für 20–22 lieferte `abnahme.py` bei den falschen Abgaben jeweils Exitcode 1 und bei den richtigen Exitcode 0. In Lab 20 lief zunächst der Aufgabenstand, danach die Referenzlösung in der Testkopie. Die acht Vorhersagen stammten aus der veröffentlichten Antwortdatei. Der REST-Test nutzte den lokalen Übungsserver.

Zusätzlich bestanden alle drei Tests der Controller-Simulation für HTTP-Fehlerfälle, WAN-Pfade und Assurance. Die Entscheidungsübungen bleiben Fallstudien. Die beiden SPAN-Fragen prüfen die Interpretation von Befunden. Eine reale RSPAN-Übertragung wurde damit nicht gemessen.

Der erste Ubuntu-Lauf bestätigte für Lab 20 die bisherigen 18 Punkte. Nach der Integration der SD-WAN-Aufgabe in die Bewertung wiederholten wir die Prüfung. Die zehn Einzeltests des SD-WAN-Clients bilden gemeinsam die siebte Testgruppe. Darum sind jetzt 19 Punkte möglich.

## Ursprünglicher Prüflauf vom 14. Dezember

## So liest du die Ergebnisse

**Vorher** ist der fehlerhafte Startstand oder eine gezielt falsche Abgabe. **Nachher** ist die erneute Prüfung nach der Reparatur oder einer korrekten Abgabe. Erst die volle Punktzahl oder PASS besteht. Ein Punkt für einen vollständigen Mitschnitt zählt auch bei falscher Konfiguration. Die Punktzahl ist kein Prozentsatz der gelösten Tickets.

- In isolierten CML-Kopien liefen die Geräte mit den Lab-Konfigurationen. Die Bewertung der CLI-Ausgaben erfolgte lokal mit den Prüffunktionen des Trainers. Nach Änderungen an der Auswertung wurden die aufgezeichneten Vorher- und Nachher-Ausgaben nochmals ausgewertet. Für 01 zählt die Wiederholung ab frischem Import.
- In 16 liefen beide NX-OS-Leafs mit je 10 GiB RAM in der Testkopie. In 23 liefen die sechs Infrastrukturknoten, H10 und H20 blieben aus. Die Bewertung von 23 verlangt keinen Hostverkehr.
- Bei 18 stammen drei Punkte aus CML und zwei aus lokalen SPAN-Fragen. Lab 20 lief in einer temporären Kopie mit Aufgabenstand und anschließend Referenzdateien. 21 und 22 sind lokale Entscheidungsübungen.
- Bei 38 und 39 lief der Prüfer auf OPS gegen CSR1. Bei 40–43 lief die Fallkonsole in CML mit simulierten Befunden. Bei diesen Zufallsaufgaben können sich die Fälle zwischen beiden Abgaben unterscheiden.

Die Ergebnisse gelten für die automatischen Kriterien des jeweiligen Hauptlabs. Zusätzliche Varianten, freie Erklärungen und die vollständige Ende-zu-Ende-Funktion jedes Dienstes sind damit nicht umfassend geprüft.

| Lab | Umgebung | Vorher | Nachher | Beobachtung |
|---|---|---:|---:|---|
| 01 | CML | 4/10 | 10/10 | Vier Konfigurationsfehler, fehlende FULL-Nachbarn und fehlende Summenroute im frischen Import erkannt. |
| 02 | CML | 3/6 | 6/6 | EIGRP und OSPFv3 getrennt geprüft. |
| 03 | CML | 2/6 | 6/6 | IOSv lässt die natürliche BGP-Maske weg. Beide Pfade erschienen im BGP-Befund. |
| 04 | CML | 2/6 | 6/6 | PBR am Eingangsport und Tracking geprüft. |
| 05 | CML | 3/7 | 7/7 | Bündel und Trunkparameter geprüft. |
| 06 | CML | 3/7 | 7/7 | MST-Region einschließlich Großschreibung, Priorität und Schutzfunktion geprüft. |
| 07 | CML | 2/5 | 5/5 | Gi0/0 auf beiden Routern aktiviert. R1 Active mit unbekanntem Standby reichte nicht. Danach R2 als Standby sichtbar. |
| 08 | CML | 3/9 | 9/9 | Die Zeitquelle durchlief FREQ. Der ausgewählte Peer allein reicht nicht. |
| 09 | CML | 1/3 | 3/3 | Statische Übersetzung und Zuordnung der Innenseite geprüft. |
| 10 | CML | 2/5 | 5/5 | Ping vom Client und gesperrte Gegenrichtung separat gemessen. |
| 11 | CML | 2/3 | 3/3 | An der lokalen Konsole mit Level 15 geprüft. Kein produktiver AAA-Server. |
| 12 | CML | 4/9 | 9/9 | Zwei Nachbarn genügten nicht. Nach der Reparatur alle drei PIM-Nachbarn und die RP-Konfiguration geprüft. |
| 13 | CML | 4/8 | 8/8 | Beide VRFs mit derselben Zieladresse geprüft. |
| 14 | CML | 2/7 | 7/7 | Tunnelzustand und IPsec-Zähler in beiden Richtungen geprüft. |
| 15 | CML | 2/5 | 5/5 | EID-Erreichbarkeit zwischen H1 und H2 und xTR-Konfiguration geprüft. |
| 16 | CML | 2/6 | 6/6 | OSPF bereits FULL bei 0/5. Nach der Korrektur VNI 10010 auf beiden Leafs Up, NVE-Peer Up. H1 → H2 zunächst 3/5, nach Konvergenz 5/5. |
| 17 | CML | 1/4 | 4/4 | WAN-Policy und Paketaktivität nach Verkehr von H1/H3 geprüft. |
| 18 | CML + lokal | 1/5 | 5/5 | NetFlow nach Verkehr von H1 geprüft. Die SPAN-Fragen sind separat. |
| 19 | CML | 2/6 | 6/6 | HTTPS, EEM-Konfiguration und Client-Status geprüft. |
| 20 | lokal | 0/18 | 18/18 | Lokale Kopie vor und nach Einsatz der Referenzdateien, Ausgaben und YANG separat. |
| 21 | lokal | 0/10 | 10/10 | Zehn Fallentscheidungen lokal mit falschen und richtigen Antworten. |
| 22 | lokal | 0/8 | 8/8 | Acht Sicherheitsentscheidungen lokal mit falschen und richtigen Antworten. |
| 23 | CML | 4/10 | 10/10 | Bündel, Konfiguration und NTP gemeinsam geprüft. |
| 24 | CML | 3/8 | 8/8 | eBGP und Tunnelzustand geprüft. |
| 25 | CML | 4/9 | 9/9 | Die EIGRP-Netzanweisung für 192.168.4.0 erscheint auf IOSv ohne Wildcard. |
| 26 | CML | 3/7 | 7/7 | Zwei Established-Sitzungen am Route Reflector geprüft. |
| 27 | CML | 3/7 | 7/7 | Tag der importierten Route auf R4 geprüft. |
| 28 | CML | 4/9 | 9/9 | Drei vollständige Nachbarschaften auf R2 geprüft. |
| 29 | CML | 2/5 | 5/5 | H2-Verkehr und PBR-Zähler geprüft. |
| 30 | CML | 5/12 | 12/12 | Standardroute und ISP-Sitzung geprüft. |
| 31 | CML | 5/11 | 11/11 | MST-Revision und Portkosten geprüft. |
| 32 | CML | 3/7 | 7/7 | IGMP-Hostversion auf REC wechselte verzögert auf 3. Danach war der SSM-Eintrag auf R4 sichtbar. |
| 33 | CML | 4/8 | 8/8 | Erreichbares und unbenutztes Ziel geprüft. |
| 34 | CML | 5/9 | 9/9 | OSPF-Nachbarschaft und Filterparameter geprüft. |
| 35 | CML | 2/7 | 7/7 | Track, Jitter-Messung und Schwellwert geprüft. |
| 36 | CML | 5/6 | 6/6 | Registrierte Applets genügten bei falschen Aktionen nicht. |
| 37 | CML | 7/10 | 10/10 | SVIs auf SW1 nach dem Startcheck neu aktiviert, danach beide VLANs 5/5. |
| 38 | CML | FAIL | PASS | GET korrekt, WALK im falschen Teilbaum abgelehnt. Danach fünf Prüfungen inklusive wrongDigest und erneuter positiver Abfrage bestanden. |
| 39 | CML | FAIL | PASS | Falsches Ziel abgelehnt. Richtige Änderung mit Rücklesen und unveränderter Gegenstelle geprüft. |
| 40 | CML · Simulation | 0/4 | 4/4 | Falsche und richtige Abgabe über die Ubuntu-Konsole. |
| 41 | CML · Simulation | 0/4 | 4/4 | Falsche und richtige Abgabe über die Ubuntu-Konsole. |
| 42 | CML · Simulation | 0/4 | 4/4 | Falsche und richtige Abgabe über die Ubuntu-Konsole. |
| 43 | CML · Simulation | 0/4 | 4/4 | Falsche und richtige Abgabe über die Ubuntu-Konsole. |
| 44 | CML | 5/9 | 9/9 | Beide OSPF-Zielrouten und getrennte ICMP-Ergebnisse. |
| 45 | CML | 4/9 | 9/9 | Exportgrenze nach ausgehendem Soft-Refresh geprüft. |
| 46 | CML | 4/7 | 7/7 | GRE, OSPF und Trennung des Transits. |
| 47 | CML | 5/7 | 7/7 | OSPFv3 über IPv6, IPv4 blieb lokal. |
| 48 | CML | 5/12 | 12/12 | Beide Dienste, ACL, Track und SLA gemeinsam geprüft. |
