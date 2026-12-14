# ENCOR · Prüfungen auf CML

[Aktuelle Zusatztests für sieben ENCOR-Ziele](../Praxischeck.md) · Die folgenden älteren Importzahlen beziehen sich auf den damaligen Bestand.

## Ticketprüfung vom 13. und 14. Dezember 2026

Für einen eigenen Versuch öffne zuerst [die Diagnoseaufträge](../DIAGNOSE.md). Die folgenden Berichte enthalten Fehlerursachen und Eingriffe. Die frühere Stichprobe überschneidet sich mit diesem Durchgang und wird nicht addiert.

| Prüfbericht | Praktische Tickets |
|---|---:|
| [01–12 und 14–19](Tickets-01-19.md) | 72 |
| [13 · VRF-Lite](Tickets-13.md) | 4 |
| [23 und 24 · Abschlussfälle](Tickets-23-24.md) | 19 |
| [25–36 · Vertiefung](Tickets-25-36.md) | 62 |

Gezählt wird jede Kombination aus Lab und Ticket einmal. Lab 18 enthält zusätzlich zwei Papierfälle. Für die Diagnose wurden die Aufgaben und die laufenden Geräte verwendet. Die Berichte unterscheiden Originalplattformen, temporäre Varianten, Teilaufbauten und Gegenproben. Die Zusatzläufe mit IOSv in 12, 13 und 19 sowie die Paketmitschnitte in 17 stehen bei den jeweiligen Tickets. Eine Änderung an der laufenden Konfiguration belegt ihre Wirkung auf dem jeweiligen Gerät. Ein Dateiimport allein belegt weder den Start aller Knoten noch die Konvergenz.

Im aktuellen Durchgang wurden alle 80 YAML-Dateien einzeln als temporäre Kopien auf dem Controller importiert. Die Anzahlen von Knoten und Links sowie der vollständige Inhalt der Lab-Notizen stimmten bei jedem Vergleich. Die Importkopien wurden danach entfernt.

## Frühere Stichprobe vom 13. Dezember 2026

Starte für den eigenen Versuch mit der [ersten Messung im jeweiligen Lab](../DIAGNOSE.md). Die folgenden Prüfberichte verraten Fehlerursachen. Vergleiche nach deinem Versuch zuerst die beobachteten Zustände und anschließend die Korrekturen.

- [Labs 01–11 · Routing, Switching und Management](Blindtest-01-11.md)
- [Labs 12–19, 23 und 24 · Multicast, Overlays, QoS und Abschlussfälle](Blindtest-12-24.md)
- [Lab 14 · Nachtest aller fünf Tickets mit aktivem IPsec-Profil](14-GRE-IPsec-Nachtest.md)
- [Labs 25–36 · Vertiefung und Fehlersuche](Blindtest-25-36.md)

Für jedes der 33 nummerierten Reparaturlabs wurde mindestens ein Diagnoseweg auf laufenden Geräten mit einem Eingriff und einer Gegenprobe geprüft. Die Prüfungen beziehen sich auf einzelne Tickets im gemeinsamen Reparaturstand. In Lab 16 lief nur LEAF2. Die zuvor sichtbare Auflösung eines separaten Falls schränkt dort den Blindversuch ein. Für lokale Messungen liefen teilweise nur die betroffenen Geräte und ihre direkten Gegenstellen. Bei solchen Teilaufbauten lassen sich fehlende Routen zu ausgeschalteten Geräten und ausbleibender Verkehr aus diesen Netzen nur im vollständigen Aufbau beurteilen.

### Was wurde zusätzlich geprüft?

Alle 74 YAML-Topologien ließen sich einzeln in CML importieren. Bei jeder Kopie stimmten Anzahl der Knoten, Anzahl der Verbindungen und der vollständige Text der Lab-Notizen nach dem Import mit der Datei überein. Das prüft die Übernahme in CML. Die tatsächlichen Konsolentests und ihre Grenzen stehen pro Lab in den drei Berichten.

