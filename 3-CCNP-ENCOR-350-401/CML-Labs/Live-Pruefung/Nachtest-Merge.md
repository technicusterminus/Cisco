# ENCOR nach dem Merge vom 17. Dezember 2026

Stand 18. Dezember 2026 · [Lernziele im Detail](../CURRICULUM.md) · [Transfercheck](../../Trainer/transfercheck.html) · [Cisco ENCOR v1.2](https://learningcontent.cisco.com/documents/marketing/exam-topics/350-401-ENCORE-v1.2.pdf)

## Was du ohne Hinweise können solltest

Der Lernplan ordnet 47 Einzelziele den sechs Prüfungsbereichen zu. Die 20 Fälle im Transfercheck folgen den Bereichsgewichten. Bei jedem Fall zählen zwei Entscheidungen zusammen. Was belegt die Ausgabe und mit welcher Gegenprobe kannst du deine Diagnose absichern?

| Bereich | Gewicht | Fälle | Nachweis für deinen Lernfortschritt |
|---|---:|---:|---|
| Architektur | 15 % | 3 | Begründe in Lab 21 die Wahl des Designs. Erkläre, was beim Ausfall eines Controllers weiterläuft. SD-WAN und SD-Access übst du anhand von Fallmaterial. |
| Virtualisierung | 10 % | 2 | Prüfe in Lab 16 zuerst die Erreichbarkeit der Tunnelendpunkte. Erkläre dann, weshalb ein intaktes Underlay allein noch keinen erfolgreichen Host-Ping garantiert. |
| Infrastruktur | 30 % | 6 | Leite in 05 und 23 aus dem Portzustand eine Ursache ab. Sage vor der Änderung voraus, welcher Datenpfad sich ändern wird. Prüfe danach auch einen unbeteiligten Pfad. |
| Network Assurance | 10 % | 2 | Trenne in 18 die aktive Spiegelungssitzung vom tatsächlichen Paketempfang. Benenne für beide einen eigenen Nachweis. |
| Sicherheit | 20 % | 4 | Belege in 10 einen erlaubten und einen blockierten Verkehrsstrom mit Zählern. Begründe in 22, wo eine Richtlinie durchgesetzt werden muss. Der Designteil ist eine Fallstudie. |
| Automatisierung | 15 % | 3 | Unterscheide in 19, 20 und 39 Transport, Anmeldung und Datenmodell. Lies nach einer Änderung den Zustand erneut aus. Controller-Übungen verwenden teils lokale Nachbildungen. |

**So übst du mit den Ergebnissen.** Löse zuerst einen gemischten Durchgang ohne Hilfen. Wiederhole besonders Fälle, bei denen du dir sicher warst und dennoch falsch lagst. Öffne das verlinkte Lab, notiere die erwartete Ausgabe vor dem ersten Befehl und teste deine Erklärung anschließend an einem unbekannten Ticket. Ein richtig gelöster Fall zeigt noch keine sichere Beherrschung des gesamten Lernziels. Die Punktzahl ist keine Vorhersage des Prüfungsergebnisses.

## Was die Nachtests belegen

Getestet wurden frische CML-Kopien nach Merge 69c9c00. Die Tabelle zählt pro Prüfweg das letzte Ergebnis einschließlich gezielter Wiederholungen. Mehrere Prüfwege nutzen dieselbe Topologie. Insgesamt gibt es 109 YAML-Dateien.

| Prüfweg | Ergebnis | Umfang |
|---|---|---|
| Hauptlabs mit CML | 45/45 | 01–19 und 23–36 mit regulärer Abnahme, 37 und 44–48 mit Variante 1, 38–39 mit SNMPv3 bzw. NETCONF, 40–43 mit je vier simulierten Zuständen auf dem Übungsserver |
| Live-Grader | 34/34 | Fehler erkennen, reparieren und wieder einbauen. Die Nummer 37 steht hier für Routenfilter, im Hauptpfad für Verteiler. |
| Aufbauvarianten | 34/34 | Import, Start, Konsolenzugang und Schnittstellen. Der vollständige Aufbau nach Musterlösung war kein Bestandteil dieser Probe. |
| Zusatzvarianten | 16/16 nach Wiederholung von 11B | Unter anderem OSPFv3, IOL, ACL, AAA, VXLAN, QoS, Spiegelung und Controller-Übungen |
| Offline | 20–22 | Lokale Übungen und Tests der Bewertungsregeln für Fallstudien. Kein CML-Start erforderlich. |

## Befunde

- **05 und 23** bestanden sowohl im Hauptpfad als auch im Live-Grader.
- **08 und 10** erhielten einen bereinigten Syslog-Startzustand bzw. eine korrigierte Prüfung der ACL-Reihenfolge. In 10 muss die abschließende Regel mit Logging erhalten bleiben.
- **12 und 32** prüfen bei PIM beide Empfänger nach der Konvergenz bzw. trennen die PIM-Graderaufgabe vom MSDP-Standardlab.
- **16** reserviert in der regulären Reparaturvariante 10 GiB pro Leaf. Bei einem Bootloader-Prompt bricht der Test ab, bevor er Konfigurationsbefehle sendet. Die reguläre Bewertung verlangt keine feste Admin-Kontozeile mehr. Der frische Nachtest ergab 6/6 Punkte einschließlich NVE-Peering und Host-Ping. Der Grader bestand separat mit fünf Tickets.
- **18** verwendet eindeutige Schnittstellenplätze in der kombinierten Topologie. Die kombinierte Variante und die separaten Spiegelungsübungen bestanden den Nachtest. Die Sitzungsprüfung ersetzt keinen Paketmitschnitt.
- **19** adressiert für die Reparatur den CSR1. Die Nachprüfung unterscheidet zwischen abgelehntem Zugriff und erfolgreichem authentifiziertem Abruf.
- **11, AAA-Zusatz** Die ursprünglichen Container antworteten nicht auf ARP. [11B](../11-Zugriff-AAA/AAA-Server/README.md) verwendet jetzt zwei getrennte Ubuntu-Knoten. Im Nachtest am 18. Dezember funktionierten beide EXEC-Stufen, die Ablehnung des lokalen Kontos, der Fallback bei Ausfall und die Rückkehr zu TACACS+. RADIUS bestätigte einen Accept und einen Reject ohne fehlende Antwort.
