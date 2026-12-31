# Automatische Bewertung für ENCOR 01–48

[Offline-Prüfbericht zu 378 Varianten](Pruefmodus-Offline.md) · [Einzelwertung vor und nach der Reparatur](Pruefmodus-378.csv)

**Zusätzliche Nachweise in 05, 13 und 23** zählen zur bestehenden Wertung. Prüfe vor dem Start in 05 auf R1 und in 23 auf R1 und R2 den physischen Port Gi0/0. In 13 ist es Gi0/2 auf beiden Routern. Ein abgeschalteter Trunk unterbricht alle seine Subinterfaces.

- In 05 prüfen H1, H2 und H3 ihre Gateways. Lass ARP vor der Messung auflösen.
- In 13 prüft R1 in jeder VRF zusätzlich 192.168.2.1 mit Quelle 10.1.1.1. Kopiere bei diesen beiden Tests die Befehlszeile mit, damit RED und BLUE unterscheidbar bleiben.
- In 23 werden zusätzlich die Konfiguration des aktiven R1, die HSRP-Rollen auf beiden Routern sowie der Zugriff auf beide virtuellen Gateways geprüft. Warte die NTP-Synchronisation auf R2 ab.

[**Prüfmodus für alle 48 Labs**](Pruefmodus.md) · 378 CML-Varianten und neun Analysefälle. Wähle einen Einzelauftrag oder eine Trainingsrunde mit fünf Abschnitten.

[Prüfbericht mit allen 48 Labs, den Fehlerkombinationen und der VXLAN-Auswertung](Live-Pruefung/Fehlerkombinationen-48.md)

[Prüfprotokoll für alle 48 Labs mit Vorher- und Nachher-Werten](Live-Pruefung/Bewertung-48.md) · [Gezielte Gegenproben für die 47 Labs neben Lab 18](Live-Pruefung/Gegenproben-47.md)

**Vor der Abgabe** prüfe auch, ob die bisher funktionierenden Teile erhalten geblieben sind. Die Bewertung zählt ausgewählte Abhängigkeiten zum Sollzustand des jeweiligen Geräts. Die Punktzahl pro Lab bleibt gleich.

- In Lab 01 zählt für die nächste Wahl die Reihenfolge der OSPF-Prioritäten. Prüfe die tatsächlich gewählten DR- und BDR-Rollen separat auf R2.
- In Lab 03 muss R1 für `198.51.100.0/24` zwei gültige Pfade sehen. Suche in `show ip bgp 198.51.100.0` den Pfad über `10.12.0.2`. Nach dem Soft-In müssen `localpref 200` und `best` bei diesem Pfad stehen. Die Pfadnummer kann wechseln. Kontrolliere außerdem `show ip bgp neighbors 10.12.0.2 advertised-routes` und denselben Befehl für `10.13.0.2`. R1 darf an jeden Nachbarn nur das eigene Netz `203.0.113.0/24` senden.
- In Lab 10 und 29 zählt die Reihenfolge der ACL-Regeln. Lies vom ersten Eintrag bis zum ersten Treffer. Prüfe anschließend, was einem erlaubten und einem gesperrten Paket passiert. In Lab 24, 27 und 34 dürfen sich die Sequenznummern von Prefix-Listen unterscheiden, sofern die Liste dieselben Präfixe erlaubt.
- In Lab 14 muss auf beiden CEs das IPsec-Profil existieren, bevor du es an Tunnel0 bindest. Prüfe die Bindung in der laufenden Konfiguration und kontrolliere die Zähler mit frischem Testverkehr.
- In Lab 17 prüfe die Eingangs-Policy auch dann, wenn die VOICE-Zähler bereits gestiegen sind. Vergleiche die Pakete von H1 und H3 wie in der Aufgabe beschrieben.
- In Lab 34 prüfst du auf R4 zwei Ziele. `show ip route 10.1.18.0` muss die Abwesenheit des gesperrten Netzes melden. `show ip route 10.1.16.0` muss weiterhin das OSPF-Summennetz `/23` als Inter-Area-Route zeigen. So fällt auch eine versehentliche Totalsperre auf.

Öffne ein Terminal im Ordner **3-CCNP-ENCOR-350-401** des vollständigen Repositorys. Python 3.10 oder neuer genügt. Installiere die Pakete einmal. Requests und Jinja2 brauchst du nur in Lab 20.

