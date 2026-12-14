# Live-Prüfung der Reparaturtickets 25 bis 36

Die Diagnose beginnt jeweils mit dem gemeinsamen Fehlerstand in CML. Korrekturen bleiben für Folgetests aktiv. Die Reihenfolge der Zeilen entspricht dem Prüfablauf, soweit Abhängigkeiten bestehen. Bei Abweichungen beschreibt die Tabelle den beobachteten Zustand. Die Tabellen enthalten Lösungshinweise.

Die Plattform steht bei jedem Lab. Bei IOL-XE und IOL-L2-XE wurden die Gerätemodelle und Schnittstellennamen für den Test angepasst. Diese Durchläufe belegen das Verhalten der Varianten. Ersatzfehler wurden an der CLI erprobt und anschließend in die Reparaturdateien übernommen. Ein erneuter Komplettdurchlauf der geänderten Dateien auf IOSv und IOSvL2 ist damit noch offen.

## Lab 25 · IOSv

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | R1 meldete im Paketdebug „authentication mismatch“ für 10.0.12.2. | Schlüssel auf R2 angeglichen, R1 sah 10.0.12.2. |
| 2 | R3 ohne Nachbarn, K2 = 1. K-Wert-Meldung auf R1 und R3, auf R2 fehlte sie. | K2 zurückgesetzt, R3 sah 10.0.13.1. |
| 3 | R4 in AS 101 ohne Nachbarn. | Prozess mit gleichen Netzen in AS 100 angelegt, R2 sah 10.0.24.2. |
| 6 | R2 hatte nur R1 und R4 als Nachbarn. | Gi0/1 aktiviert im EIGRP-Prozess, dritter Nachbar 10.0.23.2. |
| 5 | R2 meldete Receive-Only, R1 ohne Route zu 192.168.4.1, 0/2. | Stub auf connected umgestellt, R2 meldete CONNECTED, R1 erreichte das Ziel 5/5. |
| 4 | R3 lernte /22 über R2, /23 und zwei /24 direkt über R1. Kein Umweg für 172.16.2.1. | Summary auf R1 Gi0/1 auf /22 korrigiert. Ein Successor über 10.0.13.1, FD 130816. Die RD über R2 war ebenfalls 130816, damit kein Feasible Successor. |

## Lab 26 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 6 | R1 und R3 erreichten 10.255.0.2 von Loopback0 jeweils 0/2. | R2-Loopback in OSPF aufgenommen. Beide 2/2, R1 erhielt zwei Präfixe von R2. |
| 1 | R1 erreichte 10.255.0.3 mit 2/2, BGP blieb Idle. | Auf beiden Seiten Loopback0 als Quelle gesetzt. R1 sah bei R3 die Zahl 0. |
| 5 | R3 meldete „peer in wrong AS“, zeitweise Closing. | Partner-AS von 65201 auf 65200 geändert, Sitzung stand, 198.18.0.0 über 192.0.2.6. |
| 2 | Auf R1 war 192.0.2.2 inaccessible, R3 fehlte 198.51.100.0/24. | next-hop-self auf R2 und Soft Refresh. R3 lernte das Netz über 10.255.0.2. |
| 3 | Für 203.0.113.1 zeigte CEF auf R3 192.0.2.6. | Local Preference bei R2 von 50 auf 200 gesetzt und eingehend aktualisiert. Nach Konvergenz zeigte CEF auf R3 10.0.13.1 und auf R1 10.0.12.2. |
| 4 | Community 65001:100 für 198.51.100.0 auf R1, kein Treffer auf R3. | send-community vom RR zu R3 ergänzt. Nach ausgehendem Refresh und Konvergenz zeigte R3 beide ISP1-Präfixe mit Community. |

