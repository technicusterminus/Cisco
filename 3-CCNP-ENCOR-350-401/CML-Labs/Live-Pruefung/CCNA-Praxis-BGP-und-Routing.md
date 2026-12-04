# CCNA-Durchlauf im CML-Labor

## Lab 03 · eBGP-Best-Path

Am 3. Dezember 2026 wurden die vier IOSv-Router aus `topology.yaml` gestartet und die BGP-Sitzungen anhand der Linktabelle eingerichtet. Auf R1 war die statische Route für 203.0.113.0/24 bereits vorhanden, auf R4 die verbundene Route für 198.51.100.0/24.

**Erster Import.** R1 lernte das Internetpräfix von R2. Der Nachbar R3 blieb `Active`. R3 erreichte 10.13.0.1 mit 0/5 Pings. Die ARP-Einträge waren auf beiden Seiten `Incomplete`. Trotz `up/up` hatten R1 Gi0/1 und R3 Gi0/0 jeweils null empfangene Pakete. Die CML-Verkabelung entsprach dem Plan. Beim Neustart dieser Verbindung meldete der Controller `Link data not unique`. Ein zusätzlich angeschlossenes Portpaar blieb im laufenden IOSv `down/down`. Mit nur einem gültigen Pfad war hier kein Vergleich der Local Preference möglich.

**Folgerung für den Einstieg.** Die Aufgabe prüft jetzt alle vier direkten Nachbarn. So lässt sich bereits vor der Policy-Konfiguration unterscheiden, ob der zweite Pfad fehlt oder ob ein vorhandener Pfad die Auswahl verliert.

**Zweiter IOSv-Import.** Diesmal antworteten R3 und beide Providerlinks von R4 jeweils mit 3/3 Paketen. Dafür blieb der R1–R2-Ping bei 0/3. Ein dritter Versuch mit vier getrennten virtuellen Ethernet-Segmenten zeigte erneut einen ausgefallenen Link zu R2. Die Linkstörung wanderte zwischen den Importen. Eine Änderung an der fachlichen BGP-Topologie ließ sich daraus nicht ableiten.

**Vergleich mit vier IOL-XE-Routern 17.16.1a.** Eigene eBGP-Grundkonfiguration anhand der Aufgabenstellung, identische /30-Direktverbindungen und AS-Nummern. Alle vier Direktnachbarn antworteten jeweils mit 3/3. R1 prüfte `show ip bgp 198.51.100.0`, `show ip route 198.51.100.1` und den Ping von 203.0.113.10 zu 198.51.100.1.

| Zustand auf R1 | Gültige Pfade | Best Path und installierter Next Hop | Echo-Antworten |
|---|---:|---|---:|
| Beide Provider mit Local Preference 100 | 2 | R2, 10.12.0.2 | 3/3 |
| R2 mit 50, R3 mit 100 | 2 | R3, 10.13.0.2 | 3/3 |
| R2 mit 200, R3 mit 100 | 2 | R2, 10.12.0.2 | 3/3 |
| R1 schaltet das Interface zu R2 ab | 1 | R3, 10.13.0.2 | 3/3 |
| R1 aktiviert das Interface wieder | 2 | R2, 10.12.0.2 | 3/3 |

Die Ausgangspfade hatten je zwei AS-Hops. Der über R2 war seit 21:11:24 UTC bekannt, der über R3 seit 21:11:27 UTC. R2 gewann hier mit der höheren Router-ID. Nach dem Soft-In lieferte der erste Befehlsaufruf mitunter noch den alten Wert. Für die Tabelle wurde abgewartet, bis BGP-Attribut und installierte Route übereinstimmten. Der Ping belegt die Erreichbarkeit nach der Konvergenz. Ein kontinuierlicher Paketverlust während des Umschaltens wurde nicht gemessen.