```text
python -m pip install pyyaml requests jinja2
python Labs-Quelle/abnahme.py 01
```

Ersetze `01` durch deine Labnummer. Für 38 und 39 zeigt der Aufruf den Einstieg auf OPS. Dort läuft die Bewertung direkt gegen den virtuellen Router. Alle anderen Hauptlabs starten über denselben Befehl.

| Nummer | So gibst du ab | Was zählt |
|---|---|---|
| 01–19, 23–36 | Im Terminal je Messpunkt nur die angeforderte Ausgabe einfügen und mit `DONE` abschließen | Gerätezuordnung, geänderte Konfigurationsabschnitte und Betriebswerte |
| 20 | Vorhersagen mit `DONE` abschließen, YANG-Fragen beantworten, lokale Tests laufen lassen | 8 Ausgaben, 4 Modellfragen und 7 Testgruppen einschließlich Verifikation und SD-WAN |
| 21–22 | Je Fall entscheiden und bei zwei Fällen pro Lab eine Gegenprobe beantworten | 10 Architektur- bzw. 8 Sicherheitsfälle. Bei einer Zusatzfrage müssen beide Antworten stimmen |
| 37, 44–48 | Je Gerät den gesamten Block **mit Befehlen und Prompts** einfügen, dann `DONE` | [IOS-Tickets mit Gegenproben](Pruefstrecke.md) |
| 38–39 | In CML auf OPS `python3 /opt/lab.py` | SNMP-Abfragen bzw. NETCONF-Änderung und Rücklesekontrolle |
| 40–43 | Alle vier Ansichten lesen und die vier Entscheidungen abgeben | Diagnose, Eingriff, Nachweis und Gegenprobe an simulierten Daten |

## Erste Abgabe mit Lab 01

1. Bearbeite das Hauptlab in CML. Du kannst vom Aufbau oder von der Reparatur starten. Stelle für die Messung den regulären Sollzustand nach den Experimenten wieder her.
2. Gib auf den angeforderten Geräten `enable` und `terminal length 0` ein. Für NX-OS genügt der privilegierte Prompt. Warte auf stabile Nachbarschaften.
3. Wenn der Prüfer `R1# show running-config` anzeigt, führe den Befehl auf R1 aus. Füge die gesamte Ausgabe mit Hostname bis einschließlich `end` ein. Drücke Enter und schreibe `DONE` auf eine eigene Zeile. NX-OS benötigt kein abschließendes `end`.
4. Folge den weiteren Aufforderungen. Eine vollständige Konfiguration bringt einen Erfassungspunkt. Für den Sollzustand und die Betriebsprüfungen gibt es eigene Punkte. Nur volle Punktzahl besteht.
5. Bei **OFFEN** erst den betreffenden Befund prüfen, nach der Änderung alle Ausgaben frisch erfassen. Ein alter erfolgreicher Messwert passt möglicherweise nicht mehr zur Konfiguration.

Die lokale Auswertung der Geräteausgaben liest ausschließlich deine Eingaben und lokale Labdateien. Sie meldet sich nicht am Controller an, schreibt keine Konfiguration und speichert keine Mitschnitte. Nutze ausschließlich das isolierte Übungsnetz. Die Konsole kann Laborpasswörter im Scrollback behalten. Teile keine vollständigen Mitschnitte.

## Vor der Messung

