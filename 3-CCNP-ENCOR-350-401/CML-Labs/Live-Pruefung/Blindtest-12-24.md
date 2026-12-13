# Konsolenproben zu den Reparaturlabs 12–19, 23 und 24

Am 13. Dezember 2026 habe ich in temporären CML-Importen je einen Diagnoseweg anhand der Lernaufträge geprüft. Die Befunde beziehen sich auf die genannten Knoten und Tickets. Andere Fehler blieben absichtlich bestehen. Die Prüfungen decken weder die kompletten Labore noch einen Durchlauf durch eine externe Lerngruppe ab.

## Reichweite des Blindversuchs

Zur Vorbereitung dienten Aufgaben, Diagnosehinweise, Lab-Notizen und README-Dateien. Die Startdateien und Lösungsverzeichnisse habe ich zur Diagnose nicht eingesehen. Die README von Lab 16 enthielt im separaten Übungsfall eine ausklappbare Diagnose, die beim Lesen sichtbar wurde. Die Segmentzuordnung war deshalb kein vollständig blinder Test. Die Auflösung steht jetzt in einer separaten Datei.

## 12 · PIM, Ticket 4

Auf R2 fehlte `ip multicast-routing`, die Gruppe 239.1.1.1 war unbekannt. Nach Aktivierung und temporärem Beitritt meldete IGMP die Gruppe auf Loopback0 mit Reporter 10.255.0.2. Die Multicast-Tabelle zeigte `(*, 239.1.1.1)`, RP 10.255.0.2 und Loopback0 als `Forward/Sparse`. Den Beitritt habe ich entfernt und die Interface-Konfiguration kontrolliert. Nur R2 lief. Damit sind der lokale Zustand und der RP-Eintrag belegt, Nachbarschaften und Empfang bei REC1/REC2 bleiben offen.

## 13 · VRF-Lite, Ticket 1

Gi0/0 und Gi0/1 lagen beide in RED. Auf R1 erreichte RED das Ziel 10.1.1.2 mit 5/5, BLUE meldete keine nutzbare Quelladresse. Beim Wechsel von Gi0/1 in BLUE entfernte IOS die IPv4-Adresse. Nach erneuter Vergabe von 10.1.1.1/30 antworteten beide Pings mit 5/5. Routingtabelle und CDP bestätigten RED über Gi0/0 zu CR1 sowie BLUE über Gi0/1 zu CB1.

Für Teil A fehlte im überlappenden Adressplan ein eindeutiges Kontrollziel. Eine temporäre Loopback913 auf R1 mit 192.0.2.13/32 in BLUE ergab dort 3/3 und in RED 0/3. Nach dem Entfernen war die Route in BLUE verschwunden. Dieser Test belegt lokale Tabellentrennung. R2 und die entfernten Kunden waren nicht gestartet.

## 14 · GRE, Ticket 3 im ersten Import

Tunnel0 war auf beiden Routern up/up. CE1 adressierte 203.0.113.11, obwohl Gi0/0 auf CE2 die Adresse 203.0.113.1 hatte. Über den ISP antwortete die physische Adresse vor und nach der Korrektur mit 3/3. Nach Änderung nur des Tunnelziels wechselte der Ping auf 172.16.0.2 von 0/3 auf 3/3.

Die Ausgabe `show crypto ipsec sa` auf CE1 blieb vor und nach dem erfolgreichen Ping bei `No SAs found`. Auf beiden Tunnelinterfaces fehlte in diesem Import die Profilbindung. Es gab keine vergleichbaren SA-Zähler und damit keinen Verschlüsselungsnachweis.

## 15 · LISP, Ticket 2

Die Abfrage `show ip route 10.0.99.1` lieferte auf xTR1 `% Subnet not in table`. Dennoch beantworteten beide Seiten den Ping mit expliziter Quelladresse mit 3/3. CEF bestätigte die Standardrouten über CORE mit 10.0.1.2 auf xTR1 und 10.0.99.2 auf MSMR. Die Einstiegshilfe verweist deshalb nun auf CEF.

xTR1 meldete ITR aktiv und ETR inaktiv. Nach `ipv4 etr` wechselte SITE1 auf dem MSMR von `never / no` zu `yes` mit RLOC 10.0.1.1 und EID 192.168.1.0/24. SITE2 blieb unregistriert. Da nur xTR1, CORE und MSMR liefen, lässt sich daraus kein Fehler bei SITE2 ableiten.

## 16 · VXLAN auf einem Leaf

Im simulierten Fall antworten beide VTEPs. Nur die VLAN-Zuordnung weicht ab. In CML habe ich dagegen ausschließlich LEAF2 gestartet und zwei lokale Fehler getrennt geprüft. Nach dem Bootstrap verlangte NX-OS 10.5(3) ein neues Kennwort für `admin`.

