# ENCOR · Blindtest der fünf Prüfungen mit offenen Gegenproben

[Zum Kurztraining](Kurztraining.md) · [Früherer Theorietest](Theorie-Blindtest.md)

## Was wurde geprüft?

Fünf getrennte Astra-Sitzungen bearbeiteten die 236 Aufgaben über die normale Offline-Konsole. Jede Sitzung hatte nur den sichtbaren Auftrag, die eingeblendeten Daten und die Abfragen über `run NAME`. Keine Sitzung erhielt vorab eine Lösung oder Zugriff auf den Bewertungscode. Die Uhr lief ab der Startbestätigung mit 120 Minuten Gesamtzeit und den unveränderten Einzelgrenzen. Lösungen erschienen erst nach Abgabe der Prüfung.

| Erster Durchgang | Startwert | Analyse | IOS mit Gegenprobe | Security und Automation | Vollständig | Laufzeit der KI |
|---|---:|---:|---:|---:|---:|---:|
| P1 | 99101 | 34/34 | 10/10 | 4/4 | 48/48 | 02:28 |
| P2 | 99102 | 34/34 | 10/10 | 3/3 | 47/47 | 02:41 |
| P3 | 99103 | 34/34 | 10/10 | 3/3 | 47/47 | 02:30 |
| P4 | 99104 | 34/34 | 10/10 | 2/3 | 46/47 | 02:38 |
| P5 | 99105 | 34/34 | 10/10 | 3/3 | 47/47 | 02:33 |

**Ein echter Bewertungsfehler in P4.** Bei SEC04 verlangte der Trainer eine einzige Schreibweise. Astra verwendete `show policy-map control-plane input`. Die [Cisco-Dokumentation zu CoPP](https://www.cisco.com/c/en/us/td/docs/routers/ios/config/17-x/qos/b-quality-of-service/m_qos-plcshp-ctrl-pln-plc-0.html) führt diese gezielte Eingangsabfrage auf. Die ursprüngliche Abgabe erfüllt nach der Korrektur alle sechs Kriterien. Die Prüfung lehnt eine reine Ausgangsabfrage weiterhin ab.

## Was hat sich fachlich geändert?

- Bei **101 von 170 Analyseaufgaben** wurden der Befund oder die Optionen überarbeitet. Das betrifft alle 57 Mehrfachauswahlen, 30 Show-Fälle und 14 Designfragen. Beispielsweise verlangt S73 Zählerdifferenzen für zwei Verkehrsklassen. S81 verbindet ICMP-Typ und Code mit der Position der ACL-Regel. D13 verlangt eine Prüfung für einen und zwei gleichzeitige Uplink-Ausfälle.
- Alle **50 IOS-Aufträge** verlangen nach der verbindlichen Abgabe zwei Vorhersagen. Die Bewertung trennt die Konfiguration von der erwarteten Wirkung. In jeder regulären Form enthalten mindestens acht Aufträge mehrere Fehler. Bei bis zu zwei Aufträgen ist `KEEP` richtig. Auch dann zählen beide Vorhersagen.
- Die **16 offenen Praxisaufgaben** verlangen eigene Abgaben. Bei SEC03 gehört zur ACL die wirksame Bindung am passenden SVI. AUT01 prüft die tatsächliche und die gewünschte Ausgabe sowie den korrigierten Ausdruck. Der Trainer liest dessen Syntax, ohne ihn auszuführen. Für alle 16 Fälle gibt es am Ende ein vollständiges Beispiel.

## Nachprüfung

Die Tabelle dokumentiert die ersten Versuche. Danach wurden einzelne Aufträge nachgeschärft. Deshalb kann eine Wiederholung mit denselben Startwerten andere Details zeigen.

- **P1 bis P3** · Eine frische Sitzung löste 13 gezielt ausgewählte Einzelaufgaben im ersten Versuch. Dazu gehörten die präzisierten Timer und der Bezugspunkt der Pfadentscheidung, die beiden OSPF-Area-Grenzen, ein Vergleich von Bündel und Endgeräteport sowie die Folgen gleichzeitiger Fehler in zwei VRFs.
- **P4** · Eine unabhängige Wiederholung mit Startwert 99204 erreichte 47/47 in 02:30. Die Korrektur für SEC04 ist zusätzlich mit der genauen Eingabe aus dem ersten Durchgang getestet.
- **P5** · K10 prüft nun, was die Provider tatsächlich als AS-Pfad erhalten. K40 behandelt die interne Pfadwahl und Next-Hop-Erreichbarkeit. K45 verbindet eine falsche VLAN-Zuordnung mit der Root-Wahl zweier Instanzen. Die neue Sitzung mit Startwert 99205 erreichte 47/47 in 02:41.
- **Weitere Einzelkontrolle** · K22, X50, X07, X31, X34 und X37 wurden mit Startwert 99377 noch einmal blind beantwortet. Alle sechs Aufgaben wurden im ersten Versuch vollständig gelöst.

Die automatisierten Tests decken alle 156 hinterlegten Fehlervarianten der 50 Aufträge ab. Sie prüfen unter anderem eine richtige Konfiguration mit falscher Prognose, eine falsche Konfiguration mit richtigen Prognosen, gesunde Ausgangslagen, Zeitablauf und die Struktur der erzeugten YAML-Dateien. Für die CML-Abgabe dienten erzeugte Konfigurationsmitschnitte als Testdaten.

## Einordnung für das Lernen

Die Theorie verlangt häufig mehrere Entscheidungen aus einem Befund. Einzelne Fragen lassen sich weiterhin durch sauberes Auswerten der Tabellen lösen. Die IOS-Aufträge bleiben kurze, auf ein Gerät begrenzte Eingriffe. Teile der Syntax lassen sich am Nachbarn oder in einer vorhandenen Policy nachschlagen. Wer hier sicher ist, sollte dieselbe Änderung im zugehörigen Hauptlab durchführen, frischen Verkehr erzeugen und die Vorhersage an echten Zählerdifferenzen oder Routen prüfen.

Der Blindtest belegt die Lösbarkeit im Offline-Trainer. Die Zeiten sind KI-Laufzeiten. Es gab in dieser Runde keinen Gerätetest in CML und keine Messung mit menschlichen Kandidaten. Aus diesen Ergebnissen lässt sich keine Bestehenswahrscheinlichkeit für die Zertifizierungsprüfung ableiten.
