# Quelle der ENCOR-Labs 32 bis 36, Prüfe dein Lab und Live-Test

[**Prüfmodus für alle 48 Labs**](../CML-Labs/Pruefmodus.md) · 378 CML-Varianten und neun Analysefälle. Wähle einen Einzelauftrag oder eine Trainingsrunde mit fünf Abschnitten.

**Import für den Grader** · Für `pruefe_lab.py` im Lab-Ordner bevorzugt `topology-repair-grader.yaml` und `README-grader.md` wählen. Fehlen sie, gelten die Standarddateien. `autortest_cml.py` trifft die Auswahl selbst. Bei Lab 37 gehört `37-Routenfilter-RouteMap-ASPath` zum Grader. Die [Abnahme der 48 Hauptlabs](../CML-Labs/Bewertung.md) verwendet die Standarddateien und für Lab 37 den Ordner `37-Verteiler`.

Die Labs 01 bis 31 liegen nur als fertige Dateien vor. Ab Lab 32 entsteht jedes Lab aus einer Definition (`lab_NN.py`): Topologie, Aufgabentexte, Musterlösung und die Fehler für Teil B stehen an einer Stelle. Daraus werden die CML- und die EVE-NG-Fassung erzeugt, sie können also nicht auseinanderlaufen.

| Datei | Zweck |
|---|---|
| `lab_32.py` … `lab_36.py` | Lab-Definitionen |
| `lablib.py` | erzeugt YAML, READMEs, Konfigurationen und Fehlerlisten, prüft Links, Adressen und Fehler |
| `annotate_cml.py` | überträgt Aufgaben aus `CML-Labs/AUFGABEN.md` und Tickets aus den Lab-READMEs in den CML-Guide und zeichnet die beschrifteten Bereiche |
| `build_labs.py` | schreibt alle Labs nach `../CML-Labs` und `../EVE-NG-Labs` |
| `live_test.py` | spielt die Labs in einer laufenden CML- oder EVE-NG-Instanz durch |
| `update_ticket_trainer.py` | trägt die Tickets aus den CML-Fehlerlisten der Labs 01–19 und 23–31 sowie aus den Python-Definitionen 32–36 in `../Trainer/ticket-trainer.html` ein |
| `update_simulation.py` | trägt die 26 Fragen zu den Themen der Labs 32 bis 36 in die Prüfungssimulation ein |
| `test_live.py` | prüft den Telnet-Zugang des Live-Tests gegen eine nachgebaute Konsole |
| `pruefe_lab.py` | **Prüfe dein Lab:** bewertet ein laufendes Lab für Lernende, mit Tipps und Punkten |
| `test_pruefe_lab.py` | prüft Bewertung, Tipps, Punkte, CML-Konsolenzugang und die Prüfdefinitionen aller Labs ohne Geräte |

## Labs neu erzeugen

```bash
pip install pyyaml
python3 Labs-Quelle/build_labs.py
python3 EVE-NG-Labs/tools/build_eve_import.py --paket ENCOR
```

Beide Befehle aus dem Ordner `3-CCNP-ENCOR-350-401` starten. Die Übersichtstabellen in den READMEs und `ZIELE.md` sind von Hand gepflegt.

Nach einer Änderung an einem älteren CML-Lab den Guide und den Canvas mit `python3 Labs-Quelle/annotate_cml.py <Labnummer>` aktualisieren, zum Beispiel `python3 Labs-Quelle/annotate_cml.py 18`. Ohne Nummern aktualisiert der Aufruf beide Varianten aller Labs. `build_labs.py` übernimmt diesen Schritt für 32 bis 36.

## Prüfe dein Lab

`pruefe_lab.py` ist für dich als Lernenden gedacht, `live_test.py` für die Pflege der Labs. Das Prüfskript ändert nichts an deiner Konfiguration. Es führt nur `show`-, `ping`- und `traceroute`-Befehle aus. Diese Befehle erscheinen auch in einer offenen Konsole, die du parallel nutzt.

| Teil | Was geprüft wird |
|---|---|
| A · Bauen | Die Endkontrollen des Labs (`checks`), jede mit Gerät, Befehl und erwartetem Ergebnis |
| B · Reparieren | Ob das Symptom jedes Tickets verschwunden ist (`probe` des Fehlers). Ein Ticket, das schon gelöst war und wieder auftritt, gilt erneut als offen. |
| Fragen | Die Denkfragen aus Teil A und die Fragen aus Teil C, abgeglichen mit den Schlüsselbegriffen der Musterantwort |

**Abdeckung:** Alle 33 Labs mit Geräten (01 bis 19 und 23 bis 36). Lab 20 (Python-Drills), 21 (Design-Fallstudien) und 22 (Security-Szenarien) haben keine Geräte und damit nichts zu prüfen. Labs 32 bis 36 beschreibt `lab_NN.py`. Für 01 bis 19 und 23 bis 31 liefert `pruefung/pruef_NN.py` nur die Prüfungen und Fehlerdefinitionen. Titel, Ticket-Texte, Weg, Ursache und Fix liest `alt_labs.py` zur Laufzeit aus dem README und `solutions/FAULTS.md` des Labs, die Knoten aus `topology-repair.yaml`. So gibt es keine zweite Kopie, die auseinanderlaufen kann.