Die Gerätekonfigurationen änderten sich nur in zwei Reparaturdateien. Lab 09 setzt `overload` ausdrücklich, wie IOSv es schon im ersten Lauf aktivierte. In Lab 14 steht das IPsec-Profil vor der Tunnelbindung. Importiere diese beiden Reparaturdateien für einen neuen Versuch frisch. Bestehende CML-Kopien behalten ihren eigenen Zustand.

## Durchläufe aus CCNA-Sicht am 3. Dezember 2026

Die Durchläufe beginnen mit der Aufgabenstellung und einem frischen Import. Die Befunde enthalten die beobachteten Ursachen und eignen sich zum Vergleich nach dem eigenen Versuch.

Der Controller importierte alle 74 Topologien einschließlich der beiden IOL-Varianten von Lab 03. Bei jeder Datei wurden die vollständigen Lab-Notizen sowie die Anzahl der Knoten und Links mit der importierten Topologie verglichen. Die folgenden Berichte nennen die zusätzlich auf laufenden Geräten geprüften Fälle.

In 32 der 33 nummerierten CML-Labs wurde mindestens ein Diagnoseweg auf laufenden Geräten geprüft. Die einzelnen Berichte geben an, welche Tickets und Geräte beteiligt waren. Bei Lab 16 blieb bereits der Einzelstart eines NX-OS-Leafs in der Warteschlange. Die Pakete 20–22 enthalten lokale Programmierübungen und Fallstudien.

- [OSPFv3 am Area Border Router – Routen, LSDB und Erreichbarkeit in fünf Zuständen](OSPFv3-CCNA-Durchlauf.md)
- [NTP, Syslog und SNMPv3 – Zeitquelle, Schlüsselgegenprobe und lokale Geräteanzeigen](08-Management.md)
- [Labs 01, 03, 04, 07, 09–11, 25 und 26 – Routing, Gateway-Redundanz, ACL und Gerätezugang](CCNA-Praxis-BGP-und-Routing.md)
- [Diagnosewege in den Vertiefungslabs 27 bis 36](CCNA-Diagnose-27-36.md)
- [Labs 02, 05 und 06 sowie Routing Assurance und ACL-Werkstatt](CCNA-Zusatzfaelle.md)
- [Labs 12–19, 23 und 24 – QoS, Overlays, Management und Capstones](CCNA-Praxis-12-bis-24.md)

## Live-Prüfung am 2. Dezember 2026

CML 2.9.1+build.7. Die Import- und Geräteprüfungen begannen auf Stand `d6e7e6a`. Nach den Exportkorrekturen in `3d17364` nahm der Controller alle **72 von 72 YAML-Dateien** an und übernahm alle vorgegebenen Startkonfigurationen.

## Import

Im ersten Durchlauf akzeptierte CML 48 Dateien. Bei 24 Dateien überschritt der Lab-Titel die Grenze von 64 Zeichen. Nach Kürzung allein des Titels ließen sich die 24 importieren. Bei allen 72 Dateien stimmten die importierten Kabelenden bis auf die Geräteschnittstelle mit dem YAML überein. In beiden Varianten von Lab 19 ersetzte CML die CSR-Konfiguration zunächst durch seine Standarddatei. Mit dem Dateinamen `iosxe_config.txt` übernahm es den vollständigen Inhalt. [Vergleich vor und nach der Korrektur](Importvergleich.json)

## Paket- und Routingnachweise

