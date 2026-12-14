# Live-Prüfung der Reparaturtickets 23 und 24

Untersucht wurden temporäre CML-Labore mit dem gemeinsamen Fehlerstand. Die Tabellen dokumentieren die Befunde an den laufenden Geräten und enthalten Lösungshinweise.

## Lab 24 · IOSv

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | Nach dem Start des ISP erreichte R1 den Nachbarn 5/5, BGP meldete 2/2. R1 erwartete 65010, der ISP war in 65000. | Peer-AS auf R1 korrigiert, BGP Up und ein empfangenes Präfix. |
| 2 | Auf R1 fehlte 203.0.113.0/30. ISP erhielt null Präfixe von R2. | R2 kündigte das Transportnetz nach Ergänzen der network-Zeile an. R1 lernte es mit Pfad 65000 65002. Die Gegenrichtung war noch gestört. |
| 3 | R1 kündigte 198.51.100.0/30 an, der ISP erlaubte .4/30. Auf R2 fehlte die Route. | Eingangsfilter korrigiert und BGP aktualisiert. ISP zeigte das Präfix als besten BGP-Pfad neben seiner Connected-Route. R2 lernte es über 203.0.113.2 und beide Transport-Pings lieferten 3/3. |
| 4 | R1 zielte auf 203.0.113.2, Tunnel up/down, IPsec 0/0. Bereits eine eingehende IKE-Verhandlung in MM_KEY_EXCH. | Ziel auf 203.0.113.1 korrigiert. Nun auch ausgehende Verhandlung, noch kein erfolgreicher Tunnel-Ping. |
| 5 | Unterschiedliche PSKs, MM_KEY_EXCH und 0/2. | Schlüssel auf R2 angeglichen und SAs zurückgesetzt. QM_IDLE, Tunnel up/up, Ping 2/2 und vier Pakete in jeder Richtung. |
| 7 | Kein OSPF-Nachbar trotz Tunnel-Ping, MD5-Schlüssel verschieden. Keine passende Logmeldung auf R1. | Schlüssel auf R2 korrigiert. Beide Seiten erreichten EXSTART. |
| 6 | IP-MTU auf R1 1400, auf R2 1434. | Auf R2 1400 gesetzt. Beide Nachbarn FULL. |
| 8 | R1 ohne Route zum zweiten LAN, H1 zu H2 0/3. | Auf R2 192.168.2.0/24 in OSPF aufgenommen, R1 über 10.99.0.2 auf Tunnel0. H1 zunächst 4/5 und danach 5/5. |
| 9 | Gastnetz global, GUEST ohne Connected-Route, H3 erreichte H1 mit 2/3. | Gi0/2 in GUEST und IP neu gesetzt. Route nur noch in GUEST. H3 zum Gateway nach Wiederholung 5/5, zu H1 0/3. |

## Lab 23 · IOL-XE und IOL-L2-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 7 | SW1 Po1(SD) mit zweimal (s), LACP active. SW2 Po1(SU) mit zweimal (P), statischer Modus on. | SW2 aus dem statischen Bündel gelöst und LACP active gesetzt. Erst (w), dann beidseits Po1(SU), je zwei (P) und zwei Partnerports. VLAN 10 und 20 auf Po1 erlaubt und aktiv. |
| 1 | Auf den IOL-Routern musste zuerst Ethernet0/0 aktiviert werden. H20 erreichte R2 mit 3/3, R1 mit 0/3. SW1 erlaubte Richtung R1 nur VLAN 10. | VLAN 20 zugelassen. Nach STP-Konvergenz erreichte H20 auch R1 mit 3/3. |
| 2 | Beide Router Active ohne Partner in VLAN 10, Meldung zu doppelter Adresse. | Auf R2 HSRPv2 für VLAN 10 aktiviert. R1 Active und R2 Standby für beide VLANs. |
| 6 | SW2 war Root beider VLANs, SW1 zeigte Po1 als Root-Port. | Auf SW2 Priorität 61440 gesetzt. SW1 mit Root-Kosten 0 und SW2 mit Root-Port Po1. |
| 10 | EDGE erreichte 8.8.8.8 mit 3/3, R1 und R2 ohne Default. Beide Hosts scheiterten. | Default in OSPF angekündigt. R1 erhielt O*E2 über 10.0.13.2, R2 zunächst über 10.0.12.1. |
| 4 | H10 erreichte 8.8.8.8 mit 3/3, H20 mit 0/3. Nur 10.10.10.11 in den NAT-Einträgen. | PAT-ACL auf 10.10.0.0/16 erweitert. Beide 3/3, zusätzlicher Eintrag für 10.10.20.12. |
| 3 | R1 über alle drei physischen Ports isoliert. R2 wurde Active, beide Hosts erreichten 8.8.8.8 mit 0/3. | EDGE zu R2 in OSPF aktiviert. R2 FULL, Default über 10.0.23.2 und beide Hosts nach Konvergenz 3/3. Alle R1-Ports wieder aktiviert. |
| 5 | H20 erreichte H10 mit 3/3, deny ohne Treffer. | Allgemeine Freigabe auf R1 hinter deny verschoben. Drei Sperrtreffer, zu H10 0/3, zu 8.8.8.8 weiterhin 3/3. |
| 8 · Peer bestätigt | R2 fragte 10.255.0.33 ab, Reach 0. Auch R1 war anfangs unsynchronisiert. Zunächst auf 10.255.0.3 korrigiert, Ping ab R2-Lo0 3/3. Während EDGE die Drift maß, blieben alle 19 empfangenen Pakete fehlerhaft. | Im Nachtest mit EDGE und R2 über den reparierten OSPF-Link wechselte EDGE zu CTRL, synchron auf Stratum 3. R2 wählte 10.255.0.3 als our_master, sane, valid. Reach stieg von 0 über 3 auf 377, 56 Pakete bei weiterhin 44 Fehlern. Zuletzt R2 auf Stratum 4, FREQ. Der Controller war bei der Abschlussabfrage nicht erreichbar. Der lokale Wechsel auf synchronized bleibt für dieses Ticket offen. |
| 9 | VTY nur für Telnet, SSH ohne RSA-Schlüssel. Auch nach Schlüsselerzeugung wurde SSH abgelehnt, Telnet öffnete die Anmeldung. | Auf R2 VTY auf SSH beschränkt. Telnet abgewiesen und SSH bis zur Passwortabfrage geprüft. Keine Anmeldung durchgeführt. |