- Vorher war VLAN 10 am Port Eth1/2 aktiv. `show nve vni` zeigte **10010 Down L2 [UC]**. Erst `show running-config vlan 10` zeigte 10011, während NVE1 den Eintrag 10010 enthielt.
- Nach dem Wechsel des VLANs auf 10010 stand dort **Down L2 [10]**. `show nve interface` meldete nur Down. `show interface nve1` bestätigte zusätzlich `admin state is down`.
- Nach `no shutdown` auf NVE1 war 10010 **Up L2 [10]**. Der Peer 10.255.0.1 blieb Down, die OSPF-Nachbarliste leer. Mit einem Leaf lassen sich weder Transportfehler am anderen Ende noch die Übertragung zwischen den Hosts beurteilen.

Die Anleitung unterscheidet nun die beiden Show-Ausgaben, beschreibt die Erstanmeldung und trennt den simulierten Fall vom Reparaturlab.

## 17 · QoS, Tickets 2 und 3

Auf R1 war die Policy WAN vorhanden, aber an Gi0/1 fehlte eine Bindung. Nach `service-policy output WAN` zeigte die Schnittstelle die Child-Policy QUEUE und zunächst nur 20.000 Bit/s. Nach Änderung von `shape average` in der Standardklasse auf 2.000.000 meldete die Ausgabe `target shape rate 2000000`. WAN und QUEUE blieben gebunden. Die Probe auf R1 prüft die wirksame Konfiguration. Durchsatz, EF-Klassifizierung und Markierung am Draht wurden nicht gemessen.

## 18 · NetFlow, Ticket 1

H1 erreichte SRV mit 5/5, doch `show flow interface` blieb leer und MON meldete `has no cache`. Nach Bindung in beiden Richtungen an Gi0/0 von R1 erzeugte derselbe Ping zwei ICMP-Einträge mit je fünf Paketen und 500 Byte. Nach 15 Sekunden Inaktivität waren beide abgelaufen. Die Exportstatistik zeigte ein Paket mit zwei Datensätzen.

Bei einer Wiederholung stieg der Zähler auf zwei Exportpakete und vier Datensätze. Auf SRV zählte eine temporäre, durchgehend erlaubende Eingangs-ACL genau ein zusätzliches UDP-Paket von 10.20.20.1 an 10.20.20.10 Port 2055. Die ACL wurde danach entfernt. Dies belegt die Ankunft am Interface. Eine Dekodierung im Collector oder ein Paketmitschnitt war nicht Teil der Probe.

## 19 · IP SLA, Ticket 5

Nach dem Start von R2 antworteten der Nachbar 10.0.12.2 und das Ziel 2.2.2.2 mit jeweils 3/3. Dieselbe Zieladresse mit Quelle Loopback0 von CSR1 ergab 0/3 und Track 1 meldete Down. R2 fehlte die Rückroute zur SLA-Quelle 1.1.1.1. Nach Eintrag von 1.1.1.1/32 über 10.0.12.1 antworteten alle drei Pings mit 3/3. Beim nächsten Messintervall von zehn Sekunden erschien OK mit 2 ms und Track 1 wechselte auf Up. Auf CSR1 und R2 wurde ausschließlich die Konsolenprobe ausgeführt. API-Client und EEM-Aktionen waren nicht Gegenstand der Prüfung.

## 23 · EtherChannel, Ticket 7

SW1 zeigte LACP mit Po1(SD) und zweimal (s). SW2 meldete scheinbar intaktes Po1(SU) mit zweimal (P), arbeitete aber statisch im Modus On. Beide LACP-Nachbarlisten waren leer. Nach Umstellung von SW2 auf passive erschienen zunächst (w), danach vorübergehend (s). Bei der erneuten Messung zeigten beide Switches LACP, Po1(SU), Gi0/2(P) und Gi0/3(P). SW1 erkannte beide Partner als SP, SW2 als SA. Auf Po1 waren VLAN 10 und 20 auf beiden Seiten zugelassen, aktiv und im Forwarding-Zustand. Der separate Fehler am Trunk Gi0/0 von SW1 blieb bestehen. Die Prüfung umfasste nur SW1 und SW2.

## 24 · eBGP, Ticket 1

R1 erreichte 198.51.100.2 vor und nach dem Eingriff mit 5/5. Trotz funktionierender Direktverbindung blieb die Sitzung zunächst Idle. R1 erwartete AS 65010, der ISP meldete lokal AS 65000. Im Log erschien die Notification 2/2. Nach Korrektur des Peer-AS auf R1 meldete `show ip bgp neighbors` Established. Das eine empfangene Präfix 192.0.2.1/32 war auch in der Routingtabelle über 198.51.100.2 installiert. Der Test umfasste nur R1 und ISP.