**Ausgelieferte IOL-Dateien.** Der separate frische Import von `topology-iol.yaml` meldete auf R1 und R4 `% BGP not active`. Alle vier Direktnachbarn antworteten nach der ARP-Auflösung mit 3/3. Ein weiterer frischer Import von `topology-repair-iol.yaml` lieferte folgende Beobachtungen.

| Ticket | Befund und Gegenprobe im Reparaturimport |
|---|---|
| 1 · Nachbar-AS | R1 erwartete AS 65011, R2 meldete lokal 65010. R1 protokollierte `peer in wrong AS`. Nach Korrektur zeigte R1 für beide Nachbarn je ein empfangenes Präfix. |
| 4 · Internetpräfix | R4 hatte ein verbundenes /24, sein BGP-Netzwerkkommando suchte ein /25. Vor der Korrektur fehlte der BGP-Eintrag. Nach der Korrektur lernte R1 das /24 über beide Provider. |
| 5 · Kundenpräfix | R1 hatte nur das Null0-/25 und den lokalen /32-Endpunkt. Mit dem exakten Null0-/24 kündigte R1 das Kundenpräfix wieder an. R4 sah den Pfad `65010 65001` und erreichte 203.0.113.10 von 198.51.100.1 mit 3/3. |
| 2 · Importpolicy | Am R2-Nachbarn fehlte die eingehende Bindung der vorhandenen Route-Map. Bei 100/100 gewann hier R3. Nach der Bindung zeigte R1 R2 mit Local Preference 200 und installierte 10.12.0.2. |
| 3 · Transit | Bei abgeschaltetem R2–R4-Link lernte R2 das Internetpräfix von R1 mit `65001 65020 65100`. Nach Aktivierung des Exportfilters hatte R2 null verfügbare Pfade und keine Route zum Ziel. R1 behielt den Weg über R3 und kündigte an beide Provider ausschließlich 203.0.113.0/24 an. Anschließend wurde der Testlink aktiviert. |

## Lab 01 · OSPFv2

**Reparaturimport mit R2, R3 und dem gemeinsamen LAN-Switch.** R2 hatte auf Gi0/1 null Nachbarn. R3 zeigte Gi0/0 unter den passiven OSPF-Interfaces. Nach Freigabe des LAN-Interfaces ging R2 zunächst in `EXSTART/DR` und schließlich in `FULL/DR` mit Nachbar 3.3.3.3. Damit war Ticket 2 auf dem geprüften Segment reproduziert und behoben.

**Gegenprobe zur Präfixlänge.** Trotz der Interfaceadresse 10.1.16.1/24 meldete R3 für Lo10 den OSPF-Typ `LOOPBACK` und `stub Host`. R2 lernte vier /32-Routen für 10.1.16.1 bis 10.1.19.1. Nach Wechsel von Lo10 bis Lo13 auf den OSPF-Netzwerktyp Point-to-Point installierte R2 vier /24 über 10.1.234.3, jeweils mit Metrik 2. Die korrigierte Bauaufgabe unterscheidet Interface- und Ankündigungsmaske. Die Reparaturdatei enthält den live geprüften Netzwerktyp bereits auf allen vier Loops. Ticket 3 betrifft damit ausschließlich die fehlende Summarisierung am ABR. R1 und R4 waren in dieser Teilprüfung ausgeschaltet.

## Lab 04 · IP SLA und Tracking

**Ticket 3, R1 und R3 im Reparaturimport.** Die gespeicherte Konfiguration auf R1 enthielt die Echo-Operation für 10.0.13.2 über Gi0/2 mit fünf Sekunden Intervall, aber keinen Startzeitpunkt. Der Fehler ließ sich separat reproduzieren: Bei `Pending trigger` war Gi0/2 up/up, der manuelle Ping erreichte R3 mit 3/3 und Track 1 blieb `Down / Unknown`. Nach Start der bestehenden Operation meldete Track 1 `Up / OK`. Die Statistik zeigte drei erfolgreiche Messungen, null Fehler und zuletzt 2 ms.

