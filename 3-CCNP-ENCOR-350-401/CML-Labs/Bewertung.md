# Automatische Bewertung für ENCOR 01–48

[Prüfprotokoll für alle 48 Labs mit Vorher- und Nachher-Werten](Live-Pruefung/Bewertung-48.md) · [Gezielte Gegenproben für die 47 Labs neben Lab 18](Live-Pruefung/Gegenproben-47.md)

**Vor der Abgabe** prüfe auch, ob die bisher funktionierenden Teile erhalten geblieben sind. Die Bewertung zählt ausgewählte Abhängigkeiten zum Sollzustand des jeweiligen Geräts. Die Punktzahl pro Lab bleibt gleich.

- In Lab 01 zählt für die nächste Wahl die Reihenfolge der OSPF-Prioritäten. Prüfe die tatsächlich gewählten DR- und BDR-Rollen separat auf R2.
- In Lab 03 muss R1 für `198.51.100.0/24` zwei gültige Pfade sehen. Suche in `show ip bgp 198.51.100.0` den Pfad über `10.12.0.2`. Nach dem Soft-In müssen `localpref 200` und `best` bei diesem Pfad stehen. Die Pfadnummer kann wechseln.
- In Lab 14 muss auf beiden CEs das IPsec-Profil existieren, bevor du es an Tunnel0 bindest. Prüfe die Bindung in der laufenden Konfiguration und kontrolliere die Zähler mit frischem Testverkehr.
- In Lab 17 prüfe die Eingangs-Policy auch dann, wenn die VOICE-Zähler bereits gestiegen sind. Vergleiche die Pakete von H1 und H3 wie in der Aufgabe beschrieben.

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
| 21–22 | Nach dem Lesen je Fall eine Entscheidung treffen | 10 Architektur- bzw. 8 Sicherheitsentscheidungen |
| 37, 44–48 | Je Gerät den gesamten Block **mit Befehlen und Prompts** einfügen, dann `DONE` | [IOS-Tickets mit Gegenproben](Pruefstrecke.md) |
| 38–39 | In CML auf OPS `python3 /opt/lab.py` | SNMP-Abfragen bzw. NETCONF-Änderung und Rücklesekontrolle |
| 40–43 | Alle vier Ansichten lesen und die vier Entscheidungen abgeben | Diagnose, Eingriff, Nachweis und Gegenprobe an simulierten Daten |

## Erste Abgabe mit Lab 01

1. Bearbeite das Hauptlab in CML. Du kannst vom Aufbau oder von der Reparatur starten. Stelle für die Messung den regulären Sollzustand nach den Experimenten wieder her.
2. Gib auf den angeforderten Geräten `enable` und `terminal length 0` ein. Für NX-OS genügt der privilegierte Prompt. Warte auf stabile Nachbarschaften.
3. Wenn der Prüfer `R1# show running-config` anzeigt, führe den Befehl auf R1 aus. Füge die gesamte Ausgabe mit Hostname bis einschließlich `end` ein. Drücke Enter und schreibe `DONE` auf eine eigene Zeile. NX-OS benötigt kein abschließendes `end`.
4. Folge den weiteren Aufforderungen. Eine vollständige Konfiguration bringt einen Erfassungspunkt. Für den Sollzustand und die Betriebsprüfungen gibt es eigene Punkte. Nur volle Punktzahl besteht.
5. Bei **OFFEN** erst den betreffenden Befund prüfen, nach der Änderung alle Ausgaben frisch erfassen. Ein alter erfolgreicher Messwert passt möglicherweise nicht mehr zur Konfiguration.

Die Prüfung liest ausschließlich deine Eingaben und lokale Labdateien. Sie meldet sich nicht am Controller an, schreibt keine Konfiguration und speichert keine Mitschnitte. Nutze ausschließlich das isolierte Übungsnetz. Die Konsole kann Laborpasswörter im Scrollback behalten. Teile keine vollständigen Mitschnitte.

## Vor der Messung

