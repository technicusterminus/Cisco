"""Simlets: eine Topologie, mehrere Teilfragen, Konsole mit festen show-Ausgaben.

Jedes Gerät bekommt ein Wörterbuch Befehl -> Ausgabe. Die Konsole erlaubt IOS-Abkürzungen
(sh ip os nei, sh run | sec nat, gi0/2 für GigabitEthernet0/2).
Die Ausgaben sind in sich stimmig: Adressen, Prioritäten und Zähler passen über alle Befehle zusammen.
"""

IP_ROUTE_CODES = """Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       o - ODR, P - periodic downloaded static route, H - NHRP, l - LISP
       + - replicated route, % - next hop override, p - overrides from PfR

Gateway of last resort is not set
"""

FRAGEN = []

# ---------------------------------------------------------------- OSPF
FRAGEN.append({
    "t": "sim", "d": 3, "z": "3.2.b",
    "q": "Simlet OSPF: R2 verbindet Area 0 (R1) mit Area 1 (R3 und R4). Die Nachbarschaft zu R4 kommt nicht hoch. Untersuche R2 und R4 mit show-Befehlen und beantworte die Fragen.",
    "e": "Ein Nachbar, der in EXSTART oder EXCHANGE hängt, deutet fast immer auf unterschiedliche MTU hin: Die Hellos passen, aber die DBD-Pakete werden abgelehnt.",
    "dev": {
        "R2": {
            "show ip ospf neighbor": """
Neighbor ID     Pri   State           Dead Time   Address         Interface
1.1.1.1           1   FULL/DR         00:00:36    10.0.12.1       GigabitEthernet0/0
3.3.3.3           0   FULL/  -        00:00:33    10.0.23.3       GigabitEthernet0/1
4.4.4.4           1   EXSTART/BDR     00:00:38    10.0.24.4       GigabitEthernet0/2""",
            "show ip ospf interface brief": """Interface    PID   Area            IP Address/Mask    Cost  State Nbrs F/C
Lo0          1     0               2.2.2.2/32         1     LOOP  0/0
Gi0/0        1     0               10.0.12.2/24       1     BDR   1/1
Gi0/1        1     1               10.0.23.2/24       1     P2P   1/1
Gi0/2        1     1               10.0.24.2/24       1     DR    0/1""",
            "show interfaces GigabitEthernet0/2": """GigabitEthernet0/2 is up, line protocol is up
  Hardware is iGbE, address is 5254.0002.0002 (bia 5254.0002.0002)
  Internet address is 10.0.24.2/24
  MTU 1400 bytes, BW 1000000 Kbit/sec, DLY 10 usec,
     reliability 255/255, txload 1/255, rxload 1/255
  Encapsulation ARPA, loopback not set
  Keepalive set (10 sec)
  Full Duplex, 1000Mbps, link type is auto, media type is RJ45""",
            "show ip route ospf": IP_ROUTE_CODES + """
      1.0.0.0/32 is subnetted, 1 subnets
O        1.1.1.1 [110/2] via 10.0.12.1, 00:14:30, GigabitEthernet0/0
      3.0.0.0/32 is subnetted, 1 subnets
O        3.3.3.3 [110/2] via 10.0.23.3, 00:14:22, GigabitEthernet0/1""",
        },
        "R4": {
            "show ip ospf interface brief": """Interface    PID   Area            IP Address/Mask    Cost  State Nbrs F/C
Lo0          1     1               4.4.4.4/32         1     LOOP  0/0
Gi0/0        1     1               10.0.24.4/24       1     BDR   0/1""",
            "show interfaces GigabitEthernet0/0": """GigabitEthernet0/0 is up, line protocol is up
  Hardware is iGbE, address is 5254.0004.0001 (bia 5254.0004.0001)
  Internet address is 10.0.24.4/24
  MTU 1500 bytes, BW 1000000 Kbit/sec, DLY 10 usec,
     reliability 255/255, txload 1/255, rxload 1/255
  Encapsulation ARPA, loopback not set
  Keepalive set (10 sec)
  Full Duplex, 1000Mbps, link type is auto, media type is RJ45""",
        },
    },
    "s": [
        {"q": "Welche Rolle hat R2 in der OSPF-Topologie?",
         "o": ["Area Border Router", "ASBR", "Interner Router in Area 0", "Interner Router in Area 1"],
         "c": [0],
         "e": "R2 hat Schnittstellen in Area 0 (Lo0, Gi0/0) und in Area 1 (Gi0/1, Gi0/2). Damit ist R2 ABR. ASBR wäre R2 nur mit Redistribution."},
        {"q": "Warum wird die Nachbarschaft zwischen R2 und R4 nicht FULL?",
         "o": ["Die MTU auf beiden Seiten des Links ist unterschiedlich", "Die Area-ID passt nicht",
               "Hello- und Dead-Timer passen nicht", "Beide Router haben dieselbe Router-ID"],
         "c": [0],
         "e": "R2 Gi0/2 hat MTU 1400, R4 Gi0/0 MTU 1500. Die Hellos passen, deshalb sieht R2 den Nachbarn und wählt DR und BDR. Die DBD-Pakete von R4 kündigen aber 1500 Byte an, R2 lehnt sie ab und bleibt in EXSTART. Bei falscher Area oder falschen Timern gäbe es gar keinen Eintrag in der Nachbartabelle."},
        {"q": "Welche zwei Maßnahmen bringen die Nachbarschaft zu R4 in den Zustand FULL?",
         "o": ["`mtu 1500` auf R2 Gi0/2", "`ip ospf mtu-ignore` auf R2 Gi0/2",
               "`ip ospf network point-to-point` auf R4 Gi0/0", "`ip ospf priority 0` auf R2 Gi0/2",
               "`area 1 stub` auf R2"],
         "c": [0, 1],
         "e": "Sauber ist gleiche MTU auf beiden Seiten. `ip ospf mtu-ignore` auf der Seite, die ablehnt (hier R2 mit der kleineren MTU), schaltet nur die Prüfung ab und löst das eigentliche Problem nicht. Netztyp und Priorität ändern nichts am DBD-Austausch."},
        {"q": "Welcher OSPF-Netztyp ist auf R2 Gi0/1 aktiv?",
         "o": ["Point-to-Point", "Broadcast", "Non-Broadcast", "Point-to-Multipoint"],
         "c": [0],
         "e": "Der Zustand P2P in `show ip ospf interface brief` und FULL/- mit Priorität 0 in der Nachbartabelle zeigen Point-to-Point: Es gibt keinen DR und keinen BDR."},
    ],
})

