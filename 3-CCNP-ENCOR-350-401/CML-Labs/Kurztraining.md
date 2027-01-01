# ENCOR · Kurztraining unter Zeitdruck

Öffne unter Windows [ENCOR-Kurztraining.cmd](../ENCOR-Kurztraining.cmd) oder wähle **T** im [Prüfmodus](../ENCOR-Pruefmodus.cmd). Zum ersten Ausprobieren empfehle ich **K07**. Du erhältst einen englischen Änderungsauftrag, die Verkabelung und die vorhandene Konfiguration. Gib dein Ergebnis ein und schließe mit `DONE` auf einer eigenen Zeile ab. Danach beantwortest du eine offene Gegenprobe auf Englisch mit zwei Werten. Die Auswertung erklärt den Zusammenhang auf Deutsch.

## Einstieg ohne Controller

Verwende Python ab 3.10. Für die Netzvorlagen brauchst du PyYAML. Alle Befehle gelten im Verzeichnis `3-CCNP-ENCOR-350-401`.

```console
python -m pip install PyYAML
python Labs-Quelle/sprint.py
```

| Eingabe | Übung | Zeit pro Aufgabe |
|---|---|---:|
| K01–K50 | IOS-Konfiguration oder `KEEP`, dann eine Gegenprobe | 5–7 min |
| B01–B40 | BGP Best Path mit vier konkurrierenden Pfaden | 75 s |
| S01–S100 | Diagnose aus gekürzten Konsolenauszügen in 20 Themengebieten | 60 s |
| D01–D30 | Architektur, Designentscheidungen und Berechnungen | 90 s |
| SEC01–SEC08 | Security-Praxis mit selbst erstellten Antworten | 7 min |
| AUT01–AUT08 | Programmierung, Datenformate und Automatisierung | 7 min |
| X01–X57 | Zwei Entscheidungen aus fünf Optionen zu einem gemeinsamen Befund | 120 s |
| T01–T05 | Freie Fehlersuche auf mehreren Geräten | 15 min |
| P1–P5 | Je eine themenübergreifende Prüfung mit 48 oder 49 Aufgaben | 120 min insgesamt |

Gib nur das Kürzel ein, etwa `B` oder `AUT`, um eine Aufgabe der Gruppe auszulosen. Enter zieht eine K-Aufgabe. Die Uhr startet nach der Startbestätigung. Bei einer Auswahlfrage zählt die erste gültige Eingabe. Bei X-Aufgaben gibst du zwei verschiedene Nummern gemeinsam ein, etwa `2 4` oder `4,2`. Beide müssen stimmen. Bei einer mehrzeiligen Antwort bleiben auch Leerzeilen erhalten. `SKIP` überspringt die Aufgabe, `ABBRUCH` beendet den Lauf.

**Zeitmessung** · Die Restzeit wird am Eingabeprompt angezeigt. Die Uhr läuft während der Eingabe weiter. Die Frist wird mit jeder Eingabe geprüft. Eine verspätete Antwort wird abgelehnt. Bei einer offenen Eingabe wechselt das Terminal erst mit Enter weiter.

## K-Aufgaben lösen

Jeder Auftrag hat genau ein Gerät, an dem du Änderungen vornehmen darfst. Die 50 Aufträge verwenden 24 Netzvorlagen. Je nach Startwert wechseln Gerätenamen, Anschlüsse, Netzadressen sowie in ausgewählten Labs VLANs und AS-Nummern. Eine direkte Verbindung kann über einen transparenten Übergabeswitch laufen. Dieser hat keine eigene Routingfunktion. Auch die Fehlerstelle kann wechseln. Gelegentlich ist der Auftrag bereits erfüllt.

1. Lies die Randbedingungen. Prüfe mit `run NAME` die Startkonfiguration weiterer Geräte aus der Verbindungsliste. Passive Switches haben keine Konsole.
2. Gib nur die benötigten **Sollzeilen** mit dem passenden IOS-Kontext ein. Beispiel für eine Änderung in einem anderen Netz
   ```text
   interface GigabitEthernet0/2
    ip ospf cost 35
   DONE
   ```
