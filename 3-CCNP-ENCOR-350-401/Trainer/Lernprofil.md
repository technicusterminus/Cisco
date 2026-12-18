# ENCOR · Gemeinsames Lernprofil

Starte unter Windows [ENCOR-Start.cmd](../ENCOR-Start.cmd) oder im Verzeichnis `3-CCNP-ENCOR-350-401` mit Python 3.10 oder neuer den Befehl `python Labs-Quelle/encor_hub.py`. Der lokale Dienst öffnet [das Lernprofil](http://127.0.0.1:8147/) und bindet nur an die Loopback-Adresse. Im Terminal beendet Strg+C den Dienst. Der Trainer benötigt keinen Internetzugriff.

**Erste Runde.** Wähle „Adaptive Prüfung“ und beginne mit 20 Fällen. Öffne anschließend im Lernprofil den obersten Fehlerschwerpunkt. Bearbeite die verknüpften Karten, prüfe den Sachverhalt am Gerät und löse nach einer Pause einen neuen Fall. Im Fokusmodus beeinflussen Fehler und fällige Themen die Auswahl. Bei noch fehlenden passenden Vorlagen nutze den verlinkten Lab- oder Kartenpfad.

## So übst du mit den neuen Fällen

Wähle „90 Exhibit-Aufgaben“ und filtere nach Domäne. Die 30 englischen Fälle zeigen zum Beispiel ein IPv6-Routingprotokoll, eine Access-Liste oder einen API-Verlauf. Pro Fall triffst du drei Entscheidungen. Erst danach zeigt der Trainer die deutschen Begründungen für jede Antwortoption und weiterführende Quellen. Verlassen vor der dritten Entscheidung verwirft den Fall. Für die Verknüpfungen zu externen Quellen benötigst du Internetzugang.

In den Abschlussprüfungen markierst du bei „Choose two“ oder „Choose three“ die geforderte Anzahl. Ein erneutes Antippen nimmt die Auswahl zurück. Die vollständige richtige Kombination zählt einen Punkt. Alle Zuordnungen erfordern Ziehen und Ablegen. Auch im Fachprüfmodus ist keine Klicklösung möglich. Bei einer CLI-Aufgabe startet jeder Konfigurationsschritt im globalen Konfigurationsmodus. Die Auswertung nennt den Befund, die Befehlsfolge, eine Gegenprobe und bis zu acht Fehlversuche. Der Vergleich erkennt ausgewählte gleichwertige Befehlsfolgen und Kurzformen. Er simuliert keine vollständige IOS-Sitzung.

Die bisherige Prüfungsbank bleibt für abgegebene und laufende Versuche im Browser lesbar. Neue Prüfungen tragen die Version 3. Ein Erstversuch dieser Version kann auf Vorwissen aus der älteren Fassung beruhen. Die externen Links sind nach Lernziel ausgewählte Vertiefungen. Die Aufgaben und Musterantworten stammen aus dem Trainer.

## Was wird gemessen?

- Die sechs Abschlussprüfungen A–F reservieren jeweils 60 Aufgaben für 120 Minuten. Die ersten Schwerpunkte variieren. Jede Form enthält 9/6/18/6/12/9 Fälle der sechs Domänen, darunter sechs Zuordnungen. Die Angaben und Aufgaben sind englisch. Nach Abgabe folgen deutsche Erläuterungen. Markierte Fragen können vor der Abgabe erneut geöffnet werden.
- Jede Form enthält 41 Aufgaben mit einer richtigen Antwort und vier mit zwei oder drei richtigen Antworten, sechs grafische Zuordnungen mit je einem ungenutzten Element, fünf vierstufige Diagnosefälle und vier Eingaben zu Python, JSON, YANG und EEM. Die 360 Aufgaben sind getrennt vom freien Training. Verwandte Themen können mehrfach vorkommen. Die 47 Lernziele verteilen sich auf alle sechs Formen. Jede Aufgabe zählt einen Punkt. Ein falscher Diagnoseschritt kostet den Punkt, die weitere Bearbeitung bleibt möglich. Die CLI erkennt ausgewählte Kurzformen. Gleichwertige Alternativen können abgelehnt werden. Python-Aufgaben verlangen das Ergebnis, der Browser führt keinen eingegebenen Code aus.
- Die adaptive Prüfung variiert pro Diagnose zwischen null, einer, zwei oder drei fehlerhaften Einstellungen. Unveränderte Sollzustände erfordern „No change required“. Das Auswahlverfahren priorisiert zuvor verwechselte Einstellungen. Eine versehentliche Änderung an einer richtigen Einstellung kostet den Aufgabenpunkt.
- Unter „Diagnose & Topologien“ gibt es sechs Fallketten mit zwei Befunden, zwei Reparaturen und einem abschließenden Nachweis. Die zweite Beobachtung erscheint erst nach der ersten Reparatur. Die CLI ist eine lokale Ablaufübung, die konkrete Kommandofolgen prüft. Semikolons oder Zeilenwechsel trennen die Befehle. Alternative IOS-Syntax kann als falsch gelten. Die sechs Diagramme erfordern Ziehen und Ablegen. Ein Klick allein setzt keine Karte.
- Der Anki-Bereich verwendet die englische Textquelle des Decks. „Gewusst“ und „Wiederholen“ sind Selbsteinschätzungen im Lernprofil. Für die Desktop-App kannst du die angezeigte Tag-Suche in den Kartenbrowser kopieren. Der optionale Abgleich ist unten beschrieben.
- Die Bibliothek verknüpft auch die bisherigen deutschsprachigen Trainer. Ihre Aufgaben bleiben erhalten. Die neuen Abschlussprüfungen, die englische adaptive Prüfung und die Diagnosewerkstatt bilden den englischsprachigen Lernweg.

## Lab-Ergebnisse

Für die lokale Übernahme in derselben PowerShell vor der Bewertung einmal `$env:ENCOR_PROFILE = "1"` setzen, dann zum Beispiel `python Labs-Quelle/abnahme.py 34` ausführen. Auch die lokalen Live-Grader und die gemischten Fälle unterstützen die Protokollierung. `Remove-Item Env:ENCOR_PROFILE` deaktiviert sie für diese Sitzung. In CML auf einem entfernten OPS-Knoten ausgeführte Tests wie 38 und 39 können über „Lab-Ergebnis nachtragen“ erfasst werden. Der Grader prüft Geräte, das Profil speichert nur Zeit, Nummer, Prüfweg und Gesamtergebnis. Bei Labs mit mehreren Zielen dient das primäre Thema zur Orientierung.

## Fortschritt und Aussagekraft

## Lernziele und Wiederholung

Öffne „Alle Lernziele und offene Kriterien“. Jeder Lückentext verlangt den fehlenden englischen Begriff aus einer Karte. Die Prüfung akzeptiert die Schreibweise der Vorlage unabhängig von Groß- und Kleinschreibung. Der deutsche Hinweis beschreibt das Thema. Diese Übung trainiert den Abruf von Begriffen. Ein auswendig gelerntes Wort ersetzt keine Diagnose.

Ein Ziel gilt im Dashboard als erfüllt, wenn mindestens zehn unterschiedliche Aufgaben mit mindestens 85 Prozent richtigen letzten Antworten vorliegen, ein weiterer Erfolg frühestens sieben Tage nach dem ersten erreicht wurde, ein Transferfall oder eine Prüfungsaufgabe gelungen ist und eine richtige Antwort innerhalb von zwei Minuten vorliegt (vier Minuten für Diagnoseketten). Bei praktischen Zielen kommt ein erfolgreicher Praxisfall hinzu. Selbstauskünfte und Kartenbewertungen zählen für die Wiederholungsplanung, aber nicht für diese Nachweise. Eine gelöste simulierte Konfiguration kann die Praxisanforderung erfüllen. Überprüfe sie zusätzlich am Gerät.

Für die Themenpriorität zählen die letzten zehn Versuche. Jeder weitere Versuch reduziert das frühere Gewicht auf 75 Prozent. Nach 21 Tagen halbiert sich der Beitrag eines Fehlers. Fehler mit hoher Sicherheit zählen doppelt. Höhere Aufgabenstufen erhalten mehr Gewicht. Langsame richtige Antworten erhöhen den Übungsbedarf leicht. Fällige Themen bekommen zwei Zusatzpunkte. Die Grundintervalle liegen bei 1, 3, 7, 14 und 30 Tagen. Schnelle richtige Antworten verlängern, langsame verkürzen sie. Karten haben einen eigenen Zeitplan mit zehn Minuten nach einem Fehler und einem Tag nach dem nächsten Erfolg. Wenn nichts fällig ist, kannst du vorzeitig üben.

## Zeitprüfung in CML

Im ENCOR-Ordner mit dem für die Lab-Grader eingerichteten Python ausführen. Ersetze Host und Benutzer. Das Passwort wird verdeckt im Terminal abgefragt.

```powershell
python Labs-Quelle/cml_exam.py 05 https://CML-HOST --user USER
```

Voraussetzungen sind eine erreichbare CML-Instanz, die zum jeweiligen Repair-Lab passenden Images, Konsolenzugang und die Rechte zum Importieren und Entfernen eigener Labs. Bei einem selbst signierten Zertifikat bevorzugt die lokale CA einrichten. Die Option `--insecure` deaktiviert die Zertifikatsprüfung und ist nur für eine vertrauenswürdige isolierte Testumgebung gedacht.

Öffne in CML nur das neu erstellte Lab mit der im Terminal genannten Kennung. Warte auf den Arbeitsauftrag. Ab dann laufen 20 Minuten. Repariere die Störungen und gib mit Enter im Terminal ab. Die vollständige Prüfung kann länger dauern. Bei Überschreitung des Zeitlimits wird der Versuch als nicht bestanden gespeichert. Die importierte Kopie wird nach der Abgabe entfernt. Nach einem Verbindungsabbruch die angezeigte Import-ID kontrollieren. Lade das Lernprofil neu. Für andere unterstützte Repair-Labs die Nummer ersetzen. Mit `--count 1` oder `--count 3` lässt sich die Anzahl kompatibler Fehler ändern. Der Modus `--self-test` repariert selbst und schreibt keinen persönlichen Nachweis.

## Optionaler Anki-Abgleich

Öffne das englische Deck ENCOR::Kompendium in Anki Desktop mit lokalem AnkiConnect. Führe im ENCOR-Ordner `python Labs-Quelle/anki_bridge.py` aus. Der Helfer liest Fälligkeiten und speichert die zugehörigen Kartenpositionen unter `.encor-due.json` im Benutzerverzeichnis. Lade die Startseite danach neu. Im Zweifel haben kürzlich im Trainer beantwortete Karten bis zum nächsten Termin Pause.

Nur wenn du Markierungen übertragen möchtest, wähle „Kartenstatus exportieren“ und führe anschließend `python Labs-Quelle/anki_bridge.py --apply "$HOME/Downloads/encor-anki.json"` aus. Verwende den aktuellen Export mit derselben Deckversion. Die letzte Kartenbewertung setzt oder entfernt nur das Tag `ENCOR::Nacharbeiten`. Uneindeutige oder veränderte Vorderseiten werden übersprungen. Anki behält seine eigene Terminplanung.

## Gemeinsame Auswertung

Exportiere unter „Gemeinsame Auswertung“ freiwillig die abgeschlossenen Erstversuche der Version 3. Die JSON-Datei enthält eine zufällige, dauerhaft im Browser gespeicherte Profilkennung, Aufgaben-IDs, Treffer, Sekunden und Indizes der gewählten Optionen. Bei Zuordnungen bleibt die Reihenfolge der belegten Felder erhalten. Freitexte und CLI-Eingaben sind ausgeschlossen. Unvollständige Antworten erhalten null Punkte und keine Bearbeitungszeit im Export. Die Daten sind pseudonym. Gib sie nur bewusst weiter.

Für eine Studie sollte jede Person mit einem eigenen Profil und ohne Kenntnis der Aufgaben arbeiten. Wähle pro Person den aktuellsten Export derselben Version aus. Die erste Datei je Profil zählt. Dateien mit fehlenden Aufgaben, gemischten Formen oder anderen Versionsnummern werden abgelehnt. Die Auswertung kann Optionen verraten und ist daher erst nach der Prüfung sinnvoll.

Die Tabelle zeigt pro Aufgabe die Trefferquote einschließlich offener Aufgaben, ein 95-Prozent-Wilson-Intervall, die mediane Dauer vollständiger Antworten und die Auswahlhäufigkeit pro Alternative. Öffne die Zähler, um die zugehörigen Texte zu sehen. Bei Mehrfachantworten kann die Summe die Zahl der Personen übersteigen. „Kennzahlen herunterladen“ speichert nur aggregierte Werte.

Die korrigierte Trennschärfe ist die Pearson-Korrelation des binären Aufgabenergebnisses mit der Punktzahl der übrigen 59 Aufgaben derselben Form. Fehlende Streuung ergibt keinen Wert. Unter 30 Personen je Aufgabe werden nur Pilotdaten ausgewiesen. Danach markieren Werte unter 0,20 auffällige Aufgaben. Bei ausreichender Trennung stehen Trefferquoten unter 25 Prozent für schwer und über 90 Prozent für leicht. Dies sind redaktionelle Prüfhinweise. Sie ersetzen keine Normierung, verändern keine Bewertung und liefern keine Cisco-Bestehenswahrscheinlichkeit. Vergleiche Formen erst nach Kontrolle der jeweiligen Teilnehmergruppen.

## Unabhängige fachliche Prüfung

Eine zweite Fachperson öffnet „Fachliche Zweitprüfung“ in einem separaten Browserprofil. Die Übersicht enthält alle 360 Abschlussaufgaben und 90 Exhibit-Fragen. Zuerst die eigene Einschätzung festhalten, dann mit dem Schlüssel vergleichen und mit einem konkreten Beleg bestätigen oder als korrekturbedürftig markieren. Bei Zuordnungen werden die Karten gezogen. Die erste Einschätzung bleibt erhalten. Die Übersicht zählt begutachtete Aufgaben und Korrekturen. Die lokale Ablage ist vom Lernprofil getrennt. Das exportierte Prüfprotokoll enthält die Freitexte der Fachperson. Es gehört nicht in eine öffentliche Ablage.

Zwei verschiedene erfolgreiche Aufgaben einer Stufe markieren diese als geübt. Die Stufen beschreiben die Aufgabenart. Erklären wird indirekt über das Erkennen von Begründungen geprüft. Freies Erklären und alternative CLI-Lösungen benötigen eine eigene Gegenprobe. Das Dashboard zeigt die persönliche Fehlerquote, Anzahl und bei zeitlich gemessenen Aufgaben die mittlere Bearbeitungszeit. Im Prüfungsmodus zählt auch Zeit auf einer offen gelassenen Frage. Offene Aufgaben kosten Prüfungspunkte und gehen nicht als fachliche Fehlantwort ins Profil ein. Ab 20 Antworten in einer Domäne wird der Trend der letzten zehn gegenüber den vorigen zehn Antworten sichtbar. Unterschiedliche Schwierigkeitsgrade beeinflussen den Vergleich. Die Werte sind keine validierte Bestehenswahrscheinlichkeit und keine Statistik über andere Lernende.

## Datenhaltung

Verwende einen Browser, einen Tab für Prüfungen und stets dieselbe lokale Adresse. Direkt per Doppelklick geöffnete Einzeldateien führen einen separaten Verlauf. Alte Einzeldatei-Verläufe werden nicht importiert. Das gemeinsame Profil umfasst die letzten 10.000 Ereignisse im lokalen Browserspeicher. Das Prüfungsarchiv liegt separat im selben Browserprofil. Das Löschen der Websitedaten löscht beide. Lokale Lab-Einträge werden bei aktivierter Protokollierung zusätzlich in `.encor-results.jsonl` im Benutzerverzeichnis abgelegt und bei erneutem Aufruf eingelesen. Die Datei bleibt außerhalb von Git.

## Prüfungen der Software

In `Trainer` mit Python, Playwright und Microsoft Edge `python test_bank.py`, `python test_hub.py` und `python test_adaptive.py` starten. Der Integrationstest nutzt eine temporäre Lab-Datei und ein frisches Browserprofil. Er prüft unter anderem die Lernziele, Bereichszahlen, Zuordnungen, Timer, Auswertung und Übergabe der Trainer. Die getrennte Rechenprüfung liest die Daten ohne Browser und prüft unter anderem Python-Ergebnisse, JSON-Datentypen, IPv6-Aggregation, MTU, Wildcards und QoS-Budgets. Der Browser prüft die Bedienung und die Statistik an synthetischen Daten. Eine unabhängige fachliche oder psychometrische Validierung steht aus.