- **01–07 und 23–31** · Nach Routing-, STP- und FHRP-Änderungen die Konvergenz abwarten. In 29 von H2 zu `192.0.2.44` senden. `show route-map PBR` muss in Sequenz 10 Treffer für H2-ONLY mit Next Hop `10.0.13.2` zeigen. Lies `show access-lists H2-ONLY` vor und nach dem Test auf R1. Welcher Zähler wächst? Für die Abgabe reicht die zweite Ausgabe. Der Prüfer verlangt Treffer auf der H2-Freigabe und prüft, ob weitere Regeln den Verkehr anders behandeln. Den Zuwachs zwischen den Messungen vergleichst du selbst. Für 31 gehört VLAN 40 zur abgeschlossenen IST-Übung.
- **07** · Prüfe auf R1 und R2 den Zustand von Gi0/0. Aktiviere das physische Interface bei `administratively down`. Warte auf R1 bei `show standby brief`, bis neben `Active local` die Adresse von R2 als Standby erscheint. `unknown` belegt keine Redundanz.
- **08 und 23** · Prüfe die Synchronisierung zuerst an der Quelle, dann auf jedem Client. Auch mit korrekter Referenz und Stratum kann während der Driftmessung (`FREQ`) noch `Clock is unsynchronized` erscheinen. Das kann pro Stufe mehrere Minuten dauern. Erst bei `Clock is synchronized` erneut bewerten.
- **12** · Auf R2 müssen alle drei PIM-Nachbarn sichtbar sein. Vergleiche die Adressen mit den drei Verbindungen im Netzplan.
- **09–16** · ARP vor dem gemessenen Ping aufwärmen. Für 14 Nutzverkehr durch den Tunnel erzeugen. Für 15 und 16 beide Endpunkte starten. Die einzelne VXLAN-Diagnose ohne zweiten Leaf genügt für den praktischen Nachweis nicht.
- **17–19** · In 17 auf H1 und H3 jeweils `ping 10.0.20.10 repeat 5 timeout 1 tos 184` ausführen. Im WAN-Ausgang muss VOICE Pakete zählen und `Priority: 20%` anzeigen. Auf Gi0/0 müssen unter MARK für GUEST-CM Pakete und Markierungen zu sehen sein. Vergleiche die Zähler vor und nach dem Test. Ob genau die Pakete von H3 den richtigen DSCP tragen, prüfst du weiterhin im Mitschnitt. In [Lab 18](18-NetFlow-SPAN/README.md) auf H1 den Server 10.20.20.10 anpingen. Sichere sofort den vollständigen Cache mit ICMP-Einträgen für Hin- und Rückweg zwischen H1 und SRV. IOSv zeigt je nach Terminalbreite Einzelblöcke oder eine Tabelle. Beide Formate zählen. Die zwei Spiegelungsfragen beziehen sich auf die Papieraufgabe des Basislabs. In 19 den HTTP-Status des vorinstallierten Clients einfügen.
- **18B** · Sichere vier Konsolenblöcke aus der [RSPAN-Praxis](18-NetFlow-SPAN/Spiegelung/README.md). Mit `python Labs-Quelle/abnahme.py 18 --rspan` prüfst du diese sieben Punkte separat.
- **18C** · Sichere drei Konsolenblöcke aus der [ERSPAN-Praxis](18-NetFlow-SPAN/ERSPAN/README.md). Mit `python Labs-Quelle/abnahme.py 18 --erspan` prüfst du diese sieben Punkte separat. Für 19/19 in Lab 18 brauchst du das Grundlab und beide Praxisteile.
- **20** · Übungen 02–04, 06 und 07 in ihren Arbeitsdateien bearbeiten. Der Prüfer führt den lokalen Python-Code samt Tests aus. Die REST-Tests starten einen lokalen Mock-Server. Für das Playbook VLAN 10 mit Namen USERS und den Trunk auf GigabitEthernet0/1 beibehalten. Bei Vorhersagen zählen auch Leerzeichen.
- **32–36** · In 32 die SSM-Quelle senden lassen und den Empfänger anmelden. In 33 muss die unbenutzte Vergleichsadresse frei bleiben. In 35 den ersten vollständigen Messlauf abwarten. In 36 die Applets vor der Prüfung registrieren.

## Frischer Testverkehr in 10, 14, 17, 18, 29, 44 und 48

Wenn die Grundprüfung bestanden ist, führt dich das Programm durch eine zusätzliche Messung. Die maximale Punktzahl bleibt gleich. Ohne erfolgreiche Messung bleibt ein Punkt offen. Die früheren Prüfberichte dokumentieren die damaligen Regeln.

1. Warte auf stabile Nachbarschaften. Wärme ARP mit einem erlaubten Ping auf. Stoppe weitere Tests, setze die Zähler aber nicht zurück. Verwende auf den Konsolen `terminal length 0` und `terminal width 240`.
2. Lies den angezeigten Zähler vor dem Test ab. Füge die Ausgabe ein und schließe sie mit `DONE` ab.
3. Sende den vorgegebenen Ping auf dem genannten Gerät. Paketanzahl und Größe wechseln. Kopiere **beim Ping auch die Zeile mit Gerätename, # und Befehl**. Schließe wieder mit `DONE` ab.
4. Lies den Zähler erneut ab. Bei zwei Tests dient die Zwischenmessung als Startwert für die Gegenprobe. Prüfe bei unerwarteten Werten, ob noch anderer Verkehr lief oder ein Zähler zurückgesetzt wurde. Wiederhole die Messung mit frischen Ausgaben.

