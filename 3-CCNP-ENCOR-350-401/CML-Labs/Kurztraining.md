# ENCOR · Kurztraining unter Zeitdruck

Öffne unter Windows [ENCOR-Kurztraining.cmd](../ENCOR-Kurztraining.cmd) oder wähle **T** im [Prüfmodus](../ENCOR-Pruefmodus.cmd). Zum ersten Ausprobieren empfehle ich **K07**. Du erhältst einen englischen Änderungsauftrag, die Verkabelung und die vorhandene Konfiguration. Gib dein Ergebnis ein und schließe mit `DONE` auf einer eigenen Zeile ab. Auswertung und Gegenprobe sind auf Deutsch.

## Einstieg ohne Controller

Verwende Python ab 3.10. Für die Netzvorlagen brauchst du PyYAML. Alle Befehle gelten im Verzeichnis `3-CCNP-ENCOR-350-401`.

```console
python -m pip install PyYAML
python Labs-Quelle/sprint.py
```

| Eingabe | Übung | Zeit pro Aufgabe |
|---|---|---:|
| K01–K50 | IOS-Konfiguration oder bewusst keine Änderung | 5–7 min |
| B01–B40 | BGP Best Path mit vier konkurrierenden Pfaden | 75 s |
| S01–S100 | Diagnose aus gekürzten Konsolenauszügen in 20 Themengebieten | 60 s |
| D01–D30 | Architektur, Designentscheidungen und Berechnungen | 90 s |
| SEC01–SEC08 | Security-Praxis mit selbst erstellten Antworten | 7 min |
| AUT01–AUT08 | Programmierung, Datenformate und Automatisierung | 7 min |
| P1–P5 | Je eine themenübergreifende Prüfung mit 47 oder 48 Aufgaben | 120 min insgesamt |

Gib nur das Kürzel ein, etwa `B` oder `AUT`, um eine Aufgabe der Gruppe auszulosen. Enter zieht eine K-Aufgabe. Die Uhr startet nach der Startbestätigung. Bei einer Auswahlfrage zählt die erste gültige Nummer. Bei einer mehrzeiligen Antwort bleiben auch Leerzeilen erhalten. `SKIP` überspringt die Aufgabe, `ABBRUCH` beendet den Lauf.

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
3. Bei einer geänderten Einstellung gibst du die gewünschte Zeile an. Bei einer ausdrücklich geforderten Löschung gibst du den negierenden Befehl an. Lasse unveränderte Konfigurationszeilen weg. Bei vollständig korrektem Zustand genügen `KEEP` und danach `DONE`.
4. Vergleiche dein Ergebnis mit der Gegenprobe. Erkläre vor dem nächsten Durchgang, welche Beobachtung deine Diagnose widerlegen würde.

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

## In CML üben

Wähle beispielsweise **K14 CML** im Menü. Der Trainer nennt den lokalen YAML-Pfad. Importiere die Datei als neues Lab mit den üblichen IOSv- und IOSvL2-Images. Warte die Konvergenz ab und beachte die Startkontrolle. Der gelb markierte Knoten ist das freigegebene Gerät. Die Aufgabe ist in der Zeichnung und im Notizfeld hinterlegt.

Starte die Uhr im Terminal. Prüfe zuerst, ob eine Änderung erforderlich ist. Kontrolliere anschließend den Dienst in CML. Setze auf dem Zielgerät `terminal length 0` und kopiere **die vollständige Ausgabe von `show running-config` bis einschließlich `end`** ins Terminal. Schließe mit `DONE` ab. Auch bei einem gesunden Startzustand ist die vollständige Ausgabe erforderlich. Die Zeit für diese Abgabe zählt zum Kurzauftrag.

Die Bewertung prüft die Konfiguration, einschließlich Zielgerät, Adressierung und aufgabenspezifischer Abhängigkeiten. Sie kann weder den aktuellen Datenpfad noch alle Nebenwirkungen belegen. Nutze dafür die Gegenprobe und anschließend die ausführlichen [Funktionsprüfungen im Hauptlab](Bewertung.md). Deren Adressen beziehen sich auf den jeweiligen Originalaufbau. Der Trainer startet oder stoppt keine Controller-Labs und speichert keine Gerätemitschnitte.

### Reproduzierbare Aufträge und Importpaket

```console
python Labs-Quelle/sprint.py K14 --seed 350401
python Labs-Quelle/sprint.py K14 --cml --seed 350401
python Labs-Quelle/sprint.py K14 --export --seed 350401
python Labs-Quelle/sprint.py --paket --seed 350401
```

Mit demselben Startwert erhältst du dieselbe K-Aufgabe im lokalen und im CML-Modus. `--export` erzeugt nur die Importdatei. `--paket` schreibt alle 50 YAML-Dateien mit einer Starttabelle in ein ZIP. Entpacke es und importiere die gewünschte YAML einzeln. Für die Abgabe steht in `START.md` der zugehörige Startbefehl. Vorhandene abweichende Dateien werden nicht überschrieben. Standardordner ist `Sprint-CML`. Mit `--ordner` kannst du ihn ändern.

## Praxisstrecken

**Security** · SEC01 bis SEC08 führen von TACACS+-Entscheidungen und VTY-Zugriff über ACL und CoPP zu MACsec, TrustSec, API-Rechten, 802.1X und Segmentierung. Nach SEC01 kannst du im [AAA-Trainer](AAA-Praxis/README.md) mit neun Messaufträgen die Folgen von Serverausfall und expliziter Ablehnung vergleichen. Für die Gegenmessung auf virtuellen Geräten gibt es [Lab 11B](11-Zugriff-AAA/AAA-Server/README.md).

**Automation** · AUT01 bis AUT08 verlangen unter anderem die Korrektur eines Python-Filters, eine JSON-Nutzlast, einen HTTP-Request mit Versionsschutz, einen NETCONF-Vorschlag, die Prüfung eines YANG-Modells und ein eigenes EEM-Applet. Bei AUT03 gehört eine Leerzeile zwischen Kopfzeilen und Nachrichtentext.

## Fünf Abschlussprüfungen

Wähle **P1** für den Offline-Durchgang oder **P1 CML** für zwei eingebettete CML-Aufträge. Im zweiten Modus importierst du beide Topologien vor dem Start der Uhr. Jede Form enthält zehn K-Aufträge, acht BGP-Entscheidungen, 20 Show-Fragen, sechs Designentscheidungen und drei oder vier Praxisaufträge. Die zwei CML-Aufträge ersetzen in diesem Modus zwei der zehn lokalen K-Aufträge.

- Die Einzelzeit und die Gesamtzeit gelten gleichzeitig. Die Reihenfolge wechselt zwischen Aufgabenarten. Es gibt keine Rückkehr zu einer abgeschlossenen Aufgabe.
- Nach der letzten Abgabe erhältst du die Ergebnisse je Format, offene Teilziele, Begründungen und eine Wiederholungsliste. Ein Auftrag zählt bei vollständiger, rechtzeitiger Lösung. Der lokal gespeicherte Bericht unter `~/.encor-sprints` enthält Startwert, Zeiten und Bewertung, keine Antworttexte.
- Jede der 236 Aufgaben kommt über die fünf Formen einmal vor. Einzeltraining und Prüfungen greifen auf denselben Bestand zu. Für einen unbekannten ersten Versuch beginne mit einer Prüfung und arbeite die offenen Themen anschließend einzeln nach.
- Die Übungszeiten und die Wertung sind Trainingsentscheidungen. Die fünf Formen ergänzen die [bisherigen Prüfungen im Lernprofil](../Trainer/Lernprofil.md) und liefern keine Bestehensprognose.
