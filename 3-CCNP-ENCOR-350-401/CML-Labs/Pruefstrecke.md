# ENCOR 37–48 · Unbekannte Tickets

[**Prüfmodus für alle 48 Labs**](Pruefmodus.md) · 378 CML-Varianten und neun Analysefälle. Wähle einen Einzelauftrag oder eine Trainingsrunde mit fünf Abschnitten.

Beginne mit [37](37-Verteiler/README.md). Plane die Zeit ab dem ersten stabilen Messwert.
Halte vor jeder Änderung kurz fest, was du vermutest und welcher Befund deine Vermutung widerlegen würde.
Entscheide auch, wann der Auftrag ohne Änderung erledigt ist.

| Lab | Auftrag | Zeit | Umgebung |
|---|---|---:|---|
| [37 · Verteiler](37-Verteiler/README.md) | Zwei Leitungen, ein Bündel. Prüfe, was beide Seiten tatsächlich aushandeln. | 15 min | 2 IOSvL2 |
| [38 · Monitoring](38-SNMPv3/README.md) | Einen Inventaralarm mit GET, WALK und einer Kontrollabfrage abklären | 15 min | Ubuntu + CSR1000v |
| [39 · Wartungsfenster](39-NETCONF/README.md) | XML-Vorschlag gegen den Auftrag prüfen und eine begrenzte Änderung verifizieren | 15 min | Ubuntu + CSR1000v |
| [40 · Campus](40-SDA/README.md) | Den Pfad zum ERP über mehrere Fabric-Ebenen verfolgen | 12 min | Fallkonsole |
| [41 · Branch](41-SDWAN/README.md) | Von der Controller-Verbindung bis zur Route und zum Datenverkehr prüfen | 12 min | Fallkonsole |
| [42 · Inventory](42-REST/README.md) | HTTP-Antwort, Datenstruktur und Python-Ausgabe auseinanderhalten | 12 min | Fallkonsole |
| [43 · Design](43-Security-Design/README.md) | Schutzmaßnahmen anhand von Verkehr und Richtlinien beurteilen | 12 min | Fallkonsole |
| [44 · Zweigstelle](44-Zweigstelle/README.md) | Zwei Dienste mit unterschiedlichen Freigaben abnehmen | 15 min | 3 IOL XE |
| [45 · Partnernetz](45-Partnernetz/README.md) | Den vereinbarten Austausch an der Unternehmensgrenze nachweisen | 15 min | 3 IOL XE |
| [46 · Außenstelle](46-Aussenstelle/README.md) | Einen Standort über ein fremdes Transitnetz anbinden | 15 min | 3 IOL XE |
| [47 · Migration](47-Migration/README.md) | Die neue Adressfamilie in Betrieb nehmen und die alte abgrenzen | 15 min | 3 IOL XE |
| [48 · Betriebsübergabe](48-Betriebsuebergabe/README.md) | Dienst, Isolation und Überwachung gemeinsam abnehmen | 15 min | 3 IOL XE |

## Drei Wege zur Bewertung

**37 und 44–48** · Öffne das Terminal im jeweiligen Lab-Ordner. Für den ersten Versuch kannst du die mitgelieferte `topology.yaml` verwenden. Für eine unbekannte Variante führe vor dem Import beispielsweise für Lab 44 mit Python ab 3.10 die folgenden Befehle aus.

```text
python -m pip install pyyaml
python ../../Labs-Quelle/mixed_cases.py 44 new
```

Importiere nur die ausgegebene Ticket-Datei. Pro Lab gibt es 16 Startzustände aus vier kombinierbaren Störungen. Einer ist intakt, vier enthalten je einen Fehler und elf enthalten mindestens zwei. Behalte die letzte Datei im Ordner, damit sich der Zustand nicht direkt wiederholt.

Prüfe nach jeder Korrektur erneut den ursprünglichen Auftrag. In Lab 44 kann eine fehlende Route eine zu offene ACL verdecken. Sobald das Routing funktioniert, teste deshalb beide Ziele erneut. In 44 und 48 folgt nach der Grundprüfung eine [geführte Gegenprobe mit ACL-Zählern](Bewertung.md).

Starte die Auswertung im selben Ordner.

```text
python ../../Labs-Quelle/mixed_cases.py 44 grade
```

Die Befehle laufen auf den CML-Geräten. Kopiere die Ausgaben einschließlich der Zeilen wie `R1#show ip route` in das lokale Programm. Beende jeden Block mit `DONE`. Es gibt keinen Zugriff auf deinen Controller durch den Prüfer. Verwende nur die isolierten Übungsgeräte. Fehlende Befehle, umgebrochene Eingaben oder ein Pager erfordern eine neue Erfassung. Eine frische vollständige Erfassung verhindert veraltete Befunde. Die Zeit misst du hier selbst.

**38 und 39** · Starte das Programm in der OPS-Konsole. Es spricht mit dem echten virtuellen IOS XE im Lab. Der nächste Aufruf erzeugt einen neuen Auftrag. Die Zugangsdaten aus der Anleitung gelten ausschließlich für diese isolierte Umgebung. Für 38 gibt es vier Profilkombinationen, für 39 drei Arten von XML-Entwürfen mit wechselnden Zielwerten.

**40–43** · Eine Ubuntu-Konsole in CML oder lokales Python genügt. Die Befunde stammen aus einer Simulation. Öffne alle vier Ansichten und wähle anschließend die Diagnose, den Eingriff, die direkte Kontrolle und die Gegenprobe. Die vier Fälle pro Lab kommen innerhalb einer Sitzung ohne Wiederholung. Die Konsole zeigt Punkte und Dauer an.

## Zweiter Durchgang

Ziehe für 44–48 neue Tickets und plane insgesamt 75 Minuten reine Arbeitszeit. Wechsle die Reihenfolge. Erkläre bei jedem negativen Ping, ob der Zielpräfix überhaupt vorhanden sein soll, wo die Entscheidung fällt und wie du den Rückweg geprüft hast. Wiederhole eine schwache Stelle nach einigen Tagen mit einem neuen Fall.

[Prüfprotokoll und Grenzen](Pruefstrecke-Test.md) · [Curriculum](CURRICULUM.md) · [120-Minuten-Simulation](../Pruefungssimulation/README.md)