Bei abgeschaltetem Gi0/2 meldete derselbe Track `Down / Timeout` und die SLA-Statistik drei Fehler. Das Interface wurde reaktiviert. Damit sind zwei Ursachen für einen Track im Zustand Down unterscheidbar. Die Paketwege von H1 und H2 waren außerhalb dieser Teilprüfung.

## Lab 07 · HSRP und VRRP

**Reparaturimport mit R1, R2, R3 und SW.** Die Switch-Trunks meldeten VLANs 10, 20 und 30 als forwarding. Beide Router zeigten für Gi0/0 und dessen Subinterfaces trotzdem `administratively down`, HSRP und VRRP meldeten `Init`. Die Importdatei enthielt auf den Elternports bereits `no shutdown`. Auf R1 stand in der vom IOSv-Start erzeugten Startup-Konfiguration dennoch `shutdown`. Nach Aktivierung beider Elternports ließen sich die eigentlichen Tickets beobachten. Der Reparaturauftrag beschreibt diese Transportprüfung jetzt auch auf der CML-Arbeitsfläche.

| Ticket | Beobachtung vor der Änderung | Gegenprobe |
|---|---|---|
| 1 · HSRP-VIP | Gruppe 10 nutzte auf R1 10.10.10.1 und auf R2 10.10.10.10. R2 protokollierte `%HSRP-4-DIFFVIP1` und erreichte trotz abweichender VIP den Zustand Standby. | Nach Angleichung zeigten beide dieselbe VIP. R1 war Active und erkannte R2 als Standby. |
| 2 · Tracking | Bei abgeschaltetem R1 Gi0/2 war Track 1 Down. Der Abzug von 5 ließ R1 mit 105 vor R2 mit 100. R1 blieb Active. | Mit Abzug 20 wurde R1 bei unverändertem Ausfall Standby mit 90. R2 übernahm mit 100. |
| 4 · Rückkehr | Nach Aktivierung von R1 Gi0/2 waren Track 1 Up und die Priorität wieder 110. R1 blieb ohne Preemption Standby. | Nach Aktivierung von Preemption wurde R1 Active mit 110 und R2 Standby mit 100. |
| 3 · VRRP | Beide Router waren Master derselben VIP 10.10.20.1. R1 nutzte Gruppe 20, R2 Gruppe 21. | Nach Zuordnung der VIP auf R2 zur bereits mit Priorität 110 konfigurierten Gruppe 20 war R2 Master und R1 Backup mit 100. |

Die Rollen wurden auf beiden Routern geprüft. GLBP-Lastverteilung und Paketverlust auf den Endgeräten waren außerhalb dieses Durchlaufs.

## Lab 09 · Statisches NAT

**Ticket 4, R1, ISP und SRV.** Die statische Übersetzung zeigte unter Inside global 203.0.113.10 und unter Inside local 172.16.0.11. Der ISP erhielt zunächst 0/3 Echo-Antworten. Nach dem Ping existierten auch dynamische ICMP-Einträge zu dieser statischen Zuordnung. Beim Entfernen fragte IOS, ob die zugehörigen Einträge ebenfalls gelöscht werden sollen. Nach Korrektur ausschließlich der internen Adresse auf 172.16.0.10 war der außen sichtbare Endpunkt weiterhin 203.0.113.10. Der erste Ping erreichte 2/3, die Wiederholung 3/3. Die gleichzeitig vorhandene TCP-Zuordnung für Port 8080 blieb bestehen. PAT für die beiden LAN-PCs war außerhalb dieser Teilprüfung.

## Lab 10 · Reihenfolge der WAN-ACL

