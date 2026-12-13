# ENCOR 350-401: Prüfungssimulation

Datei: [`encor-pruefungssimulation.html`](encor-pruefungssimulation.html). Im Browser öffnen, sie läuft offline.

## Drei Durchläufe mit frischen Fällen

Lade den [Repo-Ordner](../) mit den benachbarten CML-Labs herunter und öffne die HTML-Datei lokal. Die Simulation allein läuft auch ohne die Labs. Zum Öffnen der empfohlenen Markdown-Dateien brauchst du die Ordnerstruktur und gegebenenfalls einen Markdown-Viewer.

Jeder Lauf kombiniert 48 Basisfragen mit **12 reservierten Diagnosefällen** aus 36 neu geschriebenen Szenarien. Die Fälle bleiben in den normalen Übungsmodi verborgen. Fehler aus abgegebenen Prüfungen kannst du gezielt wiederholen. Der Export enthält nur den Basispool. Die Auswahl bevorzugt Fragen mit den wenigsten bisherigen Prüfungsziehungen. In drei aufeinanderfolgenden ersten Starts erhältst du 180 verschiedene Aufgaben, sofern der Browser die Daten speichert. Ein verworfener Start zählt mit. Bereits beim freien Üben gelesene Basisfragen können dir bekannt vorkommen. Später wiederholen sich Fälle.

