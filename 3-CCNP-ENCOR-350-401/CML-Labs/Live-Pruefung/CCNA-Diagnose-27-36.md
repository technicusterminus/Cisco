# Diagnose aus CCNA-Sicht – Labs 27 bis 36

Die nachstehenden Beobachtungen stammen aus separaten CML-Reparaturinstanzen vom 3. Dezember 2026. Jede Aussage gilt für den genannten Diagnoseweg.

## 27 – Redistribution, Ticket 6

Auf R1 war R2 bereits FULL. Richtung R3 waren beide Transitports up/up. Ein Ping von R3 an 10.0.13.1 erhielt eine Antwort auf zwei Echo Requests. Trotzdem fehlte der Nachbar. `show ip ospf interface brief` zeigte auf R1 Gi0/1 Area 0, auf R3 Gi0/0 Area 1. R3 protokollierte `mismatched area ID from backbone area`.

Nach Zuordnung von R3 Gi0/0 zu Area 0 sah R1 die Nachbarn 10.255.0.2 und 10.255.0.3 als FULL. R1 lernte 10.255.0.3/32 über 10.0.13.2 als OSPF-Intra-Area-Route mit Metrik 2. Tickets 1 bis 5 sind in diesem Durchlauf offen.

## 28 – OSPF-Areatypen, Ticket 1

R2 Gi0/1 und R3 Gi0/0 waren beide OSPF-Area 1 zugeordnet und hatten keinen Nachbarn. Auf R2 meldete `show ip ospf` für Area 1 `It is a stub area`. R3 meldete eine normale Area, null Stub-Areas. Nach Angleichung des Areatyps auf R3 meldete R2 den Nachbarn 192.168.3.1 unter der Transitadresse 10.0.23.2 als FULL/DR. R2 lernte 192.168.1.0/24 mit Metrik 2 über denselben Next-Hop. Beide Echo Requests an 10.0.23.2 kamen zurück. Tickets 2 bis 6 sind offen.

## 29 – PBR, Ticket 5 auf dem Provider-B-Abschnitt

Für die Eingrenzung liefen R3 und R4. Von 10.0.34.1 aus antwortete der nächste Router 10.0.34.2 dreimal. Der Dienst 192.0.2.44 antwortete bei drei Versuchen keinmal. R4 führte die Adresse auf seiner aktiven Loopback0, R3 meldete für den Dienst `% Network not in table`. Nach Ergänzung der statischen /32-Route über 10.0.34.2 antworteten Dienst und Transitnachbar jeweils 3/3. Der End-to-End-Test von H2 und die Policy-Tickets 1 bis 4 bleiben offen.

## 30 – Routing-Capstone, Ticket 1 am Providerlink

Für das eBGP-Peering liefen ISP und R1. R1 zeigte für 198.51.100.2 `Idle`, Remote-AS 65010 und keine Default-Route. Der ISP meldete als eigenes AS 65000. R1 protokollierte `2/2 (peer in wrong AS)`. Nach Korrektur der AS-Nummer war die Sitzung hergestellt. Nach 16 Sekunden zeigte `State/PfxRcd` zunächst 0, beide Zielrouten fehlten und der Ping blieb erfolglos. Bei der Messung nach 55 Sekunden stand der Zähler auf 2. R1 führte 0.0.0.0/0 und 203.0.113.0/24 mit AD 20 über 198.51.100.2. Der Ping von 198.51.100.1 an 203.0.113.1 erhielt 2/2 Antworten. Die Erreichbarkeit aus R2 bis R4 und Tickets 2 bis 8 bleiben offen.

## 31 – MST, Ticket 1 am Link AS2–DS1

Nur DS1 und AS2 liefen. AS2 Gi0/0 war ein verbundener Trunk zu DS1. In MST0 und MST2 stand am Port `P2p Bound(RSTP)`. Beide Switches meldeten den Namen CAMPUS und denselben VLAN-Mapping-Digest. DS1 hatte Revision 1, AS2 Revision 2. AS2 bezeichnete sich in MST0 als regionale Root.

Nach Angleichung der Revision auf AS2 blieb das Mapping-Digest identisch. AS2 zeigte auf Gi0/0 in MST0 nun `Root FWD ... P2p`; die regionale Root entsprach der Bridge-Adresse von DS1. Der Trunk blieb verbunden. Die Boundary zu DS2, die vollständige MST2-Rootwahl und Tickets 2 bis 4 bleiben offen.

