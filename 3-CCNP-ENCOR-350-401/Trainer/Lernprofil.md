# ENCOR · Gemeinsames Lernprofil

Starte unter Windows [ENCOR-Start.cmd](../ENCOR-Start.cmd) oder im Verzeichnis `3-CCNP-ENCOR-350-401` mit Python 3.10 oder neuer den Befehl `python Labs-Quelle/encor_hub.py`. Der lokale Dienst öffnet [das Lernprofil](http://127.0.0.1:8147/) und bindet nur an die Loopback-Adresse. Im Terminal beendet Strg+C den Dienst. Der Trainer benötigt keinen Internetzugriff.

**Erste Runde.** Wähle „Adaptive Prüfung“ und beginne mit 20 Fällen. Öffne anschließend im Lernprofil den obersten Fehlerschwerpunkt. Bearbeite die verknüpften Karten, prüfe den Sachverhalt am Gerät und löse nach einer Pause einen neuen Fall. Im Fokusmodus beeinflussen Fehler und fällige Themen die Auswahl. Bei noch fehlenden passenden Vorlagen nutze den verlinkten Lab- oder Kartenpfad.

## Was wird gemessen?

- Die sechs Abschlussprüfungen A–F reservieren jeweils 60 Aufgaben für 120 Minuten. Die ersten Schwerpunkte variieren. Jede Form enthält 9/6/18/6/12/9 Fälle der sechs Domänen, darunter sechs Zuordnungen. Die Angaben und Aufgaben sind englisch. Nach Abgabe folgen deutsche Erläuterungen. Markierte Fragen können vor der Abgabe erneut geöffnet werden.
- Die 360 Formulierungen und Datensätze sind von den Übungsmodi getrennt. Die Formen teilen 60 Themenvorlagen und verwenden teilweise umgekehrte Fragestellungen. Wer die Auflösung eines Tests kennt, kann bei verwandten Fragen einen Vorteil haben. Erstversuche und Wiederholungen werden getrennt gekennzeichnet. Die Aufgaben sind Eigenentwicklungen ohne Cisco-Prüfungsinhalte aus realen Prüfungen.
- Die adaptive Prüfung variiert pro Diagnose zwischen null, einer, zwei oder drei fehlerhaften Einstellungen. Unveränderte Sollzustände erfordern „No change required“. Das Auswahlverfahren priorisiert zuvor verwechselte Einstellungen. Eine versehentliche Änderung an einer richtigen Einstellung kostet den Aufgabenpunkt.
- Unter „Diagnose & Topologien“ gibt es sechs Fallketten mit zwei Befunden, zwei Reparaturen und einem abschließenden Nachweis. Die zweite Beobachtung erscheint erst nach der ersten Reparatur. Die CLI ist eine lokale Ablaufübung, die konkrete Kommandofolgen prüft. Semikolons oder Zeilenwechsel trennen die Befehle. Alternative IOS-Syntax kann als falsch gelten. Die sechs Diagramme erfordern Ziehen und Ablegen. Ein Klick allein setzt keine Karte.
- Der Anki-Bereich verwendet die englische Textquelle des Decks. „Gewusst“ und „Wiederholen“ sind Selbsteinschätzungen im Lernprofil. Für die Desktop-App kannst du die angezeigte Tag-Suche in den Kartenbrowser kopieren. Es gibt keine Synchronisation mit der Anki-Datenbank oder deren Terminplanung.
- Die Bibliothek verknüpft auch die bisherigen deutschsprachigen Trainer. Ihre Aufgaben bleiben erhalten. Die neuen Abschlussprüfungen, die englische adaptive Prüfung und die Diagnosewerkstatt bilden den englischsprachigen Lernweg.

## Lab-Ergebnisse

Für die lokale Übernahme in derselben PowerShell vor der Bewertung einmal `$env:ENCOR_PROFILE = "1"` setzen, dann zum Beispiel `python Labs-Quelle/abnahme.py 34` ausführen. Auch die lokalen Live-Grader und die gemischten Fälle unterstützen die Protokollierung. `Remove-Item Env:ENCOR_PROFILE` deaktiviert sie für diese Sitzung. In CML auf einem entfernten OPS-Knoten ausgeführte Tests wie 38 und 39 können über „Lab-Ergebnis nachtragen“ erfasst werden. Der Grader prüft Geräte, das Profil speichert nur Zeit, Nummer, Prüfweg und Gesamtergebnis. Bei Labs mit mehreren Zielen dient das primäre Thema zur Orientierung.

## Fortschritt und Aussagekraft

Für jede Antwort sinkt das vorherige Fehlergewicht auf 65 Prozent. Fehler addieren zwei Punkte, bei hoher Sicherheit vier. Fällige Themen erhalten zwei zusätzliche Punkte. Nach einem Fehler ist das Thema am nächsten Tag fällig, nach einem bis vier richtigen Antworten nach 3, 7, 14 bzw. 30 Tagen. Die Fälligkeit gilt pro Lernziel. Die Selbsteinschätzung einer Anki-Karte ist kein Beleg für praktische Kompetenz.

Zwei verschiedene erfolgreiche Aufgaben einer Stufe markieren diese als geübt. Die Stufen beschreiben die Aufgabenart. Erklären wird indirekt über das Erkennen von Begründungen geprüft. Freies Erklären und alternative CLI-Lösungen benötigen eine eigene Gegenprobe. Das Dashboard zeigt die persönliche Fehlerquote, Anzahl und bei zeitlich gemessenen Aufgaben die mittlere Bearbeitungszeit. Im Prüfungsmodus zählt auch Zeit auf einer offen gelassenen Frage. Offene Aufgaben kosten Prüfungspunkte und gehen nicht als fachliche Fehlantwort ins Profil ein. Ab 20 Antworten in einer Domäne wird der Trend der letzten zehn gegenüber den vorigen zehn Antworten sichtbar. Unterschiedliche Schwierigkeitsgrade beeinflussen den Vergleich. Die Werte sind keine validierte Bestehenswahrscheinlichkeit und keine Statistik über andere Lernende.

## Datenhaltung

Verwende einen Browser, einen Tab für Prüfungen und stets dieselbe lokale Adresse. Direkt per Doppelklick geöffnete Einzeldateien führen einen separaten Verlauf. Alte Einzeldatei-Verläufe werden nicht importiert. Das gemeinsame Profil umfasst die letzten 10.000 Ereignisse im lokalen Browserspeicher. Das Prüfungsarchiv liegt separat im selben Browserprofil. Das Löschen der Websitedaten löscht beide. Lokale Lab-Einträge werden bei aktivierter Protokollierung zusätzlich in `.encor-results.jsonl` im Benutzerverzeichnis abgelegt und bei erneutem Aufruf eingelesen. Die Datei bleibt außerhalb von Git.

## Prüfungen der Software

In `Trainer` mit Python, Playwright und Microsoft Edge `python test_hub.py` und `python test_adaptive.py` starten. Der Integrationstest nutzt eine temporäre Lab-Datei und ein frisches Browserprofil. Er prüft unter anderem die Lernziele, Bereichszahlen, Zuordnungen, Timer, Auswertung und Übergabe der Trainer. Die technischen Tests prüfen die Programmlogik. Eine unabhängige fachliche oder psychometrische Validierung steht aus.