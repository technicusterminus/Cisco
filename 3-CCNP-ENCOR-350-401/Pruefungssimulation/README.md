# ENCOR 350-401: Prüfungssimulation

Datei: [`encor-pruefungssimulation.html`](encor-pruefungssimulation.html). Im Browser öffnen, sie läuft offline.

## Was drin ist

- **375 Fragen** aus den sechs Domänen des Blueprints, im Prüfungsstil: Einfachauswahl, „Wähle zwei/drei“, **58 Exhibit-Fragen** mit `show`-Ausgaben, Routing-Tabellen, ACLs, JSON, YANG und Python, **34 Fragen zum Ordnen und Zuordnen** und **8 Simlets**.
- **Jede Frage gehört zu einem der 47 Lernziele** des Blueprints v1.2, und jedes Lernziel hat mindestens 6 Fragen. Die Erklärung nennt das Lernziel, die Labs dazu und den Anki-Suchbegriff (`tag:Ziel::3.2.b`).
- **Jede Erklärung** nennt zuerst die richtige Antwort, dann den Grund. Wo eine falsche Antwort naheliegt, steht dabei, warum sie nicht passt.

| Domäne | Fragen |
|---|---:|
| 1 Architektur | 45 |
| 2 Virtualisierung | 46 |
| 3 Infrastruktur | 123 |
| 4 Network Assurance | 51 |
| 5 Security | 65 |
| 6 Automation | 45 |

## Simlets

Ein Simlet ist eine kleine Topologie mit einer Konsole pro Gerät und drei bis vier Fragen dazu. Du tippst `show`-Befehle und liest die Ausgaben wie am echten Gerät. Abkürzungen funktionieren wie in IOS (`sh ip os nei`, `sh int gi0/2`), `?` listet die Befehle der Übung, die Pfeiltasten holen frühere Befehle zurück. Mehrdeutige oder unvollständige Eingaben quittiert die Konsole mit den IOS-Meldungen.

Die acht Simlets: OSPF mit MTU-Fehler, eBGP-Pfadwahl mit Route-Map, HSRP mit Tracking, NAT und PAT, Rapid PVST+, LACP mit suspendiertem Port, Redistribution mit Route-Map und Tags (wie Lab 37), IP SLA mit Floating Static. Ein Simlet zählt anteilig: Drei von vier richtigen Teilfragen ergeben 0,75 Punkte.

## Modi

**Prüfung**

- **Prüfung:** 100 Fragen in 120 Minuten wie die echte Prüfung, gewichtet nach Domänen (Architektur 15 %, Virtualisierung 10 %, Infrastruktur 30 %, Assurance 10 %, Security 20 %, Automation 15 %), mit bis zu drei Simlets. Du kannst Fragen **markieren**, vor dem Abgeben zeigt eine **Übersicht** offene und markierte Fragen.
- **Wie bei Pearson VUE:** Mit diesem Schalter gibt es kein Zurückblättern und kein Markieren, wie in der echten Prüfung.
- **Alle Fragen:** der komplette Pool unter Zeitdruck.

**Lernen mit sofortigem Feedback**

- **Fällige Wiederholungen:** Jede Frage liegt in einem von sechs Lernkarten-Kästen. Richtig beantwortet kommt sie nach 1, 3, 7, 16 und 35 Tagen wieder, falsch beantwortet sofort.
- **Schwächste Lernziele:** 20 Fragen aus den fünf Lernzielen mit der niedrigsten Trefferquote.
- **Nach Lernziel üben:** alle 47 Lernziele mit Fragenzahl und deiner Quote.
- **Falsch beantwortete wiederholen**, **noch nie bearbeitete Fragen**, **Simlets**, **Ordnen und Zuordnen**, **Exhibits** und je **Domäne**.

Beim Üben kannst du jederzeit mit **Beenden und auswerten** aufhören. Gewertet werden dann nur die Fragen, die du geprüft hast.

## Auswertung und Stand

Nach jedem Lauf siehst du das Ergebnis je Domäne und **je Lernziel, die schwächsten zuerst**, mit Links zu den Labs, in denen du das Lernziel übst, und dem Anki-Suchbegriff. Darunter stehen alle falschen oder offenen Fragen mit Erklärung.