- **QoS, Lab 17.** H1 und H3 sendeten je fünf ICMP Echo Requests mit DSCP 46. Vor R1 zeigten die Mitschnitte zehn Pakete mit DSCP 46. Nach R1 trugen die fünf H1-Pakete weiterhin DSCP 46, die fünf H3-Pakete DSCP 0. [Paketbefunde](QoS-Paketprobe.json)
- **OSPFv3, Zusatzlab 02.** Die IPv6-Adressen waren nach dem Boot vorhanden, die Transitports administrativ down. Nach `no shutdown` auf beiden Seiten lernte R1 drei /128. Die Range ersetzte ::10 und ::11 durch ein /127. Der Area-Filter entfernte nur dieses /127. Beide Ziele beantworteten dann 0/2 Pings, das Kontrollziel ::12 beantwortete 2/2. Nach Rücknahme erschienen erst das Aggregat, dann die Einzelrouten wieder. [Startbefund](OSPFv3-Start.json) · [RIB, LSDB, Nachbarn und Pings](OSPFv3-Gegenproben.json)
- **Lab 20, lokale Übungen.** Mit den Musterlösungen bestanden 19 Unit-Tests für JSON/XML, REST gegen die lokale Mock-API und die Python-Fehleraufgaben. Jinja2 erzeugte den erwarteten Text. Der Playbook-Prüfer akzeptierte die korrigierte YAML-Datei.

## Geräteproben je Starttopologie

Die Tabelle umfasst 36 Startstände einschließlich ACL-Werkstatt und OSPFv3-Zusatzlab. Bei Übungen mit Musterlösung wurde sie für die jeweilige Probe zur Basiskonfiguration hinzugefügt. Bei ursprünglich überlangen Titeln stammen die CLI-Befunde aus Kopien mit gekürztem Titel. „Bestätigt“ bezieht sich auf das jeweils abgefragte Merkmal. Reparatur- und Transferdateien wurden auf Import geprüft; die einzelnen Störungstickets benötigen eigene Durchläufe. [Befehle, Prüfmuster und Geräteausgaben](Funktionsproben.json)