# ---------------------------------------------------------------- BGP
FRAGEN.append({
    "t": "sim", "d": 3, "z": "3.2.c",
    "q": "Simlet eBGP: R1 (AS 65001) ist an ISP-A (AS 65100, 10.1.12.2) und ISP-B (AS 65200, 10.1.13.3) angebunden. Auf die Updates von ISP-A wirkt eingehend die Route-Map FROM-A. Untersuche R1.",
    "e": "Der Pfadauswahl-Algorithmus prüft in dieser Reihenfolge: Weight, Local Preference, lokal erzeugt, AS-Path-Länge, Origin, MED, eBGP vor iBGP, IGP-Metrik zum Next Hop.",
    "dev": {
        "R1": {
            "show ip bgp": """BGP table version is 14, local router ID is 1.1.1.1
Status codes: s suppressed, d damped, h history, * valid, > best, i - internal,
              r RIB-failure, S Stale, m multipath, b backup-path, f RT-Filter,
              x best-external, a additional-path, c RIB-compressed,
              t secondary path, L long-lived-stale,
Origin codes: i - IGP, e - EGP, ? - incomplete
RPKI validation codes: V valid, I invalid, N Not found

     Network          Next Hop            Metric LocPrf Weight Path
 *>   192.0.2.0        0.0.0.0                  0         32768 i
 *    198.51.100.0     10.1.13.3                              0 65200 65300 i
 *>                    10.1.12.2                     200      0 65100 65300 i
 *>   203.0.113.0      10.1.13.3                              0 65200 i
 *                     10.1.12.2                              0 65100 65300 65200 i""",
            "show ip bgp summary": """BGP router identifier 1.1.1.1, local AS number 65001
BGP table version is 14, main routing table version 14
3 network entries using 744 bytes of memory
5 path entries using 680 bytes of memory
2/2 BGP path/bestpath attribute entries using 576 bytes of memory
4 BGP AS-PATH entries using 128 bytes of memory

Neighbor        V           AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
10.1.12.2       4        65100      48      45       14    0    0 00:38:12        2
10.1.13.3       4        65200      47      46       14    0    0 00:38:09        2""",
            "show route-map FROM-A": """route-map FROM-A, permit, sequence 10
  Match clauses:
    ip address prefix-lists: PL-A-PREF
  Set clauses:
    local-preference 200
  Policy routing matches: 0 packets, 0 bytes
route-map FROM-A, permit, sequence 20
  Match clauses:
  Set clauses:
  Policy routing matches: 0 packets, 0 bytes""",
            "show ip prefix-list": """ip prefix-list PL-A-PREF: 1 entries
   seq 5 permit 198.51.100.0/24""",
            "show running-config | section router bgp": """router bgp 65001
 bgp log-neighbor-changes
 network 192.0.2.0
 neighbor 10.1.12.2 remote-as 65100
 neighbor 10.1.12.2 route-map FROM-A in
 neighbor 10.1.13.3 remote-as 65200""",
        },
    },
    "s": [
        {"q": "Warum nutzt R1 für 198.51.100.0/24 den Pfad über ISP-A?",
         "o": ["Local Preference 200 durch FROM-A Sequenz 10", "Kürzerer AS-Path",
               "Niedrigere Router-ID von ISP-A", "Höheres Weight des Pfads über ISP-A"],
         "c": [0],
         "e": "Beide Pfade haben zwei AS im Pfad und Weight 0. Sequenz 10 von FROM-A trifft 198.51.100.0/24 über PL-A-PREF und setzt Local Preference 200. Der andere Pfad hat den Standard 100 (in der Tabelle leer dargestellt). Local Preference wird vor der AS-Path-Länge verglichen."},
        {"q": "Warum gewinnt für 203.0.113.0/24 der Pfad über ISP-B?",
         "o": ["Kürzerer AS-Path (1 statt 3 AS)", "Höhere Local Preference", "Niedrigerer MED", "Älterer Pfad"],
         "c": [0],
         "e": "Für 203.0.113.0/24 setzt FROM-A nichts (Sequenz 20 ohne set), beide Pfade haben Local Preference 100. Danach entscheidet die AS-Path-Länge: 65200 gegen 65100 65300 65200."},
        {"q": "Ein Kollege löscht `route-map FROM-A permit 20`. Was passiert nach einem Soft-Reset mit den Präfixen von ISP-A?",
         "o": ["Nur 198.51.100.0/24 wird von ISP-A noch angenommen, 203.0.113.0/24 nicht mehr",
               "Alle Präfixe von ISP-A werden weiter angenommen, nur ohne Local Preference",
               "Die BGP-Sitzung zu ISP-A geht down", "Alle Präfixe von ISP-A werden abgewiesen"],
         "c": [0],
         "e": "Am Ende jeder Route-Map steht ein implizites deny. Ohne Sequenz 20 passiert nur, was Sequenz 10 trifft. Die Sitzung bleibt bestehen, R1 filtert nur. 203.0.113.0/24 bleibt über ISP-B erreichbar."},
        {"q": "Welche Spalte zeigt, wie viele Präfixe R1 von einem Nachbarn angenommen hat, und was stünde dort, wenn die Sitzung nicht steht?",
         "o": ["State/PfxRcd; ein Zustand wie Idle oder Active statt einer Zahl",
               "MsgRcvd; der Wert 0", "TblVer; der Wert 0", "InQ; eine wachsende Zahl"],
         "c": [0],
         "e": "Steht die Sitzung (Established), zeigt State/PfxRcd die Zahl angenommener Präfixe. Sonst steht dort der Zustand, etwa Idle, Active oder Idle (Admin) nach `neighbor shutdown`."},
    ],
})

