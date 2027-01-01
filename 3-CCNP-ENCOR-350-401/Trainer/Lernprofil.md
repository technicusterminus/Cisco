# ENCOR · Gemeinsames Lernprofil

[**Kurztraining mit 50 IOS-Aufträgen**](../CML-Labs/Kurztraining.md) · 24 variable Netzvorlagen, 16 Praxislabs, 170 Einfach- und 57 Mehrfachauswahlfragen. Alle fünf 120-Minuten-Prüfungen enthalten jetzt eine freie Fehlersuche auf mehreren Geräten mit automatischer Bewertung. [Windows-Start](../ENCOR-Kurztraining.cmd)

Starte unter Windows [ENCOR-Start.cmd](../ENCOR-Start.cmd) oder im Verzeichnis `3-CCNP-ENCOR-350-401` mit Python 3.10 oder neuer den Befehl `python Labs-Quelle/encor_hub.py`. Der lokale Dienst öffnet [das Lernprofil](http://127.0.0.1:8147/) und bindet nur an die Loopback-Adresse. Im Terminal beendet Strg+C den Dienst. Der Trainer benötigt keinen Internetzugriff.

**Erste Runde.** Wähle „Adaptive Prüfung“ und beginne mit 20 Fällen. Öffne anschließend im Lernprofil den obersten Fehlerschwerpunkt. Bearbeite die verknüpften Karten, prüfe den Sachverhalt am Gerät und löse nach einer Pause einen neuen Fall. Im Fokusmodus beeinflussen Fehler und fällige Themen die Auswahl. Bei noch fehlenden passenden Vorlagen nutze den verlinkten Lab- oder Kartenpfad.

## Prüfungsvarianten und Praxis

## Persönliche Vorbereitung

Öffne „Lernplan bis zum Prüfungstermin“, setze Datum und tägliche Lernzeit. Der Plan verteilt die Zeit auf eine Aufgabe und Wiederholung. Er gewichtet nach Fehlerbild und Fälligkeit neu, wenn das Lernprofil geladen wird. Für sieben und drei Tage vor dem Termin schlägt er die bisher ungenutzten Reserveformen vor. Diese benötigen einen zusammenhängenden Zweistundentermin. Am Prüfungstag ist nur ein kurzer Abruf vorgesehen. Die Planung bleibt lokal im Browser.

Der Fehlercoach schlägt anhand deiner Eingabe, Zeit und Sicherheit einen möglichen Fehlergrund vor. Im Prüfungsbericht kannst du die Zuordnung je Frage ändern. Hochsicher falsch beantwortete Aufgaben erhalten mehr Gewicht. Das Gewicht halbiert sich alle 21 Tage. Jüngere Erfolge senken die Priorität. Die Folgeschritte verknüpfen Karten, Abruf, neue Varianten und passende Konsolenübungen.

Prüfungsreife umfasst acht selbst gewählte Trainingskriterien. Öffne die Einzelansicht für Messwerte und offene Punkte. Maßgeblich sind die ersten Reserveversuche, mindestens 85 Prozent je Form, 80 Prozent pro Domäne über beide Formen, vier von fünf CLI-Ketten pro Form, mindestens elf der zwölf Zuordnungen und vollständige Abgaben in der Zeit. Weitere Kriterien betreffen den Diagnoseerfolg, die jüngste ausdrücklich als Blinddiagnose abgegebene CML-Prüfung und die Stabilität über drei Sieben-Tage-Fenster. Wurde schon die alte Reservefassung bearbeitet, gilt die neue Fassung als Übung und der unbekannte Erstversuch bleibt offen. Keine Punktzahl ist eine Bestehensprognose.

### Kalibrierung überprüfen

Die Auswertung verwendet nur den ersten Reserveversuch je Profil. Sie trennt G und H und vergleicht pro Punktebereich den Anteil gemeldeter bestandener Prüfungen aus einer Form mit den tatsächlichen Rückmeldungen der anderen. Die Schwelle von 51 Punkten wird vorab festgelegt. Die Tabelle zeigt auch, wie häufig das gemeldete Ergebnis von der Einstufung abweicht. Fehlende Rückmeldungen zählen weder als bestanden noch als durchgefallen.

Für einen Vergleich müssen in beiden Formen mindestens 30 Rückmeldungen im jeweiligen Punktebereich vorliegen und in jeder Form beide Ausgänge vorkommen. Das ist eine Mindestmenge für die Auswertung. Sie garantiert keine repräsentative Stichprobe. Der Brier-Score misst den mittleren quadratischen Fehler der vorhergesagten Anteile. Als Vergleich dient die undifferenzierte Erfolgsquote der jeweils anderen Gruppe. Die Auswertung zeigt, wie viele Fälle berücksichtigt wurden. Ein Rückschluss auf die persönliche Bestehenswahrscheinlichkeit ist daraus nicht möglich.

### Schnellzugriff und Vertiefung

Oben im Lernprofil findest du direkte Einstiege für die nächste fällige Übung, die sieben Vertiefungsrunden, CML, Lernziele, Prüfungen und Kalibrierung. Jede Vertiefung enthält drei englische Entscheidungsaufgaben und eine Zuordnung, die nur per Drag and Drop funktioniert. Nach der Abgabe bekommst du die Lösung und eine deutsche Erklärung. Beim Wiedereinstieg werden offene Aufgaben zuerst angeboten.

Die 28 zusätzlichen Aufgaben vertiefen alle Ziele, die in A bis F weniger als sechs eigene Aufgaben haben. Das betrifft Hypervisor, virtuelle Maschinen, virtuelle Switches, VXLAN, IP SLA, Catalyst Center und Controller-APIs. Die beiden Reserveprüfungen bleiben davon getrennt.

### Fehlercoach und Wiederholungen

Öffne im Lernprofil „Fehlercoach“. Die Prüfungsauswertung zeigt die beobachteten Fehlerspuren. Eine falsche Antwort trotz hoher Sicherheit löst zusätzlich eine Übung zur Selbsteinschätzung aus. Bei einem manuellen Wechsel des Fehlergrunds bestimmt deine Auswahl die Folgeübung. Die Einstufungen sind Vermutungen, besonders bei langen Antwortzeiten.

„Jetzt üben“ erzeugt eine englische Variante zum betroffenen Lernziel. Für Zeitdruck gilt ein Übungsziel von 90 Sekunden. Nach einem Fehler wird die nächste Aufgabe nach zehn Minuten fällig. Nach Erfolg steigen die Abstände auf einen, drei und sieben Tage. Nach vier erfolgreichen, fristgerechten Abrufen ist die Reihe abgeschlossen. Ein neuer Fehler eröffnet sie erneut. Diese Übungen zählen nicht als unabhängige Leistungsnachweise.

Ein gemischter Fall hat ein Gesamtergebnis und getrennte Befunde pro Lernziel. Stellst du den Clientzugang wieder her und bleibt nur die Nachbarschaft am Router gestört, übst du anschließend das Routing. Ein reparierter Teilbereich bleibt im Themenverlauf sichtbar. Abhängige, noch nicht beurteilbare Prüfungen werden dabei zurückgestellt. Fehlende Abschlussmessungen und Zeitüberschreitungen erhalten einen eigenen Diagnosehinweis. Frühere Einträge ohne Einzelbefunde behalten ihre ursprüngliche Zuordnung.

### Intensivlabs mit 15 Minuten Zeitlimit

Öffne im Lernprofil „Intensivlabs“ und starte einen unbekannten Fall. Die drei lokalen Szenarien wechseln Adressen, Parameter und Fehlerursachen. Lies den englischen Auftrag, erhebe den Ausgangszustand und arbeite direkt an der Konsole. Die Schaltflächen über der Konsole wechseln das Gerät. Enter führt die Eingabe aus. Umschalt + Enter fügt eine weitere Zeile ein. Nutze nur fiktive Eingaben.

- **Diagnose.** Notiere vor dem ersten Eingriff einen Befund, der deine Vermutung stützt. Überlege, welche andere Ursache dasselbe Symptom hätte. Die Simulation bewertet den Zustand und die Nachweise. Deine Überlegungen prüfst du selbst anhand der deutschen Auswertung.
- **Änderung.** Bewahre die im Auftrag genannten Dienste auch zwischen zwei Befehlen. Eine bereits ausgelöste Nebenwirkung bleibt in der Wertung. Der Verlauf zeigt bis zu 100 Einträge. Das Modell bildet einen begrenzten IOS-Befehlssatz und den Zustand nach Konvergenz ab.
- **Kontrolle.** Belege alle geforderten Ergebnisse nach der letzten Konfigurationsänderung erneut. Ein erreichbarer Host allein beweist weder das richtige Netz noch den gewünschten Pfad. Plane zwei Minuten für Gegenproben ein.
- **Wiederholung.** Die Zeit läuft nach einem Seitenwechsel weiter. Öffne denselben Fall im selben Browser wieder, um fortzusetzen oder die Auswertung nach Fristablauf zu sehen. Für den Nachweis unabhängiger Erstversuche zählt jede der drei Vorlagen einmal. Vergleiche nach einer Fehlentscheidung den ersten falschen Eingriff mit der gezeigten Musterlösung. Bearbeite am Folgetag eine andere Variante.

Für ein Gerätelab startet [ENCOR-Intensiv.cmd](../ENCOR-Intensiv.cmd) eine isolierte CML-Kopie. Wie im Blindmodus bleibt die Fehlerzahl verborgen. Der Grader kombiniert kompatible Tickets mit möglichst vielen unterschiedlichen Lernzielen. Die 15 Minuten beginnen nach dem Aufbau mit dem englischen Auftrag. Gib im Terminal ab. Beim automatischen Prüfen nach der Abgabe läuft die Bearbeitungszeit nicht weiter. Die CML-Wertung vergleicht den Ausgangs- und Endzustand. Vorübergehende Unterbrechungen zwischen den Messungen kann sie übersehen.

In Lab 10, 14, 17, 18 und 29 erzeugt der Grader zusätzlich Testverkehr und vergleicht die passenden Zähler vor und nach den Proben. Halte währenddessen eigene Tests an. Bei unvollständigen Messwerten gibt es keine Wertung. Für einen Serienlauf ohne Lernprofil verwende im ENCOR-Verzeichnis `python Labs-Quelle/cml_exam.py all --expert --self-test`. Dieser Lauf startet die 34 Reparaturtopologien nacheinander und benötigt freie CML-Kapazität.

### Freie Blinddiagnose

Öffne „Blinddiagnose“. Du hast 20 Minuten für eine lokale, zufällig gestörte Zweigstelle. Über den Gerätenamen wechselst du die Konsole. Die Aufgabenstellung enthält keine Befehlsliste. Die WAN-Gegenstelle in der ersten Zweigstelle ist schreibgeschützt. Die Simulation bildet einen begrenzten IOS-Befehlssatz ab. Alternative Reihenfolgen und verschiedene Lösungen werden anhand des Zustands bewertet. Nach der letzten Konfigurationsänderung zählen nur erneut durchgeführte Prüfungen. Eine während der Arbeit verursachte Unterbrechung bleibt protokolliert. Beim Verlassen läuft die Uhr weiter. Der Versuch wird beim nächsten Öffnen fortgesetzt oder nach Zeitablauf ausgewertet.

In beiden Fällen musst du die betroffene Einstellung vor der Änderung untersuchen. Eine passende Zustandsanzeige oder die laufende Konfiguration liefert den Befund. Das Programm kann prüfen, welche Ausgaben du aufgerufen hast. Ob du sie richtig interpretiert hast, zeigt sich erst beim Eingriff. Ein unveränderter Befehl entwertet vorhandene Messungen nicht.

Bei der „WAN-Blinddiagnose“ stehen zwei Verbindungen zur Verfügung. Der simulierte Betreiber kann den bevorzugten Anschluss abschalten und wieder freigeben. Die Simulation berechnet nach jedem Eingriff die Pfade nach abgeschlossener OSPF-Konvergenz. Verzögerungen während der Konvergenz bildet sie nicht ab. Für die Bewertung zählen der tatsächlich gewählte Pfad, der Erhalt der Erreichbarkeit und die Messungen in allen drei Betriebszuständen.

Für den Diagnosenachweis zählt pro lokaler Topologie nur der erste abgegebene Versuch im Lernprofil. Weitere Kombinationen dienen der Übung. Die Wochenquote verwendet die erstmalige Bearbeitung jeder Aufgabenfamilie im gespeicherten Verlauf. In jedem der drei Siebentagefenster brauchst du mindestens zehn neue Aufgaben und mindestens 80 Prozent richtige Erstversuche.

Die lokale Diagnose speichert maximal 160 Verlaufseinträge bis zur Abgabe. Nutze ausschließlich fiktive Daten. Für einen separaten Geräteversuch gibt es zusätzlich den CML-Blindmodus. Die lokale Simulation zählt nicht als CML-Nachweis.

### Controller und API

Die fünf interaktiven Konsolen bilden Geräteinventar und Bereitstellung, Versionskonflikte, befristete Konfigurationsänderungen, die Auswahl eines WAN-Pfads und die Aktualisierung einer Zugangssitzung ab. Wähle Methode und Ressource, gib bei Bedarf JSON ein und untersuche die Antwort. Ein fehlerhafter Aufruf kann korrigiert werden. Die Bewertung verlangt den richtigen Endzustand und einen eigenen Kontrollabruf. Verbotene Änderungen oder verursachte Ausfälle zählen auch nach der Reparatur. Der befristete Commit läuft in Anfrageschritten ab. Der Aufruf am angegebenen Rollback-Schritt löst bereits die Rücknahme aus.

Die Schnittstellen sind reduzierte lokale Übungsmodelle. Sie senden keine Befehle an produktive Systeme. Beim Verlassen einer Konsole wird ihr Zustand verworfen. Nur abgegebene Ergebnisse fließen ins Lernprofil ein. Die acht dreistufigen Übungen bleiben separat verfügbar.

## Lernprofil

Auf der Startseite führen die nächsten Lernschritte direkt zur Übung. Unter „Lernziele“ kannst du alle 47 Ziele nach Domäne und Nachweis filtern. Der Verlauf öffnet die letzten acht abgegebenen Prüfungen. Die drei Angaben sind unabhängig voneinander.

- Für „Wissen“ habe ich als Übungsschwelle acht verschiedene bewertete Aufgaben der Stufen 1 bis 3 mit mindestens 85 Prozent richtigen letzten Antworten angesetzt. Karten, Labore und Selbstauskünfte zählen dafür nicht.
- „Prüfungskriterien“ verwendet den unten beschriebenen Maßstab einschließlich Transfer und Wiederholung.
- Eine bestandene CML-Prüfung zählt nur bei einem erfolgreichen letzten Eintrag aus „Grader CML Exam“ oder „Grader CML Blind“ für das Ziel. Ein späterer Fehlversuch öffnet es wieder. Teil A und B des Geräte-Graders erscheinen separat. Manuell eingereichte Ausgaben, Selbsteinschätzung und Fallkonsole liefern keinen CML-Nachweis. Nur Ziele mit passenden Reparaturlabs sind hier sinnvoll bewertbar. Das lokale Journal ist kein manipulationssicheres Zertifikat.

Die 22 Kombifälle verbinden zwei Ursachen mit einem Test für die Wiederherstellung. Wähle genau zwei Befunde und einen Test. Erst die vollständige Lösung zählt als Erfolg. Für den Transfer zählt auch hier der erste Versuch. Prüfe nach der Abgabe die deutschen Begründungen aller Optionen. Die Fälle behandeln unter anderem LACP, OSPF, VXLAN, IP SLA, CoPP, MACsec, Endpunktprüfung, API-Aufträge und Telemetrie. Die Fälle 7 bis 10 enthalten Netzpläne mit redundanter Campus-Anbindung, geteilten Diensten, Pfadauswahl und Client-Mobilität. Der englische Befund beschreibt auch die zum Lösen notwendigen Details der Zeichnung.

Wähle in einer der sechs Formen „Dynamisch“ für die neue Prüfung. Sie dauert 120 Minuten und enthält 60 Aufgaben. 32 Aufgaben (53,3 Prozent) verwenden generierte Befunde. Je nach Form gehören auch Mehrfachauswahl oder EEM-Eingabe dazu. Der Generator berücksichtigt frühere Durchgänge im lokalen Archiv und bevorzugt bisher seltene Entscheidungsfälle. Die Zuordnung der übrigen 28 Aufgaben zur klassischen Form bleibt gleich. Eine weitere Form bietet daher mehr unbekannte Inhalte als der direkte Wechsel zwischen den Modi derselben Form.

Die 47 Generatoren variieren je nach Form unter anderem Erreichbarkeit und BGP-Attribute, STP-Kosten, VRF-Präfixe, HSRP-Tracking, NAT-Ports, Berechtigungen, Policerraten, Python-Messdaten, API-Antworten, SD-WAN-Pfade, LISP, VXLAN, ACLs, EtherChannel, OSPF, EIGRP, PBR, RPF und die Kapselung von GRE mit IPsec. Verschiedene Werte können zum gleichen Lösungsprinzip führen. Der Browser speichert Aufgaben und Werte mit dem Versuch. Nach dem Neuladen siehst du dieselben Befunde und die bereits gewählte Antwort. „Klassisch“ verwendet weiter die feste Prüfungsbank.

Die „38 Praxisaufgaben“ verlangen je zwei unterschiedliche Konfigurationen oder Eingaben für 19 Lernziele. Setze den angezeigten Zahlenwert statt des Platzhalters N aus der Übersicht ein. Die Zahl allein erzeugt keinen neuen Nachweis. Unter „20 neue Diagnosefälle“ findest du zwölf zusätzliche Fälle aus Security, Automation und Assurance sowie acht Ergänzungen für Virtualisierung und IP SLA. Die API-Beispiele sind gekürzte Übungsprotokolle. Es werden keine Zugangsdaten benötigt.

## So übst du mit den neuen Fällen

Wähle „90 Exhibit-Aufgaben“ und filtere nach Domäne. Die 30 englischen Fälle zeigen zum Beispiel ein IPv6-Routingprotokoll, eine Access-Liste oder einen API-Verlauf. Pro Fall triffst du drei Entscheidungen. Erst danach zeigt der Trainer die deutschen Begründungen für jede Antwortoption und einen lokalen Lernhinweis. Verlassen vor der dritten Entscheidung verwirft den Fall.

In den Abschlussprüfungen markierst du bei „Choose two“ oder „Choose three“ die geforderte Anzahl. Ein erneutes Antippen nimmt die Auswahl zurück. Die vollständige richtige Kombination zählt einen Punkt. Alle Zuordnungen erfordern Ziehen und Ablegen. Auch im Fachprüfmodus ist keine Klicklösung möglich. Bei einer CLI-Aufgabe startet jeder Konfigurationsschritt im globalen Konfigurationsmodus. Die Auswertung nennt den Befund, die Befehlsfolge, eine Gegenprobe und bis zu acht Fehlversuche. Der Vergleich erkennt ausgewählte gleichwertige Befehlsfolgen und Kurzformen. Er simuliert keine vollständige IOS-Sitzung.

Die bisherige Prüfungsbank bleibt für abgegebene und laufende Versuche im Browser lesbar. Die klassische Ausgabe trägt die Version 3, die neue dynamische Ausgabe die Version 8. Die bisherigen Versionen 4, 5 und 6 bleiben separat exportierbar. Ein Erstversuch jeder Version kann auf Vorwissen aus der älteren Fassung beruhen. Zu jedem Ziel gibt es einen lokal gespeicherten Lernhinweis.

## Was wird gemessen?

- Die sechs Abschlussprüfungen A–F reservieren jeweils 60 Aufgaben für 120 Minuten. Die ersten Schwerpunkte variieren. Jede Form enthält 9/6/18/6/12/9 Fälle der sechs Domänen, darunter sechs Zuordnungen. Die Angaben und Aufgaben sind englisch. Nach Abgabe folgen deutsche Erläuterungen. Markierte Fragen können vor der Abgabe erneut geöffnet werden.
- Jede Form A bis F enthält 41 Aufgaben mit einer richtigen Antwort und vier mit zwei oder drei richtigen Antworten, sechs grafische Zuordnungen mit je einem ungenutzten Element, fünf vierstufige Diagnosefälle und vier Eingaben zu Python, JSON, YANG und EEM. Die 360 Aufgaben sind getrennt vom freien Training. Verwandte Themen können mehrfach vorkommen. Die 47 Lernziele verteilen sich auf alle sechs Formen. Jede Aufgabe zählt einen Punkt. Ein falscher Diagnoseschritt kostet den Punkt, die weitere Bearbeitung bleibt möglich. Die CLI erkennt ausgewählte Kurzformen. Gleichwertige Alternativen können abgelehnt werden. Python-Aufgaben verlangen das Ergebnis, der Browser führt keinen eingegebenen Code aus.
- Die adaptive Prüfung variiert pro Diagnose zwischen null, einer, zwei oder drei fehlerhaften Einstellungen. Unveränderte Sollzustände erfordern „No change required“. Das Auswahlverfahren priorisiert zuvor verwechselte Einstellungen. Eine versehentliche Änderung an einer richtigen Einstellung kostet den Aufgabenpunkt.
- Unter „Diagnose & Topologien“ gibt es sechs Fallketten mit zwei Befunden, zwei Reparaturen und einem abschließenden Nachweis. Die zweite Beobachtung erscheint erst nach der ersten Reparatur. Die CLI ist eine lokale Ablaufübung, die konkrete Kommandofolgen prüft. Semikolons oder Zeilenwechsel trennen die Befehle. Alternative IOS-Syntax kann als falsch gelten. Die sechs Diagramme erfordern Ziehen und Ablegen. Ein Klick allein setzt keine Karte.
- Der Anki-Bereich verwendet die englische Textquelle des Decks. „Gewusst“ und „Wiederholen“ sind Selbsteinschätzungen im Lernprofil. Für die Desktop-App kannst du die angezeigte Tag-Suche in den Kartenbrowser kopieren. Der optionale Abgleich ist unten beschrieben.
- Die Bibliothek verknüpft auch die bisherigen deutschsprachigen Trainer. Ihre Aufgaben bleiben erhalten. Die neuen Abschlussprüfungen, die englische adaptive Prüfung und die Diagnosewerkstatt bilden den englischsprachigen Lernweg.

## Lab-Ergebnisse

Für die lokale Übernahme in derselben PowerShell vor der Bewertung einmal `$env:ENCOR_PROFILE = "1"` setzen, dann zum Beispiel `python Labs-Quelle/abnahme.py 34` ausführen. Auch die lokalen Live-Grader und die gemischten Fälle unterstützen die Protokollierung. `Remove-Item Env:ENCOR_PROFILE` deaktiviert sie für diese Sitzung. In CML auf einem entfernten OPS-Knoten ausgeführte Tests wie 38 und 39 können über „Lab-Ergebnis nachtragen“ erfasst werden. Der Grader prüft Geräte, das Profil speichert nur Zeit, Nummer, Prüfweg und Gesamtergebnis. Bei Labs mit mehreren Zielen dient das primäre Thema zur Orientierung.

## Fortschritt und Aussagekraft

## Lernziele und Wiederholung

Öffne „Alle Lernziele und offene Kriterien“. Jeder Lückentext verlangt den fehlenden englischen Begriff aus einer Karte. Die Prüfung akzeptiert die Schreibweise der Vorlage unabhängig von Groß- und Kleinschreibung. Der deutsche Hinweis beschreibt das Thema. Diese Übung trainiert den Abruf von Begriffen. Ein auswendig gelerntes Wort ersetzt keine Diagnose.

Der Nachweis setzt alle folgenden Kriterien voraus.

- Mindestens 15 unterschiedliche Aufgaben, davon mindestens 85 Prozent im letzten Versuch richtig. Ergebnisse aus Anki und Selbstauskünfte sind ausgenommen.
- Nach dem ersten Erfolg ein weiterer Erfolg frühestens sieben Tage später und ein dritter frühestens sieben Tage nach dem zweiten. Alle drei müssen zum selben Lernziel gehören.
- Drei unterschiedliche Transferfälle beim ersten erfassten Versuch und auch zuletzt richtig. Die vierte Ausgabe protokolliert auch ausgelassene Prüfungsfragen als Misserfolg. Der Trainer erkennt nur den Verlauf in diesem Browserprofil und kann externes Vorwissen nicht ausschließen.
- Mindestens fünf gemessene Aufgaben ohne Lückentexte. Pro Aufgabe wird die Dauer durch das Zeitbudget geteilt, vier Minuten bei Stufe 5 und zwei Minuten bei anderen Stufen. Der Median der bis zu neun zuletzt bearbeiteten unterschiedlichen Aufgaben darf 1 nicht überschreiten.
- Zwei erfolgreich bearbeitete unterschiedliche praktische Aufgaben für die 19 Ziele im Praxismenü. Auch erfolgreiche Konfigurations- und Diagnoseaufgaben der Stufen 4 und 5 zählen. Für einen praktischen Nachweis ist keine echte CML-Sitzung zwingend. Prüfe den Transfer zusätzlich in CML.

Die drei Fragen zu einem gemeinsamen Exhibit zählen als ein Transferfall, wenn alle drei beim ersten und letzten Versuch richtig waren. Einfache Wissensabfragen aus der Ausschlussliste, Lückentexte und Karten ergeben keinen Transfer. Varianten eines Generators und Durchläufe desselben Workflows ergeben jeweils nur einen eigenständigen Nachweis pro Lernziel. Der erste und letzte Erfolg sind für den Transfer erforderlich. Die wiederholte Konfiguration derselben Praxisaufgabe zählt ebenfalls nur einmal. Ein zunächst verfehlter Transfer kann über andere Fälle desselben Ziels nachgewiesen werden. Nutze die Reserveaufgaben bewusst, denn der Bestand an unabhängigen Fällen ist endlich.

Für die Themenpriorität zählen die letzten zehn Versuche. Jeder weitere Versuch reduziert das frühere Gewicht auf 75 Prozent. Nach 21 Tagen halbiert sich der Beitrag eines Fehlers. Fehler mit hoher Sicherheit zählen doppelt. Höhere Aufgabenstufen erhalten mehr Gewicht. Langsame richtige Antworten erhöhen den Übungsbedarf leicht. Fällige Themen bekommen zwei Zusatzpunkte. Die Grundintervalle liegen bei 1, 3, 7, 14 und 30 Tagen. Schnelle richtige Antworten verlängern, langsame verkürzen sie. Karten haben einen eigenen Zeitplan mit zehn Minuten nach einem Fehler und einem Tag nach dem nächsten Erfolg. Wenn nichts fällig ist, kannst du vorzeitig üben.

## Zeitprüfung in CML

Im ENCOR-Ordner mit dem für die Lab-Grader eingerichteten Python ausführen. Ersetze Host und Benutzer. Das Passwort wird verdeckt im Terminal abgefragt.

```powershell
python Labs-Quelle/cml_exam.py auto https://CML-HOST --user USER --blind
```

Voraussetzungen sind eine erreichbare CML-Instanz, die zum jeweiligen Repair-Lab passenden Images, Konsolenzugang und die Rechte zum Importieren und Entfernen eigener Labs. Bei einem selbst signierten Zertifikat bevorzugt die lokale CA einrichten. Die Option `--insecure` deaktiviert die Zertifikatsprüfung und ist nur für eine vertrauenswürdige isolierte Testumgebung gedacht.

Unter Windows startet `ENCOR-Blind.cmd` direkt im ENCOR-Ordner eine zufällige Blinddiagnose. Gib die Serveradresse und den Benutzernamen ein. Das Kennwort wird verdeckt abgefragt. Verwende die Option ohne Zertifikatsprüfung nur im eigenen isolierten Testnetz. Im Lernprofil zeigt „CML“ die zuletzt eingereichten Ergebnisse, die Zeit und den Stand je Lernziel. „Ergebnisse aktualisieren“ übernimmt neue Einträge aus dem Journal.

Mit `auto` wählt der Trainer aus 34 reparierbaren Topologien. Unbekannte Fälle haben Vorrang, danach werden die bislang seltensten ausgelost. Maßgeblich sind die abgegebenen Blinddiagnosen im lokalen Journal. Für einen gezielten Versuch kannst du die gewünschte Labnummer einsetzen. Der Prüfungsimport enthält keine Trainingsnotizen oder Aufgabenfelder. Die automatische Abnahme prüft die ursprünglichen Störungen, zuvor intakte Prüfungen, Designvorgaben, zusätzliche Funktionstests und Zeit. Sie erfasst den Endzustand. Zwischenzeitliche Ausfälle und deine persönliche Befehlsfolge werden in CML nicht durchgehend aufgezeichnet. Bei einem Fehlversuch erhält das Lernprofil den wichtigsten erkannten Fehlergrund.

Öffne in CML nur das neu erstellte Lab mit der im Terminal genannten Kennung. Warte auf den Arbeitsauftrag. Ab dann laufen 20 Minuten. Repariere die Störungen und gib mit Enter im Terminal ab. Die vollständige Prüfung kann länger dauern. Bei Überschreitung des Zeitlimits wird der Versuch als nicht bestanden gespeichert. Die importierte Kopie wird nach der Abgabe entfernt. Nach einem Verbindungsabbruch die angezeigte Import-ID kontrollieren. Lade das Lernprofil neu. Für andere unterstützte Repair-Labs die Nummer ersetzen. Im Blindmodus wählt der Trainer eine zufällige kompatible Fehlerkombination und blendet Ticketnummern, Anzahl und Gerätevorgaben während der Bearbeitung aus. Für einen geführten Durchgang ersetze `--blind` durch `--count 1`, `--count 2` oder `--count 3`. Der Modus `--self-test` repariert selbst und schreibt keinen persönlichen Nachweis.

Die Importprüfung vergleicht Gerätenamen und Anzahl der Verbindungen auf dem Server, ohne Geräte zu starten. Für den vollständigen seriellen Selbsttest muss auf dem Server ausreichend Kapazität für die jeweils nächste Topologie zur Verfügung stehen. Der Selbsttest zieht pro Lab eine zufällige kompatible Kombination. Beide Modi löschen die selbst erstellten Kopien wieder.

```powershell
python Labs-Quelle/cml_exam.py all https://CML-HOST --user USER --blind --check-imports
python Labs-Quelle/cml_exam.py all https://CML-HOST --user USER --blind --self-test
```

## Optionaler Anki-Abgleich

Öffne das englische Deck ENCOR::Kompendium in Anki Desktop mit lokalem AnkiConnect. Führe im ENCOR-Ordner `python Labs-Quelle/anki_bridge.py` aus. Der Helfer liest Fälligkeiten und speichert die zugehörigen Kartenpositionen unter `.encor-due.json` im Benutzerverzeichnis. Lade die Startseite danach neu. Im Zweifel haben kürzlich im Trainer beantwortete Karten bis zum nächsten Termin Pause.

Nur wenn du Markierungen übertragen möchtest, wähle „Kartenstatus exportieren“ und führe anschließend `python Labs-Quelle/anki_bridge.py --apply "$HOME/Downloads/encor-anki.json"` aus. Verwende den aktuellen Export mit derselben Deckversion. Die letzte Kartenbewertung setzt oder entfernt nur das Tag `ENCOR::Nacharbeiten`. Uneindeutige oder veränderte Vorderseiten werden übersprungen. Anki behält seine eigene Terminplanung.

## Gemeinsame Auswertung

Exportiere unter „Gemeinsame Auswertung“ freiwillig die abgeschlossenen Erstversuche der klassischen oder der dynamischen Ausgabe getrennt. Die JSON-Datei enthält eine zufällige, dauerhaft im Browser gespeicherte Profilkennung, Aufgaben-IDs, Treffer, Sekunden und Indizes der gewählten Optionen. Bei generierten Aufgaben steht zusätzlich der Startwert für die Reproduktion des Befunds im Export. Bei Zuordnungen bleibt die Reihenfolge der belegten Felder erhalten. Freitexte und CLI-Eingaben sind ausgeschlossen. Unvollständige Antworten erhalten null Punkte und keine Bearbeitungszeit im Export. Die Daten sind pseudonym. Gib sie nur bewusst weiter.

Die Startseite zeigt unter „Qualitätssicherung“ den letzten lokalen Import der Ausgabe 8. Für die Übersicht speichert der Browser nur Summen der verglichenen Protokolle und Pilotkennzahlen. Jede der 360 Positionen wird getrennt betrachtet. Werte aus unterschiedlichen Zufallsvarianten einer Position werden zusammengefasst. Die Zahl der Muster zeigt die Streuung der Aufgaben, aber keine gesicherte Gleichwertigkeit. Prüfe insbesondere Widersprüche im Fachurteil, niedrige Trennschärfe und extreme Lösungsquoten vor einem Einsatz als Leistungstest.

Für eine Studie sollte jede Person mit einem eigenen Profil und ohne Kenntnis der Aufgaben arbeiten. Wähle pro Person den aktuellsten Export derselben Version aus. Für eine echte Kalibrierung sollten Teilnehmende jede Form nur in einer Ausgabe sehen. Das Vorwissen durch die jeweils andere Ausgabe lässt sich nicht nachträglich eliminieren. Die erste Datei je Profil zählt. Dateien mit fehlenden Aufgaben, gemischten Formen oder anderen Versionsnummern werden abgelehnt. Die Auswertung kann Optionen verraten und ist daher erst nach der Prüfung sinnvoll.

Die Tabelle zeigt pro Aufgabe die Trefferquote einschließlich offener Aufgaben, ein 95-Prozent-Wilson-Intervall, die mediane Dauer vollständiger Antworten und die Auswahlhäufigkeit pro Alternative. Öffne die Zähler, um die zugehörigen Texte zu sehen. Bei Mehrfachantworten kann die Summe die Zahl der Personen übersteigen. „Kennzahlen herunterladen“ speichert nur aggregierte Werte.

Dynamische Positionen werden pro Form und Platz zusammengefasst. Die Anzahl verschiedener beobachteter Entscheidungsmuster steht neben der ID. Die Häufigkeiten unterscheiden Lösung und zwei Alternativen nach interner Reihenfolge. Sie beschreiben je nach Fall unterschiedliche Texte. Die Kennzahlen beziehen sich auf die jeweilige Generatorposition, nicht auf eine isolierte Zahlenvariante.

Die korrigierte Trennschärfe ist die Pearson-Korrelation des binären Aufgabenergebnisses mit der Punktzahl der übrigen 59 Aufgaben derselben Form. Fehlende Streuung ergibt keinen Wert. Unter 30 Personen je Aufgabe werden nur Pilotdaten ausgewiesen. Danach markieren Werte unter 0,20 auffällige Aufgaben. Bei ausreichender Trennung stehen Trefferquoten unter 25 Prozent für schwer und über 90 Prozent für leicht. Dies sind redaktionelle Prüfhinweise. Sie ersetzen keine Normierung, verändern keine Bewertung und liefern keine Cisco-Bestehenswahrscheinlichkeit. Vergleiche Formen erst nach Kontrolle der jeweiligen Teilnehmergruppen.

## Unabhängige fachliche Prüfung

Eine zweite Fachperson öffnet „Fachliche Zweitprüfung“ in einem separaten Browserprofil. Ausgabe 8 enthält 745 Prüfeinträge. Sie umfasst die 360 klassischen Aufgaben, 90 Exhibit-Fragen, 20 zusätzliche Diagnosefälle, 38 Praxisaufgaben, 44 Teilfragen aus 22 Kombifällen und 193 reproduzierbare Stichproben der Entscheidungsmuster. Die alten Fachnotizen bleiben unter ihrem eigenen Speicherschlüssel erhalten. Zuerst die eigene Einschätzung festhalten, dann mit dem Schlüssel vergleichen und mit einem konkreten Beleg bestätigen oder als korrekturbedürftig markieren. Bei Zuordnungen werden die Karten gezogen. Die erste Einschätzung bleibt erhalten. Die Übersicht zählt begutachtete Aufgaben und Korrekturen. Die lokale Ablage ist vom Lernprofil getrennt. Das exportierte Prüfprotokoll enthält die Freitexte der Fachperson. Es gehört nicht in eine öffentliche Ablage. Die Option „Protokolle vergleichen“ kombiniert die aktuellen Exporte verschiedener Prüfprofile lokal. Eine wiederholte Profilkennung zählt einmal. Die Ansicht kennzeichnet unterschiedliche Urteile und zeigt den zugehörigen Befund. „Zweifach bestätigt“ erfordert zwei verschiedene Profile mit Zustimmung und keinen Einwand. Das belegt keine persönliche Unabhängigkeit. Die Auswertung ändert keine Lösungsschlüssel.

Die eingebauten Tests verwenden synthetische Eingaben. Solange keine unabhängig erfassten Prüfprotokolle und realen Erstversuche vorliegen, sind externe Freigabe und empirische Kalibrierung offen.

Zwei verschiedene erfolgreiche Aufgaben einer Stufe markieren diese als geübt. Die Stufen beschreiben die Aufgabenart. Erklären wird indirekt über das Erkennen von Begründungen geprüft. Freies Erklären und alternative CLI-Lösungen benötigen eine eigene Gegenprobe. Das Dashboard zeigt die persönliche Fehlerquote, Anzahl und bei zeitlich gemessenen Aufgaben die mittlere Bearbeitungszeit. Im Prüfungsmodus zählt auch Zeit auf einer offen gelassenen Frage. Offene Aufgaben kosten Prüfungspunkte und werden bei neuer Abgabe als fehlende Lösung im Profil gezählt. Ab 20 Antworten in einer Domäne wird der Trend der letzten zehn gegenüber den vorigen zehn Antworten sichtbar. Unterschiedliche Schwierigkeitsgrade beeinflussen den Vergleich. Die Werte sind keine validierte Bestehenswahrscheinlichkeit und keine Statistik über andere Lernende.

## Datenhaltung

Verwende einen Browser, einen Tab für Prüfungen und stets dieselbe lokale Adresse. Direkt per Doppelklick geöffnete Einzeldateien führen einen separaten Verlauf. Alte Einzeldatei-Verläufe werden nicht importiert. Das gemeinsame Profil umfasst die letzten 10.000 Ereignisse im lokalen Browserspeicher. Das Prüfungsarchiv liegt separat im selben Browserprofil. Das Löschen der Websitedaten löscht beide. Lokale Lab-Einträge werden bei aktivierter Protokollierung zusätzlich in `.encor-results.jsonl` im Benutzerverzeichnis abgelegt und bei erneutem Aufruf eingelesen. Die Datei bleibt außerhalb von Git.

## Prüfungen der Software

In `Trainer` mit Python, Playwright und Microsoft Edge `python -m unittest test_bank test_variants` (benötigt auch Node.js), `node test_practice.cjs`, `python test_hub.py` und `python test_adaptive.py` starten. Der Integrationstest nutzt eine temporäre Lab-Datei und ein frisches Browserprofil. Er prüft unter anderem die Lernziele, Bereichszahlen, Zuordnungen, Timer, Auswertung und Übergabe der Trainer. Eine separate Auswertung berechnet für jede der 47 Generatorfamilien 512 Lösungen oder Entscheidungen anhand der englischen Angaben neu. Die getrennte Rechenprüfung liest die Daten ohne Browser und prüft unter anderem Python-Ergebnisse, JSON-Datentypen, IPv6-Aggregation, MTU, Wildcards und QoS-Budgets. Der Browser prüft die Bedienung und die Statistik an synthetischen Daten. Eine unabhängige fachliche oder psychometrische Validierung steht aus.

## Generalprobe G und H

Beide Reserveprüfungen sind für eine Standortbestimmung vor der Prüfung gedacht. Jede hat 60 Aufgaben mit 120 Minuten Zeit. Auf die sechs Domänen entfallen jeweils 9, 6, 18, 6, 12 und 9 Aufgaben. Enthalten sind 41 Einfachauswahlen, vier Mehrfachauswahlen, sechs Zuordnungen mit verpflichtendem Ziehen sowie vier freie Eingaben und fünf interaktive CLI-Ketten. Jede Kette umfasst zwei Diagnosen und zwei Änderungen. Ein fehlerhafter Versuch kostet den Punkt für den Fall. Weitere Schritte bleiben zur Übung offen. Die lokale Prüfung vergleicht Kommandos mit hinterlegten Lösungswegen und akzeptiert ausgewählte Abkürzungen. Kreative Alternativlösungen können deshalb trotz fachlicher Plausibilität abgelehnt werden.

Die Bank enthält 120 separat verfasste Aufgaben. Sie erscheint weder in der Übungsauswahl noch im regulären Fachprüfungsmenü. Inhalte können bekannte Lernziele und Mechanismen erneut aufgreifen. Die Reihenfolge der Fragen und Antworten wird bei Beginn gemischt und mit dem Versuch gespeichert. Nach Abgabe führt der Startknopf dieser Form zur Auswertung. Der lokale Quelltext ist einsehbar und ein anderes Browserprofil kann neu beginnen. Ein echter Geheimhaltungs- oder Identitätsnachweis ist damit ausgeschlossen.

## Externe Pilotstudie

1. Verwende pro Teilnehmer ein frisches Browserprofil. Bearbeite zuerst die auf der Startseite zugeloste Form G oder H, ohne vorherigen Zugriff auf die Lösungen. Dokumentiere Abweichungen getrennt. Die Auswahl ist im Trainer freiwillig.
2. Öffne „Externe Pilotstudie“ und exportiere den ersten abgeschlossenen Reserveversuch. Das Exportformat 9 enthält eine zufällige Profilkennung, den ersten Versuch und optional das später selbst gemeldete Prüfungsergebnis. Keine Zugangsdaten, Freitexte oder Namen ergänzen. Die Dateien sind pseudonym und gehören nicht ins Repository.
3. Für die Nachbefragung im selben Profil das Ergebnis ergänzen und erneut exportieren. Die Studienleitung importiert die freiwillig bereitgestellten Dateien gemeinsam. Identische Wiederholungen zählen einmal. Bei gleichbleibendem Versuch ergänzt die zweite Datei eine fehlende Ergebnisangabe. Widersprüche werden zurückgewiesen.
4. G und H getrennt auswerten. Insgesamt 30 unabhängige Erstversuche pro Form sind eine erste Sichtungsschwelle. Bei zu kleinen Gruppen, fehlender Streuung, selektiver Teilnahme oder vielen fehlenden Nachbefragungen ist keine belastbare Prognose möglich. Die freiwillige Auswahl und mögliche Vorübung müssen in der Auswertung berücksichtigt werden.
5. Unter „Kennzahlen speichern“ stehen Lösungsanteile, Wilson-Intervalle, Auswahlhäufigkeiten, Zeitmediane und Trennschärfen mit der Restpunktzahl zur Verfügung. KR-20 beschreibt die interne Konsistenz der dichotom bewerteten Aufgaben bei ausreichender Streuung. Die Ergebnisgruppen 0–41, 42–50 und 51–60 vergleichen nur vorhandene Selbstauskünfte. Die Grenzen sind frei gewählte Beobachtungsbereiche.
6. Auffällige Aufgaben unabhängig nachprüfen. Überarbeitete Fassungen mit einer neuen Stichprobe untersuchen. Die Kennzahlen belegen weder die Echtheit der Meldungen noch Gleichwertigkeit mit einer Zertifizierungsprüfung.

## Redaktioneller Prüfstand

Die technische Sichtung erfasst die früheren 734 sowie die 11 hinzugekommenen Prüfeinträge. Sie sucht unter anderem nach fehlenden Erklärungen, ungültigen Schlüsseln, doppelten Optionen, wiederholten Texten, absoluten Aussagen und auffällig langen Lösungen. Die Reservebank wird im Browsertest separat kontrolliert. Markierte Antwortalternativen wurden gezielt überarbeitet. Diese Kontrolle ersetzt keine unabhängige fachliche Abnahme aller Aufgaben. Die Tests nutzen synthetische Profile. Es wurden keine externen Teilnehmerergebnisse in die Auslieferung übernommen.

## Änderungen der aktuellen Ausgabe

- Alle 47 Lernziele besitzen dynamische Aufgaben. In jeder dynamischen Form ist eine JSON-Konstruktion enthalten. Vier Schemata variieren Objekte, geordnete Listen, Wahrheitswerte und null. Schlüsselreihenfolge und Leerraum sind frei. Die VM-Aufgaben prüfen unter anderem verfügbare Ressourcen nach Reservierung sowie die Unterscheidung zwischen Hypervisor und Container.
- Unter „Durchgängige Diagnose“ stehen acht dreistufige Übungen. Die ersten fünf betreffen Catalyst Center, RESTCONF, SD-WAN Manager, NETCONF und Assurance. Die weiteren drei erzeugen Pfade mit wechselnden Rollen, Parametern und Fehlern. Die Bearbeitung läuft offline. Der Trainer verwendet reduzierte Beispiele mit ausdrücklich angegebenen Eingabeformaten. Ein dargestellter Adapter beschreibt das jeweilige Übungsformat. Es werden keine Controller kontaktiert.
- Jede Stufe wird einzeln bewertet. Die nächste Stufe zeigt den nächsten vorgesehenen Befund auch nach einer falschen Antwort. Erst die gemeinsame Auswertung zeigt Lösungen und deutsche Erklärungen. Für den Transfer zählt ein vollständig gelöster Fall. Nur andere Zahlenwerte ergeben innerhalb einer Variante keinen zusätzlichen Transfernachweis.
- Die Reservefassung 9 ersetzt je fünf bisherige Einfachauswahlen. Version 7 bleibt auswertbar. Form G oder H kann nach einem früheren Versuch aus Version 7 erneut als Übung geöffnet werden. 55 Aufgaben je Form stammen aus dem früheren Bestand. Für die Pilotstudie bleibt stets der erste Reserveversuch maßgeblich. Verschiedene Fassungen dürfen nicht in derselben Stichprobe gemischt werden.
- Die Redaktion sieht bei Einfachauswahlen, wie häufig der Lösungstext der längste oder kürzeste ist. Die interne Warnschwelle von über 50 Prozent ab 20 Aufgaben ist eine Sichtungshilfe. Sie belegt keine psychometrische Qualität.
- Der Protokollvergleich zeigt für genau zwei unterschiedliche Prüfprofile die Zahl gemeinsam bewerteter Aufgaben, die rohe Übereinstimmung und Cohen-Kappa für Freigabe oder Überarbeitung. Bei fehlender Überschneidung oder fehlender Berechenbarkeit entfällt der jeweilige Wert. Die Konten bestätigen weder Identität noch fachliche Unabhängigkeit. Im Pilotbericht werden je Form Rückmeldungen und ab Fassung 9 die mittlere Trefferquote der fünf CLI-Aufgaben gesondert ausgewiesen.

Für eine echte unabhängige Prüfung zwei Fachpersonen getrennt ohne Kenntnis der jeweils anderen Bewertung arbeiten lassen. Jede Person verwendet ein eigenes frisches Profil mit derselben Ausgabe. Erst nach Festhalten der Entscheidungen die Protokolle gemeinsam importieren. Bei Einwänden Belege und alternative Lösungswege prüfen. Erst nach erneuter Prüfung einer Korrektur eine neue Fassung bewerten. Die Pilotgruppe bleibt von der Fachprüfung getrennt. Für die aktuelle Fassung liegen keine externen Bewertungen oder Teilnehmerdaten vor.