3. Bei einer geänderten Einstellung gibst du die gewünschte Zeile an. Bei einer ausdrücklich geforderten Löschung gibst du den negierenden Befehl an. Lasse unveränderte Konfigurationszeilen weg. Bei vollständig korrektem Zustand gibst du `KEEP` und danach `DONE` ein.
4. Nach `DONE` ist die Konfigurationsabgabe verbindlich. Für die **Gegenprobe** nimmst du den geforderten Sollzustand an, auch bei `KEEP`. Je nach Fall ändert sich jetzt zum Beispiel der Zustand eines Links, eine Paketart oder ein Messwert. Im Offline-Modus zeigt `run NAME` weiterhin die ursprüngliche Konfiguration.
5. Gib beide gefragten Werte in der angegebenen Reihenfolge mit Leerzeichen ein. Fragt der Trainer etwa nach den Kosten zweier Pfade mit den Teilkosten 3 + 6 und 3 + 9, gibst du `9 12` ein und drückst Enter. Kein weiteres `DONE`. Die erste Zeile mit zwei Werten zählt. Für beide Schritte gilt dieselbe Uhr.
6. Für eine vollständige Aufgabe müssen Konfiguration **und** beide Werte stimmen. Die Auswertung am Ende zeigt getrennt, welcher Teil offen blieb, und erklärt die erwartete Wirkung.

Das Offline-Arbeitsblatt prüft die eingegebenen Zielzeilen und ihren Kontext. Es führt keine Befehle aus und simuliert keine Protokolle. In IOS müssen veraltete Regeln bei Bedarf explizit entfernt werden. Bei der Abgabe einer vollständigen Gerätekonfiguration prüft der Trainer zusätzlich Voraussetzungen und unerwünschte Einträge. Beide Modi können fachlich abweichende Lösungswege nur im Umfang der hinterlegten Regeln bewerten.

### Themen der 50 Kurzaufträge

| Aufgaben | Schwerpunkt |
|---|---|
| K01–K06 | OSPF-Timer, DR-Wahl, Summen, passive Interfaces, Named EIGRP, OSPFv3 |
| K07–K12 | BGP-Eingang und Export, AS-Pfad, No-Transit, PBR und Tracking |
| K13–K18 | LACP, PAgP, VLANs, MST, HSRP und VRRP |
| K19–K25 | PAT, statische Veröffentlichungen, ACL-Richtung, CoPP und PIM |
| K26–K30 | VRF, Tagging, Tunnelziele, MTU und MSS |
| K31–K36 | QoS-Hierarchie, Vertrauensgrenze, NetFlow und Campus-Edge |
| K37–K42 | EIGRP-Summen, Adjazenzen, Route Reflection, Communities, Stub und NSSA |
| K43–K50 | Anwendungsrouting, Standardrouten, MST-Grenze, OSPF-Filter, IP SLA und EEM |

## K-Aufgaben in CML üben

Wähle beispielsweise **K14 CML** im Menü. Der Trainer nennt den lokalen YAML-Pfad. Importiere die Datei als neues Lab mit den üblichen IOSv- und IOSvL2-Images. Warte die Konvergenz ab und beachte die Startkontrolle. Der gelb markierte Knoten ist das freigegebene Gerät. Die Aufgabe ist in der Zeichnung und im Notizfeld hinterlegt.

Starte die Uhr im Terminal. Prüfe zuerst, ob eine Änderung erforderlich ist. Kontrolliere anschließend den Dienst in CML. Setze auf dem Zielgerät `terminal length 0` und kopiere **die vollständige Ausgabe von `show running-config` bis einschließlich `end`** ins Terminal. Schließe mit `DONE` ab. Auch bei einem gesunden Startzustand ist die vollständige Ausgabe erforderlich. Beantworte anschließend die Gegenprobe im Terminal. Für Mitschnitt und beide Werte gilt dieselbe Frist wie im Offline-Modus.

Die Bewertung prüft die Konfiguration, einschließlich Zielgerät, Adressierung und aufgabenspezifischer Abhängigkeiten. Sie kann weder den aktuellen Datenpfad noch alle Nebenwirkungen belegen. Nutze dafür die Gegenprobe und anschließend die ausführlichen [Funktionsprüfungen im Hauptlab](Bewertung.md). Deren Adressen beziehen sich auf den jeweiligen Originalaufbau. Der Trainer startet oder stoppt keine Controller-Labs und speichert keine Gerätemitschnitte.

