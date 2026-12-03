# Unabhängige Diagnose in ergänzenden CML-Fällen

## Lab 02 – reguläre Reparaturvariante, Ticket 4, 3. Dezember 2026

Alle drei Router liefen. Auf R2 fehlte der OSPFv3-Nachbar an Gi0/1, während das Interface up/up war. R2 ordnete es Area 1 zu, R3 den gegenüberliegenden Port Gi0/0 Area 0. Die Meldung `AREA_MISMATCH` bestätigte den Unterschied. R2 erreichte die R3-Loopback 2001:db8:ff::3 trotzdem mit 2/2 Antworten von seiner Loopback0. Die vorhandene OSPF-Route lief über Gi0/0 zu R1 und hatte Metrik 60.

Nach Angleichung der Area auf R2 Gi0/1 meldete R2 sowohl R3 auf Gi0/1 als auch R1 auf Gi0/0 als FULL. Die /128-Route zur R3-Loopback wechselte auf Gi0/1 und Metrik 10. Der identische Ping lieferte weiter 2/2 Antworten. Die IPv4-EIGRP-Nachbartabelle auf R2 war in beiden Zuständen leer (AS 101). Die drei EIGRP-Tickets wurden dabei nicht repariert.

## ACL-Werkstatt – Reparaturvariante, 3. Dezember 2026

Der Test umfasste PC1, PC2, den LAN-Switch, R1 und SRV. Auf R1 war LAN-DMZ eingehend auf Gi0/0 gebunden, SRV meldete den HTTP-Server als aktiv. Anfangs erhielt PC1 von 172.16.0.10 null von zwei Echo-Antworten. Auch der TCP-Verbindungsaufbau an Port 80 endete mit `Destination unreachable`. Die allgemeine DMZ-Sperre zählte drei Treffer. Die speziellere ICMP-Freigabe stand dahinter.

Nach Versetzen der ICMP-Freigabe vor die Sperre erhielt PC1 2/2 Antworten. PC2 erhielt 0/2. HTTP fiel weiterhin von beiden PCs aus. Die TCP-Regel prüfte Port 80 an der Quelladresse. Nach Korrektur auf den Zielport erhielten beide Clients beim neuen Verbindungsaufbau `Open` und auf `GET / HTTP/1.0` eine Antwort des Servers mit `HTTP/1.1 401 Unauthorized`. Die ICMP-Gegenproben blieben bei 2/2 für PC1 und 0/2 für PC2. Auf R1 zählten TCP-Freigabe, ICMP-Freigabe und DMZ-Sperre abschließend 13, 6 und 9 Treffer. Die ISP-Strecke und die Bauvariante waren außerhalb dieses Durchlaufs.

## Lab 05 – LACP, Ticket 1, 3. Dezember 2026

SW1 und SW2 liefen mit ihren beiden direkten Links. SW1 zeigte `Po1(SD) LACP Gi0/0(s) Gi0/1(s)`. SW2 zeigte gleichzeitig `Po1(SU)` mit zwei gebündelten Ports, aber einen Strich in der Protokollspalte. SW1 verwendete den aktiven LACP-Modus, SW2 ein statisches Bündel.

Nach Wechsel beider SW2-Ports auf passives LACP meldeten beide Switches `Po1(SU) LACP Gi0/0(P) Gi0/1(P)`. Die Partnerinformationen enthielten auf SW1 zwei passive und auf SW2 zwei aktive Partnerports. Auf Po1 waren VLAN 10 und 20 im Forwarding. Beim Abschalten von SW2 Gi0/1 blieb Po1 über Gi0/0 in Betrieb. Nach dem Wiederanschalten führte SW2 beide Mitglieder wieder mit (P) und zeigte beide LACP-Partnerports. Die Hostverbindung und Tickets 2 bis 4 wurden nicht getestet.

## Lab 06 – MST, Ticket 2, 3. Dezember 2026

Auf SW1 und SW2 waren VLAN 10 und 20 den MST-Instanzen 1 und 2 zugeordnet und am Trunk zugelassen. Im ersten `show interfaces trunk` stand unter den zugelassenen **und aktiven** VLANs `none`. Beide Switches meldeten für MST1 und MST2 `No mst information available`. Erst nach Anlegen der fehlenden VLANs auf beiden Switches ließen sich die Root-Wahlen prüfen.

SW1 war für beide Instanzen Root. In MST2 hatte SW2 die Basispriorität 32768, SW1 die niedrigere 8192. Nach Setzen der vorgesehenen Basispriorität 4096 auf SW2 für MST2 sahen beide Switches SW2 als Root dieser Instanz. SW1 lernte sie über Gi0/0 (angezeigte Priorität 4098 einschließlich Instanz-ID). Als unabhängige Kontrolle blieb SW1 in MST1 Root (4097). Die Access-Switches, der Hostverkehr sowie Tickets 1 und 3 waren außerhalb dieser Teilprüfung.

Ein weiterer frischer Start prüfte die Ursache des fehlenden VLAN-Bestands. Nur SW1 lief. Die einzige Änderung an seinem Reparatur-Starttext war `vtp mode transparent` unmittelbar vor der ersten VLAN-Definition. Ohne manuelle VLAN-Eingabe nach dem Boot zeigte SW1 VTP-Modus Transparent, VLAN 10 USERS, 20 SERVERS und 99 NATIVE jeweils aktiv. Alle drei Trunks führten 10 und 20 als zugelassen und aktiv. Für beide MST-Instanzen war eine Bridge-ID ablesbar. Bau- und Reparaturdatei verwenden diese Reihenfolge jetzt für alle fünf IOSvL2-Switches. Der zusätzliche Bootnachweis gilt für SW1 der Reparaturvariante.

## Routing Assurance – Reparaturfall, 3. Dezember 2026

Alle drei Geräte liefen. PROBE hatte auf beiden Transitinterfaces eine FULL-Nachbarschaft zur EDGE-ID 10.255.0.2. Mit Quelle 10.255.0.1 erhielt PROBE von 203.0.113.10 keine von zwei Antworten und vom Kontrollziel 198.51.100.10 beide. IP SLA 10 meldete `Timeout`.

ISP kündigte EDGE drei /32-Präfixe an, darunter beide Dienste und 203.0.113.99. Die Route zurück zur Messquelle zeigte auf EDGE. Auf EDGE fehlten 203.0.113.10 und 203.0.113.99 sowohl in BGP als auch in der Routingtabelle. Die eingehende Präfixliste SERVICES enthielt ausschließlich das Kontrollziel. Damit war der erste Unterschied zwischen der ausgehenden Ankündigung und dem empfangenen Routenbestand lokalisiert.

Nach Ergänzung der exakten Dienst-/32 und einer erneuten Auswertung der eingehenden Updates stieg der Präfixzähler von 1 auf 2. Die Sitzungsdauer lief weiter. EDGE installierte 203.0.113.10/32 mit AD 20 über 192.0.2.2. ISP kündigte weiterhin alle drei Präfixe an, EDGE führte 203.0.113.99 weder in BGP noch in der Routingtabelle. Am Messpunkt antworteten Dienst und Kontrollziel jeweils 2/2. Der neue SLA-Lauf um 21:33:43 UTC meldete `OK` und 3 ms. Ein früherer Lauf nach der Änderung hatte noch `Timeout` gemeldet.
