"""Original operational briefs and scoped edits to the validated ENCOR lab targets."""
from typing import NamedTuple


class Edit(NamedTuple):
    host: str
    line: str
    replacement: str = ""
    section: str = ""


class Case(NamedTuple):
    title: str
    target: str
    control: str
    edits: tuple[Edit, ...]


CASES = {
    1: Case("Filialen nach der Umschaltung",
        "R1 und R2 müssen sich mit Hello/Dead 3/12 s erreichen. Die vier Filialnetze 10.1.16.0/24 bis 10.1.19.0/24 erscheinen im Backbone nur als 10.1.16.0/22. Im gemeinsamen Segment ist bei Neuwahl R3 vor R4 vorgesehen. R2 ist nicht wählbar.",
        "Prüfe eine Adresse in jedem Teilnetz. Begründe, warum eine korrekte Priorität die aktuelle DR-Rolle nicht automatisch ändert.", (
            Edit("R1", "ip ospf hello-interval 3", "ip ospf hello-interval 5"),
            Edit("R2", "area 1 range 10.1.16.0 255.255.252.0"),
            Edit("R3", "no passive-interface GigabitEthernet0/0"),
            Edit("R2", "ip ospf priority 0", "ip ospf priority 250"))),
    2: Case("Zwei Protokollfamilien im selben Ring",
        "Erhalte das Dreieck mit EIGRP LAB, AS 100 für IPv4 und OSPFv3 Prozess 1, Area 0 für IPv6. Verteile alle Loopback0-Adressen und erhalte die bestehende IPv4-Summe 10.3.0.0/22. R2 benötigt je zwei Nachbarn pro Familie.",
        "Belege den direkten Pfad je Adressfamilie auf R2. Erkläre, wie ein Umweg über den dritten Router eine fehlende Nachbarschaft verdecken kann.", (
            Edit("R1", "network 1.1.1.1 0.0.0.0"),
            Edit("R1", "network 10.0.13.0 0.0.0.3"),
            Edit("R2", "network 10.0.12.0 0.0.0.3"),
            Edit("R2", "ospfv3 1 ipv6 area 0", "", "interface GigabitEthernet0/1"))),
    3: Case("Zwei Carrier, ein Exportvertrag",
        "R1 muss 198.51.100.0/24 über beide Carrier lernen und A mit Local Preference 200 bevorzugen. Beide erhalten nur 203.0.113.0/24. Zu B soll AS 65001 einmal zusätzlich erscheinen.",
        "Belege je Richtung die tatsächlich wirksame Policy. Prüfe getrennt, welcher Pfad lokal gewinnt und ob R1 fremde Präfixe weitergibt.", (
            Edit("R1", "set local-preference 200", "set local-preference 50"),
            Edit("R1", "ip as-path access-list 1 permit ^$", "ip as-path access-list 1 permit .*"),
            Edit("R1", "set as-path prepend 65001"),
            Edit("R1", "ip route 203.0.113.0 255.255.255.0 Null0", "ip route 203.0.113.0 255.255.255.128 Null0"))),
    4: Case("Getrennte Wege für Clients und Router",
        "Nur H1 (.11) nutzt bei verfügbarem Track 1 den Weg über 10.0.13.2. H2 und der Rückfallweg nutzen 10.0.12.2. Lokales ICMP zu 9.9.9.9 nutzt R3, zu 8.8.8.8 den regulären Weg. SLA 1 läuft dauerhaft.",
        "Vergleiche H1 und H2 am zweiten Hop. Teste ICMP von R1 mit Quelle 192.168.1.1 zu beiden Zielen. Prüfe R3s Rückweg und erkläre, warum beim Ausfall R1–R3 der Hinweg allein keine Aussage über die Antwort von R4 erlaubt.", (
            Edit("R1", "match ip address H1-ONLY"),
            Edit("R1", "match ip address TO-9"),
            Edit("R1", "ip sla schedule 1 life forever start-time now"),
            Edit("R3", "ip route 192.168.1.0 255.255.255.0 10.0.13.1"))),
    5: Case("Etagenumzug ohne VLAN-Erweiterung",
        "Auf den Bündeln sind nur VLAN 10 und 20 zugelassen. Native VLAN bleibt 99. Po1 nutzt LACP, Po2 PAgP. Der PC an SW3 Gi1/1 gehört zu VLAN 10. R1 terminiert beide getaggten Netze.",
        "Weise pro VLAN den aktiven Pfad und die gebündelten Ports nach. Prüfe den lokalen L2-Weg vor dem Test über das Gateway. VLAN 99 bleibt aus der erlaubten Liste.", (
            Edit("SW2", "switchport trunk native vlan 99"),
            Edit("SW2", "switchport trunk allowed vlan 10,20", "switchport trunk allowed vlan 10"),
            Edit("SW3", "switchport trunk allowed vlan 10,20", "switchport trunk allowed vlan 20"),
            Edit("SW3", "switchport access vlan 10", "switchport access vlan 20", "interface GigabitEthernet1/1"))),
    6: Case("Unerwartete Grenze im Campus",
        "SW1 bis SW4 bilden die Region ENCOR mit Revision 1 und der Zuordnung von SW1. SW2 führt Instanz 2 mit Priorität 4096. SW5 ist ein absichtlich angeschlossener Fremdswitch und bleibt außerhalb der Region.",
        "Vergleiche die Root- und Portrollen beider Instanzen. Erkläre die Schutzreaktion am Anschluss von SW5. Deaktiviere keinen Schutzmechanismus.", (
            Edit("SW2", "spanning-tree mst 2 priority 4096", "spanning-tree mst 2 priority 24576"),
            Edit("SW3", "revision 1", "revision 4"),
            Edit("SW4", "name ENCOR", "name BRANCH"),
            Edit("SW2", "name ENCOR", "name CAMPUS"))),
    7: Case("Gateway nach Rückkehr des Uplinks",
        "Aktiviere die physischen Trunks Gi0/0 an R1 und R2, falls nötig. HSRP 10 soll R1 mit 110 vor R2 mit 100 bevorzugen und nach Rückkehr zurückschalten. Track 1 reduziert um 20. VRRP 20 bevorzugt R2 mit 110. GLBP 30 bleibt erhalten.",
        "Prognostiziere zuerst die Rollen bei Uplink-Ausfall. Belege bei der Rückkehr den tatsächlichen Standby-Partner und die Erreichbarkeit der anderen VLANs.", (
            Edit("R1", "standby 10 priority 110", "standby 10 priority 90"),
            Edit("R1", "standby 10 preempt"),
            Edit("R1", "standby 10 track 1 decrement 20", "standby 10 track 1 decrement 5"),
            Edit("R2", "vrrp 20 priority 110", "vrrp 20 priority 90"))),
    8: Case("Zeitlinie für die Störungsanalyse",
        "Die authentifizierte Zeitkette verläuft von R1 mit Stratum 3 über R2 nach R3. Syslog muss auf allen drei Routern von Loopback0 stammen. Auf R2 sind 16384 Byte lokaler Puffer bis einschließlich Informational gefordert.",
        "Unterscheide erreichbare Zeitquelle und synchronisierte Uhr. Prüfe Referenz und Stratum pro Stufe. Dokumentiere die Messwartezeit getrennt von deiner Arbeitszeit.", (
            Edit("R1", "ntp master 3", "ntp master 5"),
            Edit("R2", "logging buffered 16384 informational", "logging buffered 4096 warnings"),
            Edit("R2", "logging source-interface Loopback0"),
            Edit("R3", "logging source-interface Loopback0"))),
    9: Case("Veröffentlichung und ausgehender Zugriff",
        "Nur 192.168.10.0/24 nutzt dynamisches PAT am WAN von R1. 172.16.0.10 bleibt über 203.0.113.10 und zusätzlich per WAN-Port TCP 8080 auf TCP 80 veröffentlicht.",
        "Löse von beiden PCs Verkehr aus und unterscheide die Einträge von der dauerhaften Zuordnung. Belege, warum ein statischer Eintrag allein kein funktionierendes PAT beweist.", (
            Edit("R1", "access-list 1 permit 192.168.10.0 0.0.0.255", "access-list 1 permit 192.168.10.0 0.0.0.7"),
            Edit("R1", "ip nat outside"),
            Edit("R1", "ip nat inside source static 172.16.0.10 203.0.113.10"),
            Edit("R1", "ip nat inside source static tcp 172.16.0.10 80 interface GigabitEthernet0/1 8080"))),
    10: Case("Abnahme der veröffentlichten Dienste",
        "Von außen sind HTTP zum Server, DNS-Antworten, etablierter TCP-Verkehr und Echo-Replies vorgesehen. Sonst protokolliert sperren. LAN darf den Server anpingen, die DMZ keine neuen Verbindungen ins LAN starten. Die vorhandene CoPP-Policy muss wirksam bleiben.",
        "Zeige getrennt, welche Eingangsregel den Rückverkehr und welche die unerwünschte Anfrage trifft. Belege außerdem, warum ein erfolgreicher Ping eine zu offene WAN-ACL nicht ausschließt.", (
            Edit("R1", "50 deny ip any any log", "45 permit tcp any any eq 23\n50 deny ip any any log"),
            Edit("R1", "ip access-group DMZ-IN in"),
            Edit("R1", "service-policy input COPP"),
            Edit("R1", "ip access-group OUTSIDE-IN in"))),
    11: Case("Abnahme nach Wechsel der Administration",
        "Nutze die Konsole und den Abschnitt „Lokaler Labzugang“. VTY 0–4 verwendet VTY_LIST für Anmeldung und EXEC-Freigabe, jeweils TACGRP mit lokalem Ausfallweg. Inaktivität endet nach fünf Minuten. Drei Fehlversuche in 30 s lösen 60 s Schutz aus.",
        "Lass die Konsole offen. Prüfe die zweite Sitzung und die Rechte. Erkläre, warum ein erreichbarer Server mit expliziter Ablehnung einen anderen Fall darstellt als ein Timeout. Keine absichtliche Aussperrung.", (
            Edit("R1", "aaa authentication login VTY_LIST group TACGRP local", "aaa authentication login VTY_LIST local"),
            Edit("R1", "authorization exec VTY_LIST"),
            Edit("R1", "exec-timeout 5 0", "exec-timeout 12 0", "line vty 0 4"),
            Edit("R1", "login block-for 60 attempts 3 within 30", "login block-for 30 attempts 5 within 60"))),
    12: Case("Ein Sender für zwei Außenstellen",
        "SRC speist 239.1.1.1 ein. Beide Empfänger benötigen den Stream über PIM Sparse Mode mit festem RP 10.255.0.2. Auf R2 werden drei PIM-Nachbarn erwartet. Unicast-Routing und Gruppenadressen bleiben erhalten.",
        "Belege am letzten Router Mitgliedschaft, RPF und Ausgangsinterface. Vergleiche beide Empfänger vor und nach frischem Verkehr. Ein erreichbarer RP allein reicht nicht.", (
            Edit("R1", "ip pim rp-address 10.255.0.2"),
            Edit("R3", "ip pim rp-address 10.255.0.2"),
            Edit("R4", "ip pim sparse-mode", "", "interface GigabitEthernet0/1"),
            Edit("R2", "ip pim sparse-mode", "", "interface GigabitEthernet0/1"))),
    13: Case("Gleiche Kundenadressen, getrennte Wege",
        "RED und BLUE nutzen überlappende Adressen. In jeder VRF müssen die Kunden-LANs 192.168.1.0/24 und 192.168.2.0/24 über OSPF erreichbar sein. RED nutzt VLAN 100, BLUE 200. Die beiden Netze dürfen sich nicht vermischen.",
        "Vergleiche für denselben Zielwert die Routingtabellen, Ausgangsports und Nachbarn beider VRFs. Prüfe zusätzlich das entfernte Kundennetz. Kein Import über die globale Tabelle.", (
            Edit("R1", "network 10.0.12.0 0.0.0.3 area 0", "", "router ospf 1 vrf RED"),
            Edit("R2", "network 10.2.2.0 0.0.0.3 area 0", "", "router ospf 2 vrf BLUE"),
            Edit("R2", "encapsulation dot1Q 200", "encapsulation dot1Q 201"),
            Edit("CR2", "network 192.168.2.0 0.0.0.255 area 0"))),
    14: Case("Geschützter Standortverkehr",
        "Die Standorte 192.168.1.1 und 192.168.2.1 kommunizieren über GRE mit IPsec-Profil PROF. Der Tunnel nutzt IP-MTU 1400, TCP-MSS 1360 und OSPF Area 0. Die WAN-Adressen müssen direkt über den Provider erreichbar bleiben.",
        "Prüfe kleine und größere Pakete mit DF. Vergleiche die SA-Zähler vor und nach Standortverkehr in beiden Richtungen. Eine offene Tunnelverbindung ohne Schutz ist keine Freigabe.", (
            Edit("CE1", "ip mtu 1400", "ip mtu 1300"),
            Edit("CE2", "ip tcp adjust-mss 1360", "ip tcp adjust-mss 1420"),
            Edit("CE2", "network 172.16.0.0 0.0.0.3 area 0"),
            Edit("CE1", "tunnel destination 203.0.113.1", "tunnel destination 203.0.113.2"))),
    15: Case("Standortzugriff nach dem Umzug",
        "Die LANs 192.168.1.0/24 und 192.168.2.0/24 bleiben EIDs in Instanz 0. Der kombinierte Mapping-Dienst ist 10.0.99.1. Beide xTRs nutzen ihre vorhandenen RLOC-Sets und die jeweiligen Core-Nachbarn als Standardweg.",
        "Prüfe RLOC-Erreichbarkeit, lokale Registrierung und den entfernten Cache getrennt. Löse neuen Datenverkehr von H1 aus. Im Core sind keine zusätzlichen EID-Routen zulässig.", (
            Edit("xTR1", "database-mapping 192.168.1.0/24 locator-set RLOC"),
            Edit("xTR2", "ipv4 itr map-resolver 10.0.99.1"),
            Edit("xTR1", "ipv4 itr map-resolver 10.0.99.1"),
            Edit("xTR2", "ip route 0.0.0.0 0.0.0.0 10.0.2.2"))),
    16: Case("Segmenterweiterung im Rechenzentrum",
        "VLAN 10 wird zwischen beiden Leafs als L2-VNI 10010 transportiert. Die VTEPs nutzen die vorhandenen Loopbacks und statische Replikation. Die gerouteten Uplinks benötigen MTU 9216.",
        "Belege Underlay, VNI und Weiterleitung getrennt. Prüfe beide Endpunkte. Begründe, welche Freigabe du auch nach fünf erfolgreichen kleinen Pings noch nicht erteilen kannst.", (
            Edit("LEAF1", "mtu 9216", "mtu 1500"),
            Edit("LEAF2", "vn-segment 10010", "vn-segment 10011"),
            Edit("LEAF1", "peer-ip 10.255.0.2", "peer-ip 10.255.0.22"),
            Edit("LEAF2", "no shutdown", "shutdown", "interface nve1"))),
    17: Case("Sprachqualität bei Gastverkehr",
        "Der WAN-Shaper liefert 2 Mbit/s. Sprache erhält 20 % LLQ, Video 30 %, kritischer Verkehr 25 %. Selbst markierte EF-Pakete von Gast H3 (.13) verlieren ihre Priorität am Eingang und unterliegen dem vorhandenen Policer. H1 bleibt priorisiert.",
        "Sende beide EF-Ströme getrennt. Vergleiche die Zuwächse am Eingang und Ausgang. Berechne die vorgesehene Sprachrate und unterscheide Markierung, Policing und Queueing.", (
            Edit("R1", "priority percent 20", "priority percent 10"),
            Edit("R1", "permit ip host 192.168.10.13 any", "permit ip host 192.168.10.12 any"),
            Edit("R1", "service-policy input MARK"),
            Edit("R1", "shape average 2000000", "shape average 1000000"))),
    18: Case("Lücken in der Verkehrsanalyse",
        "Der bestehende Monitor MON muss an Gi0/0 beide Richtungen des Verkehrs zwischen H1 und SRV erfassen. EXP exportiert an 10.20.20.10 auf UDP 2055. Der Datensatz und das normale Routing bleiben erhalten.",
        "Trenne Erfassung und Export. Belege mit neuen Echo-Paketen beide Flussrichtungen und prüfe das Exportziel separat. Die beiden Spiegelungslabs sind eigene Topologien und folgen nach der Zeitmessung.", (
            Edit("R1", "destination 10.20.20.10", "destination 10.20.20.99"),
            Edit("R1", "transport udp 2055", "transport udp 9999"),
            Edit("R1", "ip flow monitor MON input"),
            Edit("R1", "ip flow monitor MON output"))),
    19: Case("Automatisierte Abnahme am Edge",
        "Der API-Client muss über HTTPS und RESTCONF lesen können. NETCONF bleibt verfügbar. SLA 1 prüft 2.2.2.2 dauerhaft. Bei Ausfall muss TRACK-DOWN Diagnosedaten sichern, LINKFLAP bleibt als unabhängige Überwachung bestehen.",
        "Trenne die HTTP-Antwort vom Zustand der Messung und vom Auslösen des Applets. Weise nach, ob das Ereignis bei Ausfall oder erst bei Wiederkehr eintritt. Die Laborkonten bleiben unverändert.", (
            Edit("CSR1", "netconf-yang"),
            Edit("CSR1", "ip sla schedule 1 life forever start-time now"),
            Edit("CSR1", "event track 1 state down", "event track 1 state up"),
            Edit("R2", "ip route 0.0.0.0 0.0.0.0 10.0.12.1"))),
    23: Case("Wiedereröffnung des Campus",
        "VLAN 10 und 20 nutzen die redundanten Gateways .1 auf R1 und R2. R1 führt beide HSRP-Gruppen mit 110 vor R2 mit 100. Beide verwenden Preemption und sperren VLAN 20 Richtung VLAN 10. Beide Netze benötigen PAT über EDGE. R2 bezieht seine Zeit von 10.255.0.3.",
        "Prüfe den Internetpfad aus beiden VLANs und belege die Sperre auch beim Wechsel des aktiven Gateways. Stelle die vorgesehenen Rollen wieder her.", (
            Edit("R2", "ip access-group V20-IN in"),
            Edit("EDGE", "ip nat inside source list 1 interface GigabitEthernet0/2 overload"),
            Edit("SW1", "switchport trunk allowed vlan 10,20", "switchport trunk allowed vlan 10"),
            Edit("EDGE", "default-information originate"))),
    24: Case("Standortkopplung mit begrenztem Transit",
        "Der ISP darf je Standort nur das eigene WAN-/30 annehmen. Die beiden LANs benötigen authentifiziertes OSPF über IPsec-geschütztes GRE in Area 0 mit IP-MTU 1400. Die Trennung von GUEST bleibt erhalten.",
        "Prüfe die Annahmeregel auch für ein unzulässiges /24. Eine direkt verbundene Route belegt keine BGP-Annahme. Belege Tunnelziel, Nachbarschaft und beide LAN-Wege. Der ISP darf kein Kundennetz lernen.", (
            Edit("ISP", "ip prefix-list FROM-R1 seq 5 permit 198.51.100.0/30", "ip prefix-list FROM-R1 seq 5 permit 0.0.0.0/0 le 32"),
            Edit("R1", "ip mtu 1400", "ip mtu 1300"),
            Edit("R2", "tunnel destination 198.51.100.1", "tunnel destination 198.51.100.2"),
            Edit("R2", "network 192.168.2.0 0.0.0.255 area 0"))),
    25: Case("Rückkehr der Außenstelle",
        "In AS 100 bilden R1, R2 und R3 ein Dreieck. R1 soll auf beiden Wegen ausschließlich 172.16.0.0/22 statt der Teilnetze bekanntgeben. R4 bleibt Stub und liefert seine angeschlossenen Netze einschließlich 192.168.4.0/24.",
        "Prüfe die tatsächlichen Nachbarn auf R2. Erkläre anhand der Präfixlänge, warum ein spezifischeres Netz die geplante Wegwahl trotz vorhandener Summe ändern würde.", (
            Edit("R1", "ip summary-address eigrp 100 172.16.0.0 255.255.252.0", "", "interface GigabitEthernet0/0"),
            Edit("R1", "network 172.16.0.0 0.0.3.255"),
            Edit("R2", "no passive-interface GigabitEthernet0/1"),
            Edit("R4", "eigrp stub connected"))),
    26: Case("Einheitliche Wegwahl in AS 65001",
        "R2 und R3 bleiben Clients des einzigen Reflectors R1. Beide setzen intern sich selbst als nächsten Hop. Für 203.0.113.0/24 soll ISP1 mit Local Preference 200 gewinnen. Die Kennzeichnung 65001:100 muss bis zum anderen Client gelangen.",
        "Vergleiche Attribute und nächste Hops auf R1 und R2 auch für 198.18.0.0/24, das nur ISP2 anbietet. Erkläre, weshalb ein etablierter Peer die korrekte Weitergabe nicht beweist.", (
            Edit("R1", "neighbor 10.255.0.3 route-reflector-client"),
            Edit("R1", "neighbor 10.255.0.3 send-community"),
            Edit("R2", "set local-preference 200", "set local-preference 60"),
            Edit("R3", "neighbor 10.255.0.1 next-hop-self"))),
    27: Case("Zwei Übergänge mit Schleifenschutz",
        "Beide Übergänge verteilen OSPF nach EIGRP mit Tag 1 und zurück mit Tag 2. Rückimporte sind gesperrt. R2 liefert externe OSPF-Metrik 20, R3 100. 10.4.1.0/24 bleibt intern in EIGRP.",
        "Belege an beiden Grenzen die Wirkung der Tags und den bevorzugten Ausgang. Unterscheide ein fehlendes Quellnetz von einem absichtlich nicht exportierten Netz.", (
            Edit("R2", "set metric 20", "set metric 100"),
            Edit("R2", "set tag 2", "set tag 7"),
            Edit("R3", "match tag 1", "match tag 99"),
            Edit("R3", "set tag 1", "set tag 8"))),
    28: Case("Unterschiedliche Informationsbedarfe der Standorte",
        "Area 1 soll für entfernte Netze nur eine Standardroute lernen. Ihre vier LANs erscheinen als 192.168.0.0/22. Area 2 muss 172.31.0.0/24 von R4 als NSSA-Route einbringen. Die bestehende Authentisierung bleibt erhalten.",
        "Verfolge die externe Route innerhalb und außerhalb der NSSA. Begründe, wo ein anderer LSA-Typ oder nur die Standardroute zu erwarten ist.", (
            Edit("R2", "area 1 range 192.168.0.0 255.255.252.0"),
            Edit("R2", "area 1 stub no-summary", "area 1 stub"),
            Edit("R2", "area 2 nssa"),
            Edit("R4", "ip route 172.31.0.0 255.255.255.0 Null0"))),
    29: Case("Zwei Klassen, zwei Provider",
        "Für 192.0.2.44 muss H2 (.12) immer über B gehen. H1 (.11) nutzt B nur für TCP-Zielport 80, sonst A. A ist 10.0.12.2, B ist 10.0.13.2. Der Standardweg bleibt A.",
        "Vergleiche beide Clients mit identischem Verkehr und beide Verkehrstypen mit identischer Quelle. Belege die Wegwahl durch Zählerdifferenzen und die Ankunft auf R4 per Mitschnitt. Ein HTTP-Dienst ist nicht vorausgesetzt.", (
            Edit("R1", "permit ip host 10.1.0.12 any", "permit ip host 10.1.0.11 any"),
            Edit("R1", "permit tcp any any eq 80", "permit ip any any"),
            Edit("R1", "ip policy route-map PBR"),
            Edit("R3", "ip route 192.0.2.44 255.255.255.255 10.0.34.2"))),
    30: Case("Abnahme der gesamten Routingkette",
        "Der ISP liefert R1 die Standardroute per BGP. Nur bei vorhandenem Weg verteilt R1 sie weiter in OSPF. R2 verbindet OSPF und EIGRP in beide Richtungen. Netze von R3 und R4 brauchen Rückverkehr vom ISP.",
        "Prüfe 203.0.113.1 mit Quellen 192.168.3.1 und 172.20.4.1. Belege auf R2, was bei Entzug der BGP-Standardroute passiert. Erkläre abweichende Befunde auf R3 und R4.", (
            Edit("R1", "default-information originate"),
            Edit("ISP", "neighbor 198.51.100.1 default-originate"),
            Edit("ISP", "ip route 192.168.0.0 255.255.0.0 198.51.100.1"),
            Edit("R2", "redistribute eigrp 100 subnets"))),
    31: Case("Lastverteilung an der Regionsgrenze",
        "Die vier Campus-Switches gehören zur Region CAMPUS, Revision 1. VLAN 10 und 30 nutzen Instanz 1, VLAN 20 Instanz 2, VLAN 40 Instanz 0. DS1 führt 0 und 1, DS2 führt 2 mit Priorität 4096. LEG1 bleibt bei Rapid-PVST.",
        "Vergleiche Region und aktive Pfade für zwei VLANs mit verschiedenen Roots. Begründe, welche Grenze bestehen bleiben muss und prüfe sie auf Inkonsistenzen.", (
            Edit("DS2", "spanning-tree mst 2 priority 4096", "spanning-tree mst 2 priority 24576"),
            Edit("AS1", "name CAMPUS", "name OTHER"),
            Edit("AS2", "revision 1", "revision 7"),
            Edit("DS1", "revision 1", "revision 4"))),
    32: Case("Drei Verteildienste am selben Standort",
        "Empfänger an R4 benötigen IGMPv3 und SSM für (192.168.1.10, 232.1.1.1). Für 239.1.1.1 gilt Anycast-RP 10.255.0.100 mit MSDP über die eindeutigen Loopbacks. 239.2.1.1 nutzt bidirektionales PIM mit RP 10.255.0.200.",
        "Vergleiche die Rolle des RP für alle drei Gruppen. Prüfe je Dienst die Zuordnung und unterscheide bei MSDP gemeinsame RP-Adresse und eindeutige Herkunft.", (
            Edit("R2", "ip msdp originator-id Loopback0"),
            Edit("R3", "ip pim ssm default"),
            Edit("R4", "ip igmp version 3", "ip igmp version 2", "interface GigabitEthernet0/1"),
            Edit("R3", "ip pim rp-address 10.255.0.200 20 bidir"))),
    33: Case("Kurze Tests sind grün",
        "H1 muss 192.168.3.10 erreichen. Auf dem Transit R2–R3 gelten beidseitig IP-MTU 1400 und eingehend auf R3 nur OSPF, ICMP, TCP sowie UDP 33434–33534. R1 puffert Diagnosemeldungen bis Debugging in 16384 Byte.",
        "Vergleiche DF-Pakete um die MTU-Grenze und einen UDP-Traceroute. Erkläre, weshalb das unbelegte Ziel .99 und ein gefilterter Hop verschiedene Befunde sind. Beende alle Debugs.", (
            Edit("R1", "logging buffered 16384 debugging", "logging buffered 16384 warnings"),
            Edit("R2", "ip mtu 1400", "ip mtu 1300"),
            Edit("R3", "permit udp any any range 33434 33534"),
            Edit("R3", "ip access-group TRANSIT in"))),
    34: Case("Gleiche Symptome, unterschiedliche Reichweite",
        "Area 1 liefert 10.1.16.0/23 als Summe. 10.1.19.0/24 bleibt dort, 10.1.18.0/24 darf nur Area 2 nicht erreichen. 10.2.21.0/24 soll ausschließlich auf R3 aus der Routingtabelle fehlen.",
        "Vergleiche pro Sperre Datenbank und Routingtabelle auf beiden Seiten der Grenze. Wähle jeweils ein erlaubtes Nachbarpräfix als Kontrolle und erhalte die externe Filterung.", (
            Edit("R1", "ip prefix-list A2-IN seq 5 deny 10.1.18.0/24", "ip prefix-list A2-IN seq 5 permit 10.1.18.0/24"),
            Edit("R2", "area 1 filter-list prefix A1-OUT out"),
            Edit("R2", "area 1 range 10.1.16.0 255.255.254.0"),
            Edit("R3", "distribute-list prefix NO-21 in"))),
    35: Case("Die Überwachung muss einen Ausfall erkennen",
        "R1 misst dauerhaft ICMP, UDP-Jitter und TCP 23 zu 10.255.1.4 über R2. Der Messweg muss vom Nutzverkehr getrennt bleiben. Nur Track 1 steuert den Wechsel auf R3 mit Distanz 10. R4 unterstützt die aktiven Messungen.",
        "Teste von H1 den Dienst 10.255.0.4. Unterbrich nur R4 Gi0/0 über Messintervall und Down-Verzögerung hinaus. Stelle den Port wieder her. Vergleiche Messwerte, Track, Dienst und Standardroute in allen drei Phasen inklusive Up-Verzögerung.", (
            Edit("R1", "ip sla schedule 3 life forever start-time now"),
            Edit("R1", "ip route 10.255.1.4 255.255.255.255 10.0.12.2"),
            Edit("R1", "ip route 0.0.0.0 0.0.0.0 10.0.13.2 10"),
            Edit("R4", "ip sla responder"))),
    36: Case("Nachvollziehbare Ereignisverarbeitung",
        "Auf R1 muss REPORT die OSPF-Nachbarn auf der Konsole ausgeben. OSPF-DOWN hängt Nachbarn und Interface-Übersicht an flash:ospf-down.txt an. BACKUP sichert bei „write memory“ zusätzlich nach flash:backup.cfg. Die übrigen Applets bleiben aktiv.",
        "Unterscheide Registrierung, Auslösung und tatsächlichen Inhalt. Vergleiche die Auslöser von „write memory“ und „copy running-config startup-config“. Prüfe, dass ältere Ereignisse erhalten bleiben. Vermeide wiederholte Portwechsel.", (
            Edit("R1", 'action 2.0 cli command "show ip ospf neighbor"', 'action 2.0 cli command "show clock"'),
            Edit("R1", 'action 3.0 puts "$_cli_result"'),
            Edit("R1", 'action 2.0 cli command "copy running-config flash:backup.cfg"', 'action 2.0 cli command "show clock"'),
            Edit("R1", 'action 2.0 cli command "show ip ospf neighbor | append flash:ospf-down.txt"', 'action 2.0 cli command "show clock"'))),
}