- **01–07 und 23–31** · Nach Routing-, STP- und FHRP-Änderungen die Konvergenz abwarten. Bei 29 zuerst den H2-Verkehr für PBR erzeugen. Für 31 gehört VLAN 40 zur abgeschlossenen IST-Übung.
- **07** · Prüfe auf R1 und R2 den Zustand von Gi0/0. Aktiviere das physische Interface bei `administratively down`. Warte auf R1 bei `show standby brief`, bis neben `Active local` die Adresse von R2 als Standby erscheint. `unknown` belegt keine Redundanz.
- **08 und 23** · Prüfe die Synchronisierung zuerst an der Quelle, dann auf jedem Client. Auch mit korrekter Referenz und Stratum kann während der Driftmessung (`FREQ`) noch `Clock is unsynchronized` erscheinen. Das kann pro Stufe mehrere Minuten dauern. Erst bei `Clock is synchronized` erneut bewerten.
- **12** · Auf R2 müssen alle drei PIM-Nachbarn sichtbar sein. Vergleiche die Adressen mit den drei Verbindungen im Netzplan.
- **09–16** · ARP vor dem gemessenen Ping aufwärmen. Für 14 Nutzverkehr durch den Tunnel erzeugen. Für 15 und 16 beide Endpunkte starten. Die einzelne VXLAN-Diagnose ohne zweiten Leaf genügt für den praktischen Nachweis nicht.
- **17–19** · In 17 auf H1 und H3 jeweils `ping 10.0.20.10 repeat 5 timeout 1 tos 184` ausführen. Im WAN-Ausgang muss VOICE Pakete zählen. Die Gegenprobe für die Gastmarkierung bleibt eine separate Paketmessung. In [Lab 18](18-NetFlow-SPAN/README.md) auf H1 den Server 10.20.20.10 anpingen. Sichere sofort den vollständigen Cache mit ICMP-Einträgen für Hin- und Rückweg zwischen H1 und SRV. Die zwei Spiegelungsfragen beziehen sich auf die Papieraufgabe des Basislabs. In 19 den HTTP-Status des vorinstallierten Clients einfügen.
- **18B** · Sichere vier Konsolenblöcke aus der [RSPAN-Praxis](18-NetFlow-SPAN/Spiegelung/README.md). Mit `python Labs-Quelle/abnahme.py 18 --rspan` prüfst du diese sieben Punkte separat.
- **18C** · Sichere drei Konsolenblöcke aus der [ERSPAN-Praxis](18-NetFlow-SPAN/ERSPAN/README.md). Mit `python Labs-Quelle/abnahme.py 18 --erspan` prüfst du diese sieben Punkte separat. Für 19/19 in Lab 18 brauchst du das Grundlab und beide Praxisteile.
- **20** · Übungen 02–04, 06 und 07 in ihren Arbeitsdateien bearbeiten. Der Prüfer führt den lokalen Python-Code samt Tests aus. Die REST-Tests starten einen lokalen Mock-Server. Für das Playbook VLAN 10 mit Namen USERS und den Trunk auf GigabitEthernet0/1 beibehalten. Bei Vorhersagen zählen auch Leerzeichen.
- **32–36** · In 32 die SSM-Quelle senden lassen und den Empfänger anmelden. In 33 muss die unbenutzte Vergleichsadresse frei bleiben. In 35 den ersten vollständigen Messlauf abwarten. In 36 die Applets vor der Prüfung registrieren.

## Aussagekraft

Die Bewertung erfasst die **48 nummerierten Hauptlabs**. Zusätzliche Topologievarianten, eigene Alternativlösungen, freie Begründungen und sämtliche Transferfragen haben keine pauschale automatische Freigabe. Die Prüfung für 01–19 und 23–36 leitet die Reparaturziele aus Basisdatei, Lösungskonfiguration und fehlerhafter Topologie ab. Sie prüft ausgewählte Betriebswerte separat. Ein auf einem anderen Image anders dargestellter Befehl, ein verschlüsselter Schlüssel oder eine gleichwertige Konfiguration kann als offen erscheinen. Auch eine volle Punktzahl ist kein vollständiger End-to-End-Test des Netzes.

### Tests für die Bewertung

Aus `Labs-Quelle` mit den oben genannten Paketen ausführen.

```text
python -m unittest test_abnahme test_rspan test_erspan test_mixed_cases test_monitor_cases test_fallkonsole
```

Die Tests kombinieren Referenzkonfigurationen mit Beispielausgaben, setzen pro Gerät die defekte Variante wieder ein und prüfen fehlende, abgebrochene und fachlich falsche Ausgaben. Zehn Betriebsproben nutzen vorhandene [CML-Mitschnitte](Live-Pruefung/Funktionsproben.json). Lab 20 wird in einer temporären Kopie getestet. Die [früheren Live-Ergebnisse für 37–48](Pruefstrecke-Test.md) sind separat dokumentiert.
