# ENCOR · Blindtest der Abschlussprüfungen P1 bis P5

**Für eine Generalprobe ist die Themenverteilung jetzt deutlich näher am ENCOR-Themenplan.** Die größten Anforderungen stellen die eigenen Konfigurationen und Arbeitsprodukte. Manche Auswahlfragen lassen sich durch Ausschluss lösen. Das Ergebnis kann daher die Sicherheit bei der Fehlersuche auf einem laufenden Gerät überschätzen.

## Was wurde geprüft?

Pro Prüfung und Runde arbeitete ein separater Astra-Prüfer im normalen Offline-Terminal. Er erhielt jeweils nur die aktuelle Aufgabe und konnte bei den Konfigurationen über `run NAME` die anderen Geräte einsehen. Die Lösungen blieben bis zur Abgabe der gesamten Prüfung verdeckt. Die 120-Minuten-Frist, die Fristen je Aufgabe und die verbindliche erste Abgabe waren aktiv. Die Startwerte wurden vor dem Start festgelegt. Kein Neustart einer misslungenen Prüfung, keine nachträgliche Aufwertung.

| Form | Ausgangsstand · Startwert | Richtig | Zeit | Überarbeitung · Startwert | Richtig | Zeit |
|---|---:|---:|---:|---:|---:|---:|
| P1 | 97101 | 48/48 | 01:50 | 97501 | 48/48 | 02:01 |
| P2 | 97102 | 47/47 | 01:50 | 97502 | 47/47 | 01:59 |
| P3 | 97103 | 47/47 | 01:50 | 97503 | 47/47 | 01:55 |
| P4 | 97104 | 47/47 | 01:53 | 97504 | 47/47 | 01:48 |
| P5 | 97105 | 47/47 | 01:48 | 97505 | 47/47 | 01:46 |

