# ENCOR · Live-Prüfung der Reparaturtickets 01–19

Aufgaben und Sollzustand aus Teil A und B, Diagnose an laufenden CML-Konsolen ohne Blick in Musterlösungen. Die Importhilfe las die YAML für die Lab-Erstellung ein. Vorwissen aus früheren Prüfungen war vorhanden. Die Reihenfolge der Tabellen folgt der Nummerierung, die tatsächliche Bearbeitung den Abhängigkeiten. Alle Messwerte sind Einzelbeobachtungen.

Bei temporären IOL-Varianten wurden IOSv und IOSvL2 für diesen Test durch IOL-XE und IOL-L2 mit entsprechenden Ethernet-Ports ersetzt. Sie prüfen die Logik der Übungen. Sie bestätigen weder das Bootverhalten der Original-Images noch identische Timer oder Zähler.

### 01 · IOSv

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | R1 und R2 Gi0/0 in Area 0, DR ohne Nachbarn. Hello/Dead 3/12 und HMAC-SHA-256 identisch, Schlüsselwerte verschieden. Schlüssel 1 auf R2 abgeglichen. | R1 sah 2.2.2.2 FULL/DR und die entfernten Netze über 10.0.12.2. |
| 2 | R3 hatte passive-interface default ohne Ausnahme für Gi0/0. LAN aktiviert. | Nach 2 und 4 sah R2 auf Gi0/1 R3 FULL/BDR und R4 FULL/DR. |
| 3 | R1 sah vier O IA /24 von 10.1.16 bis 19. Auf R2 den Bereich 10.1.20.0/22 auf 10.1.16.0/22 berichtigt. | R1 nur noch ein /22 mit Metrik 3, Ping 10.1.19.1 3/3. R2 behielt vier /24 und die lokale Null0-Summary. |
| 4 | R4 Hello/Dead 5/20, R2 und R3 10/40. Hello-Override an R4 entfernt. | Timer 10/40, R4 sah R2 und R3 FULL. Die DR-Rolle hängt vom Zeitpunkt der Wahl ab. |

### 02 · IOSv

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | Auf R2 AS 101, außen AS 100. Die IPv4-Adressfamilie im benannten Prozess mit AS 100 und ihren bisherigen Netzen und Interface-Regeln wiederhergestellt. | Zunächst genau ein Nachbar auf R2, 10.0.12.1. |
| 2 | Unterschiedliche HMAC-Werte auf R1 und R3 an Gi0/1. R1 an R3 angeglichen. | R1 lernte 10.0.13.2 und 10.3.0.0/22 über diesen Nachbarn. |
| 3 | R2 hatte nur auf Gi0/0 die Ausnahme von passive-interface default. Gi0/1 aktiv gesetzt. | Auf R2 zusätzlich 10.0.23.2 auf Gi0/1. |
| 4 | R2 Gi0/1 in Area 1, R3 Gi0/0 in 0. Auf R2 in Area 0 gesetzt. | 2001:db8:ff::3 von Lo0 vorher und nachher 3/3, Metrik 60 → 10. R3 FULL am Direktlink. |

### 03 · Mitgelieferte IOL-Variante

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 4 | R4 kündigte 198.51.100.0 mit /25 an, exakter /24-Eintrag fehlte in BGP auf R1. Maske auf /24 gesetzt. | R1 lernte das /24 über 10.13.0.2 mit Pfad 65020 65100. |
| 1 | R1 erwartete 65011, R2 meldete 65010. Nachbar auf R1 neu definiert. | Präfixzahl 1 statt Idle auf R1 für 10.12.0.2. |
| 5 | R1 hatte einen Null0-Anker /25, beide Provider ohne 203.0.113.0/24. Auf /24 geändert. | R2 Pfad 65001, R3 65001 65001. Beide erreichten 203.0.113.10 mit 3/3. |
| 3 | Bei deaktiviertem R2 Et0/1 blieb 65001 65020 65100 als einziger Pfad zum Internetpräfix. TO-ISPA auf R1 ausgehend gebunden und Soft-Out ausgelöst. | Auf R2 null verfügbare Pfade, Kundenpräfix weiterhin über 65001. R1 behielt den Weg über ISP-B. Link wieder aktiviert. |
| 2 | Beide Pfade zunächst Local Preference 100. FROM-ISPA auf R1 eingehend gebunden und Soft-In ausgelöst. | Nach Konvergenz beide Pfade sichtbar, 200 über ISP-A gewinnt gegen 100 über ISP-B, Routingtabelle über 10.12.0.2. |