## Lab 27 · IOSv

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | R4 hatte keinen Weg zu 10.1.0.0/24, R2 eine OSPF-Route mit Metrik 2. | Seed-Metrik ergänzt. R4 lernte D EX über 10.0.24.1, Metrik 281856, Tag 1. |
| 5 | R4 hatte nur einen Nachbarn. | 10.0.34.0/30 in EIGRP aufgenommen, zweiter Nachbar 10.0.34.1. |
| 4 | R1 lernte 10.4.1.0/24 über R2. | LOCAL-ONLY auf R2 von 10.4.2.0/24 auf 10.4.1.0/24 geändert. R1 meldete „Subnet not in table“. |
| 3 | R3 lernte 10.1.0.0/24 mit Tag 1 und erzeugte eine eigene Typ-5-LSA mit Tag 2. R1 hatte das Netz direkt angeschlossen. | Deny-Regel in E2O von Tag 9 auf 1 umgestellt und Redistribution aktualisiert. Die externe LSA verschwand. Die Aufgabe verwendet nun die LSDB als Beleg. |
| 6 | R1 erreichte 10.0.13.2 mit 4/5, aber Area 0 traf auf Area 1. | Transit auf R3 in Area 0 gelegt. R1 sah R2 und R3 FULL sowie 10.255.0.3/32 über 10.0.13.2. |
| 2 | IOSv ergänzte subnets automatisch. Ersatzfehler per CLI getestet. Mit Metrik 10 gewann auf R1 für 10.4.0.0/24 der Pfad über R3. | R3 wieder auf Metrik 100 gesetzt. Beide LSAs in der LSDB, R1 wählte R2 mit Metrik 20 und Tag 2. Der Ersatzfehler steht im Reparaturlab. |

## Lab 28 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | Area 1 war auf R2 Stub und auf R3 normal. | R3 auf Stub gesetzt. R2 sah 192.168.3.1 FULL und 192.168.1.0/24 über 10.0.23.2. |
| 3 | Kein Nachbar, verschiedene MD5-Schlüssel. | Schlüssel auf R1 angeglichen, R2 FULL. |
| 5 | R4 hatte den Transit passiv. | Transit aktiviert, R4 sah 10.255.0.2 FULL. |
| 2 | R1 lernte vier /24 aus Area 1. | Range auf /22 erweitert, nur noch 192.168.0.0/22. |
| 6 | R3 hatte neben der Default sechs O-IA-Netze. | no-summary am ABR gesetzt, nur noch O*IA über 10.0.23.1. |
| 4 | Ohne explizites subnets war Typ 7 bereits vorhanden. Als Ersatz die Redistribution auf R4 entfernt. Typ 7 und die externe Route auf R1 verschwanden. | Redistribution statischer Subnetze wieder aktiviert. Typ 7 auf R4, O E2 mit Metrik 20 auf R1. Ersatzfehler per CLI geprüft und ins Reparaturlab übernommen. |

## Lab 29 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | Keine Policy auf R1. In der Gegenprobe ohne Policy lief H2 über 10.0.12.2. | PBR auf Ethernet0/2 aktiviert. Nach den weiteren Korrekturen lief H2 über 10.0.13.2, H1 über 10.0.12.2. Ein Verbindungsversuch auf Port 80 zählte ein Paket in Sequenz 20. |
| 2 | ACL für 10.1.0.21, keine Treffer. | Quelle auf 10.1.0.12 korrigiert. Die ACL zählte zehn Treffer. |
| 4 | Trotz ACL-Treffern blieb die deny-Sequenz bei null Paketen. | Sequenz 10 als permit mit gleichem Match und Next Hop neu angelegt, fünf Pakete gezählt. |
| 3 | H2 lief trotz Treffern über 10.0.12.2. | Next Hop von 10.0.31.2 auf 10.0.13.2 geändert. Traceroute erreichte R3 mit !H. |
| 5 | Ab 10.0.34.1 erreichte R3 den Nachbarn mit 4/5, den Server mit 0/2. Keine Route zum Server. | /32 über 10.0.34.2 ergänzt, beide Pings 5/5. H2 erreichte 192.0.2.44 mit 2/2 und Traceroute über R3 bis 10.0.34.2. |

