# CWDM-Abschnittsdiagnose

## Weboberfläche

Lade den Ordner herunter und öffne [index.html](index.html) per Doppelklick. HTML, CSS und JavaScript müssen zusammen im Ordner liegen. Die Beispielmessung zeigt den Abschnitt SW-1 bis SW-2. Ziehe die Griffe über den Switches an die richtige Position oder benutze dort die Pfeiltasten. Die Cores bleiben an den Enden. Mit einem Klick auf den Gerätenamen kannst du ihn ändern.

Über **Importieren** lädst du zuerst dein Inventar und danach die zugehörige JSON-Messung aus dem CLI. Alternativ bearbeitest du die Zustände direkt in der Tabelle. Eine manuelle Wahl gilt für beide Portenden. Bei unterschiedlichen Werten steht zuerst der Core, dann der Switch. Nach einer Änderung der Verkabelung werden die betroffenen Messwerte verworfen. Bei einer reinen Umsortierung bleiben die Portpaare erhalten.

Die Oberfläche speichert die letzte Ansicht lokal, soweit der Browser dies zulässt. Sichere Inventar und Messung vor dem Wechsel zu einer anderen Trasse über **Exportieren**. Die SSH-Erfassung und der Import der Catalyst-Center-Textdateien erfolgen über die nachfolgenden CLI-Befehle mit `--speichern`.

Das Werkzeug prüft, welche Abschnitte einer linearen Fasertrasse zu beobachteten physischen Portzuständen passen. Es läuft mit Python 3 und für die Live-Erfassung mit dem OpenSSH-Client. Die Befehle unten im Ordner dieser Datei ausführen.

## 1. Trasse zuordnen

Kopiere `inventar.json` nach `meine-trasse.json`. Trage den linken und rechten Core sowie die Zwischenstandorte **in ihrer physischen Reihenfolge** ein. Für jeden Standort dokumentierst du je Richtung den physischen Port am Core und den zugehörigen Uplink am entfernten Switch. Die Hostnamen dürfen auch SSH-Aliasse sein.

Das Modell setzt voraus, dass jeder linke Uplink alle Abschnitte vom linken Core bis zum Standort durchläuft und jeder rechte Uplink entsprechend vom rechten Core kommt. Beide Richtungen müssen für das untersuchte Schadensszenario am selben Abschnitt betroffen sein. Prüfe diese Annahme am Spleißplan und an den CWDM-Add/Drop-Zuordnungen. Parallel geführte Kabel mit getrenntem Schadensrisiko, Wellenlängenkonverter mit lokalem Link-Erhalt und optische Schutzumschaltungen können andere Muster erzeugen. CDP/LLDP dokumentiert Ethernet-Nachbarn. Passive Muxe, Muffen und der tatsächliche Faserweg stehen im Trassenplan.

## 2. Messen

**Beispiel ohne Netzwerk.** `python cwdm.py inventar.json --messung beispiel.json` meldet den Abschnitt SW-1 bis SW-2.

**SSH.** `python cwdm.py meine-trasse.json --ssh --user netzleser --speichern stoerung.json` liest auf jedem konfigurierten Endpunkt ausschließlich `show interfaces <Port>`. SSH benötigt funktionierende Schlüssel- oder Agent-Anmeldung, einen verifizierten Hostschlüssel in known_hosts und die Berechtigung für den Befehl. Vorab an einem Gerät mit `ssh netzleser@CORE-L "show interfaces Te1/1/1"` prüfen. Das Werkzeug baut maximal vier Verbindungen gleichzeitig auf. Fehlende Antworten bleiben unbekannt. Die JSON-Datei lässt sich mit `--messung stoerung.json` erneut auswerten. Zielnamen beim Speichern müssen neu sein.

**Catalyst Center.** Im Command Runner für die beteiligten Geräte im selben Zeitfenster `show interfaces` ausführen. Die unveränderte CLI-Textausgabe jedes Geräts als UTF-8-Text im Ordner `messwerte` ablegen, z. B. `messwerte/CORE-L.txt` und `messwerte/SW-1.txt`. Dann `python cwdm.py meine-trasse.json --ausgaben messwerte` ausführen. Der Import verarbeitet den CLI-Text mit den Interface-Kopfzeilen. Der Command Runner unterstützt lesende Kommandos. [Cisco Command Runner](https://developer.cisco.com/docs/catalyst-center/command-runner/)

## 3. Befund eingrenzen

- Dokumentiere einmal den Normalzustand. Für eine Bruchdiagnose sollten alle eingeplanten Uplinks vorher physisch aktiv gewesen sein. Erhebe während der Störung erneut. Bei flappenden Ports hilft eine zweite Messung nach kurzer Wartezeit.
- Das Werkzeug vergleicht jeden möglichen Abschnitt mit **allen** verwertbaren Links. Ein physisches `up` gilt als Durchgang für den Test eines vollständigen Bruchs. Ein physisches `down` gilt als Ausfall. `up, line protocol down` bleibt mit beiden Angaben sichtbar. Administrativ abgeschaltete Ports, ausdrücklich als err-disabled erkannte Ports und widersprüchliche Enden werden ausgeklammert. Liefert nur eine Seite einen verwertbaren Zustand, zählt dieser als einseitige Beobachtung.
- Mehrere Kandidaten grenzen einen Bereich ein. Ein einzelner Kandidat beschreibt eine Hypothese. Bei keinem passenden Kandidaten prüfe auch Einzelader, Patchkabel, SFP, Wellenlänge, Stromversorgung, fehlerhafte Portzuordnung und Messzeitpunkt. Ein Ausfall der Management-Verbindung allein liefert keinen Nachweis für einen optischen Ausfall.
- Für verdächtige Portpaare an **beiden** Enden Rx/Tx aus `show interfaces <Port> transceiver detail` mit den SFP-spezifischen Schwellen und früheren Werten vergleichen, sofern das Modul DOM unterstützt. Einseitig eingebrochene Empfangsleistung hilft, die betroffene Übertragungsrichtung einzugrenzen. Das Tool liest diese Pegel in dieser Version nicht automatisiert aus. [Cisco Interface Command Reference](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst3650/software/release/16-11/command_reference/b_1611_3650_cr.pdf)
- Für die Entfernung zur Schadstelle ist eine geeignete optische Messung, typischerweise OTDR, samt Faser- und Spleißplan erforderlich.