Ein Folgeversuch prüfte den Startbestand auf DS1. Im ersten Lauf zeigte DS1 das korrekte Mapping von VLAN 20 auf MST2, meldete für MST2 aber `No mst information available`. Ein frischer DS1 startete mit `vtp mode transparent` vor der ersten VLAN-Definition. Ohne weitere Eingabe waren VLAN 10 USERS, 20 SERVERS und 30 VOICE aktiv, auf Gi0/0 bis Gi0/2 wurden sie als aktiv und weiterleitend geführt, und MST2 meldete die Bridge-Priorität 8194. Der Einzelstart prüfte die lokale Instanz. Der Vergleich der Roots über mehrere Switches gehört weiter zum Campus-Test.

## 32 – Multicast, Ticket 3

Die OSPF-Routen zu den gegenseitigen Loopbacks standen auf R2 und R3 jeweils mit Metrik 2. Bei ausgefallener MSDP-Sitzung erreichte R3 die 10.255.0.2 mit Quelle 10.255.0.3 in beiden Pingversuchen. R2 hatte 10.255.0.3 als MSDP-Partner eingetragen, R3 jedoch 10.255.0.4. Nach Korrektur des Partners auf R3 wechselte dieser zunächst zu `Listen`. Anschließend meldeten beide Seiten `Up`, jeweils mit Loopback0 als Verbindungsquelle und null Resets. Beide SA-Zähler standen bei dieser Messung auf null. SSM, Bidir und der Empfängernachweis aus Ticket 4 bleiben offen (Tickets 1, 2 und 4).

## 33 – ICMP-Debugging, Ticket 4

Nur H1 und R1 liefen. Auf R1 wurde `debug ip icmp` für den Versuch eingeschaltet. H1 erreichte das Gateway 192.168.1.1 mit 3/3 Pings. Auf R1 war ICMP-Debugging aktiv, der Meldungspuffer stand auf `warnings` und enthielt keine Zeile mit `ICMP:`.

Nach Umstellung des Puffers auf `debugging` erreichten dieselben drei Pings das Ziel. Der Puffer enthielt diesmal genau drei `ICMP: echo reply sent` von 192.168.1.1 an 192.168.1.10. Die Konsolenschwelle blieb `informational`. Zum Abschluss meldete `show debugging` nach `undebug all` keine aktiven Debugs. Tickets 1 bis 3 sind offen.

## 34 – OSPF-MTU, Ticket 2

Für den Link liefen R2 und R3. R2 zeigte EXCHANGE, R3 EXSTART. Auf beiden Interfaces meldete `show interfaces` eine MTU von 1500 Bytes. Erst `show ip interface` zeigte die abweichende IPv4-MTU von 1400 auf R3 Gi0/0 gegenüber 1500 auf R2 Gi0/1.

Nach Angleichung der IPv4-MTU an 1500 ergab dieselbe Kontrolle FULL auf R2. R2 lernte 10.255.0.3/32 als OSPF-Intra-Area-Route über 10.0.23.2 mit Metrik 2. Zwei 1500-Byte-Pings mit gesetztem DF-Bit an den Transitnachbarn wurden beantwortet. Tickets 1 und 3 bis 5 bleiben offen.

## 35 – IP SLA, Ticket 3

R1, R2 und R4 bildeten den Primärpfad. Die Hostroute zur Messadresse 10.255.1.4 zeigte auf 10.0.12.2. Der Ping mit Quelle 10.0.12.1 erhielt 2/2 Antworten. Gleichzeitig meldete die laufende UDP-Jitter-Messung `No connection`, null Erfolge und elf Fehlschläge. Auf R4 stand der allgemeine Responder auf `Disabled`.

Nach Aktivierung zählte R4 zwei Kontrollmeldungen von 10.0.12.1 und null Fehler. Der aktuelle Lauf auf R1 lieferte 20 RTT-Werte (2/4/6 ms Minimum/Mittel/Maximum), je 19 Jitter-Stichproben und null Paketverluste in beiden Richtungen. Wegen des separat konfigurierten Schwellenwerts von 1 ms meldete er `Over threshold`; Track 2 stand auf Down. Tickets 1, 2 und die Behebung von Ticket 4 bleiben offen.

## 36 – EEM, Ticket 1

Auf R1 beendete `write memory` das normale Speichern mit `[OK]`. Das Applet BACKUP meldete eine angestoßene Sicherung und stand in der Ereignishistorie als `Actv success`. Trotzdem blieb `dir flash: | include backup.cfg` leer. In der registrierten Aktionsfolge war der Kopierbefehl der erste CLI-Schritt.

Nach Ergänzung von `enable` als erster Applet-Aktion löste derselbe Befehl wieder BACKUP aus. Diesmal listete R1 die Datei `backup.cfg` mit 4770 Bytes und dem Zeitstempel des zweiten Laufs. Im Ereignisverlauf standen anschließend beide Läufe als erfolgreich. Tickets 2 bis 4 sind in diesem Durchlauf offen.