## Lab 30 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | R1 erwartete AS 65010, ISP verwendete 65000. BGP Idle, keine Default. | Peer-AS korrigiert. Zwei Präfixe, Default und 203.0.113.0/24. Ping ab 198.51.100.1 erfolgreich 2/2. |
| 3 | R2 hatte Area 1 normal, R3 Stub und keinen Nachbarn. | R2 auf Stub gestellt. R3 sah R2 FULL und O*IA über 10.0.23.1. |
| 2 | R2 hatte keine OSPF-Default. | default-information originate auf R1 ergänzt. R2 erhielt O*E2 über 10.0.12.1. |
| 4 | Mit redistribute eigrp 100 ohne subnets entstand bereits O E2. Für den Ersatzfehler Redistribution entfernt. R1 meldete „Network not in table“. | Mit subnets wieder aktiviert. Typ 5 für 172.20.4.0 von 10.255.0.2 auf R1, keine solche LSA auf R3. Ersatzfehler im Reparaturlab übernommen. |
| 7 | R1 fehlte 192.168.3.0/24, Ping ab R3-Lo10 0/2. | Lo10 in Area 1 aufgenommen. R1 lernte O IA und Ping ab R3-Lo10 3/3. |
| 5 | R4 trotz Nachbar 10.0.24.1 ohne D EX. | Seed-Metrik auf R2 gesetzt. R4 lernte unter anderem 10.0.12.0/30 und 10.255.0.3/32 über 10.0.24.1. |
| 6 | R4 hatte die Default über Loopback10. Erster Hop war 172.20.4.1, Ping ab Lo10 0/2. | Default über 10.0.24.1 eingerichtet. Ping ab Lo10 3/3. |
| 8 | R2-Lo0 0/2, Traceroute nur bis 10.0.12.1. Auf ISP fehlte der Rückweg. | Next Hop der Rückroute für 10.0.0.0/8 auf 198.51.100.1 gesetzt. Ping ab R2-Lo0 3/3. |

## Lab 31 · IOL-L2-XE und IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | Bei gleichem Digest hatte AS2 Revision 2, beide Uplinks Bound(RSTP) und die regionale Root lokal. | Revision 1 gesetzt. MST0 zeigte DS1 als regionale Root und die Uplinks als Root und Alternate ohne Boundary. |
| 2 | DS1 war Root für MST2 mit Priorität 8194. | DS2 auf 4096 gesetzt, operative Priorität 4098. AS2 nutzte Ethernet0/1 zu DS2. |
| 3 | IOL kostete pro Link 2000000, daher reichten 200000 am direkten Link für den Umweg nicht. Nach Anpassung auf 10000000 und erneuter Protokollerkennung auf dem Link AS1–DS2 wechselte MST1 über DS2 (4000000). | Manuelle Kosten entfernt, AS1 nutzte für MST1 Ethernet0/0 und für MST2 Ethernet0/1. Der höhere Fehlerwert wurde ins Reparaturlab übernommen. |
| 4 | H3 erreichte beide Ziele 0/2. Nach Ticket 1 meldeten AS2 und DS2 je drei PVST-Inkonsistenzen. | Prioritätsvorgabe für VLAN 10 auf LEG1 entfernt. Nach Konvergenz keine Inkonsistenzen, Gateway 3/3, H1 nach Wiederholung 5/5. |

## Lab 32 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | R4 nutzte IGMPv2, kein Eintrag für 232.1.1.1. REC hatte einen IGMPv3-Beitritt mit Quelle. | Auf R4 zum Empfänger IGMPv3 aktiviert. R4 zeigte (192.168.1.10, 232.1.1.1), zwei von drei Antworten von REC. |
| 2 | R3 führte den RP für 239.2.0.0/16 ohne bidir. Auch isoliert nach Konvergenz blieb der Ping bei 0/3. | bidir ergänzt, 3/3 Antworten auf 239.2.1.1. |
| 3 | MSDP Down, R3 erwartete 10.255.0.4. Frühe Loopback-Pings scheiterten noch während des OSPF-Aufbaus. | Peer auf 10.255.0.2 korrigiert. Nach Konvergenz beide Loopback-Tests 2/2 und beide Peers Up. Vor dem Versand jeweils null SAs. |
| 4 | Trotz fehlendem PIM auf R2-Lo1 vier Antworten auf 239.1.1.1 und SA auf R3. Nach Aktivierung von PIM einen ausgehenden SA-Filter auf R2 getestet. Für die frische Gruppe 239.1.1.2 sah R2 die Quelle, R3 keine SA und SRC 0/4. | Filter entfernt. Erst nach der nächsten SA erhielt R3 den Eintrag von 10.255.0.2 und REC antwortete 4/4. Das Reparaturlab verwendet jetzt diesen Filter mit der ursprünglichen Gruppe. |