### Reproduzierbare Aufträge und Importpaket

```console
python Labs-Quelle/sprint.py K14 --seed 350401
python Labs-Quelle/sprint.py K14 --cml --seed 350401
python Labs-Quelle/sprint.py K14 --export --seed 350401
python Labs-Quelle/sprint.py --paket --seed 350401
```

Mit demselben Startwert erhältst du dieselbe K-Aufgabe im lokalen und im CML-Modus. `--export` erzeugt nur die Importdatei. `--paket` schreibt alle 50 YAML-Dateien mit einer Starttabelle in ein ZIP. Entpacke es und importiere die gewünschte YAML einzeln. Für die Abgabe steht in `START.md` der zugehörige Startbefehl. Vorhandene abweichende Dateien werden nicht überschrieben. Standardordner ist `Sprint-CML`. Mit `--ordner` kannst du ihn ändern.

## Freie Fehlersuche auf mehreren Geräten

[**T01 bis T05 direkt in CML starten**](Fehlersuche/README.md) · Fünf fertige Importdateien mit automatischer Funktionsprüfung und Gegenproben. Du kannst dieselben Fälle auch mit wechselnden Fehlern und Adressen erzeugen.

Jede Prüfung enthält einen zusammenhängenden Störungsfall. Du bekommst eine Dienstbeschreibung, einen Netzplan und Messwerte. Welche Geräte du untersuchst und in welcher Reihenfolge du sie änderst, entscheidest du selbst. Ein anderer Startwert kann die Fehler auf andere Geräte verteilen. Es gibt auch funktionierende Verbindungen, die bei der Reparatur intakt bleiben müssen.

| Prüfung | Fall | Was du untersuchst |
|---|---|---|
| P1 | T01 | OSPF zwischen fünf Standorten, Nachbarn, Datenbank und lokale Routen |
| P2 | T02 | Campuszugang, VLANs, LACP sowie Hin- und Rückweg zu einem Dienst |
| P3 | T03 | ACLs für zwei Standorte, Anfragen, Antworten und gesperrte Kontrollpakete |
| P4 | T04 | Zwei BGP-Provider, Pfadauswahl, Exportgrenzen und Ausfall je eines Anschlusses |
| P5 | T05 | NetFlow vom Messpunkt über den Transport bis zu zwei Collectoren |

### Offline trainieren

**Für den ersten Versuch** kannst du im Menü `T` für einen zufälligen Fall wählen oder den Fall einzeln starten.

```console
python Labs-Quelle/sprint.py T03 --seed 350401
```

1. Vergleiche einen gestörten und einen funktionierenden Dienst. Prüfe mit `MAP`, welche Abschnitte des Wegs sie gemeinsam haben.
2. Ersetze `NAME` durch einen Gerätenamen im Netzplan. `SHOW NAME ?` listet die verfügbaren Ausgaben auf. Mit `NAME show ip route` fragst du beispielsweise die Routingtabelle ab. `RUN NAME` zeigt die Konfiguration. Prüfe auch die Gegenstelle.
3. Beginne jeden Änderungsblock mit `DEVICE NAME`. Darunter gehören nur die fehlenden oder korrigierten Sollzeilen im vollständigen IOS-Kontext. Eine Sollzeile ersetzt eine falsche Einstellung. Bei nummerierten Regeln bleibt die Sequenz erhalten. Schreibe keine zusätzlichen Löschbefehle und kopiere keine unveränderten Zeilen.
4. Nutze `TEST` auch nach einer Teilreparatur. Die Ausgaben und die Diensttests zeigen den simulierten Zustand nach Konvergenz. Prüfe, welche Symptome bleiben und ob eine andere Störung erst jetzt sichtbar wird. Kontrolliere auch die negativen Tests.
5. Prüfe mit `PLAN` deinen Entwurf. `UNDO` entfernt die letzte Zeile, `RESET NAME` entfernt die Änderungen für ein Gerät und `RESET` leert den gesamten Entwurf. Mit `HELP` siehst du die Eingabehilfe.
6. Erst `DONE` gibt den gesamten Fall ab. Alle Abfragen und Änderungen teilen sich 15 Minuten innerhalb der 120 Prüfungsminuten. Für volle Wertung müssen die Änderungen auf den richtigen Geräten im passenden Kontext stehen und alle Dienste die Abnahme bestehen. Doppelte Zeilen, unnötige Änderungen und Eingriffe außerhalb des Auftrags verhindern die volle Wertung.

