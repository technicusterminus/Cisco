# ENCOR · Blindtest der freien Fehlersuche

[Zur Bedienung im Kurztraining](Kurztraining.md#freie-fehlersuche-auf-mehreren-geräten) · [Vorheriger Stand mit IOS-Gegenproben](Konfiguration-Blindtest.md)

## Vorgehen

Astra absolvierte jede Prüfung in einer eigenen Sitzung über die normale Offline-Konsole. Die Prüfenden hatten vor der Abgabe nur den Auftrag, die Topologie und die selbst abgefragten Anzeigen. Sie konnten den Entwurf nach einer Teilreparatur testen. Die Lösung erschien erst nach der letzten Aufgabe. Die Grenzen von 15 Minuten für die Fehlersuche und 120 Minuten für die komplette Prüfung blieben aktiv.

| Form | Startwert | Gesamt | Laufzeit | Störung | Zeit im Fall | Diensttests nach Reparatur |
|---|---:|---:|---:|---|---:|---:|
| P1 | 99501 | 49/49 | 03:06 | T01 | 00:15 | 7/7 |
| P2 | 99502 | 48/48 | 03:10 | T02 | 00:18 | 5/5 |
| P3 | 99503 | 48/48 | 03:15 | T03 | 00:21 | 10/10 |
| P4 | 99504 | 48/48 | 02:59 | T04 | 00:19 | 6/6 |
| P5 | 99505 | 48/48 | 03:03 | T05 | 00:21 | 5/5 |

Die Zeiten sind Minuten und Sekunden aus den KI-Durchgängen. Sie eignen sich nicht zur Planung des Zeitbedarfs menschlicher Kandidaten.

## Was die Anzeigen leisten

- **T01** · In der ersten Variante waren nach zwei Korrekturen die Nachbarn wieder im Zustand FULL. Ein Netz war in der OSPF-Datenbank sichtbar und fehlte weiterhin in der lokalen Routingtabelle. Der Auftrag beschreibt jetzt die Filtervorgabe ohne den Namen des zuständigen Standorts.
- **T02** · Nach einer Teilreparatur erreichte das Gateway den Dienst, der Client aber noch nicht. Die erste Fassung benannte die benötigten Routen pro Gerät. Die neue Fassung gibt allgemeine Routingvorgaben. Die Ausfallprobe reicht nun bei beiden einzeln unterbrochenen Mitgliedern bis zum Dienst.
- **T03** · Eine reparierte Freigabe auf dem Hinweg ließ den Sperrzähler auf dem Rückweg von drei auf sechs steigen. Gesperrte Kontrollpakete werden bereits bei unerwünschter Zustellung erkannt, selbst wenn keine Antwort zum Sender gelangt.
- **T04** · Nach zwei Korrekturen funktionierte der Ersatzweg. Erst die gezielte Prüfung des anderen Providers zeigte, dass noch eine Ankündigung fehlte. Die gekürzte BGP-Übersicht zeigt jetzt Sitzungszustand und Präfixzahl ohne fiktive Laufzeit. Den gewünschten Abstand der Local Preference leitet man vom BGP-Standardwert ab.
- **T05** · Nach Wiederherstellung der Erfassung meldete der Exporter sechs gesendete Datagramme. Nur ein Collector erhielt sie. Sechs Sperrtreffer auf dem anderen Pfad erklärten die fehlenden Datensätze. Die Konsole akzeptiert nun sowohl `show access-lists` als auch `show ip access-lists` für die modellierten IPv4-Listen.

## Zweite Stichprobe

Eine weitere unabhängige Sitzung löste alle fünf Fälle mit anderen Startwerten im ersten Anlauf. Bei T02 waren nun drei Switches beteiligt. In T05 musste zunächst der Transport funktionieren, bevor sich der verbleibende Filterfehler am Ziel nachweisen ließ.

| Fall | Startwert | Zeit | Gefundene Ursachen |
|---|---:|---:|---:|
| T01 | 99700 | 00:14 | 3 |
| T02 | 99708 | 00:12 | 3 |
| T03 | 99709 | 00:14 | 2 |
| T04 | 99708 | 00:13 | 2 |
| T05 | 99732 | 00:14 | 3 |

Nach den letzten Präzisierungen folgte ein weiterer Blindtest von T01, T02 und T04 mit den Startwerten der vollständigen Prüfungen. Alle drei Fälle waren im ersten Versuch lösbar. Bei T02 funktionierten beide LACP-Mitglieder bereits vor dem Eingriff. Nur die beiden tatsächlich fehlenden Routen mussten ergänzt werden.

## Automatisierte Gegenproben

Bei den Startwerten 0 bis 499 je Fall traten 118 unterschiedliche Kombinationen von Fehlern auf. Unterschiedliche Adressen und Timer allein zählen hierbei nicht als neue Fehlerkombination. Für jede Kombination wurden alle Teilmengen der Reparaturen einmal ausgewertet, einschließlich Ausgangszustand und vollständiger Reparatur.

| Fall | Verschiedene Gerätegruppen | Fehlerkombinationen | Geprüfte Zustände |
|---|---:|---:|---:|
| T01 | 20 | 20 | 120 |
| T02 | 20 | 20 | 120 |
| T03 | 8 | 20 | 128 |
| T04 | 10 | 38 | 232 |
| T05 | 20 | 20 | 120 |
| Insgesamt | 78 | 118 | 720 |

Bei jeder unvollständigen Reparatur blieb mindestens ein Diensttest offen. Auch eine zusätzliche Änderung an einem gesunden Gerät, eine falsche Schnittstelle oder ein falscher IOS-Kontext verhindern die volle Wertung. Die Tests prüfen außerdem Neustart mit demselben Startwert, Rücknahme, Zeitüberschreitung und Unterbrechung der Eingabe.

## Grenzen

Die Diensttests sind berechnete Beobachtungen eines Offline-Modells nach Konvergenz. Die Konsole bildet ausgewählte IOS-Befehle und gleichwertige Schreibweisen ab. Andere technisch mögliche Architekturen oder Reparaturen können außerhalb dieses Modells liegen. Es wurden weder Router in CML gestartet noch reale Datenpakete gemessen. Die Ergebnisse sind eine Funktionsprüfung des Trainers und keine Prognose für die Zertifizierungsprüfung.