# ---------------------------------------------------------------- HSRP
FRAGEN.append({
    "t": "sim", "d": 3, "z": "3.3.c",
    "q": "Simlet HSRP: D1 und D2 sind Gateway für VLAN 10 (10.10.10.0/24) und VLAN 20 (10.20.20.0/24). Geplant ist: D1 aktiv für beide VLANs. Seit einigen Minuten ist D2 aktiv für VLAN 10. Untersuche D1 und D2.",
    "e": "Tracking senkt die Priorität, wenn das verfolgte Objekt ausfällt. Übernehmen kann ein Router mit höherer Priorität aber nur mit Preemption.",
    "dev": {
        "D1": {
            "show standby brief": """                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10    90 P Standby 10.10.10.3      local           10.10.10.1
Vl20        20   110 P Active  local           10.20.20.3      10.20.20.1""",
            "show standby vlan10": """Vlan10 - Group 10
  State is Standby
    4 state changes, last state change 00:02:11
  Virtual IP address is 10.10.10.1
  Active virtual MAC address is 0000.0c07.ac0a (MAC Not In Use)
    Local virtual MAC address is 0000.0c07.ac0a (v1 default)
  Hello time 3 sec, hold time 10 sec
    Next hello sent in 1.408 secs
  Preemption enabled
  Active router is 10.10.10.3, priority 100 (expires in 9.024 sec)
  Standby router is local
  Priority 90 (configured 110)
    Track object 1 state Down decrement 20
  Group name is "hsrp-Vl10-10" (default)""",
            "show track": """Track 1
  Interface GigabitEthernet1/0/1 line-protocol
  Line protocol is Down
    2 changes, last change 00:02:13
  Tracked by:
    HSRP Vlan10 10""",
            "show ip interface brief": """Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES unset  administratively down down
Vlan10                 10.10.10.2      YES manual up                    up
Vlan20                 10.20.20.2      YES manual up                    up
GigabitEthernet1/0/1   10.0.1.2        YES manual down                  down
GigabitEthernet1/0/2   unassigned      YES unset  up                    up""",
        },
        "D2": {
            "show standby brief": """                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   100 P Active  local           10.10.10.2      10.10.10.1
Vl20        20   100   Standby 10.20.20.2      local           10.20.20.1""",
        },
    },
    "s": [
        {"q": "Warum ist D2 aktiv für VLAN 10?",
         "o": ["Der Uplink Gi1/0/1 von D1 ist down, Tracking senkt D1 auf 90, D2 mit 100 und Preemption übernimmt",
               "D2 hat die höhere IP-Adresse und gewinnt bei gleicher Priorität",
               "D1 hat keine Preemption für VLAN 10", "Die Hello-Timer passen nicht zusammen"],
         "c": [0],
         "e": "`show standby vlan10` zeigt Priority 90 (configured 110) und Track object 1 state Down decrement 20. `show track` nennt den Grund: Gi1/0/1 line-protocol down. D2 hat 100 und Preemption (P), also übernimmt D2."},
        {"q": "Gi1/0/1 auf D1 kommt wieder hoch. Was passiert in VLAN 10?",
         "o": ["D1 kehrt auf Priorität 110 zurück und wird wegen Preemption wieder aktiv",
               "D2 bleibt aktiv, bis D2 ausfällt", "Beide werden aktiv, bis die Hold-Time abläuft",
               "D1 bleibt Standby, weil D2 die höhere IP-Adresse hat"],
         "c": [0],
         "e": "Mit Tracking-Objekt Up gilt wieder die konfigurierte Priorität 110. D1 hat Preemption, also übernimmt D1 die aktive Rolle."},
        {"q": "Welche virtuelle MAC-Adresse verwenden Hosts in VLAN 20 als Gateway-MAC?",
         "o": ["0000.0c07.ac14", "0000.0c07.ac20", "0000.0c9f.f014", "0000.5e00.0114"],
         "c": [0],
         "e": "HSRPv1 bildet die MAC als 0000.0c07.acXX mit der Gruppe in Hex: 20 = 0x14. HSRPv2 nutzt 0000.0c9f.fXXX, VRRP 0000.5e00.01XX."},
        {"q": "D2 hat für VLAN 20 keine Preemption. Welche Aussage stimmt?",
         "o": ["Das stört nicht: D1 hat die höhere Priorität und selbst Preemption, D1 holt sich die aktive Rolle nach einem Neustart zurück",
               "D2 kann in VLAN 20 nie aktiv werden",
               "Nach einem Neustart von D1 bleibt D2 dauerhaft aktiv für VLAN 20",
               "Ohne Preemption auf beiden Seiten bildet sich keine HSRP-Gruppe"],
         "c": [0],
         "e": "Preemption braucht nur der Router, der übernehmen soll. Fällt D1 aus, wird D2 ohne Preemption trotzdem aktiv, denn der Wechsel bei Ausfall ist keine Preemption."},
    ],
})