So sieht die Eingabe in einem anderen Netz aus. Du kannst zwischen den Blöcken jederzeit weitere Anzeigen abrufen.

```text
RUN LAB9
LAB9 show ip ospf neighbor
DEVICE LAB9
interface GigabitEthernet0/2
 ip ospf cost 35
TEST
DEVICE LAB8
router ospf 1
 passive-interface Loopback8
PLAN
TEST
DONE
```

Ohne CML modelliert der Trainer die für den jeweiligen Auftrag relevanten Konfigurationszeilen, Protokollzustände und Messungen. Er akzeptiert die vorgesehenen Sollzeilen und ausgewählte gleichwertige Schreibweisen. Bei einem unvollständigen oder nicht darstellbaren Entwurf kennzeichnet er die Vorschau als Ausgangslage.

### Mit CML trainieren

Starte beispielsweise `python Labs-Quelle/sprint.py T04 --cml --seed 99504`. Importiere die erzeugte Datei als isoliertes Lab und warte vor dem Start der Uhr auf die Konvergenz. Führe die Diagnose und die Änderungen an den Geräten aus. Gib im Trainer nur `DONE` ein. Die automatische Prüfung greift dann auf die Konsolen zu. Bei T01, T02 und T04 schaltet sie vorübergehend Verbindungen ab. T03 und T05 erzeugen eigenen Verkehr. [Zugang, Gegenproben und Hilfe bei Abbrüchen](Fehlersuche/README.md)

## Praxisstrecken

**Security** · SEC01 bis SEC08 führen von TACACS+-Entscheidungen und VTY-Zugriff über ACL und CoPP zu MACsec, TrustSec, API-Rechten, 802.1X und Segmentierung. Nach SEC01 kannst du im [AAA-Trainer](AAA-Praxis/README.md) mit neun Messaufträgen die Folgen von Serverausfall und expliziter Ablehnung vergleichen. Für die Gegenmessung auf virtuellen Geräten gibt es [Lab 11B](11-Zugriff-AAA/AAA-Server/README.md).

**Automation** · AUT01 bis AUT08 verlangen unter anderem die Korrektur eines Python-Filters, eine JSON-Nutzlast, einen HTTP-Request mit Versionsschutz, einen NETCONF-Vorschlag, die Prüfung eines YANG-Modells und ein eigenes EEM-Applet. Bei AUT03 gehört eine Leerzeile zwischen Kopfzeilen und Nachrichtentext.

## Fünf Abschlussprüfungen

Wähle **P1** für den Offline-Durchgang oder **P1 CML** für drei eingebettete CML-Labs. Importiere im zweiten Modus vor dem Start der Uhr zwei K-Aufträge und den T-Fall. Bei den K-Aufträgen gibst du die Konfiguration als Mitschnitt ab. Beim T-Fall läuft nach `DONE` die automatische Prüfung auf den Geräten. Während der Messung pausiert die Prüfungsuhr. Mindestens acht K-Aufträge pro regulärer Prüfung enthalten jeweils mehrere Fehler. Bei bis zu zwei Aufträgen kann die Ausgangslage bereits stimmen.

