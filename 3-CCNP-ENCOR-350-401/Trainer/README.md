# Trainer

Vier Übungsprogramme, jeweils als einzelne HTML-Datei. Im Browser öffnen, sie laufen offline.

## Campus & WAN

[21 Fälle öffnen](architektur.html) · Wähle einen Themenblock oder die gemischte Runde. Plane je Block etwa elf Minuten ein. Das Training zeigt nach jeder Abgabe die Begründung. Im Prüfungsmodus erhältst du die Auflösung erst am Ende. Der Zeitmesser läuft ohne automatische Abgabe. Eine Mehrfachauswahl oder Zuordnung zählt nur vollständig richtig. Wiederhole Fehler direkt in derselben Sitzung.

| Thema | Ziele | Vertiefung |
|---|---|---|
| Architektur und QoS | 1.1.a, 1.1.b, 1.4 | [Designentscheidungen](../CML-Labs/21-Design-Fallstudien.md) und [QoS](../CML-Labs/17-QoS-MQC/) |
| SD-Access | 1.3.a, 1.3.b | [Campus mit unbekanntem Fehler](../CML-Labs/40-SDA/) |
| Catalyst SD-WAN | 1.2.a, 1.2.b | [Filiale mit unbekanntem Fehler](../CML-Labs/41-SDWAN/) |

Beantworte die Gegenprobe in eigenen Worten, bevor du die Musterantwort öffnest. Diese Vertiefung wird nicht automatisch bewertet. Die Fälle sind eigene Übungen zum [Blueprint](https://learningcontent.cisco.com/documents/marketing/exam-topics/350-401-ENCORE-v1.2.pdf). Die Gewichtung innerhalb dieser Vertiefung ist didaktisch gewählt.

## Befund und Gegenprobe

[Transfercheck öffnen](transfercheck.html) · 20 neue Fälle zu allen sechs Bereichen des [Cisco-Blueprints v1.2](https://learningcontent.cisco.com/documents/marketing/exam-topics/350-401-ENCORE-v1.2.pdf). Plane zunächst 20 Minuten ein. Entscheide vor dem Aufdecken der zweiten Frage, was die Ausgabe wirklich belegt. Wähle dann eine Gegenprobe. Markiere hohe Sicherheit vor der Auswertung.

Wiederhole zuerst falsch beantwortete Fälle mit hoher Sicherheit im verlinkten Lab. Notiere vor jedem Eingriff eine Erwartung und eine Beobachtung, die sie widerlegen würde. Verändere anschließend genau eine Bedingung und erkläre die abweichende Ausgabe. Eine fehlerfreie Runde ist ein Lernsignal. Für eine Prognose der Prüfungsleistung ist die Stichprobe zu klein.

## Rechentrainer

Datei: [`encor-rechentrainer.html`](encor-rechentrainer.html). Zufallsaufgaben, bei denen du rechnen oder ableiten musst, statt dich an eine Frage zu erinnern. Jede Aufgabe ist neu.

| Aufgabentyp | Was du bestimmst |
|---|---|
| BGP Best Path | besten Pfad und das entscheidende Kriterium aus einer Tabelle mit Weight, LocPrf, AS-Pfad, Origin, MED, Typ, IGP-Metrik, Alter und Router-ID |
| STP | Root Bridge, Root Port eines Switches und den blockierten Port in einem Dreieck oder Ring |
| OSPF DR/BDR | DR und BDR aus Priorität und Router-ID, auch mit einem Router, der später dazukommt |
| OSPF Areatypen und LSAs | welche LSA-Typen es in welcher Area gibt, wer sie erzeugt und woher die Default-Route kommt |
| EIGRP Feasible Successor | Successor und Feasible Successors aus `show ip eigrp topology` |
| EIGRP Variance | welche Nachbarn bei `variance` Verkehr bekommen (Feasible Successor und FD kleiner als Variance × FD des Successors) und die kleinste passende Variance |
| OSPF Kosten | Interface-Kosten aus der Reference Bandwidth, Pfadkosten und Pfadwahl (auch ECMP) |
| HSRP Wahl und Preempt | Active und Standby bei gleichzeitigem Start, bei späterem Einschalten und nach einem Tracking-Ausfall (Priorität, höchste IP, Preempt) |
| QoS: DSCP und PHB | AF, EF und CS in Dezimal, Binär, IP Precedence und ToS-Byte umrechnen |

Der Lösungsweg rechnet mit den Zahlen der Aufgabe. `node test_rechentrainer.js` (Playwright) prüft alle Generatoren mit je 3000 Aufgaben und rechnet die neuen Aufgabentypen unabhängig nach. Bei BGP geht er die Kriterien der Reihe nach durch, bis eines entscheidet.

## Ticket-Trainer

Datei: [`ticket-trainer.html`](ticket-trainer.html). Die 173 Tickets aus den Grader-Labs 01 bis 19 und 23 bis 37 als Quiz: Du liest das Symptom und wählst unter vier Ursachen die richtige. Die falschen Antworten stammen aus anderen Tickets desselben Labs, sie klingen also plausibel.

- **Hinweis zeigen** blendet ein, wie man die Ursache findet. Wer ihn nutzt, hat das Ticket noch nicht sicher gelöst.
- Nach der Antwort siehst du Ursache, Fix und den eingebauten Fehler als Diff.
- Der Browser merkt sich den Fortschritt. „Nur noch nicht sicher gelöste“ wiederholt alles, was falsch oder nur mit Hinweis gelöst war.

## So nutzt du sie

Den Rechentrainer am besten in kurzen Runden zwischendurch, 10 Minuten am Tag reichen. Den Ticket-Trainer nach jedem Lab für dessen Tickets und in der Prüfungsphase für alle. Überprüfe sichere Treffer anschließend an einer frischen Konsole ohne Lösungshinweis.