# ---------------------------------------------------------------- NAT
FRAGEN.append({
    "t": "sim", "d": 3, "z": "3.3.b",
    "q": "Simlet NAT: R1 übersetzt für das LAN hinter Gi0/0 ins Internet (Gi0/1). Der Webserver 192.168.1.50 soll von außen erreichbar sein. Benutzer im neuen Netz 192.168.2.0/24 (ebenfalls hinter Gi0/0, über einen L3-Switch) melden: kein Internet. Untersuche R1.",
    "e": "Dynamische NAT greift nur für Verkehr, der von einer inside- zu einer outside-Schnittstelle geht und von der referenzierten ACL erlaubt wird.",
    "dev": {
        "R1": {
            "show ip nat translations": """Pro Inside global         Inside local          Outside local         Outside global
tcp 203.0.113.5:51544     192.168.1.10:51544    198.51.100.20:443     198.51.100.20:443
udp 203.0.113.5:53122     192.168.1.10:53122    9.9.9.9:53            9.9.9.9:53
tcp 203.0.113.5:49822     192.168.1.11:49822    198.51.100.20:443     198.51.100.20:443
--- 203.0.113.10          192.168.1.50          ---                   ---
tcp 203.0.113.10:443      192.168.1.50:443      198.51.100.77:60122   198.51.100.77:60122
Total number of translations: 5""",
            "show ip nat statistics": """Total active translations: 5 (1 static, 4 dynamic; 4 extended)
Outside interfaces:
  GigabitEthernet0/1
Inside interfaces:
  GigabitEthernet0/0
Hits: 18734  Misses: 212
Expired translations: 198
Dynamic mappings:
-- Inside Source
[Id: 1] access-list NAT-INSIDE interface GigabitEthernet0/1 refcount 3
nat-limit statistics:
 max entry: max allowed 0, used 0, missed 0""",
            "show running-config | section ip nat": """interface GigabitEthernet0/0
 ip address 192.168.1.1 255.255.255.0
 ip nat inside
interface GigabitEthernet0/1
 ip address 203.0.113.5 255.255.255.0
 ip nat outside
ip nat inside source list NAT-INSIDE interface GigabitEthernet0/1 overload
ip nat inside source static 192.168.1.50 203.0.113.10""",
            "show access-lists": """Standard IP access list NAT-INSIDE
    10 permit 192.168.1.0, wildcard bits 0.0.0.255 (2034 matches)""",
            "show ip interface brief": """Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.168.1.1     YES manual up                    up
GigabitEthernet0/1     203.0.113.5     YES manual up                    up
GigabitEthernet0/2     unassigned      YES unset  administratively down down""",
        },
    },
    "s": [
        {"q": "Was ist die Inside-Global-Adresse des Webservers?",
         "o": ["203.0.113.10", "192.168.1.50", "203.0.113.5", "198.51.100.77"],
         "c": [0],
         "e": "Inside global ist die Adresse, unter der ein innerer Host außen erscheint. Die statische Zeile ohne Ports bildet 192.168.1.50 fest auf 203.0.113.10 ab. 198.51.100.77 ist ein äußerer Client (outside)."},
        {"q": "Warum wird 192.168.2.0/24 nicht übersetzt?",
         "o": ["Die ACL NAT-INSIDE erlaubt nur 192.168.1.0/24", "Gi0/0 fehlt `ip nat inside`",
               "Der Pool ist erschöpft", "Für PAT fehlt das Schlüsselwort overload"],
         "c": [0],
         "e": "Gi0/0 ist inside, Gi0/1 outside, overload ist gesetzt. Die ACL enthält aber nur 192.168.1.0/24. Lösung: `ip access-list standard NAT-INSIDE` und `20 permit 192.168.2.0 0.0.0.255`."},
        {"q": "Welche NAT-Form zeigen die Einträge mit 203.0.113.5?",
         "o": ["PAT mit der Adresse der äußeren Schnittstelle", "Statische NAT", "Dynamische NAT aus einem Pool ohne Portübersetzung", "Twice-NAT"],
         "c": [0],
         "e": "Mehrere innere Hosts teilen sich 203.0.113.5, die Adresse von Gi0/1, und werden über Ports unterschieden: `interface GigabitEthernet0/1 overload`."},
        {"q": "Bei 192.168.1.50 gibt es zwei Einträge. Welche zwei Aussagen stimmen?",
         "o": ["Die Zeile mit --- ist der statische Eintrag selbst, er gilt dauerhaft",
               "Die Zeile mit tcp und Ports ist eine aktive Verbindung, die über den statischen Eintrag entstand",
               "Der Server ist doppelt konfiguriert, eine Zeile muss weg",
               "Die tcp-Zeile verschwindet erst mit `clear ip nat translation *` und nie von selbst"],
         "c": [0, 1],
         "e": "Statische Einträge stehen dauerhaft in der Tabelle. Jede Verbindung darüber erzeugt einen erweiterten Eintrag mit Ports, der nach dem Timeout von selbst abläuft."},
    ],
})