### 04 · IOL-XE

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | PBR auf ISP-Port Et0/1 statt LAN Et0/0. Umgebunden. | show ip policy korrekt, zunächst 0 Treffer. H1 weiterhin 3/3 über den normalen Weg. |
| 2 | H1-ONLY wählte .21 statt .11. Quelle berichtigt. | Nach dem Pfadtest 13 Treffer. H2 erhöhte den Zähler nicht. |
| 3 | Ping von Et0/2 3/3, SLA Pending trigger. Dauerhaft gestartet. | Track Up, OK, zwei Erfolge und null Fehler. H1 jetzt über 10.0.13.2, aber 0/3. |
| 4 | R3 ohne Route zu 8.8.8.8 und ohne Default. Default über 10.0.34.2 ergänzt. | Beide 3/3. H1 über 10.0.13.2 und 10.0.34.2, H2 über 10.0.12.2 und 10.0.24.2. |

### 05 · IOL-XE und IOL-L2

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | R1 Et0/0 administrativ aus, aktiviert. SW1 LACP suspendiert, SW2 statisch SU. SW2 auf LACP umgestellt. | Einseitige Abschaltung kurzzeitig 0/3. Beidseitig Et0/0 abgeschaltet, Po1 SU mit Et0/1(P), H1 → Gateway 3/3. Nach Rückbau beide P. |
| 2 | SW3 Po2 erlaubte nur 10. VLAN 20 ergänzt. | Po2 forwarding 10,20, H2 trotzdem 0/2 bis Ticket 3. |
| 3 | R1 .20 taggte 21. Auf 20 berichtigt. | H2 zweimal 3/3 zum Gateway, H3 3/3 zum eigenen Gateway. |
| 4 | Et1/1 auf SW3 in VLAN 20 statt 10. Access-VLAN berichtigt. | H3 → H1 nach Rückbau des Ausfalltests 3/3. |

### 06 · IOL-L2, SW1–SW5

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | SW4 Encor statt ENCOR bei gleicher Revision und VLAN-Abbildung. Namen korrigiert. | SW4 ohne Bound(RSTP) an den Uplinks. |
| 2 | MST1 und MST2 auf SW1, SW2 ohne abgesenkte Priorität für MST2. Dort 4096 gesetzt. | SW4 nutzt Et0/0 zur Root 4097 für MST1 und Et0/1 zur Root 4098 für MST2, verschiedene MACs. |
| 3 | SW3 bezog die CIST-Root mit Priorität 0 über Et1/1, SW1 meldete ROOT_Inc. BPDU Guard am Edge-Port aktiviert. | Et1/1 err-disabled bpduguard, MST0 auf SW3 wieder über Et0/0 zur Root 4096. |

### 07 · IOL-XE und IOL-L2, R1/R2 und SW

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | Physische Trunks aktiviert. Beide meldeten DIFFVIP1, R2 mit .10 statt .1. VIP berichtigt. | R1 erkannte .3 als Standby, beide nutzen 10.10.10.1. |
| 2 | Bei abgeschaltetem Et0/2 Track Down, R1 mit 105 weiter Active. Decrement von 5 auf 20 erhöht. | R1 mit 90, R2 mit 100 Active. |
| 3 | Beide Master, Gruppen 20 und 21. Auf R2 VIP aus 21 entfernt und der bereits priorisierten 20 zugeordnet. | R2 Master mit 110, R1 Backup mit 100. |
| 4 | Et0/2 wieder aktiv. R1 mit 110 weiterhin Standby. Preempt aktiviert. | R1 110 P Active, R2 verließ Active. Geprüft wurden die Rollen, kein Hostverkehr. |