Die Zeiten sind Minuten und Sekunden aus der Abschlussanzeige. Die erste Runde lief auf [74cc914](https://github.com/technicusterminus/Cisco/commit/74cc914bc6491b1ee40188654ad88493db6a61a2). Diese Version rundete beim Speichern teilweise anders als bei der Anzeige. Die zweite Runde lief mit dem neuen Aufgabenmix. In beiden Runden waren alle 236 Antworten rechtzeitig und vollständig. Die Zeiten beschreiben die Arbeit eines KI-Prüfers mit direkter Texteingabe. Ob 120 Minuten für Menschen mit CCNA-Vorwissen knapp sind, bleibt offen.

## Themenvergleich

Die Gewichtung stammt aus dem [Cisco-Themenplan für 350-401 ENCOR v1.2](https://learningcontent.cisco.com/documents/marketing/exam-topics/350-401-ENCORE-v1.2.pdf). Die Einordnung nach dem primären Lernziel ist eine Trainingsentscheidung. Eine Aufgabe kann zusätzlich weitere Themen streifen. Die [Aufteilung nach Aufgaben-ID](../Labs-Quelle/sprint_blueprint.py) ist einsehbar.

| Bereich | Cisco | P1 | je P2 bis P5 | Gesamt |
|---|---:|---:|---:|---:|
| Architektur | 15 % | 7 | 7 | 35 |
| Virtualisierung | 10 % | 5 | 5 | 25 |
| Infrastruktur | 30 % | 14 | 14 | 70 |
| Network Assurance | 10 % | 5 | 5 | 25 |
| Security | 20 % | 10 | 9 | 46 |
| Automation und KI | 15 % | 7 | 7 | 35 |
| **Aufgaben** | **100 %** | **48** | **47** | **236** |

Jede Form liegt in jedem Bereich weniger als einen Prozentpunkt vom Themenanteil entfernt, gemessen an der Aufgabenanzahl. Eine siebenminütige Praxisabgabe und eine einminütige Show-Frage zählen dabei jeweils einmal. Weder Arbeitszeit noch Punktevergabe der realen Prüfung lassen sich daraus ableiten.

## Was hat sich geändert?

- Früher enthielt jede Prüfung acht isolierte BGP-Pfadentscheidungen. P5 hatte nur eine primäre Security-Aufgabe. Die fünf neuen Formen enthalten je einen eigenständigen Best-Path-Fall und weitere Routingaufgaben. Alle 40 BGP-Fälle bleiben einzeln verfügbar.
- 57 neue Mehrfachauswahlfälle verlangen zwei zusammenpassende Entscheidungen. Die Auswertung weist alle sechs Bereiche getrennt aus. 236 verschiedene IDs verteilen sich auf die fünf Formen. Die zusätzlichen Einzelübungen bleiben über das [Kurztraining](Kurztraining.md) erreichbar.
- Bei P4 waren ursprünglich vier von zehn Konfigurationen bereits korrekt. Jetzt können je Prüfung höchstens zwei intakt sein. Mindestens vier kombinieren mehrere Fehler. Bei den neuen Startwerten der zweiten Runde waren es sechs, sieben, acht, fünf und fünf kombinierte Fehlerfälle.
- Die Startkonfigurationen enthalten keine widersprüchlichen STP-Modi, doppelten Trunk-Blöcke oder wiederholten Standardrouten aus den betroffenen Vorlagen mehr. Leere, erneut geöffnete Interface-Abschnitte verraten die Fehlerstelle nicht mehr. Bei K01 ist der falsche Dead-Timer explizit gesetzt.
- Die Aufträge unterscheiden den einzureichenden Sollzustand von einem ausführbaren IOS-Änderungsskript. Die Adressen bei NAT, die Reichweite der BGP-Policy und die Ausfallannahme beim IP-SLA-Test sind präzisiert. Die Python-Bewertung verwirft zusätzliche Felder in der vorhergesagten Ausgabe.

Nach der zweiten Runde wurden einzelne Fälle weiter geschärft. Dazu gehören die Auswertung zweier Messzeitpunkte bei NetFlow, die Zuordnung lokaler VLANs zur VNI, die Berechnung der QoS-Überlast und der Vergleich mit Nachbargeräten. Die beiden Tabellenläufe dokumentieren den jeweiligen Teststand. **17 geänderte Fälle** wurden anschließend mit Startwert 97611 einzeln erneut blind gelöst, alle beim ersten Versuch. Das waren K01, K07, K13, K14, K17, K25, K30, K44, K45, K48, S56, S61, S76, X27, X30, X42 und AUT01. Abschließend wurden Zeilenumbrüche und die Rundung der Zeitanzeige vereinheitlicht.

## Gegenproben und Grenzen

Die automatisierten Tests prüfen unter anderem alle 570 Antwortpaare der 57 neuen Fälle, fehlerhafte Eingaben, abgelaufene Fristen, die Verteilung der Fehler sowie die Verfügbarkeit der benötigten Nachbardaten. Vollständige Konfigurationen aus den Vorlagen dienen zusätzlich als lokale Testdaten für den Import- und Bewertungsweg.

In einer zusätzlichen automatisierten Gegenprobe erhielt jede Form je eine absichtlich falsche oder leere Antwort in jeder der sieben Aufgabengruppen. Die Bewertung erkannte 35 von 35 Fehlern und akzeptierte die übrigen 201 Referenzantworten. Ein kompletter Durchgang mit ausschließlich übersprungenen Fragen ergab in beiden Varianten jeweils null Punkte. Diese technischen Gegenproben zählen getrennt von Astras Blindläufen.

Kein Live-Test auf einem CML-Controller. Offline prüft der Trainer die abgegebenen Sollzeilen und Arbeitsprodukte. Tatsächliche Konvergenz, Zähler und Datenverkehr musst du in den Praxislabs beobachten. Für eine belastbare Selbstkontrolle solltest du bei einem neuen Fehlerbild auch erklären können, welche Beobachtung deine Diagnose widerlegen würde. Die Zeitwerte und Trefferquoten hier liefern keine Bestehensprognose.