# ---------------------------------------------------------------- RSTP
FRAGEN.append({
    "t": "sim", "d": 3, "z": "3.1.c",
    "q": "Simlet Rapid PVST+: SW2 hängt über Gi1/0/1 an SW1 und über Gi1/0/2 an SW3. An Gi1/0/10 ist ein PC. Untersuche SW2 für VLAN 10.",
    "e": "RSTP kennt die Rollen Root, Designated, Alternate und Backup. Alternate ist ein Ersatzweg zur Root Bridge über eine andere Bridge, er blockiert (Discarding).",
    "dev": {
        "SW2": {
            "show spanning-tree vlan 10": """
VLAN0010
  Spanning tree enabled protocol rstp
  Root ID    Priority    24586
             Address     5254.0001.0001
             Cost        4
             Port        1 (GigabitEthernet1/0/1)
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    32778  (priority 32768 sys-id-ext 10)
             Address     5254.0002.0002
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec

Interface           Role Sts Cost      Prio.Nbr Type
------------------- ---- --- --------- -------- --------------------------------
Gi1/0/1             Root FWD 4         128.1    P2p
Gi1/0/2             Altn BLK 4         128.2    P2p
Gi1/0/10            Desg FWD 4         128.10   P2p Edge""",
            "show cdp neighbors": """Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone,
                  D - Remote, C - CVTA, M - Two-port Mac Relay

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW1              Gig 1/0/1         152              S I   C9300-24T Gig 1/0/1
SW3              Gig 1/0/2         139              S I   C9300-24T Gig 1/0/2

Total cds entries displayed : 2""",
            "show running-config interface GigabitEthernet1/0/10": """Building configuration...

Current configuration : 112 bytes
!
interface GigabitEthernet1/0/10
 switchport access vlan 10
 switchport mode access
 spanning-tree portfast
end""",
        },
    },
    "s": [
        {"q": "Welcher Switch ist Root Bridge für VLAN 10, und mit welcher konfigurierten Priorität?",
         "o": ["SW1 mit Priorität 24576", "SW1 mit Priorität 24586", "SW2 mit Priorität 32768", "SW3, weil Gi1/0/2 blockiert"],
         "c": [0],
         "e": "Die Root-MAC 5254.0001.0001 liegt hinter Gi1/0/1, laut CDP SW1. 24586 ist die Bridge-Priorität einschließlich sys-id-ext: 24576 + VLAN 10. Konfiguriert ist 24576, etwa durch `spanning-tree vlan 10 root primary` oder `priority 24576`."},
        {"q": "Was bedeutet die Rolle Altn auf Gi1/0/2?",
         "o": ["Ein blockierter Ersatzweg zur Root Bridge über SW3, der bei Ausfall von Gi1/0/1 sofort übernehmen kann",
               "Ein Backup-Port zu einem zweiten Port desselben Segments",
               "Der Port ist wegen eines Fehlers deaktiviert", "Der Port leitet nur BPDUs weiter, aber blockiert nichts"],
         "c": [0],
         "e": "Alternate ist ein Ersatz-Root-Port über eine andere Bridge. Backup wäre ein zweiter Port zum selben Segment derselben Bridge (heute praktisch nur mit Hubs). Alternate blockiert Daten, empfängt aber weiter BPDUs."},
        {"q": "An Gi1/0/10 wird statt des PCs ein Switch angeschlossen, der BPDUs sendet. Was passiert mit der gezeigten Konfiguration?",
         "o": ["Der Port verliert den Edge-Status und nimmt normal an RSTP teil", "Der Port geht in err-disabled",
               "Der Port ignoriert die BPDUs und bleibt Edge", "Der Port wird Root-Port, weil er zuletzt eine BPDU empfangen hat"],
         "c": [0],
         "e": "PortFast allein schützt nicht. Ein Edge-Port, der eine BPDU empfängt, wird zu einem normalen Port. err-disabled gibt es erst mit `spanning-tree bpduguard enable` (oder global `portfast bpduguard default`)."},
    ],
})