| Lab | Ergebnis der Geräteprobe | Beobachtung |
|---|---|---|
| 01-OSPFv2-Multiarea/topology.yaml | bestätigt | R1 lernte 10.1.16.0/22 als O IA. |
| 02-EIGRP-OSPFv3/ospfv3-abr.yaml | Nach Portaktivierung bestätigt | Im Ausgangszustand kein Nachbar. Nach Aktivierung der Transitports bestanden alle fünf Zustandsproben. |
| 02-EIGRP-OSPFv3/topology.yaml | bestätigt | R1 lernte 10.3.0.0/22 per EIGRP. |
| 03-eBGP-Policy/topology.yaml | bestätigt | Beide eBGP-Sitzungen waren Established. Bei der Abfrage meldeten beide null empfangene Präfixe. |
| 04-PBR-IPSLA/topology.yaml | bestätigt | R1 meldete für Track 1 Reachability Up. |
| 05-VLAN-Trunk-EtherChannel/topology.yaml | bestätigt | Auf SW1 liefen Po1 mit LACP und Po2 mit PAgP, beide mit je zwei gebündelten Ports. |
| 06-STP-MST-Schutz/topology.yaml | bestätigt | MST-Instanz 0 war auf SW1 sichtbar. |
| 07-FHRP-HSRP-VRRP-GLBP/topology.yaml | Sollbefund ausgeblieben | HSRP-Gruppe 10 auf R1 blieb in Init. Active und Standby waren unknown. |
| 08-NTP-Syslog-SNMP/topology.yaml | Sollbefund ausgeblieben | R2 meldete im Prüfzeitfenster unsynchronized, Stratum 16. |
| 09-NAT-PAT/topology.yaml | bestätigt | Die statische NAT-Abbildung war in der Übersetzungstabelle sichtbar. |
| 10-ACL-CoPP/ACL-Werkstatt/topology.yaml | bestätigt | PC1 erreichte 172.16.0.10 im Ausgangszustand. |
| 10-ACL-CoPP/topology.yaml | bestätigt | Auf R1 war OUTSIDE-IN als Eingangs-ACL an Gi0/1 gebunden. |
| 11-Zugriff-AAA/topology.yaml | offen | CML meldete die Geräte als gebootet. Die authentifizierte CLI-Abnahme konnte nicht abgeschlossen werden. |
| 12-Multicast-PIM/topology.yaml | bestätigt | R2 sah PIM-Nachbarn auf Gi0/0 und Gi0/1. |
| 13-VRF-Lite/topology.yaml | Sollbefund ausgeblieben | Auf R1 fehlte in VRF RED die erwartete OSPF-Route 192.168.2.0/24. |
| 14-GRE-IPsec/topology.yaml | bestätigt | Auf CE1 war der OSPF-Nachbar über Tunnel0 FULL. |
| 15-LISP/topology.yaml | Teilbefund | MSMR meldete SITE2 registriert, SITE1 stand zum Zeitpunkt der Abfrage auf never. |
| 16-VXLAN/topology.yaml | offen | Die zwei NX-OSv-Nodes verlangen mit den Controller-Standardwerten zusammen 24 GiB RAM. Der Host hatte insgesamt rund 16,7 GiB. Keine Laufzeitprobe. |
| 17-QoS-MQC/topology.yaml | bestätigt | WAN-Policy an Gi0/1 aktiv. Die separate Paketprobe belegte die selektive Neumarkierung. |
| 18-NetFlow-SPAN/topology.yaml | bestätigt | Auf SW1 waren SPAN-Quellports sichtbar. |
| 19-Programmierbarkeit-EEM/topology.yaml | offen | Übernahme der korrigierten CSR-Konfiguration verifiziert. Keine abgeschlossene EEM-/RESTCONF-Abnahme. |
| 23-Capstone-Campus-Edge-Troubleshooting/topology.yaml | bestätigt | SW1 zeigte einen aktiven Layer-2-Port-Channel Po1. |
| 24-Capstone-WAN-Overlay-Troubleshooting/topology.yaml | bestätigt | R1 hatte das BGP-Präfix 203.0.113.0/30. |
| 25-EIGRP-Klassisch-Summary-Stub/topology.yaml | bestätigt | EIGRP-Nachbarn waren auf R1 sichtbar. |
| 26-iBGP-RouteReflector-Communities/topology.yaml | Teilbefund | Ein iBGP-Client Established, der zweite Idle. Die Community-Weitergabe ist damit offen. |
| 27-Redistribution-Routenfilter/topology.yaml | bestätigt | R1 meldete für 10.4.0.0 den externen OSPF-Routentyp 2. |
| 28-OSPF-Areatypen-Summary-Auth/topology.yaml | bestätigt | R3 hatte die OSPF-Inter-Area-Default-Route. |
| 29-PBR-Quelle-Anwendung/topology.yaml | bestätigt | R1 zeigte Sequenz 10 der Route-Map PBR. |
| 30-Capstone-Routing-Troubleshooting/topology.yaml | bestätigt | eBGP-Sitzung zum ISP Established, beim Auslesen null empfangene Präfixe. |
| 31-MST-Regionen-PVST-Interop/topology.yaml | bestätigt | DS1 lieferte einen MST-Digest für CAMPUS, Revision 1. Vergleich zwischen allen Switches offen. |
| 32-Multicast-SSM-Bidir-MSDP/topology.yaml | bestätigt | MSDP-Peerstatus auf R2 abgefragt. |
| 33-Diagnose-Ping-Traceroute-Debug/topology.yaml | bestätigt | Das Prüfmuster für Debugging im Logging-Puffer wurde auf R1 erreicht. |
| 34-OSPF-Filter-Netztyp-MTU/topology.yaml | bestätigt | R1 lernte das Aggregat 10.1.16.0/23 als O IA. |
| 35-IPSLA-Tracking-Jitter/topology.yaml | bestätigt | Rückgabecode der IP-SLA-Operation auf R1 geprüft. |
| 36-EEM-Applets/topology.yaml | bestätigt | Registrierte EEM-Applets auf R1 geprüft. |
| Routing-Assurance/topology.yaml | bestätigt | PROBE hatte zwei FULL-Nachbarschaften zur EDGE-Router-ID. |

Die offenen oder teilweise bestätigten Zustände sind Beobachtungen aus dem jeweiligen Prüfzeitfenster. Ein einzelner `show`-Befehl weist nur die darin sichtbaren Nachbarn, Routen, Policies oder Zähler nach.