Nach Domäne sind es 9, 6, 18, 6, 12 und 9 Aufgaben. Zeit und Gewichte folgen dem [Cisco-Blueprint v1.2](https://learningcontent.cisco.com/documents/marketing/exam-topics/350-401-ENCORE-v1.2.pdf). Die Anzahl und Bewertung der Aufgaben sind eigene Trainingsentscheidungen.

**Zeit und Speicherung** · Öffne nur einen Tab. Nach dem Start gilt ein fester Endzeitpunkt. Bei einem Neuladen oder nach „Speichern & schließen“ läuft die Zeit weiter. Öffne dieselbe Datei im selben Browserprofil und wähle „Fortsetzen“. Nach Ablauf erscheint die Auswertung beim nächsten Öffnen des Laufs. Der lokale Browserspeicher kann bei privaten Fenstern, Dateiumzug oder Browserwechsel verloren gehen.

**Schwachstellen** · Jede vollständig richtige Aufgabe zählt einen Punkt. Fehlende und unvollständige Antworten zählen als offen. Die Auswertung sortiert nach verlorenen Punkten, bei Gleichstand nach falschen Antworten. Folge der Fragennummer zum Beleg und dem Lab-Link zur Nacharbeit. Vergleiche z. B. 0/1 mit 2/8 unter Berücksichtigung der Stichprobe. Nutze die [Transferaufgaben](../CML-Labs/Transfer.md) für eine neue Gegenprobe.

**Entwicklung** · `node test_simulator.cjs` prüft lokal Auswahl, Timer, Wiederaufnahme, Auswertung und Verweise. Wenn du Basisfragen umsortierst, passe die Tabelle `courses` an.

## Basispool

- **267 Basisfragen** aus den sechs Domänen des Blueprints, im Prüfungsstil: Einfachauswahl, „Wähle zwei/drei“, **53 Exhibit-Fragen** mit `show`-Ausgaben, Routing-Tabellen, ACLs, JSON, NETCONF und Python sowie **24 Fragen zum Ordnen und Zuordnen**.
- **Jede Erklärung** nennt zuerst die richtige Antwort, dann den Grund. Wo eine falsche Antwort naheliegt, steht dabei, warum sie nicht passt.

| Domäne | Fragen |
|---|---:|
| 1 Architektur | 29 |
| 2 Virtualisierung | 26 |
| 3 Infrastruktur | 89 |
| 4 Network Assurance | 35 |
| 5 Security | 42 |
| 6 Automation | 46 |

## Modi

- **Prüfung:** 60 Aufgaben in 120 Minuten. Die Auswahl richtet sich nach dem Gewicht der Domänen (Architektur 15 %, Virtualisierung 10 %, Infrastruktur 30 %, Assurance 10 %, Security 20 %, Automation 15 %). Die Auswertung kommt erst am Ende.
- **Alle Basisfragen:** die 267 Übungsfragen unter Zeitdruck.
- **Üben** mit Erklärung direkt nach jeder Frage: pro Domäne, nur Exhibits oder nur Ordnen und Zuordnen.
- **Falsch beantwortete wiederholen:** Jede falsche Antwort, auch aus einer Prüfung, landet auf einer Liste. Eine Frage verschwindet davon, sobald du sie richtig beantwortest.

Die Auswertung zeigt das Ergebnis pro Domäne und listet alle falschen oder offenen Fragen mit Erklärung. Ergebnisse und Wiederholungsliste speichert der Browser lokal.

## Ordnen und Zuordnen

Wie in der echten Prüfung gibt es Fragen, bei denen du Elemente in eine Reihenfolge bringst oder Begriffe zuordnest. Am Rechner ziehst du sie mit der Maus. Auf Tablet und Handy tippst du erst die Karte und dann das Feld an, die Reihenfolge änderst du mit den Pfeilen. Gewertet wird nur die vollständig richtige Lösung.

## So nutzt du sie

1. Erst im Modus **Üben** pro Domäne durcharbeiten und jede Erklärung lesen, auch bei richtigen Antworten.
2. Dann eine **Prüfung** unter Zeitdruck. Danach **Falsch beantwortete wiederholen**, bis die Liste leer ist.
3. Über 80 % in mehreren Läufen ist ein gutes Zeichen. Weil sich die Fragen bei mehreren Läufen wiederholen, ersetzt das aber nicht das Verstehen.

Die Fragen sind eigene Übungsfragen, keine Original-Prüfungsfragen. Antworten und Elemente werden bei jedem Start neu gemischt.

Wireless gehört in v1.2 nicht zu 350-401 und kommt deshalb nicht vor.

## Eigene Fragen laden

Die Simulation ist zugleich ein Player für eigene Fragenpools. Unter **Eigene Fragen** speicherst du den eingebauten Pool als JSON-Datei. Die nimmst du als Vorlage, ergänzt oder ersetzt Fragen und lädst die Datei mit **Fragenpool laden** wieder. Ergebnisse und Wiederholungsliste eines eigenen Pools werden getrennt gespeichert, der eingebaute Pool bleibt unverändert.

Eine Datei ist ein JSON-Objekt mit `questions` (Pflicht) und optional `title`, `domains` (Nummer → Name), `weights` (Nummer → Prozent) und `examN` (Fragen im Prüfungsmodus). Drei Fragetypen:

```json
{
  "title": "Mein Pool",
  "questions": [
    {"d": 1, "q": "Welcher Port nutzt SSH?", "o": ["22", "23", "443"], "c": [0],
     "e": "22. Telnet nutzt 23."},
    {"d": 1, "t": "order", "q": "Bring DORA in die richtige Reihenfolge.",
     "o": ["Discover", "Offer", "Request", "Acknowledge"], "e": "Erklärung"},
    {"d": 1, "t": "match", "q": "Ordne die Ports zu.", "l": ["SSH", "DNS"],
     "o": ["22", "53"], "c": [0, 1], "e": "Erklärung"}
  ]
}
```

- **Auswahl** (Standard): `o` sind die Antworten, `c` die Indizes der richtigen (mehrere = „Wähle zwei“). `x` nimmt ein Exhibit auf, etwa eine `show`-Ausgabe.
- **Reihenfolge** (`"t": "order"`): `o` steht in der richtigen Reihenfolge, die Simulation mischt selbst.
- **Zuordnung** (`"t": "match"`): `l` sind die Begriffe links, `o` die Karten, `c` gibt für jeden Begriff den Index der passenden Karte an. Gibt es weniger Karten als Begriffe, darf eine Karte mehrfach passen.

In `q`, `o` und `e` sind `<code>` und `<b>` erlaubt. Fehler in der Datei meldet der Player mit der Nummer der Frage.