# ---------------------------------------------------------------- EtherChannel
FRAGEN.append({
    "t": "sim", "d": 3, "z": "3.1.b",
    "q": "Simlet EtherChannel: Zwischen SW1 und SW2 sollen drei Links als LACP-Kanal Po1 laufen. Ein Link trägt keinen Verkehr. Untersuche SW1.",
    "e": "Alle Mitglieder eines Kanals brauchen gleiche Einstellungen: Geschwindigkeit, Duplex, Switchport-Modus, native VLAN und erlaubte VLANs. Abweichende Ports werden suspendiert.",
    "dev": {
        "SW1": {
            "show etherchannel summary": """Flags:  D - down        P - bundled in port-channel
        I - stand-alone s - suspended
        H - Hot-standby (LACP only)
        R - Layer3      S - Layer2
        U - in use      f - failed to allocate aggregator

        M - not in use, minimum links not met
        u - unsuitable for bundling
        w - waiting to be aggregated
        d - default port

        A - formed by Auto LAG


Number of channel-groups in use: 1
Number of aggregators:           1

Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SU)         LACP      Gi1/0/1(P)  Gi1/0/2(P)  Gi1/0/3(s)""",
            "show logging": """Log Buffer (4096 bytes):

*Dec  8 09:14:02.118: %LINK-3-UPDOWN: Interface GigabitEthernet1/0/3, changed state to up
*Dec  8 09:14:04.390: %EC-5-CANNOT_BUNDLE2: Gi1/0/3 is not compatible with Gi1/0/1 and will be suspended (vlan mask is different)""",
            "show running-config interface GigabitEthernet1/0/2": """Building configuration...

Current configuration : 151 bytes
!
interface GigabitEthernet1/0/2
 switchport trunk allowed vlan 10,20,30
 switchport mode trunk
 channel-group 1 mode active
end""",
            "show running-config interface GigabitEthernet1/0/3": """Building configuration...

Current configuration : 148 bytes
!
interface GigabitEthernet1/0/3
 switchport trunk allowed vlan 10,20
 switchport mode trunk
 channel-group 1 mode active
end""",
            "show etherchannel load-balance": """EtherChannel Load-Balancing Configuration:
        src-dst-ip

EtherChannel Load-Balancing Addresses Used Per-Protocol:
Non-IP: Source XOR Destination MAC address
  IPv4: Source XOR Destination IP address
  IPv6: Source XOR Destination IP address""",
        },
    },
    "s": [
        {"q": "Warum ist Gi1/0/3 suspendiert?",
         "o": ["Die Liste der erlaubten VLANs weicht von den anderen Mitgliedern ab", "Auf SW2 fehlt LACP",
               "Gi1/0/3 hat eine andere Geschwindigkeit", "LACP erlaubt höchstens zwei aktive Links"],
         "c": [0],
         "e": "Das Log nennt den Grund (vlan mask is different), die Konfiguration zeigt ihn: 10,20 statt 10,20,30. LACP bündelt bis zu 8 aktive Links."},
        {"q": "Welche zwei Moduskombinationen bilden keinen Kanal?",
         "o": ["passive auf beiden Seiten", "on auf der einen, active auf der anderen Seite",
               "active auf beiden Seiten", "active auf der einen, passive auf der anderen Seite",
               "on auf beiden Seiten"],
         "c": [0, 1],
         "e": "passive wartet nur, also braucht es mindestens eine Seite active. on spricht kein LACP und passt nur zu on."},
        {"q": "Der Verkehr läuft fast nur über einen Link, weil alle Clients mit einem einzigen Server reden. Welche Einstellung verteilt besser?",
         "o": ["`port-channel load-balance src-dst-mixed-ip-port`", "`port-channel load-balance src-ip`",
               "`lacp rate fast`", "`lacp max-bundle 3`"],
         "c": [0],
         "e": "Mit src-dst-ip ergibt jedes Paar aus Quell- und Ziel-IP genau einen Link. Nimmt man die Ports dazu, verteilen sich auch die Sitzungen zwischen denselben zwei Hosts. src-ip verteilt bei vielen Clients, aber nicht besser als src-dst-ip. LACP-Rate und max-bundle ändern die Verteilung nicht."},
    ],
})