| Lab | Erwartete Änderung |
|---|---|
| 10 | PC1 erreicht SRV. Auf R1 zählt DMZ-IN die Echo-Replies. Beim Gegenversuch von SRV zu PC1 steigen nur die Deny-Treffer der beiden geprüften Regeln. |
| 14 | CE1 erreicht das entfernte LAN von Loopback100. Die IPsec-Zähler für Kapselung und Entkapselung steigen. |
| 17 | EF von H1 erhöht VOICE. EF von H3 erhöht die Markierungen unter GUEST-CM, während VOICE unverändert bleibt. |
| 18 | Warte vor der ersten Messung, bis die alten H1-Flows aus dem Cache verschwunden sind. Sichere direkt nach dem Ping den Cache, bevor die Einträge ablaufen. Die Paketzahl muss in beiden Richtungen steigen. |
| 29 | H2 erhöht den Trefferzähler der PBR-Sequenz 10. Der Ping von H1 erreicht dasselbe Ziel, ohne diesen Zähler zu erhöhen. |
| 44 und 48 | Die erlaubte Adresse .3 antwortet ohne neue Deny-Treffer. Beim gesperrten Ziel .33 muss die passende Regel der ACL 101 auf R2 die Anfragen zählen. |

Beispiel für Lab 29 mit fünf Testpaketen von H2 und vier von H1. Ein Verlauf von 45 auf 50 und dann wieder 50 passt. Dreimal 45 belegt keine neue Klassifizierung. Ein Anstieg auf 54 beim zweiten Test deutet auf eine zu breite Regel oder anderen Verkehr hin.

Für einen erwarteten Anstieg müssen mindestens so viele neue Pakete wie gesendete Anfragen sichtbar sein. Zählerdifferenzen sind ein Indiz in einem ruhigen Lab. Kopierte Konsolenausgaben lassen sich weder zeitlich authentifizieren noch einem einzelnen Datenstrom zweifelsfrei zuordnen. Nutze bei Zweifeln den Paketmitschnitt.

## Gleichwertige Lösungen

In den Tickets 44, 46 und 48 darf OSPF-Prozess 1 die Schnittstelle auch über eine passende `network`-Anweisung in Area 0 aktivieren. IP-Adressen und Routingtabellen bleiben Teil der Aufgabe. Widersprüchliche Area-Zuordnungen werden nicht als gleichwertig gewertet. In den ACLs akzeptiert die Prüfung unter anderem Hostadressen mit Wildcard 0.0.0.0 und die Portnamen www, domain, ssh, telnet und https für die entsprechenden Nummern. Die Reihenfolge über Permit- und Deny-Grenzen hinweg bleibt relevant.

## Aussagekraft

Die Bewertung erfasst die **48 nummerierten Hauptlabs**. Zusätzliche Topologievarianten, eigene Alternativlösungen, freie Begründungen und sämtliche Transferfragen haben keine pauschale automatische Freigabe. Die Prüfung für 01–19 und 23–36 leitet die Reparaturziele aus Basisdatei, Lösungskonfiguration und fehlerhafter Topologie ab. Sie prüft ausgewählte Betriebswerte separat. Ein auf einem anderen Image anders dargestellter Befehl, ein verschlüsselter Schlüssel oder eine gleichwertige Konfiguration kann als offen erscheinen. Auch eine volle Punktzahl ist kein vollständiger End-to-End-Test des Netzes.

### Tests für die Bewertung

Aus `Labs-Quelle` mit den oben genannten Paketen ausführen.

```text
python -m unittest discover -p "test_*.py"
```

Die Tests prüfen einzelne Fehler und Fehlerpaare. Bei den IOS-Labs bleiben dabei absichtlich auch intakte Betriebswerte stehen. So lässt sich erkennen, ob ein alter Zähler einen neuen Konfigurationsfehler verdecken könnte. Die Tests kombinieren Referenzkonfigurationen mit Beispielausgaben, setzen pro Gerät die defekte Variante wieder ein und prüfen fehlende, abgebrochene und fachlich falsche Ausgaben. Zehn Betriebsproben nutzen vorhandene [CML-Mitschnitte](Live-Pruefung/Funktionsproben.json). Lab 20 wird in einer temporären Kopie getestet. Die [früheren Live-Ergebnisse für 37–48](Pruefstrecke-Test.md) sind separat dokumentiert.
