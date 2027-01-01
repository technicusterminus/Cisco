# ENCOR · Theoriefragen im Blindtest

Jede [Abschlussprüfung](Kurztraining.md#fünf-abschlussprüfungen) enthält 34 Theorieaufgaben. Alle **170 unterschiedlichen Fälle** wurden gegenüber [5ddd2a4](https://github.com/technicusterminus/Cisco/commit/5ddd2a408a6290b8c578549ca95038909644836d) überarbeitet. Themen und Gewichtung der fünf Formen bleiben erhalten. Die Orientierung am [Cisco-Themenplan für ENCOR 350-401 v1.2](https://learningcontent.cisco.com/documents/marketing/exam-topics/350-401-ENCORE-v1.2.pdf) betrifft die Lernziele. Für den Schwierigkeitsgrad und die Bewertung gibt es hier keine Kalibrierung anhand echter Prüfungsdaten.

## Was du jetzt können musst

| Format | Fälle in P1 bis P5 | Beispiel für die geforderte Entscheidung |
|---|---:|---|
| Show-Ausgaben | 80 | Bei einem IPsec-Fehler die Richtung der fehlenden Antworten bestimmen und den passenden SPI auf der richtigen Seite überprüfen. |
| Design | 28 | Für eine Hochverfügbarkeitslösung prüfen, ob Kapazität und Trennung der Komponenten auch nach einem Ausfall reichen. |
| BGP | 5 | Zwei aufeinanderfolgende Zustände vergleichen. Jede einzelne Teilentscheidung lässt noch zwei Antwortmöglichkeiten offen. |
| Mehrfachauswahl | 57 | Bei einem asynchronen API-Auftrag Transportstatus, Auftragskennung und fachliches Ergebnis getrennt auswerten. |

Für S, D und B ist genau eine von vier Antworten richtig. Bei X müssen beide gewählten Aussagen stimmen. Die Rückmeldung erscheint erst am Prüfungsende. Die **120 Minuten Gesamtzeit** und die bisherigen Fristen pro Aufgabe gelten gleichzeitig. Ein neuer Startwert ändert die Antwortreihenfolge und die Konfigurationsvarianten. Die Theoriefragen bleiben je Form dieselben.

## So wurde geprüft

Pro Form und Runde bearbeitete ein eigener Astra-Prüfer die vollständige Prüfung im Offline-Terminal. Er sah jeweils die aktuelle Aufgabe, konnte bei K-Aufträgen weitere Gerätekonfigurationen mit `run NAME` abfragen und hatte vor der Auswertung keinen Zugang zu Lösungsschlüsseln, Tests oder Quellcode. Die Uhr lief ab der Startbestätigung ohne Pausen oder Anpassungen.

| Form | Erste Runde · Startwert | Gesamt | Zeit | Zweite Runde · Startwert | Gesamt | Zeit |
|---|---:|---:|---:|---:|---:|---:|
| P1 | 98101 | 48/48 | 01:48 | 98201 | 48/48 | 01:40 |
| P2 | 98102 | 47/47 | 01:41 | 98202 | 47/47 | 01:43 |
| P3 | 98103 | 47/47 | 01:45 | 98203 | 47/47 | 01:42 |
| P4 | 98104 | 47/47 | 01:48 | 98204 | 47/47 | 01:44 |
| P5 | 98105 | 46/47 | 01:47 | 98205 | 47/47 | 01:42 |

Astra löste in beiden Runden je 170 von 170 Theoriefragen. Über alle Formate wurden in Runde eins 235 von 236 und in Runde zwei 236 von 236 Aufgaben akzeptiert. Die Zeiten sind Minuten und Sekunden laut Trainer. Sie zeigen den Zeitbedarf eines KI-Prüfers mit direkter Texteingabe. Die zweite Runde prüfte die Änderungen aus der ersten Runde. Für die menschliche Bearbeitungszeit oder eine persönliche Bestehenswahrscheinlichkeit sind diese Werte ungeeignet.

## Was die Blindläufe verändert haben

1. **Antwortmuster.** Bei Startwert 98102 lag die richtige Antwort in allen sieben Viererauswahlen an Position drei. Bei 98103 erschien dasselbe Antwortpaar fünfmal. Die Prüfung kontrolliert die gemischten Positionen vor dem Start auf auffällige Häufungen und zieht bei Bedarf neu. Die Positionen haben keine feste Quote.
2. **Diagnosetiefe.** Alle 100 Show-Aufgaben, einschließlich der 20 außerhalb der fünf Formen, haben jetzt vier Optionen. Unter anderem verlangen die Fälle zur IPFIX-Dekodierung, QoS-Verlustrechnung und SD-WAN-Fehlersuche mehrere zusammengehörige Beobachtungen. Mehrere zuvor rechnerische Security-Fälle prüfen zusätzlich den Unterschied zwischen angefordertem und tatsächlich erzwungenem Zustand.
3. **Auftragsumfang.** In P5 wurde K40 im ersten Lauf als offen gewertet. Eine gezielte Lösung für das ausdrücklich genannte Präfix erfüllte den zu eng formulierten Auftrag. Die automatische Bewertung erwartete jedoch eine Policy für sämtliche von ISP1 empfangenen Routen. Der Auftrag nennt nun den vollständigen Umfang. Eine Gegenprobe kontrolliert den separaten ISP2-Weg in den Ausgangsdaten.
4. **Präzisierungen.** Nach der zweiten Runde wurden einzelne Formulierungen und Alternativen nachgeschärft. Astra löste 15 ausgewählte Aufgaben anschließend einzeln blind unter Zeitlimit, darunter K40 mit dem ursprünglichen Startwert. Alle 15 wurden akzeptiert. Beim erneuten Start verschiedener Einzelaufgaben mit demselben Startwert fiel eine zusätzliche Häufung gleicher Antwortpositionen auf. Die Einzelübung mischt jetzt unter Einbeziehung der Aufgaben-ID. Das und die kompaktere Darstellung einer Tabelle wurden danach automatisiert geprüft.

## Technische Gegenproben und Grenzen

Die automatisierten Tests spielen bei der Einfachauswahl alle 452 Antwortmöglichkeiten und bei der Mehrfachauswahl alle 570 Antwortpaare durch. Für ausgewählte Fälle werden Ergebnisse unabhängig vom hinterlegten Schlüssel nachgerechnet. Dazu gehören die beiden BGP-Entscheidungen, QoS-Zähler, OSPFv3-Präfixe, SLA-Grenzen, Failover und Datenformate. Die Verteilung der Antwortpositionen wird für 102 Startwerte je Prüfung geprüft. Für die fachliche Nacharbeit gibt es unter anderem die [Cisco-Befehlsreferenz für synchrone EEM-Ereignisse](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/eem/command/eem-cr-book/eem-cr-e1.html) und [RFC 7396 für JSON Merge Patch](https://www.rfc-editor.org/rfc/rfc7396.html).

## Einordnung

Astra bewertete die Theorie insgesamt als mittelschwer. Zu den anspruchsvolleren Aufgaben zählen das Nachvollziehen zweier BGP-Zustände, die Gültigkeit von IPFIX-Templates, die Unterscheidung von Control Plane und Datenpfad sowie die Zuordnung von QoS-Verlusten. Die Blindläufe zeigen, welche Fälle mit den bereitgestellten Daten lösbar sind. Einzelne Aufgaben lassen sich mit sorgfältigem Lesen oder Ausschlussverfahren beantworten. Eine laufende CML-Instanz war an den Tests nicht beteiligt. Nutze für die praktische Gegenprobe die [CML-Labs](README.md) und vergleiche echte Zähler oder Nachbarschaften vor und nach deiner Änderung. Die [frühere Prüfung der Themenverteilung](Blindtest-Abschlusspruefungen.md) dokumentiert den vorangegangenen Stand.