# ---------------------------------------------------------------- Redistribution mit Route-Map (Lab 37)
FRAGEN.append({
    "t": "sim", "d": 3, "z": "3.2.a",
    "q": "Simlet Redistribution: R1 verteilt statische Routen in OSPF. Nur Präfixe aus 10.50.0.0/16 mit Länge /24 oder /25 sollen in OSPF erscheinen, solche mit Tag 7 als E1, der Rest als E2. Untersuche R1 und R3.",
    "e": "Eine Route-Map bei der Redistribution filtert und setzt Attribute in einem Schritt. Was keine Sequenz trifft, fällt durch das implizite deny.",
    "dev": {
        "R1": {
            "show running-config | section router ospf": """router ospf 1
 router-id 1.1.1.1
 redistribute static subnets route-map STATIC-TO-OSPF
 network 10.0.12.0 0.0.0.255 area 0""",
            "show route-map STATIC-TO-OSPF": """route-map STATIC-TO-OSPF, permit, sequence 10
  Match clauses:
    ip address prefix-lists: P50
    tag 7
  Set clauses:
    metric-type type-1
    metric 50
  Policy routing matches: 0 packets, 0 bytes
route-map STATIC-TO-OSPF, permit, sequence 20
  Match clauses:
    ip address prefix-lists: P50
  Set clauses:
    metric 100
  Policy routing matches: 0 packets, 0 bytes""",
            "show ip prefix-list": """ip prefix-list P50: 1 entries
   seq 5 permit 10.50.0.0/16 ge 24 le 25""",
            "show ip route static": """Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       O - OSPF, IA - OSPF inter area, E1 - OSPF external type 1, E2 - OSPF external type 2

Gateway of last resort is not set

      10.0.0.0/8 is variably subnetted, 7 subnets, 5 masks
S        10.50.0.0/16 [1/0] via 192.168.99.2
S        10.50.1.0/24 [1/0] via 192.168.99.2
S        10.50.2.0/24 [1/0] via 192.168.99.2
S        10.50.3.128/25 [1/0] via 192.168.99.2
S        10.50.4.0/26 [1/0] via 192.168.99.2""",
            "show running-config | include ip route": """ip route 10.50.0.0 255.255.0.0 192.168.99.2
ip route 10.50.1.0 255.255.255.0 192.168.99.2
ip route 10.50.2.0 255.255.255.0 192.168.99.2 tag 7
ip route 10.50.3.128 255.255.255.128 192.168.99.2 tag 7
ip route 10.50.4.0 255.255.255.192 192.168.99.2 tag 7""",
        },
        "R3": {
            "show ip route ospf": """Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       O - OSPF, IA - OSPF inter area, E1 - OSPF external type 1, E2 - OSPF external type 2

Gateway of last resort is not set

      10.0.0.0/8 is variably subnetted, 6 subnets, 3 masks
O        10.0.12.0/24 [110/2] via 10.0.23.2, 00:21:40, GigabitEthernet0/0
O E2     10.50.1.0/24 [110/100] via 10.0.23.2, 00:03:12, GigabitEthernet0/0
O E1     10.50.2.0/24 [110/52] via 10.0.23.2, 00:03:12, GigabitEthernet0/0
O E1     10.50.3.128/25 [110/52] via 10.0.23.2, 00:03:12, GigabitEthernet0/0""",
        },
    },
    "s": [
        {"q": "Warum fehlt 10.50.4.0/26 bei R3, obwohl die Route Tag 7 trägt?",
         "o": ["/26 liegt außerhalb von ge 24 le 25, keine Sequenz trifft, das implizite deny filtert",
               "Sequenz 10 trifft, aber metric-type type-1 verhindert die Redistribution",
               "Ohne das Schlüsselwort subnets werden nur klassenvolle Netze verteilt",
               "OSPF verteilt keine Routen mit Tag"],
         "c": [0],
         "e": "Beide Sequenzen verlangen P50. 10.50.4.0/26 passt nicht zu ge 24 le 25. Ohne passende Sequenz greift das implizite deny am Ende der Route-Map."},
        {"q": "Warum fehlt 10.50.0.0/16?",
         "o": ["Die Länge /16 liegt nicht im Bereich ge 24 le 25", "Klassenvolle Netze werden nie verteilt",
               "Das Netz ist kleiner als die Summary", "Ohne Tag wird nichts verteilt"],
         "c": [0],
         "e": "Steht ge in der Prefix-Liste, gilt die /16 nur noch als Bereich, in dem die Präfixe liegen müssen. Die Länge muss zwischen 24 und 25 liegen. 10.50.1.0/24 hat auch kein Tag und erscheint trotzdem, über Sequenz 20."},
        {"q": "Warum zeigt R3 für die E1-Routen die Metrik 52 und für die E2-Route 100?",
         "o": ["E1 addiert die internen Kosten zum ASBR (50 + 2), E2 behält die gesetzte Metrik",
               "E1 verdoppelt die Metrik nicht, E2 schon", "R3 rundet E2-Metriken auf",
               "Die Metrik hängt vom Tag ab"],
         "c": [0],
         "e": "Bei E1 kommen zur externen Metrik die OSPF-Kosten bis zum ASBR hinzu (hier 2). Bei E2 bleibt die externe Metrik stehen. Bei Gleichstand vergleicht OSPF erst danach die Kosten zum ASBR."},
    ],
})