## Lab 33 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | Beide OSPF-Nachbarn auf R2 FULL, 192.168.3.0/24 fehlte auf R1 und R2. H1 sah Punkte, 0/3. | Servernetz auf R3 in OSPF aufgenommen. R1 lernte es über 10.0.12.2 und H1 erreichte SRV mit 3/3. |
| 2 | Traceroute endete bei 10.0.23.2 mit !A. Die Sperre in TRANSIT zählte einen Treffer. | UDP 33434–33534 als Sequenz 35 zugelassen. Hop 4 war 192.168.3.10. |
| 3 | 1500 Byte DF ergaben drei Punkte. | ICMP Unreachables eingangs auf R2 aktiviert. 1500 Byte ergaben M.M, 1400 Byte 3/3. |
| 4 | Debug zunächst aus. Nach Aktivierung drei Antworten an H1, keine ICMP-Zeile im Puffer. Konsole informational, Puffer warnings. | Puffer auf debugging gestellt. Erneut drei Antworten und drei echo-reply-Zeilen. Debug beendet und in show debugging kontrolliert. |

## Lab 34 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | R1 und R2 FULL, R1 ohne Routen über R2. Broadcast traf auf Punkt-zu-Punkt. | R1 auf Punkt-zu-Punkt gesetzt, 10.255.0.2/32 über 10.0.12.2 und auf R2 10.255.0.1/32 über 10.0.12.1. |
| 2 | R2 EXCHANGE, R3 EXSTART. Interface-MTU jeweils 1500, IP-MTU 1500 und 1400. | Abweichende IP-MTU auf R3 entfernt. Beide FULL, DF-Ping mit 1500 Byte zu 10.0.23.1 erfolgreich 5/5. |
| 3 | R2 sah vier /24, R1 keine davon und keine Summary. | Freigabe nach der Sperre in A1-OUT ergänzt, R1 lernte 10.1.16.0/23 und 10.1.18.0/24. |
| 4 | R4 lernte auch 10.1.18.0/24. | A2-IN auf R1 von out auf in gestellt. R4 meldete „Subnet not in table“, /23 blieb erhalten. |
| 5 | Beide statischen Routen auf R4 aktiv, keine externe auf R1. | EXT-OK auf /24 korrigiert, nur 198.51.100.0/24 als Typ 5 und auf R1 und R3 als O E2. |

## Lab 35 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | H1 über 10.0.13.2, Track 1 Down und Unknown. | Zeitplan für SLA 1 gestartet, nach 30 Sekunden Verzögerung Up und OK. |
| 2 | Beide Next Hops waren mit Distanz 1 aktiv. | Distanz für 10.0.13.2 auf 10 gesetzt, nur 10.0.12.2 aktiv und H1 über diesen Weg. |
| 3 | Ping ab 10.0.12.1 erreichte 10.255.1.4 mit 2/3. SLA 2 meldete No connection, null RTT-Werte. | Responder auf R4 aktiviert. Zwei Kontrollmeldungen ohne Fehler, 20 RTT-Werte, keine Verluste in beiden Richtungen und OK. |
| 4 | Bei 1 ms lagen 16 von 20 Werten über der Schwelle. Der Return Code war trotzdem OK und Track 2 Up. | Messung gestoppt und mit 500 ms neu gestartet. Null von 20 darüber, weiterhin OK und Up. Die Aufgabe trennt jetzt die drei Messgrößen. |

## Lab 36 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | flash: war hier nicht verfügbar. Bei gleichem Versuch mit unix: meldete BACKUP Erfolg, aber die Datei fehlte. | enable als erste Aktion eingefügt. write memory lieferte OK und backup.cfg hatte 2669 Byte. IOSv-Dateipfad damit nicht geprüft. |
| 2 | Drei lokale OSPF-Neustarts auf R1 lösten die kritische Meldung aus, Ethernet0/1 blieb up/up. | shutdown von 10.0 nach 4.0 verschoben. Nach einem früheren und zwei weiteren Abrissen war Ethernet0/1 administrativ down, Ethernet0/0 FULL. Testlink wieder aktiviert. |
| 3 | Neustarts auf R2 erzeugten auf R1 nur FULL-Meldungen. Lokale Neustarts erzeugten ADJCHG, aber keinen Applet-Lauf. | Muster von ADJCHANGE auf ADJCHG geändert. Zwei Läufe beim ersten lokalen Neustart, Protokolldatei auf unix: später 3537 Byte. |
| 4 | Sperrmeldung trotz Bestätigungsfrage. Frage mit no beantwortet. | skip yes gesetzt. Die Frage entfiel, Applet lief und keine Debugs waren aktiv. |