Die Startseite zeigt deinen **Stand**: die Trefferquote, gewichtet nach dem Prüfungsgewicht der Domänen, wie viel vom Pool du schon bearbeitet hast und deine fünf schwächsten Lernziele. Belastbar wird die Zahl ab etwa 60 % bearbeitetem Pool.

Alles speichert der Browser lokal. Mit **Lernstand sichern** und **Lernstand einlesen** nimmst du ihn auf ein anderes Gerät mit.

## Ordnen und Zuordnen

Wie in der echten Prüfung gibt es Fragen, bei denen du Elemente in eine Reihenfolge bringst oder Begriffe zuordnest. Am Rechner ziehst du sie mit der Maus. Auf Tablet und Handy tippst du erst die Karte und dann das Feld an, die Reihenfolge änderst du mit den Pfeilen. Gewertet wird nur die vollständig richtige Lösung.

## So nutzt du sie

1. Erst **Noch nie bearbeitete Fragen** oder **Nach Lernziel üben**, passend zum Lernplan, und jede Erklärung lesen, auch bei richtigen Antworten.
2. Täglich die **fälligen Wiederholungen**. Bei schwachen Lernzielen das verlinkte Lab machen und dann **Schwächste Lernziele** üben.
3. Ab der Hälfte des Lernplans eine **Prüfung** im Modus „Wie bei Pearson VUE“. Über 80 % in mehreren Läufen bei großer Abdeckung ist ein gutes Zeichen. Weil sich die Fragen wiederholen, ersetzt das aber nicht das Verstehen.

Die Fragen sind eigene Übungsfragen, keine Original-Prüfungsfragen. Antworten und Elemente werden bei jedem Start neu gemischt.

Wireless gehört in v1.2 nicht zu 350-401 und kommt deshalb nicht vor.

## Eigene Fragen laden

Die Simulation ist zugleich ein Player für eigene Fragenpools. Unter **Eigene Fragen** speicherst du den eingebauten Pool als JSON-Datei. Die nimmst du als Vorlage, ergänzt oder ersetzt Fragen und lädst die Datei mit **Fragenpool laden** wieder. Ergebnisse und Wiederholungsliste eines eigenen Pools werden getrennt gespeichert, der eingebaute Pool bleibt unverändert.

Eine Datei ist ein JSON-Objekt mit `questions` (Pflicht) und optional `title`, `domains` (Nummer → Name), `weights` (Nummer → Prozent) und `examN` (Fragen im Prüfungsmodus). Vier Fragetypen:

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
- **Simlet** (`"t": "sim"`): `dev` ordnet jedem Gerät seine Befehle und Ausgaben zu, etwa `{"R1": {"show ip route": "…"}}`. `s` ist eine Liste von Teilfragen im Format der Auswahlfrage (`q`, `o`, `c`, `e`).

Optional ist `z`, das Lernziel (etwa `"3.2.b"`). Hat eine Frage eins, zählt sie in der Auswertung je Lernziel.

In `q`, `o` und `e` sind `<code>` und `<b>` erlaubt. Fehler in der Datei meldet der Player mit der Nummer der Frage.

.vce-Dateien lädt er nicht: Das Format ist proprietär und verschlüsselt, und in Umlauf sind damit fast nur Dumps echter Prüfungsfragen.

## Pflege

Die HTML-Datei wird aus [`quelle/`](quelle/) gebaut: `kopf.html` (Seitenkopf und Stil), `app.js` (Programm), `lernziele.py` (47 Lernziele mit Labs) und `fragen_*.py` (Ergänzungen und Simlets). Der übrige Fragenpool steht weiter in der HTML-Datei.

```
cd Pruefungssimulation/quelle
python build.py --check   # prüft alle Fragen und zeigt Lernziele mit weniger als 6 Fragen
python build.py           # schreibt encor-pruefungssimulation.html
```

`Labs-Quelle/update_simulation.py` aktualisiert die Fragen zu den Labs 32 bis 36 an Ort und Stelle und behält dabei das Lernziel.