```bash
# CML: Das Lab läuft bereits. Teil A oder B erkennt das Skript am Titel („(Repair)“).
pip install paramiko
python Labs-Quelle/pruefe_lab.py cml 35 https://cml.example.net --user admin [--insecure]

# EVE-NG: Telnet-Ports der Nodes angeben, Teil wählen
python Labs-Quelle/pruefe_lab.py eve 35 192.168.1.50 --teil b --ports R1=32769 R2=32770 R3=32771 R4=32772 H1=32773

python Labs-Quelle/pruefe_lab.py tipp 35 2   # nächste Tippstufe zu Ticket 2
python Labs-Quelle/pruefe_lab.py stand       # Punkte, Tipps und Zeit aller Labs
python Labs-Quelle/pruefe_lab.py neu 35      # Stand löschen, für einen zweiten Durchgang

python Labs-Quelle/pruefe_lab.py frage 35         # Fragen des Labs mit Stand
python Labs-Quelle/pruefe_lab.py antwort 35 C1 "Deine Antwort in ganzen Sätzen"
python Labs-Quelle/pruefe_lab.py loesung 35 C1    # Musterantwort, danach höchstens 1 Punkt
```

- **CML-Zugang:** Das Skript sucht über die REST-API ein gestartetes Lab mit dem Titel `Lab NN – …`. Danach öffnet es per SSH auf Port 22 die Konsolen über den Konsolenserver (`open /<Lab-Id>/<Node>/0`). Das Kennwort kommt aus `CML_PASSWORD` oder wird abgefragt. Die verdeckte Abfrage nimmt in manchen eingebetteten Terminals keine Eingabe an; dann `CML_PASSWORD` in der Sitzung setzen. `--debug` schreibt die Rohdaten der Konsole nach stderr, falls ein Node nicht antwortet. Laufen mehrere passende Labs, nennt das Skript ihre Ids für `--lab-id`.
- **Tipps:** Für jedes Ticket gibt es drei Stufen. Sie stammen aus der Fehlerliste: zuerst der Weg („So findest du es“), dann die Ursache, zuletzt der Fix.
- **Punkte:** Jedes Ticket zählt 10 Punkte, jede genutzte Tippstufe kostet 3. Ein gelöstes Ticket bringt mindestens 1 Punkt. Die Zeit läuft ab der ersten Prüfung von Teil B. Der Stand liegt in `~/.encor-labs/fortschritt.json`, ein anderer Ort lässt sich mit `ENCOR_FORTSCHRITT` festlegen.
- **Auslöser:** Lab 36, Ticket 1, prüft ein Applet, das beim Speichern eine Sicherung schreibt. Dafür führt das Skript `delete /force flash:backup.cfg` und `write memory` aus und zeigt das vorher an. Mit `--nur-lesen` unterbleibt das, und das Ticket gilt als ungeprüft.
- **Wartet:** Ein Ticket kann ein anderes verdecken, etwa wenn ohne Nachbarschaft keine Route entstehen kann. Solche Tickets tragen `needs=[…]` und zeigen `wartet`, bis die Voraussetzungen gelöst sind, statt dich mit einem falschen „offen“ zu verwirren. Ein Fehler, der auf mehreren Routern steckt, trägt `auch=[(Router, revert, inject)]`.
- **Fragen:** `antwort` vergleicht deine Antwort mit den Schlüsselbegriffen der Musterantwort. Das ist ein Begriffsabgleich und kein Verständnistest: Ab 50 % gilt die Antwort als voll (5 Punkte), ab 25 % als teilweise (3 Punkte). Wer vorher die Lösung ansieht, bekommt höchstens 1 Punkt. Fragen, deren Musterantwort nur aus Zahlen und Fakten besteht, laufen mit `[s]` zum Selbstvergleich und geben keine Punkte.
- **Zufallsdurchgang:** Wer ein Lab ein zweites Mal übt, kennt die Fehler schon. `python Labs-Quelle/pruefe_lab.py cml <Nr> <CML-URL> --zufall [N]` auf dem Repair-Lab nimmt zuerst alle Fehler zurück und baut dann nur N zufällig gewählte wieder ein (ohne N etwa die Hälfte). Das Skript nennt nur die Symptome dieser Tickets. Geprüft, bepunktet und mit Tipps versehen werden nur sie, die übrigen Tickets zählen als behoben. Mit `--seed <Zahl>` bekommt eine ganze Klasse oder Prüfung dieselbe Auswahl. `neu <Nr>` kehrt zu allen Tickets zurück. Der Modus schreibt auf die Geräte und nutzt dieselben `inject`- und `revert`-Zeilen wie der Autorentest.
- **Autorentest:** `python Labs-Quelle/pruefe_lab.py cml <Nr> <CML-URL> --autortest` ändert die Geräte. Es prüft, ob vor den Reparaturen alle Tickets offen oder `wartet` sind, wendet die `revert`-Zeilen an und prüft, dass danach alles gelöst ist. Zuletzt setzt es die Fehler wieder ein (außer mit `--behalten`). Nur auf einem Repair-Lab nutzen, das du dafür gestartet hast.
- `--ausgabe` zeigt zusätzlich die Geräteausgaben, mit denen bewertet wurde.