### 08 · IOL-XE

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | R1 Stratum 16 ohne Referenz. Lokale Referenz mit ntp master 3 eingerichtet. | Während FREQ trotz Stern und Reach 377 unsynchronisiert. Später CTRL und Clock is synchronized, Stratum 3. |
| 2 | R2 erreichte 10.0.12.1 von Lo0 3/3. Trusted-Key 1 fehlte. Vertrauen ergänzt und Laborschlüssel aus Teil A gesetzt. | Nach Synchronisation von R1 stiegen die empfangenen Pakete von 44 auf 60, Fehler blieben bei 44. R2 schließlich synchron, Stratum 4 über 10.0.12.1. Kein isolierter Nachweis der Schlüsselwirkung. |
| 3 | R3 fragte 10.0.23.10 bei Reach 0 ab. Server auf 10.0.23.1 umgestellt. | Auch bei Reach 377 zunächst FREQ. Abschlussmessung gleichzeitig auf allen drei Geräten mit CTRL, R3 synchron auf Stratum 5 mit Referenz 10.0.23.1. |
| 4 | R2 pufferte nur errors. Auf informational umgestellt und temporäres Loopback88 geschaltet. | Im Puffer LINEPROTO-5-UPDOWN für Loopback88 mit Zustand up. Testinterface entfernt. |

### 09 · Temporäre IOL-Variante

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | LAN-Port fehlte unter Inside. Nach Korrektur der ACL die LAN-Zuordnung als isolierte Gegenprobe nochmals entfernt. | PC1 ohne Inside 0/3, mit Inside 3/3 bei unveränderter korrekter ACL. |
| 2 | Bei aktiver LAN-Zuordnung und erreichbarem ISP erfasste ACL 1 das Netz 192.168.1.0/24. Auf 192.168.10.0/24 geändert. | Beide Clients zuvor 0/3, danach 3/3, ACL zwei Treffer. |
| 3 | Die bestehende PAT-Regel unverändert gelassen. | Die gleichzeitigen Übersetzungen zeigten 192.168.10.11 → 203.0.113.1:1025 und .12 → 203.0.113.1:1024. |
| 4 | ISP 0/3. Global .10 zeigte auf Server .11, das Interface tatsächlich .10. Entfernen der aktiven Zuordnung bestätigt, auf .10 korrigiert. | ISP zunächst 2/3, danach 3/3. TCP 8080 → 80 blieb vorhanden. |

### 10 · Temporäre IOL-Variante, ohne PC2

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | OUTSIDE-IN verwarf bereits mit Sequenz 5 sämtlichen Verkehr. Deny entfernt und mit log am Ende eingefügt. | PC1 0/3 → 3/3 zu 8.8.8.8, drei Echo Replies erlaubt. Gegenrichtung vom ISP 0/3. Sequenz 50 zählte fünf Treffer einschließlich des zusätzlichen Telnet-Tests. |
| 2 | DMZ-IN hing ausgehend an Et0/2. SRV erreichte PC1 2/3. Auf eingehend umgestellt. | SRV → PC1 0/3, PC1 → SRV 3/3. Je drei Treffer auf Deny und Echo-Reply-Permit. |
| 3 | Trotz fünf erfolgreicher lokaler Pings keine Treffer in CM-ICMP. UDP in der Klassifizierungs-ACL durch ICMP ersetzt. | SRV → 172.16.0.1 zuerst 5/5, anschließend 12/15 mit 500 Byte. 20 Treffer, 17 konform, 3 verworfen. |
| 4 | Die VTY-ACL erlaubte 192.168.1.0/24 statt 192.168.10.0/24. Präfix berichtigt. | PC1 vorher Connection refused, danach Open mit Passwortabfrage. ISP weiterhin gesperrt. Geprüft wurde der Zugang bis zum Login. |

