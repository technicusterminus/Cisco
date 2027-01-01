# ENCOR · Freie Fehlersuche in CML

Jedes Lab beginnt mit einer Störungsmeldung. Lies in CML zuerst die **Lab Notes**. Zeichne den erwarteten Hin- und Rückweg nach und wähle selbst, auf welchem Gerät du deine erste Hypothese prüfst. Die Farben unterscheiden Netzgeräte und Endpunkte. Sie verraten keine Fehlerstelle.

## Import auswählen

Lade je Fall die verlinkte `topology.yaml` herunter oder verwende die Datei aus deinem lokalen Repository. Die YAML enthält die Verkabelung, die Startkonfigurationen, die Aufgabe und bei Bedarf die Messdienste.

| Prüfung | Import | Startwert | Geräte | Woran du den Erfolg erkennst |
|---|---|---:|---|---|
| P1 | [T01 · Standortnetz](T01/topology.yaml) | 99501 | 10 IOSv | Fünf LANs sind in beiden Richtungen erreichbar. Nach einer Netztrennung verschwinden die betroffenen Routen und kehren wieder. |
| P2 | [T02 · Produktionsnetz](T02/topology.yaml) | 99708 | 2 IOSv, 3 IOSvL2 | Produktion und Management erreichen den Dienst über jedes einzelne Mitglied des Bündels. Das Park-VLAN bleibt isoliert. |
| P3 | [T03 · Lagerdienste](T03/topology.yaml) | 99503 | 5 IOSv, 4 Ubuntu | Nur die genehmigten TCP- und UDP-Dialoge funktionieren. Unzulässiger Verkehr scheitert bereits am vorgesehenen Eingang. |
| P4 | [T04 · Zwei WAN-Anbieter](T04/topology.yaml) | 99504 | 6 IOSv | Die Standorte bevorzugen den vereinbarten Anbieter und bleiben beim Ausfall eines beliebigen Anbieters verbunden. |
| P5 | [T05 · Auftragsdaten](T05/topology.yaml) | 99732 | 5 IOSv, 4 Ubuntu | APP erhält die Aufträge. Beide Collector-Hosts dekodieren den aktuellen Flow von beiden Messpunkten. |

## Erste Runde ohne Zeitdruck

1. Im Verzeichnis `3-CCNP-ENCOR-350-401` auf dem eigenen Rechner einmalig `python -m pip install PyYAML paramiko` ausführen. Für die Bewertung brauchst du HTTPS zum Controller, SSH zum CML-Konsolenserver auf Port 22 und Zugriff auf die Labkonsolen.
2. **Nur als eigenes, isoliertes Lab importieren.** Titel, Gerätenamen und Verkabelung unverändert lassen. Keine externen Verbindungen ergänzen. Alle Nodes starten und die Konvergenz abwarten. Die Knoten `PC-*` sind IOSv-Endgeräte mit festem Standardgateway. In T02 liegt der ungetaggte Anschluss auf LINE an Gi1/0.
3. Bei T03 und T05 auf jedem Ubuntu-Gast `cloud-init status --wait` und `systemctl is-active encor-probe` prüfen. Der Dienst muss `active` melden. Für die lokale Übungskonsole gilt `cisco` / `cisco`. Die Gastdienste benötigen keinen Internetzugang. Die TCP- und UDP-Proben prüfen Transport und Filterung, keine vollständigen TLS- oder DNS-Sitzungen.
4. Eine Hypothese formulieren und mit Ausgaben an mindestens zwei Punkten prüfen. Für den ersten Versuch kannst du die Bewertung vor der Reparatur auslassen, um keine Hinweise zu bekommen. Für einen Vorher-Nachher-Vergleich denselben Befehl zweimal ausführen.
5. Die IOS-Konfiguration mit `end` verlassen, laufende Eingaben beenden und die Konsolen während der Prüfung freigeben. Auf deinem Rechner im ENCOR-Verzeichnis den passenden Befehl starten. Er fragt die Controller-Adresse mit `https://`, Benutzername und Passwort ab.

```text
python Labs-Quelle/incident_cml.py T01
python Labs-Quelle/incident_cml.py T02
python Labs-Quelle/incident_cml.py T03
python Labs-Quelle/incident_cml.py T04
python Labs-Quelle/incident_cml.py T05
```

Der Prüfer wählt genau ein gestartetes Lab mit passendem Titel, Startwert und Gerätebestand aus. Bei mehreren Kopien zusätzlich `--lab-id ID` verwenden. Optional sind `--controller https://cml.example.net`, `--user NAME` und bei einem vertrauten Controller mit selbstsigniertem HTTPS-Zertifikat `--insecure` möglich. Alternativ liest der Prüfer `CML_URL`, `CML_USER` und `CML_PASSWORD`. Das Passwort gehört weder in die YAML noch in die Kommandozeile.

**Nur Verkehr erzeugen und beobachten** kannst du vor der Abgabe in T03 und T05. So lässt sich zum Beispiel eine ACL-Zähleränderung mit dem Empfang am Ziel vergleichen. Bei einem eigenen Export denselben `--seed` ergänzen.

```text
python Labs-Quelle/incident_cml.py T03 --messung
python Labs-Quelle/incident_cml.py T05 --messung
```

## Was die automatische Prüfung macht