Jede Prüfung enthält **34 Theorieaufgaben** sowie zehn K-Aufträge, einen freien Störungsfall und drei oder vier weitere praktische Aufgaben. Die Aufgaben verteilen sich näherungsweise wie im [Cisco-Themenplan für ENCOR v1.2](https://learningcontent.cisco.com/documents/marketing/exam-topics/350-401-ENCORE-v1.2.pdf). Eine Aufgabe zählt für ihren Hauptbereich. Der [Blindtest der neuen Störungsfälle](Fehlersuche-Blindtest.md) dokumentiert die komplette Prüfung. Der [frühere Blindtest mit Gegenproben](Konfiguration-Blindtest.md) zeigt Ergebnisse und Grenzen der Auswertung. Der [frühere Theorietest](Theorie-Blindtest.md) dokumentiert den Vorgängerstand.

| Form | Show-Ausgaben | Design | BGP | Zwei aus fünf | Insgesamt mit Praxis |
|---|---:|---:|---:|---:|---:|
| P1 | 17 | 6 | 1 | 10 | 49 |
| P2 | 17 | 6 | 1 | 10 | 48 |
| P3 | 17 | 5 | 1 | 11 | 48 |
| P4 | 14 | 7 | 1 | 12 | 48 |
| P5 | 15 | 4 | 1 | 14 | 48 |

### So gehst du an die Theoriefragen heran

- **S · Show-Ausgaben** — Prüfe zuerst Gerät, Richtung und Messzeit. Rechne bei Zählern mit der Differenz innerhalb desselben Messintervalls. Prüfe, welche Beobachtung deine erste Vermutung widerlegen würde.
- **D · Design** — Halte die Randbedingungen fest. Spiele auch den beschriebenen Ausfall oder die Rückkehr eines Geräts durch. Eine Lösung muss in allen geforderten Zuständen funktionieren.
- **B · BGP** — Ermittle zuerst den Gewinner bei T1. Übernimm diesen Zustand in T2 und ändere nur die dort genannten Bedingungen. Gib die Nummer des richtigen Pfadpaars ab.
- **X · Mehrfachauswahl** — Entscheide für jede Aussage einzeln, ob die Befunde sie tragen. Lies genau, ob zwei Maßnahmen gemeinsam wirken sollen oder jeweils für sich ausreichen müssen.

Bei S, D und B wählst du in den Abschlussprüfungen **eine von vier Antworten**, auch wenn eine Antwort zwei zusammengehörige Beobachtungen enthält. Nur bei X sind es **zwei von fünf**. Die Antwortpositionen werden für jede Prüfung gemischt. Der Trainer verwirft auffällige Häufungen. Derselbe Startwert ist innerhalb desselben Programmstands reproduzierbar.

### Auswertung und Wiederholung

- Die Einzelzeit und die Gesamtzeit gelten gleichzeitig. Die Reihenfolge wechselt zwischen Aufgabenarten. Es gibt keine Rückkehr zu einer abgeschlossenen Aufgabe.
- Nach der letzten Abgabe siehst du die Ergebnisse je Format und Themenbereich, offene Teilziele, Begründungen und eine Wiederholungsliste. Ein Auftrag zählt bei vollständiger, rechtzeitiger Lösung. Auch übersprungene Aufgaben und Zeitüberschreitungen zählen zum Umfang des Themenbereichs. Der lokal gespeicherte Bericht unter `~/.encor-sprints` enthält Startwert, Zeiten und Bewertung. Antworttexte und Geräteausgaben bleiben außen vor.
- 241 der 298 verfügbaren Aufgaben kommen über die fünf Formen jeweils einmal vor. Die übrigen 57 vertiefen unter anderem BGP und spezielle Routingfälle. Starte für eine unbekannte Prüfung vor dem Einzeltraining. Ein neuer Startwert ändert Topologien, Fehler und die Reihenfolge der Antwortoptionen. Der Fragenbestand je Prüfung bleibt gleich.
- Wiederhole nach der Auswertung die offenen K- und T-Aufträge mit demselben Startwert und prüfe deine Diagnose anschließend mit einem anderen. Die Übungszeiten und die Wertung sind Trainingsentscheidungen. Die fünf Formen ergänzen die [bisherigen Prüfungen im Lernprofil](../Trainer/Lernprofil.md) und liefern keine Bestehensprognose.

Für die frühere Verteilung mit acht BGP-Fällen pro Prüfung bleibt `--klassisch` verfügbar. Damit kannst du auch ältere K-Aufträge mit dem bisherigen Auswahlverfahren wiederholen. Aufgabentexte, freie Fehlersuche, Fehlerkatalog und Gegenproben gelten für beide Varianten. Startwerte reproduzieren einen Durchgang innerhalb desselben Versionsstands.

```console
python Labs-Quelle/sprint.py P2 --seed 350401
python Labs-Quelle/sprint.py K07 --seed 350401
python Labs-Quelle/sprint.py P2 --klassisch --seed 350401
```