Die Tests laufen ohne Geräte: `python Labs-Quelle/test_pruefe_lab.py`.

## Live-Test: Labs in einer laufenden Instanz sicherstellen

Die Prüfung per Skript beweist, dass Dateien, Kabel und Adressen stimmen. Sie beweist nicht, dass ein IOS-Image jede Zeile annimmt und dass ein eingebauter Fehler wirklich das Symptom aus dem Ticket erzeugt. Dafür ist der Live-Test da. Je Lab läuft er so ab:

1. **Musterlösung einspielen** und jede Konfigurationszeile auf eine Ablehnung durch den Parser prüfen.
2. **Gesunden Zustand prüfen:** die Befehle aus `checks` der Lab-Definition, jeweils gegen ein erwartetes Muster.
3. **Jeden Fehler einzeln einbauen** (`inject`): Die zugehörige Probe muss fehlschlagen. Dann **zurücknehmen** (`revert`): Die Probe muss wieder passen. So ist für jedes Ticket belegt, dass der Fehler wirkt und der Fix aus `FAULTS.md` ihn behebt.

Am Ende steht `live-test-bericht.md` mit jeder Abweichung samt Befehl, Muster und echter Geräteausgabe.

### CML

```bash
pip install virl2_client "pyats[full]"
export CML_PASSWORD='…'
python3 Labs-Quelle/live_test.py cml https://<CML-Adresse> --user <Benutzer> --insecure
```

Das Skript importiert `topology.yaml`, startet das Lab, testet und löscht es wieder (`--keep` lässt es stehen). `--lab 32 36` beschränkt auf einzelne Labs. `--insecure` nur bei selbstsigniertem Zertifikat. Ein Durchlauf aller fünf Labs dauert rund eine Stunde, der größte Teil ist Wartezeit auf Protokoll-Timer.

### EVE-NG

```bash
python3 Labs-Quelle/live_test.py eve <EVE-Adresse> --lab 36 --ports R1=32769 R2=32770
```

Vorher das Lab *Bauen* aus `EVE-Import.zip` öffnen und alle Nodes starten. Die Telnet-Ports zeigt EVE-NG je Node an. Hier wird ein Lab pro Aufruf getestet.

### Syntaxprüfung für alle Labs, auch 01 bis 31

Für die älteren Labs gibt es keine maschinenlesbaren Proben je Ticket. Prüfen lässt sich aber, ob das Image jede Konfigurationszeile annimmt. Mit `--syntax` spielt das Skript je Lab die vollständige Reparatur-Konfiguration aller Geräte ein (Basis, Lösung und eingebaute Fehler) und meldet jede abgelehnte Zeile:

```bash
python3 Labs-Quelle/live_test.py cml https://<CML-Adresse> --user <Benutzer> --insecure --syntax
```

```bash
python3 Labs-Quelle/live_test.py eve <EVE-Adresse> --syntax --lab 05 --ports SW1=32769 SW2=32770
```

Das belegt nicht, dass ein Ticket das beschriebene Symptom zeigt. Es findet aber die häufigste Ursache für ein Lab, das „hakt“: einen Befehl, den die Image-Version nicht kennt. Die Labs 15, 16 und 19 brauchen besondere Images (LISP, NX-OSv 9000, CSR1000v).

### Ohne Geräte

```bash
python3 Labs-Quelle/live_test.py selftest
python3 Labs-Quelle/test_live.py
```

Das prüft nur den Ablauf des Skripts und den Telnet-Zugang, nicht die Labs.

### Stand

Der Live-Test ist gegen einen Platzhalter und eine nachgebaute Konsole geprüft. **Gegen ein echtes CML oder EVE-NG ist er noch nicht gelaufen**, weil in der Entstehungsumgebung keine Instanz und keine Cisco-Images zur Verfügung standen. Rechne beim ersten Lauf mit zwei Arten von Meldungen:

- **Parser:** Das Image lehnt eine Zeile ab. Dann ist die Lab-Definition zu korrigieren.
- **Prüfung oder Ticket:** Die Ausgabe sieht anders aus als das Muster erwartet, oder ein Timer braucht länger als `settle`. Der Bericht zeigt die Ausgabe. Meist ist dann das Muster oder die Wartezeit anzupassen, nicht das Lab.

Ein Issue mit dem Bericht im Anhang genügt, um beides zu beheben.