### 11 · IOL-XE

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | VTY_LIST nannte nur TACGRP. Lokalen Fallback ergänzt. | Nach korrekter Bindung gelang der Login trotz unerreichbarem TACACS+. Kein Test einer expliziten Ablehnung. |
| 2 | EXEC-Liste fehlte. Selbst nach Definition mit Gruppe und local blieb die neue Sitzung bei R1>. | Erst nach Lösen und erneutem Binden zeigte eine frische Sitzung ohne enable „Current privilege level is 15“. |
| 3 | Login verwies auf VTY-LIST statt VTY_LIST. Bindung korrigiert. | Auf R2 Telnet Open, auf R1 show users mit admin auf vty 0. |
| 4 | Idle EXEC und Idle Session jeweils never. exec-timeout auf VTY 0–4 geändert. | Idle EXEC 00:05:00, Idle Session weiterhin never. Abgelesener Timer, kein Abwarten des Ablaufs. |

### 12 · IOL-XE

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | R3 mit IGMP-Beitritt am LAN und OSPF FULL zum RP, aber auf dem Uplink kein PIM. Sparse Mode aktiviert. | PIM-Nachbar 10.0.23.1 und vier Antworten von REC1. In der Schlussprobe antworteten 192.168.3.10 und 192.168.4.10 beide auf Anfrage 0. |
| 2 | R4 hatte den Beitritt von REC2, aber RP 10.255.0.9 und Incoming interface Null. RP auf 10.255.0.2 gesetzt. | R4 mit RPF über 10.0.24.1 und Ausgang Et0/1. REC2 musste wegen der Lizenzgrenze neu gestartet werden. Die Zustellung an REC2 wurde erst mit beiden reparierten Zweigen bestätigt. |
| 3 | R1 ohne PIM auf dem Quell-LAN. Trotz gesendetem Verkehr fehlte der Gruppenstatus. PIM auf Et0/1 aktiviert. | (192.168.1.10, 239.1.1.1) auf R1 mit Eingang Et0/1, auf R2 über Et0/0. |
| 4 | Auf R2 PIM-Nachbarn, aber globales Multicast-Routing fehlte. Aktiviert und Testbeitritt auf Lo0 eingerichtet. | IGMP und (*,G) auf Lo0 mit RP 10.255.0.2. Testbeitritt entfernt. Am Ende beide Empfängerzweige am RP in Forward/Sparse. |

#### Nachtest mit sieben IOSv aus der Reparaturdatei

- Vor dem ersten Eingriff hatte R2 drei OSPF-Nachbarn in FULL und zwei PIM-Nachbarn. Der Testbeitritt an Lo0 erschien nach Aktivierung des Multicast-Routings in IGMP und als (*,G)-Ausgang. Anschließend wurde er entfernt.
- SRC erreichte beide Empfänger per Unicast mit jeweils 3/3. Beim Multicast-Ping fehlte auf R1 der Gruppeneintrag. Nach Aktivierung von PIM auf Gi0/1 erschien (192.168.1.10, 239.1.1.1) auf R1 und R2.
- Nach Korrektur des RP auf R4 antwortete nur REC2 (192.168.4.10) auf alle vier Anfragen. R3 hatte bereits einen lokalen IGMP-Beitritt und OSPF FULL, aber keinen PIM-Nachbarn.
- Nach Aktivierung von PIM am Uplink von R3 antworteten REC1 und REC2 jeweils auf alle vier Anfragen 0–3. R2 führte im (S,G)-Eintrag Gi0/1 und Gi0/2 als Forward/Sparse. Damit konnte auch die im IOL-Lauf fehlende Einzelprobe für REC2 bestätigt werden.

### 14 · Original IOSv

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | Nach Ticket 3 aktive IKE-Sitzung in MM_KEY_EXCH. Die abweichende Peer-Authentisierung angeglichen und neu ausgehandelt. | Aktive Sitzung QM_IDLE. Bei 0/2 Tunnel-Pings nach wie vor null verschlüsselte Pakete. |
| 2 | CE1 esp-aes, CE2 esp-256-aes. Auf CE1 neues AES-256-Transform-Set mit SHA-256 im Transportmodus eingebunden. | Tunnel up/up, 3/3 zu 172.16.0.2, encaps 5 und decaps 3. Noch kein OSPF-Nachbar. |
| 3 | CE1 zielte auf 203.0.113.11 statt .1. Ziel berichtigt. | Beide WAN-Adressen 3/3 erreichbar, korrektes Tunnelziel abgelesen, IKE noch blockiert. |
| 4 | CE2 hatte nur LAN und WAN in OSPF. Tunnelnetz in Area 0 aufgenommen. | CE1 meldete um 22:41:00.655 FULL, um 22:41:06.470 RECURDOWN und zwei Millisekunden später DOWN. Gerätezeit UTC. |
| 5 | CE1 erreichte den äußeren Peer über Tunnel0. WAN-Netz aus CE2-OSPF entfernt und CE1-Hostroute über 198.51.100.2 gesetzt. | Zunächst 0/3 während der Erholung. Danach beidseitig FULL, 192.168.2.1/32 über 172.16.0.2 im Tunnel und 3/3 von Lo100. |