Die volle Wertung verlangt alle Funktionsnachweise, alle Gegenproben und die passenden Konfigurationen. Die Prüfung kontrolliert unter anderem Adressen, Routing, Filter, deren Reihenfolge und Bindung an die richtige Schnittstelle. Ohne vollständigen Nachweis bleibt der Fall offen. Bei fehlgeschlagener Grundprüfung werden Ausfälle übersprungen. Dadurch kann die Anzahl der gemessenen Kriterien pro Versuch variieren. Vergleiche die offenen Kriterien und den Gesamtstatus.

| Fall | Grundprüfung und Gegenprobe |
|---|---|
| T01 | OSPF-Nachbarn, passive LANs, Präfixe, Metriken und nächste Hops sowie 20 gerichtete Host-Pings. Die Trennung CTRL–HALL muss die Kette teilen. Die beiden Teilnetze müssen intern funktionieren. Anschließend wird das Gesamtnetz erneut geprüft. |
| T02 | LACP auf beiden Seiten, VLANs auf den Trunks, PARKING ohne Access-Port, Gateway und Dienst-IP. Der Prüfer schaltet nacheinander je einen FAB-Port ab, wartet auf den einzelnen verbleibenden Partner und prüft beide Quellen. Erst nach erfolgter Wiederherstellung folgt der nächste Ausfall. |
| T03 | Vier erlaubte Dialoge und acht negative Proben über beide Lager. Jede Sperre verlangt einen neuen Sendeversuch, einen zusätzlichen Treffer am richtigen expliziten Deny und unveränderte Empfangszähler am Ziel. |
| T04 | BGP-Pfade, Local Preference, installierter Next Hop und die tatsächlich angekündigten Präfixe. Beide Provider werden einzeln an den Standorten getrennt. Auch der Rückweg und die erneute Auswahl des bevorzugten Pfades zählen. |
| T05 | Zehn neue UDP-Aufträge an APP auf Port 6000. Vier NetFlow-v9-Nachweise mit passender Quelle, Fünfertupel, Paket- und Bytezahl. Pro Collector müssen zusätzlich drei direkte CLIENT-Pakete blockiert und am passenden Deny gezählt werden. |

**Wichtig bei Abbruch** · In T01, T02 und T04 sendet der Prüfer vorübergehend `shutdown` und anschließend `no shutdown`. Er speichert keine Konfiguration. Die Rücknahme läuft auch bei Fehlern an. Ein Ausfall der Konsole oder des Controllers kann sie verhindern. Kontrolliere dann mit `show interfaces` und `show running-config interface …` die folgenden Ports und aktiviere nur die vom Test abgeschalteten Ports wieder.

| T01 | T02 | T04 |
|---|---|---|
| CTRL Gi0/2 und HALL Gi0/1 | FAB Gi0/1 und Gi0/2 | OFFICE und PLANT jeweils Gi0/1 und Gi0/2 |

Die Auswertung kann wegen der Konvergenz mehrere Minuten dauern. Prüfe bei ACL-Änderungen die aktiven Sequenzen mit `show ip access-lists`. In T05 können nach dem Start bereits andere Einträge eine gewünschte Nummer belegen. Stelle die in den Lab Notes vereinbarte Reihenfolge durch Neunummerieren oder geordneten Neuaufbau her. Das abschließende Deny muss nach beiden Freigaben stehen.

## Mit Zeitlimit und wechselnden Varianten

```text
python Labs-Quelle/sprint.py T04 --cml --seed 99504
python Labs-Quelle/sprint.py P4 --cml
python Labs-Quelle/sprint.py P4 --export --seed 350401
```

Der erste Aufruf erzeugt genau das T04 aus der Tabelle. Eine bereits gestartete, unveränderte Kopie desselben Imports genügt. Ohne Startwert zieht der Trainer eine neue Variante. `P4 --cml` erzeugt zwei K-Aufträge und einen T-Fall. Importiere die drei Dateien vor dem Start der Uhr. Bei T gibst du nach der Arbeit direkt an den Geräten im Trainer nur `DONE` ein. Die 15 Minuten für T sind Teil der 120 Prüfungsminuten. Die anschließende automatische Messung pausiert die Uhr. Bei K bleibt die Abgabe per Konfigurationsmitschnitt bestehen. `--export` erzeugt die Dateien ohne Prüfung oder Anmeldung.

[Zurück zum Kurztraining](../Kurztraining.md) · [Cisco IOSv](https://developer.cisco.com/docs/modeling-labs/iosv/) · [Cisco IOSvL2](https://developer.cisco.com/docs/modeling-labs/iosvl2/) · [Cisco Ubuntu und cloud-init](https://developer.cisco.com/docs/modeling-labs/ubuntu/)

## Stand der Prüfung

Die mitgelieferten Importe wurden offline mit dem Generator verglichen. Getestet wurden unter anderem Portzuordnung, Startfehler, Konfigurationen nach Reparatur, fehlerhafte Gegenproben, Konsolenausgaben, Rücknahme abgebrochener Linktests und die Gastprogramme. Der Blinddurchgang verwendete Auftrag, Verkabelung und IOS-Startkonfigurationen. Ein vollständiger Import mit laufenden CML-Images und Messung vor und nach der Reparatur steht aus. Insbesondere die Ausgabeformate der IOS-Images, die Startkonfiguration der Ubuntu-Gäste und die tatsächlichen Konvergenzzeiten sind noch am Controller zu bestätigen.