**Ticket 1, R1 und ISP.** R1 pingte 8.8.8.8 mit Quelle 203.0.113.1. Die Serie lieferte 0/3, während der Trefferzähler der ersten Regel `5 deny ip any any log` von 20 auf 23 stieg. Nach Verschieben der abschließenden Sperre hinter die Ausnahmen erreichte derselbe Ping 3/3, und die Echo-Reply-Regel zeigte drei Treffer. Beim Gegenversuch vom ISP mit Quelle 8.8.8.8 zu 203.0.113.1 kamen 0/3 zurück. Jetzt zählte die abschließende Sperre genau drei Treffer.

Der Test belegt, warum ein Echo Request vom ISP kein geeigneter positiver Test für die spätere CoPP-Aufgabe ist. Er wird bereits von der WAN-ACL verworfen. Die Aufgabe benutzt dafür jetzt den LAN-Eingang. CoPP-Durchsatz, HTTP und die übrigen Reparaturtickets waren außerhalb dieser Teilprüfung.

## Lab 11 · Konsolenzugang und VTY-Timeout

**Ticket 4, R1 im Reparaturimport.** Die Konsole forderte sofort einen Benutzernamen. Das bestehende lokale Übungskonto `admin` führte zum Prompt `R1>`. Nach `enable` mit dem vorgesehenen Laborkennwort bestätigte `show privilege` Level 15. Die Zugangsdaten standen zuvor nicht im offenen Reparaturauftrag. Sie sind jetzt im README und in den Lab-Notizen verfügbar.

Auf VTY 0 zeigte `show line vty 0` unter Idle EXEC zunächst `never`. Nach Konfiguration auf VTY 0 bis 4 zeigte derselbe Befehl `00:05:00`. Geprüft wurde der wirksame Timer auf der virtuellen Leitung. Eine tatsächlich fünf Minuten untätige Fernsitzung und die drei übrigen AAA-Tickets wurden in diesem Durchlauf nicht geprüft.

## Lab 25 · EIGRP-Nachbarschaft und Stub-Ankündigung

**Tickets 3 und 5, R2 und R4.** Auf beiden Seiten war der /30-Link aktiv. R4 erreichte 10.0.24.1 bereits vor der Korrektur, aber `show ip protocols` meldete auf R2 AS 100 und auf R4 AS 101. Nach Angleichung an AS 100 sah R2 den Nachbarn 10.0.24.2. Das entfernte Ziel 192.168.4.1 fehlte weiter. Die Detailansicht erklärte die Trennung zwischen Sitzungs- und Routenfehler mit `Receive-Only Peer Advertising (No) Routes`.

Nach Umstellung auf `eigrp stub connected` meldete R2 den Nachbarn als `Stub Peer Advertising (CONNECTED) Routes` und installierte 192.168.4.0/24 über 10.0.24.2, Distanz 90, Metrik 130816. Der Ping mit Quelle 10.0.24.1 erreichte 192.168.4.1 mit 3/3. Die Pfade von R1 und R3 waren außerhalb dieser Teilprüfung.

## Lab 26 · Provider-Nachbarschaft am iBGP-Rand

**Ticket 5, R3 und ISP2.** R3 erreichte 192.0.2.6 über den direkt angeschlossenen /30-Link, aber die Sitzung blieb in Idle. R3 erwartete für ISP2 AS 65201 und protokollierte `peer in wrong AS`. ISP2 meldete lokal AS 65200. Nach Korrektur der Nachbar-AS zeigte R3 zunächst eine etablierte Sitzung mit null empfangenen Präfixen. Erst nach Konvergenz standen dort zwei Präfixe. Für 198.18.0.0/24 zeigte R3 den externen Best Path über 192.0.2.6, AS-Pfad 65200. Die Routing-Tabelle bestätigte den Next Hop, und der Ping von 192.0.2.5 zu 198.18.0.1 erreichte 3/3.

Diese Teilprüfung erfasst die eBGP-Strecke zum Provider. Route Reflection, Communities und die übrigen Tickets erfordern weitere Geräte.