### 15 · Original IOSv

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | Bei richtigem Präfix blieb SITE2 nicht registriert. Abweichende Authentisierung zwischen xTR2 und MSMR angeglichen. | Beide Standorte yes, SITE2 über 10.0.2.1. Ein negativer Cacheeintrag konnte noch bis zum Ablauf stören. |
| 2 | CEF zeigt in beide Richtungen auf CORE, nach Boot je 3/3. ITR enabled, ETR disabled. Auf xTR1 ETR aktiviert. | SITE1 yes mit 192.168.1.0/24 über 10.0.1.1, SITE2 weiterhin no. |
| 3 | xTR2 meldete für 192.168.22.0/24 NO ROUTE TO EID PREFIX. Auf 192.168.2.0/24 korrigiert. | Neuer Eintrag mit erreichbarem Locator, alter Eintrag Inactive. SITE2 blieb bis Ticket 1 ohne Registrierung. |
| 4 | Der ursprünglich fehlende Resolver-Befehl reichte nicht aus. IOSv verwendete 10.0.99.1 und H1 erreichte H2 zweimal 4/4. Explizit falschen Resolver .9 gesetzt und Cacheeintrag gelöscht. | H1 0/3, Host /32 incomplete. Mit .1 nach gezieltem Löschen 4/5, dann 3/3. SITE2 /24 complete über 10.0.2.1. Getestete Abweichung in den Startstand übernommen. |

### 16 · Zwei NX-OS 9300v 10.5.3.F mit je 10 GiB, Hosts auf IOL-XE

Nach einem unterbrochenen Start wurde die Kopie frisch importiert. Getestet wurden beide Leafs gleichzeitig in einer temporären RAM-Variante. Die reguläre Speicheranforderung der Images blieb unverändert. Die gesonderte Trockenübung im README enthält bereits ein Beispiel für eine abweichende VNI-Zuordnung.

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | Auf beiden NVE-Interfaces stand 10010. LEAF2 zeigte Down L2 [UC], VLAN 10 hatte vn-segment 10011. Auf 10010 geändert. | Beide VTEPs Up L2 [10]. H1 weiter 0/3, LEAF1 zeigte den falschen Peer Down. |
| 2 | LEAF1 replizierte zu 10.255.0.22 ohne Route. Peer auf 10.255.0.2 berichtigt. | Beide Peers Up, H1 zuerst 2/4, danach 3/3 in beide Richtungen. Beide MAC-Tabellen zeigten den lokalen Host an Eth1/2 und den entfernten über nve1 mit der jeweiligen Gegenadresse. |
| 3 | LEAF2 meldete State Down, show interface nve1 zusätzlich admin state is down. NVE aktiviert. | State Up und admin state is up, die Zuordnung blieb zunächst [UC]. |
| 4 | OSPF FULL auf Eth1/1, aber LEAF2 ohne Route zu 10.255.0.1, VTEP-Ping 0/2. Lo0 auf LEAF1 in OSPF aufgenommen. | LEAF2 lernte die /32 über 10.0.12.1 mit [110/41]. Ping mit Quelle 10.255.0.2 anschließend 3/3. |