# ---------------------------------------------------------------- IP SLA und Tracking
FRAGEN.append({
    "t": "sim", "d": 4, "z": "4.4",
    "q": "Simlet IP SLA: R1 hat zwei Default-Routen. Die primäre über ISP-A (10.1.12.2) hängt an Track 1, die Ersatzroute über ISP-B (10.1.13.3) hat AD 250. Seit heute früh läuft der Verkehr über ISP-B. Untersuche R1.",
    "e": "Eine statische Route mit `track` steht nur in der Routing-Tabelle, solange das Tracking-Objekt Up ist. Eine Floating Static Route mit höherer AD springt dann ein.",
    "dev": {
        "R1": {
            "show ip sla statistics": """IPSLAs Latest Operation Statistics

IPSLA operation id: 10
        Latest RTT: NoConnection/Busy/Timeout
Latest operation start time: 07:42:10 CET Tue Dec 8 2026
Latest operation return code: Timeout
Number of successes: 2817
Number of failures: 41
Operation time to live: Forever""",
            "show ip sla configuration": """IP SLAs Infrastructure Engine-III
Entry number: 10
Type of operation to perform: icmp-echo
Target address/Source interface: 192.0.2.1/GigabitEthernet0/1
Type Of Service parameter: 0x0
Request size (ARR data portion): 28
Operation timeout (milliseconds): 5000
Verify data: No
Vrf Name:
Schedule:
   Operation frequency (seconds): 10  (not considered if randomly scheduled)
   Next Scheduled Start Time: Start Time already passed
   Life (seconds): Forever
Threshold (milliseconds): 2000
Distribution Statistics:
   Number of statistic hours kept: 2
History Statistics:
   Number of history Lives kept: 0
Enhanced History:""",
            "show track": """Track 1
  IP SLA 10 reachability
  Reachability is Down
    6 changes, last change 00:41:22
  Delay down 30 secs
  Latest operation return code: Timeout
  Tracked by:
    Static IP Routing 0""",
            "show running-config | include ip route": """ip route 0.0.0.0 0.0.0.0 10.1.12.2 track 1
ip route 0.0.0.0 0.0.0.0 10.1.13.3 250""",
            "show ip route static": """Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       * - candidate default

Gateway of last resort is 10.1.13.3 to network 0.0.0.0

S*    0.0.0.0/0 [250/0] via 10.1.13.3""",
            "ping 192.0.2.1 source GigabitEthernet0/1": """Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.0.2.1, timeout is 2 seconds:
Packet sent with a source address of 10.1.12.1
.....
Success rate is 0 percent (0/5)""",
            "ping 10.1.12.2": """Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 10.1.12.2, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 1/1/2 ms""",
        },
    },
    "s": [
        {"q": "Warum nutzt R1 die Route über ISP-B?",
         "o": ["Das SLA-Ziel 192.0.2.1 antwortet nicht, Track 1 ist Down, die primäre Route wird entfernt",
               "Die Route über ISP-B hat die bessere AD", "Der Link zu ISP-A ist down",
               "Track 1 ist Up, aber die Delay-Zeit läuft noch"],
         "c": [0],
         "e": "Der Link zu ISP-A lebt (Ping auf 10.1.12.2 klappt), aber das Ziel hinter ISP-A antwortet nicht. Genau dafür ist IP SLA gedacht: Es prüft die Erreichbarkeit hinter dem Next Hop, nicht nur den Link."},
        {"q": "Was bewirkt `Delay down 30 secs` in Track 1?",
         "o": ["Track 1 meldet Down erst, wenn das SLA 30 Sekunden ohne Unterbrechung fehlschlägt",
               "Die Route kommt erst 30 Sekunden nach der Erholung zurück",
               "Das SLA sendet alle 30 Sekunden ein Echo", "Nach 30 Sekunden Down wird das SLA neu gestartet"],
         "c": [0],
         "e": "`delay down` dämpft kurze Aussetzer: Ein einzelnes verlorenes Echo schaltet noch nicht um. Für die Rückkehr gibt es separat `delay up`."},
        {"q": "Welcher Wert in der Konfiguration bestimmt, wie lange auf eine Echo-Antwort gewartet wird, bevor es Timeout heißt?",
         "o": ["Operation timeout 5000", "Threshold 2000", "Operation frequency 10", "Request size 28"],
         "c": [0],
         "e": "threshold markiert nur Antworten über 2000 ms als überschritten, die Antwort zählt aber als Erfolg. Als Timeout gilt erst eine fehlende Antwort nach `timeout` (hier der Standard, 5000 ms). frequency legt fest, wie oft gemessen wird."},
    ],
})