### 17 · Original IOSv, ohne H2

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | VOICE verlangte gleichzeitig EF und CS5. H1-Ping 5/5, VOICE blieb 0. Zweite Bedingung entfernt. | Beide EF-Serien zusammen 10 Treffer. Nach der Gastkorrektur erhöhte H1 allein den Zähler 15 → 20. |
| 2 | WAN hing ausgehend am LAN-Port. Auf Gi0/1 ausgehend umgebunden. | Service-policy output WAN mit untergeordneter QUEUE sichtbar. |
| 3 | target shape rate 20000. In WAN auf 2000000 Bit/s gesetzt. | Geräteanzeige 2000000, keine Aussage zum realen Durchsatz. |
| 4 | MARK setzte für Gäste EF. H3 allein erhöhte VOICE von 10 auf 15. Auf Default korrigiert. | H3 5/5 ohne Zähleranstieg, danach H1 5/5 und fünf neue Treffer. Zwei CML-Mitschnitte bestätigen die Paketmarkierung. |

Für jedes Echo Request an 10.0.20.10 wurden Quelle, ICMP-ID und Sequenznummer auf SW–R1 und R1–R2 abgeglichen.

| Quelle | ID | Sequenzen | DSCP vor R1 | DSCP nach R1 |
|---|---|---|---|---|
| 192.168.10.11 | 3 | 0–4 | 5 × 46 | 5 × 46 |
| 192.168.10.13 | 3 | 0–4 | 5 × 46 | 5 × 0 |

### 18 · IOL-XE und IOL-L2, R1/SW1/H1/SRV

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | MON has no cache. An Et0/0 in beide Richtungen gebunden. Fünf Pings erzeugten zwei Flows mit je 5 Paketen und 500 Byte. | Zwei Flows gealtert, zwei Records in einem Exportpaket gesendet. Temporäre, durchlässige Eingangs-ACL auf SRV zählte genau ein UDP-Paket von 10.20.20.1 an Port 2055. ACL entfernt. |
| 2 | Im REC fehlten beide Transportports. Bindungen und Zuordnung gelöst, Portfelder ergänzt und wieder gebunden. | Sechs Einträge mit ICMP und zwei abgelehnten TCP-Versuchen. Zielports 80 und 443 bei Quellports 20544 und 22836, Rückrichtungen separat. |

Die ausdrücklich als Papierfälle gekennzeichneten Tickets 3 und 4 gehören nicht zum Live-Umfang.

### 19 · CSR1000v und Ubuntu, R2 zuerst IOL-XE, Nachtest mit IOSv

| Ticket | Befund und Eingriff | Gegenprobe |
|---|---|---|
| 1 | Entgegen der alten Aufgabe gelang RESTCONF auch mit HTTP-Methode enable. Clientprofil als Fehlerquelle getestet und Aufgabe ersetzt. | Bei lokaler HTTP-Methode gleicher GET mit altem Namen 401, mit dem dokumentierten Namen 200 und JSON für ietf-interfaces. |
| 2 | TCP 830 zunächst abgelehnt. netconf-yang aktiviert. | Ubuntu erhielt per SSH-Subsystem ein NETCONF-hello mit Capabilities für base 1.0 und 1.1. |
| 3 | Fehlender positiver HTTPS-Befehl ergab auf diesem Image Enabled. Nach RSA-Einrichtung zunächst TLS-Fehler. HTTPS explizit deaktiviert und wieder aktiviert. | Deaktiviert curl (7) auf 443, danach HTTP 200. Nach frischem Import mit expliziter Deaktivierung war HTTPS vor und nach der RSA-Erzeugung Disabled. Nach Aktivierung erneut 401/200 mit beiden Namen, das mitgelieferte Python-Skript lieferte HTTP 200 und Interface-Daten. |
| 4 | Gi2 im Muster statt GigabitEthernet2. Vorher nur Link-Meldungen. Muster korrigiert und Port erneut geschaltet. | LINKFLAP meldete den Wechsel, ipint.txt mit 487 Byte vorhanden. |
| 5 | Direkter Nachbar und normaler Ping zum Ziel 3/3, von Lo0 0/3. R2 ohne Rückroute zu 1.1.1.1. Hostroute über 10.0.12.1 ergänzt. | Beide Zielproben 3/3, SLA OK, Track Up. Beim Nachtest mit IOSv die nicht installierte Default-Route über .11 durch .1 ersetzt. Beide Pings 3/3 und Track Up auch ohne Hostroute. |
