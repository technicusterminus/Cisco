"""Standalone ENCOR console exercises. Options are in authoring order."""

# Exhibits are condensed teaching examples, including summaries of selected fields.
# A record starts with an exhibit. Its last six lines are the question,
# four choices (correct first) and a German explanation with a follow-up check.
_GROUPS = (
    ("Spanning Tree", """
SW3# show spanning-tree vlan 10 detail
All three BPDUs advertise root 4106.0010.0000.0001
Port   Local cost   BPDU cost   Sender bridge ID      Sender port
Gi0/1       11           8      8202.0010.0000.0003   128.1
Gi0/2        4          15      8202.0010.0000.0002   128.9
Gi0/3       15           7      8202.0010.0000.0004   128.3
SW3 lowers the cost of Gi0/3 to 12. With the same incoming BPDUs, which port wins the root port election and why?
Gi0/2 wins on the lowest sender bridge ID.
Gi0/1 wins on the lowest sender port ID.
Gi0/3 wins on the lowest advertised cost.
Gi0/2 wins on the lowest local port cost.
Nach der Änderung ergeben alle drei Summen 19. Die Sender-Bridge mit Endung 0002 gewinnt vor dem Vergleich der Port-IDs. Prüfe Root-Port und Gesamtkosten mit show spanning-tree vlan 10.

SW1# show spanning-tree inconsistentports
VLAN0010  Gi0/8  Root Inconsistent
SW1# show running-config interface Gi0/8
 spanning-tree guard root
SW1# show spanning-tree vlan 10
 This bridge is the root: 8202.0010.0000.0001
Gi0/8 received root IDs before and after a downstream change:
 Before: 4106.0010.0000.0002   After: 8202.0010.0000.0002
The new BPDUs continue to arrive. What happens on Gi0/8 once the old information ages out?
Superior BPDUs cease and Root Guard releases VLAN 10 automatically.
Superior BPDUs persist because the two root priorities now match.
Superior BPDUs cease but VLAN 10 needs a manual port reset.
Root Guard keeps VLAN 10 blocked until all BPDUs stop arriving.
Bei gleicher Priorität gewinnt die kleinere MAC von SW1. Die neuen BPDUs sind unterlegen und Root Guard hebt die Sperre selbst auf. Anders als bei Errdisable entfällt der Reset. Prüfe Portrolle und Inconsistent-Status für VLAN 10.

D1# show spanning-tree mst configuration
Name [HQ] Revision 7
1  10,20,30
A1# show spanning-tree mst configuration
Name [HQ] Revision 7
1  10,30
2  20
A1# show interfaces trunk
Po1   Vlans allowed: 10,30   Native: 30
VLAN 20 is absent from both VLAN databases. Which change on A1 makes this MST link internal?
Move VLAN 20 from MST2 to MST1 on A1, retaining revision 7.
Remove VLAN 20 from MST2 on A1, leaving it in the default instance.
Move VLAN 20 from MST2 to MST1 on A1, advancing to revision 8.
Add VLAN 20 to Po1's allowed list on A1, retaining revision 7.
Auch inaktive VLANs zählen zum MST-Digest. Löschen der Zuordnung ergäbe MST0 statt MST1. Bei Revision 8 blieben die Regionen trotz gleicher Zuordnung getrennt. Vergleiche Revision und Digests und prüfe den Boundary-Status von Po1.

SW2# show spanning-tree interface Gi0/2 detail
Rapid PVST+, point-to-point trunk, loop guard enabled
Initial state       BPDU receive counters at t=0 and t=90 s
VLAN 10  Root FWD       910 -> 955
VLAN 20  Altn BLK       903 -> 903
Gi0/2 remains up. Gi0/1 still receives the best path for VLAN 20.
After the VLAN 20 BPDU information expires, which pair of states should SW2 report on Gi0/2?
VLAN 10 stays forwarding and VLAN 20 becomes loop-inconsistent.
VLAN 10 stays forwarding and VLAN 20 becomes designated forwarding.
VLAN 10 becomes loop-inconsistent and VLAN 20 becomes loop-inconsistent.
VLAN 10 stays forwarding and VLAN 20 stays alternate blocking.
Nur VLAN 20 verliert erwartete BPDUs. Loop Guard verhindert dort den Übergang zum Designated-Port. Der weiterhin aktive Root-Port für VLAN 10 bleibt unberührt. Prüfe show spanning-tree inconsistentports und beide Empfangszähler.

AS1# show spanning-tree detail
Rapid PVST+    Gi0/1 to D1    Gi0/2 to D2
Local cost          4              10
VLAN 30 BPDU cost   4               0
VLAN 40 BPDU cost   8               0
Each VLAN has one root ID. The losing uplink blocks.
D1--D2 trunk forwards both VLANs. D2 is HSRP active in both.
After convergence and MAC learning, which client traffic to the virtual gateways traverses the D1--D2 trunk?
VLAN 30 via Gi0/1, but not VLAN 40.
VLAN 40 via Gi0/1, but not VLAN 30.
Both VLANs via Gi0/1.
Neither VLAN, both use Gi0/2.
Für VLAN 30 gewinnt Gi0/1 mit 4 + 4 vor 10 + 0. Die Frames müssen von D1 weiter zu D2. Für VLAN 40 gewinnt Gi0/2 mit 10 vor 12. Prüfe je VLAN die virtuelle MAC und den Root-Port auf AS1.
"""),
    ("EtherChannel and VLANs", """
SW1# show etherchannel summary
1  Po1(SD)  LACP  Gi0/1(I) Gi0/2(I)
Po1 on each switch: port-channel min-links 2
LACP modes for the two point-to-point links:
Link     SW1        SW2
Gi0/1    passive    passive
Gi0/2    passive    passive
SW1 changes Gi0/1 to active. With matching link parameters, what should the engineer see after negotiation?
One link has an LACP neighbor and Po1 stays down.
One link has an LACP neighbor and Po1 comes up.
Both links have LACP neighbors and Po1 comes up.
Neither link has an LACP neighbor and Po1 stays down.
Gi0/1 startet LACP. Auf Gi0/2 bleiben beide Enden passiv, daher fehlen für min-links 2 die zwei Partnerlinks. Prüfe show lacp neighbor und den Zustand von Po1 vor und nach Aktivierung von Gi0/2 auf SW1.

SW1# show etherchannel summary
1  Po1(SU)  LACP  Gi0/1(P) Gi0/2(s)
SW1# show interfaces trunk
Po1   Allowed 10,20,30    Active 10,20    Native 99
SW1# show interfaces Gi0/2 switchport
Trunking VLANs Enabled: 10,20    Native 99
SW2 Po8 and members: allowed 10,20    Native 99
SW1 adds VLAN 30 to Gi0/2, then activates it in both VLAN databases. Other parameters match. What happens after LACP and STP settle?
Gi0/2 bundles. Po8's allowed VLAN set still blocks VLAN 30.
Gi0/2 stays suspended until Po8's allowed VLAN set matches Po1.
Gi0/2 bundles. Po8 forwards VLAN 30 when it becomes active.
Gi0/2 stays suspended until the allowed VLAN set includes VLAN 99.
Gi0/2 erfüllt jetzt die lokalen Bedingungen von Po1. LACP gleicht die VLAN-Listen der beiden Switches nicht ab. Auch ein aktives VLAN 30 fehlt auf Po8 in der Freigabe. Prüfe die P-Flags und sende je einen Test in VLAN 20 und 30.

D1# show interfaces trunk
Port   Vlans allowed on trunk
Po2    10,20,30,40
Port   Vlans allowed and active in management domain
Po2    10,30,40
Port   Vlans in spanning tree forwarding state and not pruned
Po2    10
D1# show spanning-tree interface Po2
VLAN0030  Desg FWD
VLAN0040  Altn BLK
Which checks target the first missing forwarding requirement for VLANs 20 and 30 respectively?
Check local VLAN status for 20 and pruning on Po2 for 30.
Check pruning on Po2 for 20 and the STP role on Po2 for 30.
Check the trunk allow-list for 20 and local VLAN status for 30.
Check local VLAN status for 20 and the STP role on Po2 for 30.
VLAN 20 ist erlaubt, fehlt aber bereits in der aktiven Menge. VLAN 30 ist aktiv und STP leitet weiter, somit bleibt Pruning. Die STP-Sperre betrifft VLAN 40. Prüfe show vlan id 20 und den Pruning-Status von Po2 für VLAN 30.

D1# show etherchannel summary
5  Po5(SU)  LACP  Gi0/1(P) Gi0/2(P)
D1# show etherchannel load-balance
src-dst-ip
D1# test etherchannel load-balance interface port-channel 5 ip ...
Source         Destination    Selected member
10.1.1.10      10.2.2.20      Gi0/1
10.1.1.11      10.2.2.21      Gi0/1
10.1.1.11      10.2.2.20      Gi0/2
Static source NAT before D1: host A -> 10.1.1.11, host B -> 10.1.1.10
Host B's transfer to .20 fills Gi0/1. Which additional transfer should use Gi0/2 under the current hash policy?
Host A to .20 with the original TCP port pair.
Host A to .21 with a different TCP port pair.
Host B to .20 with a different TCP port pair.
Host A to .21 using UDP instead of TCP.
D1 sieht für A die übersetzte Quelle .11. Der Hash nutzt keine TCP-Ports und .11 nach .21 trifft erneut Gi0/1. Sende parallel von A nach .20 und prüfe die Ausgangsdifferenzen beider Mitglieder.

D1# show interfaces Gi0/1 switchport
Operational Mode: trunk
Trunking Native Mode VLAN: 99
D2# show interfaces Gi0/1 switchport
Operational Mode: trunk
Trunking Native Mode VLAN: 1
VLANs 1 and 99 forward both ways. Native tagging is disabled.
Host A on D1 (VLAN 99) and host B on D2 (VLAN 1) send broadcasts.
D2 changes its native VLAN to 99. Which VLAN pair (A learned on D2, B learned on D1) appears before and after fresh broadcasts?
Before (1, 99), after (99, 1).
Before (99, 1), after (99, 1).
Before (1, 99), after (99, 99).
Before (99, 1), after (1, 99).
Zunächst senden beide Trunks ungetaggt. Der Empfänger ordnet die Frames jeweils seinem eigenen nativen VLAN zu. Nach der Änderung sendet D2 die Frames von B mit Tag 1. Vergleiche die neuen MAC-Einträge auf beiden Seiten mit dem Trunk-Mitschnitt.
"""),
    ("IP forwarding", """
R1# show ip route
S* 0.0.0.0/0 [1/0] via 10.0.0.1
D  10.80.0.0/16 [90/30720] via 10.0.0.2
O  10.80.32.0/20 [110/30] via 10.0.0.3
B  10.80.48.0/20 [20/0] via 10.0.0.4
Which next hop handles 10.80.47.254 without policy routing?
10.0.0.3 via the OSPF route.
10.0.0.2 via the lower-distance EIGRP route.
10.0.0.4 via the lower-distance BGP route.
10.0.0.1 via the static route with distance 1.
Das erste /20 umfasst die dritten Oktette 32 bis 47. Vergleiche show ip cef für 10.80.47.254 und 10.80.48.1 an der Präfixgrenze.

R1# show ip route 203.0.113.8
Routing entry for 203.0.113.0/24
 Known via "bgp 65001", distance 200
 * 10.255.0.9
R1# show ip route 10.255.0.9
Routing entry for 10.255.0.9/32
 * 10.12.0.2, via GigabitEthernet0/0
Which IPv4 address needs a Layer 2 adjacency on Gi0/0 for this packet?
10.12.0.2, the directly attached next hop after recursion.
10.255.0.9, the next hop originally selected by BGP.
203.0.113.8, the destination of the packet being forwarded.
203.0.113.0, the prefix address in the selected BGP entry.
Die rekursive Auflösung führt zum direkt angeschlossenen Nachbarn. Vergleiche show ip cef 203.0.113.8 detail mit dem ARP-Eintrag für 10.12.0.2.

R2# show ip route 192.0.2.0
Routing entry for 192.0.2.0/24
 Known via "ospf 1", distance 110, metric 90
R2# show ip bgp 192.0.2.0
 BGP routing table entry for 192.0.2.0/24
Paths: (1 available, best #1, table default, RIB-failure)
  65100
    10.12.0.1 from 10.255.0.1, valid, internal, best
Which explanation reconciles the two outputs under default distances?
The best iBGP path loses installation to OSPF for the same prefix.
OSPF wins because metric 90 is smaller than the BGP local preference.
RIB-failure means the BGP path failed its AS-loop check.
RIB-failure indicates that BGP could not resolve 10.12.0.1.
Die BGP-Bestpfadauswahl und die Installation in der Routingtabelle sind getrennt. Prüfe show ip bgp rib-failure auf höhere Distanz des iBGP-Pfads.

R3# show ip route
S* 0.0.0.0/0 [1/0] via 10.1.1.1
D  172.20.8.0/21 is a summary, Null0
D  172.20.10.0/24 [90/30720] via 10.1.2.2
The /24 disappears and the summary stays. What happens to traffic for 172.20.10.8?
The remaining summary discards it locally.
The default route wins because its distance is 1.
The packet is sent to 10.1.2.2 until the summary expires.
Null0 discards it only if the default next hop is unreachable.
Die Summe bleibt spezifischer als die Standardroute und zeigt auf Null0. Prüfe das Ziel und als Gegenprobe eine Adresse außerhalb des /21 per show ip cef.

R4# show ipv6 route
O  2001:DB8:44::/64 [110/30]
    via FE80::2, GigabitEthernet0/1
O  2001:DB8:55::/64 [110/30]
    via FE80::2, GigabitEthernet0/2
R4# show ipv6 neighbors
FE80::2  0  0011.0000.0002  REACH  Gi0/1
FE80::2  0  0011.0000.0003  REACH  Gi0/2
What identifies the next hop for 2001:DB8:55::9?
The pair FE80::2 and Gi0/2 selects the adjacency ending in 0003.
The first FE80::2 entry wins because both IPv6 routes have equal cost.
Duplicate address detection must disable one link before forwarding can work.
Both FE80::2 entries share the traffic because their routes have equal cost.
Link-Local-Adressen sind pro Link eindeutig. Prüfe den Eintrag für das /64 und teste die Link-Local-Adresse unter expliziter Angabe des Ausgangsinterfaces.
"""),
    ("OSPF adjacency and path selection", """
R1# show ip ospf neighbor
2.2.2.2  1  EXSTART/DR  00:00:36  10.12.0.2  Gi0/0
R1# show ip interface Gi0/0
 MTU is 1500 bytes
R2# show ip interface Gi0/0
 MTU is 9000 bytes
Hellos and authentication match. Which condition best explains repeated DBD negotiation?
R1 rejects a database description advertising a larger interface MTU.
R2 is the DR, so it must remain in EXSTART with every non-DR neighbor.
The dead timer expired while both routers were still exchanging Hellos.
R2 rejects the DBD because R1 advertises an MTU below 9000 bytes.
Ein zu hoher MTU-Wert im DBD kann den Austausch stoppen. Prüfe die IP-MTU beider Enden und nach dem Abgleich den Übergang zu FULL.

R5# show ip ospf interface Gi0/0
 Network Type BROADCAST, State DROTHER, Priority 0
R5# show ip ospf neighbor
1.1.1.1  100  FULL/DR
2.2.2.2   80  FULL/BDR
3.3.3.3    0  2WAY/DROTHER
R5 raises its priority to 150. The DR then fails, with all other routers still up. After convergence, what are R5's role and adjacency with 3.3.3.3?
R5 is BDR and reaches FULL with 3.3.3.3.
R5 is DR and reaches FULL with 3.3.3.3.
R5 is DROTHER and stays 2WAY with 3.3.3.3.
R5 is BDR and stays 2WAY with 3.3.3.3.
Eine höhere Priorität verdrängt den amtierenden BDR nicht. Er rückt zum DR auf, R5 wird BDR und bildet auch mit dem Router der Priorität 0 eine volle Adjazenz. Prüfe DR und BDR auf Gi0/0 und die Nachbartabelle von R5.

R1# show ip ospf interface Gi0/1
 Process ID 10, Area 0, POINT_TO_POINT, Hello 10, Dead 40
R2# show ip ospf interface Gi0/1
 Process ID 20, Area 1, POINT_TO_POINT, Hello 5, Dead 40
IP MTU: R1 1500, R2 9000. OSPF MTU checks enabled.
R2 changes to area 0 and Hello 10. The dead timer stays at 40.
Both routers exchange Hellos and list each other. What should the next capture show?
R1 rejects R2's DBD even if the packet fits within 1500 bytes.
R2 rejects R1's DBD because its advertised MTU is below 9000.
R1 rejects R2's DBD because their process IDs differ.
Both accept the DBDs until an update exceeds 1500 bytes.
Area und Timer stimmen nun überein. Prozessnummern gelten lokal. R1 vergleicht den MTU-Wert im DBD mit der eigenen Empfangsgrenze, auch bei einem kurzen Paket. Prüfe die MTU-Felder und nach dem Abgleich den Übergang zu FULL.

R1# show ip ospf database external 198.51.100.0
 Advertising Router   Type   Metric   Forwarding Address
 2.2.2.2               E2      10     10.24.0.4
 3.3.3.3               E2      10     0.0.0.0
R1# show ip ospf border-routers
i 2.2.2.2 [35] via 10.12.0.2, ASBR, Area 0
i 3.3.3.3 [15] via 10.13.0.3, ASBR, Area 0
R1# show ip route 10.24.0.4
O 10.24.0.0/24 [110/8] via 10.14.0.4, Area 0
Both LSAs describe the same /24. Which entry should R1 install?
An E2 route via 10.14.0.4 with displayed external metric 10.
An E2 route via 10.13.0.3 with displayed external metric 10.
An E2 route via 10.14.0.4 with displayed external metric 18.
An E2 route via 10.12.0.2 with displayed external metric 10.
Bei gleichem E2-Wert zählt hier der interne Weg zur Forwarding Address (8) bzw. bei 0.0.0.0 zum ASBR (15). Die 35 zum ersten ASBR sind unerheblich. E2 addiert die 8 nicht zur angezeigten Metrik. Prüfe Next-Hop und Metrik des /24.

R2# show ip ospf database nssa-external 172.31.0.0
 Type-7 AS External Link States (Area 2)
 Advertising Router: 4.4.4.4
R1# show ip ospf database external 172.31.0.0
 Type-5 AS External Link States
 Advertising Router: 2.2.2.2
R2 is the only ABR for area 2. Why do the advertising router IDs differ?
R2 translated R4's NSSA advertisement into a Type 5 LSA.
R1 independently redistributed the route and preserved R2's router ID.
R4 generated both LSAs and the backbone rewrote the router ID at each hop.
R2 redistributed R4's intra-area route as a separate external route.
Der NSSA-ABR erzeugt bei der Übersetzung ein neues LSA. Vergleiche Präfix, Metrik und Forwarding Address im Typ 7 und Typ 5 auf R2.
"""),
    ("OSPF filtering and summarization", """
ABR# show running-config | section router ospfv3
router ospfv3 10
 address-family ipv6 unicast
  area 1 range 2001:DB8:100::/62
ABR# show ospfv3 database prefix
Area 1   2001:DB8:100:1::/64
Area 1   2001:DB8:100:3::/64
Area 1   2001:DB8:100:7::/64
Area 1   2001:DB8:100:8::/64
Area 2   2001:DB8:100:2::/64
Area 2   2001:DB8:100:4::/64
Area 2   2001:DB8:100:9::/64
The ABR replaces the sole range with 2001:db8:100::/61 for area 1. Which /64 loses its individual inter-area prefix LSA in area 0 as a result?
2001:DB8:100:7::/64
2001:DB8:100:3::/64
2001:DB8:100:4::/64
2001:DB8:100:9::/64
Das bisherige /62 fasst in Area 1 die Hextette 0 bis 3 zusammen. Das neue /61 reicht bis 7. Damit verliert nur die 7 ihren eigenen Eintrag. Der Bereich gilt nicht für die 4 aus Area 2. Prüfe die LSAs in Area 0 vor und nach der Änderung.

ABR# show running-config | section router ospfv3
 address-family ipv6 unicast
  area 2 filter-list prefix HIDE in
ABR# show ipv6 prefix-list HIDE
seq 5 deny 2001:db8:20:7::/64
seq 10 permit ::/0 le 128
Area 1 intra-area prefixes on the ABR:
 P = 2001:db8:20:7::/64     Q = 2001:db8:20:7:8000::/65
This is the sole ABR for areas 1 and 2. With no ranges or other filters, which inter-area prefixes does it advertise into areas 0 and 2?
Area 0 gets P and Q. Area 2 gets Q.
Area 0 gets P and Q. Area 2 gets neither.
Area 0 gets Q. Area 2 gets P and Q.
Area 0 gets Q. Area 2 gets Q.
In bezieht sich auf das Zielgebiet 2. Ohne Längenbereich sperrt Sequenz 5 genau P. Das darin enthaltene /65 Q trifft die Freigabe. Vergleiche die Inter-Area-Prefix-LSAs in Area 0 und 2 für beide Längen.

R3# show ospfv3 database
 Inter Area Prefix Link States (Area 1)
 2001:DB8:44:1::/64     2001:DB8:44:1:8000::/65
R3# show running-config | section router ospfv3
 address-family ipv6 unicast
  distribute-list prefix-list LOCAL in
R3# show ipv6 prefix-list LOCAL
seq 5 deny 2001:db8:44:1::/64
seq 10 permit ::/0 le 128
Area 1: ABR --- R3 --- R4. R4 has no filters and installs both routes.
R3 extends sequence 5 with le 128. With stable adjacencies and no competing routes, which routers retain the /65 LSA and which install the /65 route?
R3 and R4 retain the LSA. R4 installs the route.
R3 and R4 retain the LSA. Both install the route.
R3 retains the LSA. Neither installs the route.
R3 and R4 retain the LSA. Neither installs the route.
Mit le 128 erfasst die Sperre auch das /65. Die Distribute-List wirkt nur auf R3s lokale Routeninstallation. R3 flutet das LSA weiter, daher behält R4 die Route. Vergleiche LSDB und IPv6-Routingtabelle beider Router getrennt.

ABR# show ipv6 prefix-list BLOCK
seq 5 deny 2001:db8:400::/48
seq 10 permit 2001:db8:400:12::/64
seq 20 permit ::/0 le 128
ABR# show running-config | section router ospfv3
 address-family ipv6 unicast
  area 3 filter-list prefix BLOCK out
Area 3 must export the exact /64 at sequence 10 but suppress its /48 parent and every other prefix within that /48. Which line should be inserted?
seq 15 deny 2001:db8:400::/48 le 128
seq 7 deny 2001:db8:400::/48 le 128
seq 15 deny 2001:db8:400::/48 ge 64
seq 15 deny 2001:db8:400::/48 le 64
Der erste Treffer entscheidet. Sequenz 15 mit le 128 lässt der Ausnahme Vorrang und erfasst auch /49 bis /63. Sequenz 7 würde die Ausnahme sperren. Prüfe ein /56, das erlaubte /64 und ein /65 innerhalb der Ausnahme.

ABR# show running-config | section router ospf
 area 1 filter-list prefix KEEP out
ABR# show ip prefix-list KEEP
seq 10 permit 10.1.16.0/24
Area 1 test prefixes and required export decisions:
10.1.16.0/23   deny      10.1.16.0/24     permit
10.1.17.0/24   permit    10.1.17.128/25   deny
Which single replacement for sequence 10 meets the export policy without admitting any other networks?
seq 10 permit 10.1.16.0/23 ge 24 le 24
seq 10 permit 10.1.16.0/23 le 24
seq 10 permit 10.1.16.0/23 ge 24
seq 10 permit 10.1.16.0/23 ge 24 le 25
Das /23 umfasst genau die beiden gewünschten /24. Erst beide Längengrenzen zusammen schließen das /23 und die längeren Präfixe aus. Prüfe auf der Backbone-Seite die vier Testpräfixe als exakte Routen.
"""),
    ("BGP", """
R1# show ip bgp 198.51.100.0
  65100 65300
    192.0.2.1, localpref 200, weight 0, valid, external
  65200 65400 65300
    192.0.2.5, localpref 100, weight 50, valid, external, best
Which attribute explains the choice on this Cisco router?
The higher local weight on the second path.
The lower local preference on the second path.
The longer AS path on the second path.
The higher next-hop address on the second path.
Weight wird vor Local Preference ausgewertet und gilt lokal. Vergleiche die Auswahl auf einem iBGP-Nachbarn ohne diese Weight-Vorgabe.

R2# show ip bgp 203.0.113.0
  65100
    192.0.2.2 (inaccessible) from 10.255.0.1
      Origin IGP, localpref 200, internal
R2# show ip route 10.255.0.1
Routing entry for 10.255.0.1/32
R2# show ip route 192.0.2.2
% Network not in table
The iBGP session is established. Which reachability gap invalidates the path?
The external next hop was preserved and cannot be resolved on R2.
The iBGP peer's loopback is missing from the routing table.
The local preference is too high for an internally learned route.
The advertised prefix lacks a matching IGP route on R2.
Die Peer-Adresse ist erreichbar, der weitergegebene Next-Hop nicht. Prüfe nach next-hop-self am Edge die neue Next-Hop-Adresse und deren IGP-Auflösung.

EDGE# show running-config | section router bgp
 network 203.0.113.0 mask 255.255.255.0
EDGE# show ip route
S* 0.0.0.0/0 [1/0] via 192.0.2.1
C 203.0.113.0/25 is directly connected, Gi0/0
C 203.0.113.128/25 is directly connected, Gi0/1
EDGE# show ip bgp 203.0.113.0/24
% Network not in table
EDGE adds ip route 203.0.113.0 255.255.255.0 Null0 250. Gi0/1 later fails. With no other routes, what does EDGE do after convergence?
It originates the /24 and sends traffic for 203.0.113.200 to Null0.
It withdraws the /24 and sends traffic for 203.0.113.200 to Null0.
It originates the /24 and sends traffic for 203.0.113.200 to 192.0.2.1.
It withdraws the /24 and sends traffic for 203.0.113.200 to 192.0.2.1.
Die statische Route liefert den exakten /24-Eintrag für network auch nach Verlust eines /25. Für .200 schlägt das /24 die Standardroute trotz höherer Distanz. Prüfe BGP für das /24 und vergleiche die CEF-Ziele .200 und .10.

RR# show ip bgp 198.18.0.0
  65200
    10.255.0.3 from 10.255.0.3
      valid, internal, best
RR# show running-config | section router bgp
 neighbor 10.255.0.2 remote-as 65001
 neighbor 10.255.0.3 remote-as 65001
 neighbor 10.255.0.4 remote-as 65001
 neighbor 10.255.0.4 route-reflector-client
All peers are up in AS 65001 with no filters. Which peer can receive this route by reflection?
Only 10.255.0.4 because the route came from a non-client.
Only 10.255.0.2 because non-clients exchange routes through the reflector.
Both 10.255.0.2 and 10.255.0.4 because the route is best.
Neither peer because the route arrived over an iBGP session.
Ein Reflector reicht Routen eines Nicht-Clients an Clients weiter. Vergleiche advertised-routes für .2 und .4 und kontrolliere die Herkunft auf .4.

R1# show ip bgp 192.0.2.0
  65100
    10.0.1.2, valid, external, best
      Community: no-export
R1# show ip bgp summary
10.0.2.2   4  65200  ...  4
10.0.3.2   4  65001  ...  9
R1 belongs to AS 65001 without confederations. What does this community permit?
Advertisement to the internal peer but no export to AS 65200.
Advertisement to AS 65200 but no distribution to internal peers.
Local use only with no advertisement to any BGP peer.
Advertisement to both peers if R1 preserves the community.
No-export begrenzt die Weitergabe an der AS-Grenze. Prüfe die ausgehenden Präfixe beider Nachbarn und unterscheide no-advertise.
"""),
    ("First-hop redundancy and tracking", """
R1# show standby brief
Gi0/0.10  10  110 P  Active   local       10.10.10.3  10.10.10.1
R1# show standby Gi0/0.10
 Priority 110 (configured 115)
 Track object 1 state Up decrement 20
 Track object 2 state Down decrement 5
R2# show standby Gi0/0.10
 Priority 100
 Preemption disabled
Track 1 fails. Five minutes later R2 enables preemption. Both objects stay down and Hellos continue. Which transition occurs?
R1 will remain active at priority 90 until R2 enables preemption.
R1 will remain active at priority 95 until R2 enables preemption.
R1 will yield at priority 90 before R2 enables preemption.
R1 will remain active at priority 90 until it stops sending Hellos.
Die angezeigten 110 enthalten bereits den Abzug für Objekt 2. Weitere 20 ergeben 90. Das P auf R1 erlaubt R2 keine Übernahme. Prüfe die Rollen vor und nach Aktivierung von Preemption auf R2.

R1# show vrrp brief
Gi0/0  20  255  Master  10.20.0.1  10.20.0.1
R1# show ip interface brief
Gi0/0  10.20.0.1  YES manual  up  up
R2# show vrrp brief
Gi0/0  20  200  Backup  10.20.0.1  10.20.0.1
What explains why R2 cannot take over by raising its configured priority to 254?
R1 owns the virtual IP as its interface address and has priority 255.
R2 can preempt only if the two configured priorities are identical.
VRRP compares interface addresses before comparing router priorities.
R2 needs an explicit preempt command before it can displace the master.
Der Adressinhaber nutzt Priorität 255. Vergleiche die virtuelle IP mit der realen Interface-Adresse und prüfe die Übernahme bei vollständigem Ausfall des Masters.

R1# show glbp brief
Gi0/0  30  -  110  Active   10.30.0.1   local
Gi0/0  30  1  -    Active   0007.b400.1e01  local
Gi0/0  30  2  -    Listen   0007.b400.1e02  10.30.0.3
H1 and H2 resolve 10.30.0.1 to different MACs ending in 01 and 02. What does this indicate?
One virtual gateway can distribute hosts across two active virtual forwarders.
The gateway address is duplicated because each GLBP group permits only one virtual MAC.
Both hosts must send every packet through the active virtual gateway itself.
Each virtual MAC identifies a separate active virtual gateway for group 30.
Der AVG beantwortet ARP mit virtuellen MACs verschiedener Forwarder. Prüfe auf dem zweiten Router die Rolle für Forwarder 2 und vergleiche die ARP-Caches.

R1# show ip sla configuration
1  Echo 10.255.1.4 source Loopback0, pending trigger
2  Echo 10.255.2.4 source Loopback0, scheduled
R1# show track
 Track 1: IP SLA 2 reachability, Up
 Track 2: IP SLA 1 reachability, Down, delay up 20 s
R1# show running-config | include ^ip route
ip route 0.0.0.0 0.0.0.0 10.0.12.2 track 1
At t=0 R1 moves the route to track 2 and starts SLA 1. Results via an independent /32 are OK at 5 s, timeout at 15 s, then OK from 25 s onward. When does this default first return?
At 45 s, after the second recovery holds.
At 25 s, when the first delay expires.
At 5 s, when the target first replies.
At 20 s, measured from the schedule start.
Die Route folgt jetzt Track 2 und damit SLA 1. Der Timeout bei Sekunde 15 bricht die erste Wartezeit ab. Erst ab Sekunde 25 bleibt der Test erfolgreich. Prüfe den Übergang von Track 2 und die Route unmittelbar vor und nach Sekunde 45.

R1# show ip cef 10.255.1.4
0.0.0.0/0
 nexthop 10.0.13.2 GigabitEthernet0/1
R1# show running-config | include ^ip route
ip route 0.0.0.0 0.0.0.0 10.0.12.2 track 1
ip route 0.0.0.0 0.0.0.0 10.0.13.2 10
Track 1 probes 10.255.1.4 from a loopback. Both WANs reach it when healthy.
Primary neighbor 10.0.12.2 is directly connected on Gi0/0.
Which pair of host routes prevents false recovery through the backup during both upstream and local link failures, yet permits automatic recovery?
Use Gi0/0 plus 10.0.12.2 untracked, with a floating /32 to Null0.
Use Gi0/0 plus 10.0.12.2 on track 1, with a floating /32 to Null0.
Use Gi0/0 plus 10.0.12.2 untracked, with a floating /32 to 10.0.13.2.
Use Gi0/0 plus 10.0.12.2 on track 1, with a floating /32 to 10.0.13.2.
Die ungetrackte Hostroute hält die Probe auf dem Primärpfad. Fällt Gi0/0 aus, schlägt die Null0-Route den Backup-Default. Eine Bindung der Hostroute an den eigenen Track würde die Erholung verhindern. Prüfe das CEF-Ziel bei beiden Ausfallarten und nach Rückkehr.
"""),
    ("VRF and address translation", """
PE# show ip vrf interfaces
Gi0/0   10.0.0.1   BLUE   up
PE routing entries (all next hops resolved):
BLUE     O 192.168.2.0/26  [110/20] via 10.2.1.2
BLUE     B 192.168.0.0/16  [20/0]   via 10.2.2.2
Global   S 192.168.2.10/32 [1/0]    via 10.9.9.2
With no route leaking or PBR, which next hops serve traffic entering Gi0/0 for 192.168.2.10 before and after the OSPF route is withdrawn?
First 10.2.1.2, then 10.2.2.2.
First 10.2.1.2, then 10.9.9.2.
First 10.2.2.2, then 10.2.2.2.
First 10.9.9.2, then 10.9.9.2.
Gi0/0 bestimmt BLUE als Tabelle. Dort gewinnt das /26 trotz höherer Distanz. Nach seinem Verlust gilt das /16, die globale Hostroute bleibt außerhalb der VRF. Vergleiche show ip cef vrf BLUE 192.168.2.10 vor und nach dem Entzug.

PE# show running-config interface Gi0/0
interface GigabitEthernet0/0
 ip vrf forwarding RED
 no ip address
PE# show ip interface brief
Gi0/0  unassigned  YES unset  up  up
PE# show ip route vrf RED
O 172.16.0.0/16 [110/25] via 10.1.1.2, Gi0/2
PE# show ip route vrf BLUE
C 172.16.7.0/24 is directly connected, Gi0/1
On classic IOS, Gi0/0 lost 172.16.7.1/24 during its move to RED. If the address is reapplied, which interfaces will RED and BLUE select for 172.16.7.20?
RED selects Gi0/0 and BLUE selects Gi0/1.
RED selects Gi0/2 and BLUE selects Gi0/1.
RED selects Gi0/0 and BLUE selects Gi0/0.
RED selects Gi0/1 and BLUE selects Gi0/1.
Die klassische VRF-Zuordnung entfernt die Adresse. Nach erneuter Vergabe gewinnt das angeschlossene /24 in RED vor dem /16. Dasselbe Netz in BLUE erzeugt keinen Konflikt. Prüfe die Connected-Routen und die ARP-Einträge in beiden VRFs.

PE# show ip ospf neighbor
Process 10, VRF RED
Neighbor ID  State     Address     Interface
2.2.2.2      FULL/-    10.1.1.2    Gi0/2.100
PE# show running-config interface Gi0/2.200
 encapsulation dot1Q 201
 ip vrf forwarding BLUE
 ip address 10.1.1.1 255.255.255.252
CE BLUE: Gi0/1.201, dot1Q 200, 10.1.1.2/30
Carrier handoff (PE tag <-> CE tag): 100 <-> 100, 201 <-> 210, 220 <-> 200
BLUE cannot resolve its peer by ARP. Keeping both CE subinterfaces and the carrier service unchanged, which PE edit restores BLUE?
Set the BLUE encapsulation tag to 220 on Gi0/2.200.
Set the BLUE encapsulation tag to 200 on Gi0/2.200.
Set the BLUE encapsulation tag to 210 on Gi0/2.200.
Move BLUE to Gi0/2.201 with encapsulation tag 201.
Das CE sendet mit Tag 200. Der Provider übersetzt ihn auf der PE-Seite in 220. Der bisherige Tag 201 führt am CE zu 210. Die Nummer der Subschnittstelle hat darauf keinen Einfluss. Prüfe ARP in BLUE und die unveränderte RED-Nachbarschaft.

EDGE# show ip nat translations
Pro Inside global       Inside local        Outside global
--- 203.0.113.10        172.16.0.10         ---
tcp 203.0.113.1:53101   192.168.10.11:5100  198.51.100.8:443
tcp 203.0.113.1:53102   192.168.10.12:5100  198.51.100.8:443
Which observation demonstrates port overloading?
Two private sources share one global address through different translated ports.
The permanent entry has no protocol or port values.
Both clients use the same destination port on the external server.
The two clients select the same local source port before translation.
Die übersetzten Quellports unterscheiden die beiden Verbindungen. Erzeuge zwei neue Verbindungen und prüfe, ob die dauerhafte Serverzuordnung unabhängig bestehen bleibt.

EDGE# show access-lists 1
10 permit 192.168.10.0, wildcard bits 0.0.0.7 (18 matches)
EDGE# show running-config | include ip nat inside source
ip nat inside source list 1 interface Gi0/1 overload
EDGE# show ip nat translations
icmp 203.0.113.1:7  192.168.10.6:7  198.51.100.8:7  198.51.100.8:7
Why does a new probe from 192.168.10.11 fail to create a translation?
The wildcard covers .0 through .7 and excludes .11.
The first ICMP translation reserves the entire WAN address.
The NAT selector matches the outside destination rather than the inside source.
The overload pool has exhausted the eight addresses selected by ACL 1.
Die Auswahl umfasst nur acht Quelladressen. Prüfe nach dem Abgleich mit dem vorgesehenen Netz neue Treffer für .11 und kontrolliere eine ausgeschlossene Quelle.
"""),
    ("Multicast", """
R4 IGMPv3 reports for SSM group 232.1.1.1:
Gi0/1   Host A   INCLUDE 192.168.1.10, 192.168.1.11
Gi0/1   Host B   INCLUDE 192.168.1.11
Gi0/2   Host C   INCLUDE 192.168.1.10
Both streams pass RPF on Gi0/0. There are no downstream routers.
Host A leaves the group. After IGMP converges, which interfaces forward each source's stream?
Source .10 uses Gi0/2. Source .11 uses Gi0/1.
Source .10 uses both ports. Source .11 uses Gi0/1.
Source .10 uses Gi0/2. Source .11 has no output.
Source .10 uses Gi0/2. Source .11 uses both ports.
R4 fasst die INCLUDE-Listen pro Interface zusammen. B hält .11 auf Gi0/1 aktiv, während dort der letzte Interessent für .10 geht. C fordert .10 auf Gi0/2 weiterhin an. Vergleiche die Ausgangslisten beider (S,G)-Einträge.

R2# show ip rpf 192.168.1.10
 RPF interface: Gi0/0
 RPF neighbor: 10.12.0.1
R2# show ip mroute 239.1.1.1
(*, 239.1.1.1)              Incoming: Gi0/1 toward RP
(192.168.1.10, 239.1.1.1)   Incoming: Gi0/0, SPT bit set
 Outgoing interface list: Gi0/2, Forward/Sparse
Capture for this (S,G): 60 packets on Gi0/0, 40 on Gi0/1
With stable state, sufficient TTL and no other drops, how many of these packets leave Gi0/2?
60 packets. Gi0/1 is the wrong RPF interface for this source.
40 packets. Gi0/0 is the wrong RPF interface for this group.
100 packets. Each input passes a separate RPF check for this flow.
0 packets. The source and RP have different RPF interfaces.
Das gesetzte SPT-Bit macht für diese Quelle Gi0/0 maßgeblich. Der Eingang des gemeinsamen Baums ist kein zweiter gültiger Weg für dasselbe (S,G). Prüfe RPF-Fehler und vergleiche den Zuwachs am Ausgang mit den 60 Paketen.

R3# show ip pim rp mapping
Group(s) 239.1.0.0/16, RP 10.255.0.100 (local)
R3# show ip msdp sa-cache
(192.0.2.7, 239.1.1.1), originating RP 10.255.0.2
R3 RPF lookups (PIM neighbors up):
192.0.2.7    via Gi0/1
10.255.0.2   via Gi0/2
R3 receives its first downstream (*,G) Join for 239.1.1.1. With no existing source tree, what should R3 send to obtain the active stream?
A PIM (S,G) Join on Gi0/1 toward the source.
A PIM (S,G) Join on Gi0/2 toward the remote RP.
A PIM (*,G) Join on Gi0/2 toward the remote RP.
A PIM (*,G) Join on Gi0/1 toward the source.
MSDP meldet dem lokalen RP die aktive Quelle. Bei lokalem Interesse baut R3 den Quellbaum über den RPF-Weg zu 192.0.2.7 auf. Der fremde RP ist kein vorgeschriebener Datenpfad. Prüfe den (S,G)-Eingang und die Join-Richtung.

R4# show ip mroute 239.2.1.1
(*, 239.2.1.1), RP 10.255.0.200, flags: B
Bidirectional PIM on a shared source LAN:
Router   RPF preference to RP   RPF metric to RP
R4              110                    5
R5               90                   30
Both routers reach the RP through other interfaces.
Two hosts on this LAN start sending to the group. After the DF election, which router forwards toward the RP and what state carries the streams?
R5 forwards both streams on the shared (*,G) tree.
R4 forwards both streams on the shared (*,G) tree.
R5 forwards each stream on a separate (S,G) tree.
R4 forwards each stream on a separate (S,G) tree.
Bei der DF-Wahl zählt zuerst die niedrigere RPF-Präferenz. R5 gewinnt mit 90 trotz höherer Metrik. Bidirektionales PIM belässt beide Quellen auf dem gemeinsamen Baum. Prüfe den DF auf dem Quell-LAN und die (*,G)-Zähler.

R4# show ip igmp groups
239.3.3.3  Gi0/1  00:01:10  00:02:22  192.168.4.10
R4# show ip pim neighbor
10.45.0.1   Gi0/2
R4 RPF lookups for PIM sparse mode:
RP 10.255.0.3       via 10.34.0.1, Gi0/0 (OSPF FULL)
Source 192.0.2.7    via 10.45.0.1, Gi0/2 (OSPF FULL)
R4 is the receiver LAN's DR. For this first IGMPv2 membership with no SSM mapping or existing tree, which upstream action is needed?
Establish PIM on Gi0/0 for a (*,G) Join toward the RP.
Use the PIM peer on Gi0/2 for an (S,G) Join toward the source.
Establish PIM on Gi0/0 for an (S,G) Join toward the RP.
Use the PIM peer on Gi0/2 for a (*,G) Join toward the source.
Ein IGMPv2-Beitritt nennt keine Quelle. Für den ersten ASM-Join braucht R4 den PIM-Nachbarn Richtung RP auf Gi0/0. OSPF FULL genügt dazu nicht. Prüfe dort PIM-Hellos und anschließend den ausgehenden (*,G)-Join.
"""),
    ("GRE and IPsec", """
CE1# show interfaces Tunnel0
 Tunnel source 198.51.100.1, destination 203.0.113.1
CE1# show ip route
S* 0.0.0.0/0 [1/0] via 198.51.100.2, Gi0/0
O  203.0.113.1/32 [110/20] via 10.0.0.2, Tunnel0
CE1# show logging
%TUN-5-RECURDOWN: Tunnel0 temporarily disabled due to recursive routing
The WAN neighbor is directly connected. Which static route via 198.51.100.2 keeps the GRE endpoint on the WAN when OSPF relearns the host route?
203.0.113.1/32 with administrative distance 100.
203.0.113.1/32 with administrative distance 120.
203.0.113.0/24 with administrative distance 1.
203.0.113.0/31 with administrative distance 100.
Das äußere Ziel muss auch bei aktivem Tunnel über Gi0/0 aufgelöst werden. Nur das /32 mit Distanz 100 schlägt das OSPF-/32 mit 110. Eine niedrige Distanz des /24 hilft bei längstem Präfix nicht. Prüfe die CEF-Auflösung nach der OSPF-Konvergenz.

CE1 pings CE2 over IPsec: 0/20 replies. No other traffic or rekeys.
Matched SA pair, counters before and after the test:
Router    Outbound SPI     Encapsulated     Decapsulated
CE1       0x1201           480 -> 500        73 -> 73
CE2       0x2102            73 -> 93        480 -> 500
Wire tap just outside CE1, before its WAN input ACL:
 20 outbound ESP packets, 20 inbound ESP packets
Which finding and next check best isolate the missing replies?
CE1 decapsulated no additional packets. Check its WAN ACL and inbound SA 0x2102.
CE1 decapsulated no additional packets. Check its WAN ACL and inbound SA 0x1201.
CE2 encapsulated 20 replies. Check for ESP loss between the two WAN links.
CE2 encapsulated 20 replies. Check CE1's ICMP policy after decryption.
Die 20 ESP-Pakete erreichen CE1 vor der Eingangs-ACL. Die Entkapselung bleibt bei 73. Die ausgehende SPI von CE2 identifiziert auf CE1 die eingehende SA. Prüfe die WAN-ACL und die Fehlerzähler für 0x2102, bevor du den entschlüsselten Verkehr untersuchst.

CE1# show ip interface Tunnel0
 MTU is 1400 bytes
CE1# show running-config interface Tunnel0
 ip tcp adjust-mss 1360
End-to-end DF test through Tunnel0 (total inner IPv4 length):
1392 bytes: !!!!!     1393 bytes: fragmentation needed, MTU 1392
Assume IPv4 and TCP headers of 20 bytes each and an 8-byte ICMP header. Which maximum TCP MSS and ICMP echo payload fit the measured path without fragmentation?
TCP MSS 1352 bytes and ICMP payload 1364 bytes.
TCP MSS 1360 bytes and ICMP payload 1372 bytes.
TCP MSS 1352 bytes and ICMP payload 1352 bytes.
TCP MSS 1352 bytes and ICMP payload 1372 bytes.
Der gemessene Pfad erlaubt 1392 Byte, weniger als die lokale Tunnel-MTU. Für TCP gehen 40 Byte ab, für ICMP 28. Die MSS-Korrektur wirkt nur beim TCP-Verbindungsaufbau. Prüfe einen neuen SYN und setze beim IOS-Ping mit DF die IPv4-Gesamtlänge auf 1392 Byte. Davon sind 1364 Byte ICMP-Nutzlast.

CE1# show interfaces Tunnel0
 up/up, GRE/IP, source Loopback0 (10.1.1.9)
CE2# show interfaces Tunnel0
 up/up, GRE/IP, source Gi0/0 (10.2.2.1)
Provider static NAT at each site, bidirectional, GRE permitted
         Loopback0 public   Gi0/0 public
CE1      198.51.100.9       198.51.100.1
CE2      203.0.113.9        203.0.113.1
Each site sees the other site's public addresses. Leaving the sources unchanged, which destinations match the incoming GRE packets on both routers?
CE1 targets 203.0.113.1 and CE2 targets 198.51.100.9.
CE1 targets 203.0.113.1 and CE2 targets 198.51.100.1.
CE1 targets 203.0.113.9 and CE2 targets 198.51.100.9.
CE1 targets 10.2.2.1 and CE2 targets 10.1.1.9.
CE1 sendet über die übersetzte Loopback-Adresse .9, CE2 über die übersetzte Gi0/0-Adresse .1. Das Tunnelziel muss jeweils zur sichtbaren Quelle der Gegenseite passen. Vergleiche die äußeren Adresspaare hinter beiden NAT-Grenzen.

CE1# show crypto isakmp sa
203.0.113.1  198.51.100.1  QM_IDLE  1001  ACTIVE
CE1# show crypto ipsec sa
 #pkts encaps: 0, #pkts decaps: 0
CE1# show ip route
S* 0.0.0.0/0 [1/0] via 198.51.100.2, Gi0/0
O  192.168.2.0/24 [110/20] via 10.0.0.2, Tunnel0
S  192.168.2.128/25 [200/0] via 198.51.100.2, Gi0/0
Only Tunnel0 uses this working IPsec SA. CE1 sends 10 small packets to 192.168.2.120 and 20 to 192.168.2.140. With no other traffic or PBR, which packets increase the encapsulation counter?
The 10 packets to .120, for an increase of 10.
The 20 packets to .140, for an increase of 20.
Both sets of packets, for an increase of 30.
Neither set of packets, for an increase of 0.
Für .140 gewinnt das /25 trotz Distanz 200 und umgeht den Tunnel. Für .120 gilt das /24 über Tunnel0. QM_IDLE verrät nichts über die Pfadwahl. Prüfe beide Ziele per CEF und vergleiche den Zähler nach jedem Paketblock.
"""),
    ("NTP and PTP", """
R2# show ntp status   (before maintenance)
Clock is synchronized, stratum 3, reference is 10.0.23.2
R2# show ntp associations   (after convergence)
 address         ref clock    st  when  poll  reach
*~10.0.12.1     10.0.1.1      3    10    64    377
+~10.0.23.2     10.1.1.1      2    20    64    377
Which result should a fresh status query on R2 report after maintenance?
R2 is at stratum 4 using 10.0.12.1.
R2 is at stratum 3 using 10.0.23.2.
R2 is at stratum 3 using 10.0.12.1.
R2 is at stratum 4 using 10.0.1.1.
Der Stern markiert den neuen System-Peer mit Stratum 3. Trotz niedrigerem Stratum bleibt .23.2 Kandidat. R2 addiert eine Stufe. Prüfe Referenz und Stratum zusammen mit show ntp status.

R3# show ntp associations
 address        ref clock   st  when  poll  reach
 ~10.0.23.1    .INIT.       16    20    64      0
Server NTP ACL: permit 10.3.3.8 0.0.0.7, implicit deny
Server return routes: 10.3.3.0/28 via R3, 10.3.3.12/30 via Null0
R3 addresses: Lo0 10.3.3.9, Lo1 10.3.3.13, Lo2 10.3.3.7
Server capture: requests arrive from Gi0/0 (10.0.23.3).
All loopbacks reach the server. Which R3 change allows the request through the ACL and the reply back to R3?
Configure ntp source Loopback0.
Configure ntp source Loopback1.
Configure ntp source Loopback2.
Configure ntp server 10.0.23.1 prefer.
Die ACL erlaubt .8 bis .15. Die spezifischere Null0-Route schließt auf dem Rückweg .12 bis .15 aus. Nur .9 erfüllt beide Bedingungen. Prüfe die Quelladresse im nächsten Request und den Reach-Wert nach der Antwort.

R1# show ntp associations
 address         ref clock  st  when  poll  reach
*~192.0.2.10    10.1.1.1    2    73    64    376
Previous poll: reach 377. The latest response window has closed.
The next three polls succeed, time out and succeed, in that order. Which octal reach value should the next snapshot show?
365
375
373
367
376 oktal entspricht 11111110 binär. Pro Poll rückt das Register nach links, rechts kommt bei Erfolg eine Eins hinzu. Die Folge lautet 375, 372, 365. Prüfe die Zwischenwerte, insbesondere die beiden Nullen in 11110101.

SW1# show ptp clock
 Domain Number: 24   Port state: LISTENING
SW1 capture: Announce messages received on Gi1/0/1
 Source   Domain   Priority1   ClockClass
 SW2         0         80          7
 SW3         0         90          6
 SW4        12         70          6
SW1 is slave-only and moves to domain 0. Later SW2 sets Priority1 to 90. Which grandmaster does the default BMCA select after each change?
SW2, then SW3.
SW2, then SW2.
SW3, then SW3.
SW4, then SW4.
SW4 gehört zur falschen Domäne. Anfangs gewinnt SW2 mit Priority1 von 80. Bei Gleichstand auf 90 zählt die kleinere ClockClass von SW3. Prüfe nach beiden Änderungen die Grandmaster-Identität über mehrere Announce-Intervalle.

SW3# show ptp clock
 Clock Identity: C3
SW3# show ptp parent
 Grandmaster Identity: C1
SW3# show ptp port
 Gi1/0/1  SLAVE    upstream to C1
 Gi1/0/2  MASTER   downstream to C4
 Gi1/0/3  MASTER   downstream to C5
Clock IDs are abbreviated. Which source clock ID and grandmaster ID should C4 see in an Announce from SW3?
Source C3, grandmaster C1, as sent by a boundary clock.
Source C1, grandmaster C1, as relayed by a transparent clock.
Source C3, grandmaster C3, as sent by a new grandmaster.
Source C1, grandmaster C3, as advertised on SW3's master port.
SW3 folgt C1 am Slave-Port und erzeugt als Boundary Clock eigene Announce-Nachrichten an den Master-Ports. Eine transparente Uhr würde die Quellidentität erhalten. Vergleiche sourcePortIdentity und grandmasterIdentity vor und hinter SW3.
"""),
    ("Quality of service", """
R1# show policy-map interface Gi0/1
 Service-policy output: WAN
  shape (average) cir 12000000
  Service-policy: QUEUE
   Class-map: VOICE
    Priority: 15 %
    30 second offered rate 2400000 bps
   Class-map: DATA
    30 second offered rate 10500000 bps
R1# show interfaces Gi0/1
 BW 1000000 Kbit/sec
Both rates persist. With LLQ based on the parent shaper, how much voice traffic exceeds its priority rate during congestion, ignoring bursts and overhead?
600 kbit/s
900 kbit/s
1800 kbit/s
0 kbit/s
Die Last von 12,9 Mbit/s übersteigt den Shaper um 900 kbit/s. Davon entfallen 600 kbit/s auf Voice oberhalb der LLQ-Grenze von 15 % × 12 Mbit/s = 1,8 Mbit/s. Prüfe die Verluste getrennt je Klasse.

R1# show policy-map interface Gi0/0 input
 Class-map: GUEST
  120 packets, set dscp default, 120 marked
R1# show policy-map interface Gi0/1 output
 Class-map: VOICE (match dscp ef)         0 packets
 Class-map: VIDEO (match dscp af41)       0 packets
 Class-map: class-default               120 packets
Next batch: 80 EF and 40 AF41 packets, all from GUEST.
New ingress order: TRUST matches EF from subnet A and transmits unchanged, then GUEST sets AF41. Subnet A sends 30 EF and 20 AF41 packets.
With first-match classification and no loss, which increments should the output policy record?
VOICE +30, VIDEO +90, class-default +0.
VOICE +80, VIDEO +40, class-default +0.
VOICE +50, VIDEO +70, class-default +0.
VOICE +0, VIDEO +120, class-default +0.
Nur die 30 EF-Pakete aus A verlassen die erste Klasse unverändert. GUEST setzt die übrigen 50 EF-Pakete auf AF41. Zusammen mit den 40 ursprünglichen AF41-Paketen ergeben sich 90 für VIDEO. Prüfe getrennt die Treffer von TRUST und GUEST.

R1# show policy-map interface Gi0/0 input
 Class-map: GUEST, three-color policer        Before   After
  conformed, action transmit                    450     510
  exceeded, action set-dscp-transmit af11       240     265
  violated, action drop                         180     195
R1# show policy-map interface Gi0/1 output
 Class-map: BULK (match dscp af11)           Before   After
  packets transmitted                           720     731
  queue depth in packets                          2       6
All GUEST packets arrive as DSCP 0. Only this test feeds BULK.
All forwarded test packets reach the output policy. With synchronized readings and no counter resets, how many packets did the BULK queue drop during the interval?
10
14
15
18
Nur die 25 zusätzlichen Exceed-Pakete erhalten AF11. BULK sendet 11 Pakete und die Queue wächst um 4. Damit verwirft sie 25 − 11 − 4 = 10 Pakete. Die 15 Violate-Pakete entfallen schon am Eingang. Vergleiche die Drop-Zähler beider Richtungen getrennt.

WAN# show policy-map interface Gi0/1 output
 Class-map: class-default
  shape (average) cir 10000000
  (queue depth/total drops/no-buffer drops)
  Before burst:  0/14/0
  End of burst: 80/14/0
  One second later: 12/20/0
  Packets offered since end of burst: 900
Depth is in packets. With no other queues, losses or counter resets, how many packets did the policy transmit during the final second?
962 packets
948 packets
968 packets
974 packets
Von 80 wartenden und 900 neu eintreffenden Paketen bleiben 12 übrig. Die kumulierten Drops steigen um 20 − 14 = 6. Gesendet wurden 80 + 900 − 12 − 6 = 962. Prüfe den Sendezähler zwischen Burst-Ende und letzter Messung.

R2# show class-map
 Class Map match-all MEDIA
  Match dscp af41
  Match access-group name VIDEO
R2# show access-lists VIDEO
 10 deny udp host 192.0.2.10 any
 20 permit udp 192.0.2.0 0.0.0.255 any
Probe A: UDP from 192.0.2.10, DSCP AF41
Probe B: UDP from 192.0.2.11, DSCP EF
Which probes match MEDIA now and after changing its mode to match-any?
Neither probe now, both probes after the change.
Probe A now, both probes after the change.
Neither probe now, probe B after the change.
Probe B now, both probes after the change.
A erfüllt nur den DSCP-Test, weil die erste ACL-Zeile den ACL-Treffer ausschließt. B erfüllt nur den ACL-Test. Das deny wirkt hier als Auswahlkriterium. Prüfe die Klassenzähler je Probe vor und nach dem Wechsel.
"""),
    ("Network assurance", """
R1# show flow exporter EXP statistics     before    after
 Data records successfully sent              80      100
Collector after restart: empty template cache, one exporter IP,
one collector IP and UDP port, no template expiry or withdrawals.
IPFIX capture in arrival order:
 Source port   Domain   Set ID   Contents
 49152           10         2    Template 256
 49153           20         2    Template 257
 49153           10         2    Template 258
 49152           20       256    Batch A, 5 records
 49153           20       257    Batch B, 5 records
 49152           10       256    Batch C, 5 records
 49152           20       257    Batch D, 5 records
All four batches arrived intact. Which batches can the collector decode using only templates valid for their IPFIX data sets?
B and C only.
A and B only.
C and D only.
A and D only.
Eine IPFIX-Vorlage gilt pro Transportsitzung und Observation Domain. Für A passt der Quellport von Vorlage 256, für D die Domäne von 257. Nur B und C stimmen bei Port, Domäne und ID überein. Prüfe jedes Set anhand dieser drei Werte.

SW1# show monitor session 1
 Type: Local Session
 Source Ports:
     RX Only: Gi1/0/7
 Destination Ports: Gi1/0/24
SW1# show mac address-table vlan 40
 Client MAC   Gi1/0/3
 Server MAC   Gi1/0/7
Each test packet crosses both ports, with one copy per matched direction. Which additional source captures each request and reply exactly once?
Gi1/0/3 in the RX direction.
Gi1/0/3 in the TX direction.
Gi1/0/3 in both directions.
VLAN 40 in the RX direction.
Am Serverport erfasst RX die Antworten. Am Clientport erfasst RX die Anfragen, TX dagegen erneut die Antworten. Prüfe in einem Mitschnitt die Anzahl gleicher TCP-Sequenznummern pro Richtung.

SW1# show monitor session 2
 Remote source, destination RSPAN VLAN 900
SW3# show monitor session 3
 Remote destination, source RSPAN VLAN 900
Path: SW1 -- Po1 SW2 Po2 -- SW3. End switches forward VLAN 900.
SW2# show interfaces trunk
Po1   Allowed 10,20,90,900   Active 10,20,90
Po2   Allowed 10,20,90       Active 10,20,90
SW2# show vlan id 900
 VLAN 900 not found
Which SW2 changes transport mirrored frames while retaining all existing trunk traffic?
Create remote-span VLAN 900 and add 900 to Po2's allow-list.
Create remote-span VLAN 900 and add 900 to Po1's allow-list.
Create standard VLAN 900 and add 900 to Po2's allow-list.
Create remote-span VLAN 900 and set Po2's list to 10,20,900.
Auf Po1 ist VLAN 900 erlaubt, aber lokal nicht aktiv. Auch der Transitswitch braucht das RSPAN-VLAN. Auf Po2 fehlt die Freigabe und ein Ersetzen durch 10,20,900 verlöre VLAN 90. Prüfe beide Trunks und die Kopien am Ziel.

R1# show logging
 Console logging: level warnings
 Buffer logging: level debugging
 Trap logging: level notifications
 Logging to 192.0.2.50
Test events in order: severity 5, then severity 6
Assume no filters or rate limits. Where should the first and second events be logged, respectively?
Buffer and server, then buffer only.
Console and server, then both again.
Buffer and server, then buffer and server.
All three destinations, then buffer only.
Notifications umfasst Stufen 0 bis 5, Warnings nur 0 bis 4. Der Puffer reicht bis 7. Deshalb fehlt die 6 am Server, obwohl er die 5 erhält. Prüfe alle drei Ziele zusätzlich mit einem Ereignis der Stufe 4.

UDP-jitter probes during the same minute (both operations OK)
Source    Destination    Loss SD    Loss DS
 R1           R2            0          8
 R2           R5            6          0
Path trace R1 to R2: R1 -- R3 -- R2
Path trace R2 to R1: R2 -- R4 -- R1
Path trace R2 to R5: R2 -- R4 -- R5
Path trace R5 to R2: R5 -- R3 -- R2
Which single egress interface is common to both directions reporting loss?
R2 toward R4.
R3 toward R2.
R4 toward R1.
R4 toward R5.
DS führt beim ersten Test von R2 zu R1, SD beim zweiten von R2 zu R5. Beide Wege beginnen mit R2 in Richtung R4 und trennen sich erst dort. Prüfe den Zählerzuwachs an diesem Ausgang und die Klassenzuordnung beider Messungen.
"""),
    ("Access control and CoPP", """
EDGE# show access-lists WAN-IN
10 permit tcp any any established (80 matches)
20 permit tcp any host 172.16.0.10 eq www (12 matches)
30 deny ip any any log (7 matches)
Two inbound segments to 172.16.0.10:80:
 A: SYN set, ACK and RST clear
 B: RST set, ACK clear, unrelated source
Which entries count A and B, respectively, if no prior traffic exists for either source?
Sequence 20 for A and sequence 10 for B.
Sequence 20 for A and sequence 20 for B.
Sequence 10 for A and sequence 20 for B.
Sequence 10 for A and sequence 10 for B.
A trifft erst auf die HTTP-Freigabe. Bei B genügt RST für established, auch ohne ACK oder bestehende Sitzung. Vergleiche nach beiden Paketen die Zählerstände 81, 13 und 7 mit den Ausgangswerten.

R1# show ip interface Gi0/0
 Inbound access list is USERS
R1# show access-lists USERS
 5 permit tcp host 10.1.2.3 host 192.0.2.5 eq 443 (18 matches)
10 permit ip 10.1.0.0 0.0.255.255 any (320 matches)
20 deny tcp host 10.1.2.3 host 192.0.2.5 eq 23 (0 matches)
The policy must retain HTTPS but block every other TCP service from .3 to .5. Which replacement for line 20 preserves all other traffic?
7 deny tcp host 10.1.2.3 host 192.0.2.5
4 deny tcp host 10.1.2.3 host 192.0.2.5
7 deny ip host 10.1.2.3 host 192.0.2.5
15 deny tcp host 10.1.2.3 host 192.0.2.5
Sequenz 7 lässt die HTTPS-Ausnahme an Position 5 bestehen und greift vor dem allgemeinen Permit. Ein IP-Deny träfe auch UDP. Prüfe HTTPS, Telnet und einen UDP-Test desselben Adresspaars getrennt.

R1# show policy-map control-plane
 Service-policy input: COPP
  Class-map: ICMP (match ICMP echo requests)
   conformed 500 packets, action transmit
   exceeded 120 packets, action drop
After a test: conformed 560, exceeded 140
Test: 80 pings to R1 and 200 hardware-forwarded transit pings.
No other traffic matched. If this policer is the sole source of loss, what success rates should the two tests report?
75% to R1 and 100% in transit.
100% to R1 and 90% in transit.
93% to R1 and 93% in transit.
25% to R1 and 100% in transit.
Die Differenzen 60 und 20 erklären die 80 Anfragen an R1. Davon kommen 60 durch, also 75 %. Die gemeinsame Erfolgsquote von rund 93 % verdeckt die Verteilung. Vergleiche die CoPP-Zähler bei getrennten Serien zum Router und durch den Router.

R1# show running-config | section line vty
line vty 0 4
 access-class MGMT in
 transport input ssh
line vty 5 15
 access-class OLD in
 transport input ssh
R1# show access-lists
MGMT 10 permit 10.10.8.0 0.0.3.255
OLD  10 permit 10.10.8.0 0.0.7.255
R1# show users
  7 vty 5   admin   idle   10.10.12.20
SSH must accept exactly 10.10.8.0/22 on every VTY. Which change fixes the policy for new logins?
Apply access-class MGMT in under line vty 5 15.
Apply access-class MGMT out under line vty 5 15.
Apply access-class OLD in under line vty 0 4.
Apply access-class MGMT in under line vty 7 15.
MGMT lässt die dritten Oktette 8 bis 11 zu. OLD reicht bis 15 und erklärt den Login von .12.20. Die 7 ist die absolute Leitung, der Eintrag gehört zu VTY 5. Prüfe bei belegten ersten fünf Leitungen die Quellen .11.20 und .12.20.

R1# show access-lists WEB
10 deny tcp host 10.0.0.9 any eq www
20 permit tcp any any eq www
R1# show route-map PBR
route-map PBR, permit, sequence 10
 Match clauses: ip address WEB
 Set clauses: ip next-hop 10.0.13.2
route-map PBR, permit, sequence 20
 Match clauses: ip address USERS
 Set clauses: ip next-hop 10.0.14.2
USERS permits 10.0.0.0/24. Normal next hop: 10.0.12.2.
PBR is active and both policy next hops are reachable. Which next hops handle HTTP from .9 and .8, in that order?
10.0.14.2 for .9 and 10.0.13.2 for .8.
10.0.12.2 for .9 and 10.0.13.2 for .8.
10.0.14.2 for .9 and 10.0.14.2 for .8.
10.0.13.2 for .9 and 10.0.13.2 for .8.
Das ACL-Deny für .9 verhindert den Treffer in Sequenz 10. Die Route-Map prüft weiter und USERS greift in 20. Für .8 greift bereits WEB. Vergleiche die Treffer beider Sequenzen und die jeweiligen Ausgangspfade.
"""),
    ("SD-WAN and fabric operations", """
BR1# show sdwan control connections
PEER TYPE   SYSTEM IP    LOCAL COLOR   STATE
vsmart      10.255.0.2   biz-internet  up
vmanage     10.255.0.3   mpls          up
BR1# show sdwan omp routes vpn 10
10.44.0.0/16   10.255.0.9 (BR9)   mpls   C,I,R
BFD packet counts during the same interval on both edges:
Edge   Local color      Remote color      TX   RX
BR1    biz-internet     public-internet   20    0
BR1    mpls             mpls              20   20
BR9    public-internet  biz-internet      20   20
BR9    mpls             mpls              20   20
The edges use IPsec for data tunnels. Which counter comparison follows the missing probes in the correct direction while leaving the installed VPN 10 path in service?
Compare BR9 public-internet IPsec encapsulation with BR1 biz-internet decapsulation.
Compare BR1 biz-internet IPsec encapsulation with BR9 public-internet decapsulation.
Compare BR9 mpls IPsec encapsulation with BR1 mpls decapsulation.
Compare vSmart DTLS transmissions with BR1 biz-internet DTLS receptions.
BR9 empfängt alle 20 Internet-Probes von BR1. In Gegenrichtung sendet BR9 über public-internet, auf BR1 kommt über biz-internet keine Probe an. BFD läuft im Datentunnel. Vergleiche die IPsec-Zähler in dieser Richtung und prüfe MPLS separat als funktionierenden Pfad.

BR2# show sdwan omp peers
PEER          STATE
10.255.0.2    up
BR2# show sdwan omp routes vpn 10
10.44.0.0/16   10.255.0.9 (BR9)   C,I,R
BR2# show ip route vrf 20
S* 0.0.0.0/0 [1/0] via 172.20.0.1
C  172.20.0.0/24 is directly connected, Gi0/2
S  10.44.0.0/25 [200/0] via 172.20.0.2
An import policy now copies the resolved VPN 10 prefix into VPN 20 with distance 250. No data policy applies.
For clients in VPN 20, which next hops serve 10.44.0.126 and 10.44.0.129 after the import?
172.20.0.2 for .126 and the BR9 overlay path for .129.
172.20.0.2 for .126 and 172.20.0.1 for .129.
The BR9 overlay path for both destinations.
172.20.0.1 for both destinations.
Die importierte /16 ist jetzt in VPN 20 verwendbar. Das statische /25 reicht bis .127, erst danach gewinnt der Overlay-Pfad. Die niedrigere Distanz des Defaults verdrängt keines der beiden Präfixe. Vergleiche beide CEF-Abfragen in VPN 20.

BR3# show sdwan app-route stats
One window. Sent and lost are cumulative counters without resets.
Color              Sent          Lost       Delay    Jitter
mpls              600 -> 800     6 -> 8     65 ms     11 ms
biz-internet      500 -> 800     8 -> 11    80 ms     10 ms
public-internet   800 -> 1000    4 -> 7     45 ms      4 ms
SLA maxima        Voice 1%, 80 ms, 10 ms     Video 2%, 65 ms, 15 ms
Both classes prefer mpls, then public-internet, then biz-internet.
All tunnels are up. Using this window alone, which compliant path does BR3 select for each class?
Voice via biz-internet, video via mpls.
Voice via public-internet, video via mpls.
Voice via biz-internet, video via public-internet.
Voice via mpls, video via public-internet.
Die Verluste betragen 2/200, 3/300 und 3/200. Für Sprache scheitert MPLS am Jitter und Public-Internet am Verlust. Biz-Internet hält alle Grenzen exakt ein. Für Video erfüllt auch Public-Internet die Vorgaben, doch MPLS hat Vorrang. Prüfe beide Klassen getrennt.

EDGE1# show access-session interface Gi1/0/8 details
 Client: 192.0.2.17   Status: Authorized   VLAN: 130   SGT: 17
EDGE1# show cts role-based sgt-map all
 Server bindings on EDGE1 (longest match):
 198.51.100.0/24    SGT 40
 198.51.100.9/32    SGT 30
EDGE1# show cts role-based counters
Source SGT  Destination SGT  Denied
17          30               18 -> 28
30          17               42 -> 42
17          40                0 -> 10
Two simultaneous tests each send ten TCP SYNs, one to .9 and one to .10.
For the failed flow from 192.0.2.17:51000 to 198.51.100.9:8443, which policy should be checked for a service exception that works across client source ports?
The SGACL from group 17 to group 30 for the server port.
The SGACL from group 30 to group 17 for the client port.
The SGACL from group 17 to group 40 for the server port.
The SGACL from group 17 to group 30 for the client port.
Für .9 hat die Hostbindung mit SGT 30 Vorrang vor dem /24 mit SGT 40. Beide Deny-Zähler steigen um zehn. Erst das Ziel trennt die Tests. Prüfe für den SYN die Richtung 17 nach 30 und den TCP-Zielport 8443, während der Quellport wechseln kann.

EDGE2# show lisp instance-id 4099 ipv4 map-cache
10.8.8.23/32, via map-reply
 Locator 10.255.0.8, State up
EDGE2# show ip route vrf USERS
O 10.255.0.8/32 [110/20] via 172.20.0.2
EDGE2# show ip route
C 172.16.0.0/30 is directly connected, Gi0/0
O 10.255.0.0/24 [110/20] via 172.16.0.2
S 10.255.0.8/32 [220/0] via Null0
The tunnel uses the global underlay. Both next hops are reachable.
With the mapping and existing route configurations unchanged, which additional static route sends the outer packet for EID 10.8.8.23 through Gi0/0?
Global 10.255.0.8/32 via 172.16.0.2 with distance 200.
Global 10.255.0.8/32 via 172.16.0.2 with distance 230.
Global 10.255.0.0/25 via 172.16.0.2 with distance 1.
Global 10.8.8.23/32 via 172.16.0.2 with distance 1.
Der äußere Header führt den RLOC 10.255.0.8 als Ziel. In der globalen Tabelle gewinnt das /32 vor /24 und /25. Für dasselbe /32 schlägt Distanz 200 die Null0-Route mit 220. Prüfe den globalen CEF-Eintrag für den RLOC und die unveränderte EID-Zuordnung.
"""),
    ("VXLAN and LISP", """
LEAF1# show mac address-table
  10   0011.2233.4401  dynamic  Eth1/2
  20   0011.2233.4403  dynamic  Eth1/4
LEAF2# show mac address-table
  20   0011.2233.4402  dynamic  Eth1/3
LEAF1# show nve vni
nve1 10010  UnicastStatic  Up  L2  [10]
nve1 10020  UnicastStatic  Up  L2  [20]
LEAF2# show nve vni
nve1 10010  UnicastStatic  Up  L2  [30]
nve1 10020  UnicastStatic  Up  L2  [20]
nve1 10030  UnicastStatic  Up  L2  [10]
Host 02 moves to access VLAN 30 on LEAF2. Assuming working BUM replication and no routing, whose broadcasts reach it before and after the move?
Host 03 before, host 01 after.
Host 03 before, neither host after.
Host 01 before, host 03 after.
Neither host before, host 01 after.
Vor dem Wechsel teilen 02 und 03 die VNI 10020. Danach verbindet VNI 10010 die VLANs 30 auf LEAF2 und 10 auf LEAF1. Prüfe bei je einem Broadcast beider Sender die VNI und den Empfang am Port von 02.

LEAF1# show nve peers
nve1  10.255.0.2  Up  CP
LEAF1# show interface ethernet1/1
 IP MTU 1600 bytes
Underlay DF probes to 10.255.0.2 (total IP bytes):
 1540: 5/5 replies
 1541: fragmentation needed, next-hop MTU 1540
VXLAN over UDP and IPv4 carries untagged inner Ethernet without FCS. No IP options. Assuming the same path and no fragmentation, what is the largest inner IP packet this path supports?
1490 bytes
1504 bytes
1550 bytes
1476 bytes
Der DF-Test begrenzt das äußere IP-Paket auf 1540 Byte. Ziehe 20 Byte IPv4, 8 UDP, 8 VXLAN und 14 inneres Ethernet ab. Äußeres Ethernet zählt nicht zur IP-MTU. Prüfe im Overlay die Grenze mit inneren IP-Paketen von 1490 und 1491 Byte.

Static ingress replication, VNI 10010, ARP suppression disabled
LEAF1 (10.255.0.1) peers: 10.255.0.2
LEAF2 (10.255.0.2) peers: 10.255.0.1, 10.255.0.3
LEAF3 (10.255.0.3) peers: 10.255.0.1
Underlay probes succeed between every pair of VTEPs.
Each leaf receives a local broadcast. Which pair of VXLAN copies is missing from the originating VTEPs' uplinks?
LEAF1 to LEAF3 and LEAF3 to LEAF2.
LEAF3 to LEAF1 and LEAF2 to LEAF3.
LEAF1 to LEAF3 and LEAF2 to LEAF3.
LEAF3 to LEAF1 and LEAF3 to LEAF2.
Die Liste des Senders bestimmt die Kopien. Bei LEAF1 fehlt .3, bei LEAF3 fehlt .2. Der Eintrag der Gegenrichtung ergänzt die Liste nicht. Prüfe die äußeren Zieladressen nach je einer lokalen ARP-Anfrage.

xTR1# show ip lisp map-cache at t=0
192.168.2.0/24, negative, action drop, expires 00:01:20
192.168.3.0/24, negative, action drop, expires 00:00:45
At t=30 s xTR2 registers both prefixes and receives Map-Notify.
At t=60 s and t=90 s xTR1 sends one probe to each prefix.
Replies arrive within 1 s and positive entries last 10 min.
With no refreshes, invalidations or other traffic, which prefixes trigger Map-Requests at each probe time?
At 60 s the .3 prefix, at 90 s the .2 prefix.
At 60 s both prefixes, at 90 s neither prefix.
At 60 s the .3 prefix, at 90 s both prefixes.
At 60 s neither prefix, at 90 s both prefixes.
Das Map-Notify erreicht xTR2. Die negativen Einträge von xTR1 laufen getrennt nach 45 und 80 Sekunden ab. Bei Sekunde 90 ist die positive Antwort für .3 noch gültig. Prüfe Zeitstempel und EIDs der beiden Anfragen auf xTR1.

xTR# show ip lisp map-cache
192.168.2.0/24, via map-reply
 Locator       State  Pri/Wgt
 10.0.2.1      up     10/20
 10.0.3.1      up     10/80
 10.0.4.1      up     20/100
At T1 10.0.3.1 goes down. At T2 10.0.4.1 changes to priority 10 with weight 100. The failed locator stays down.
After each cache update, what is the expected split of new flows between 10.0.2.1 and 10.0.4.1, in that order?
T1 at priority 10 uses 1:0, T2 uses 1:5.
T1 at priority 10 uses 1:0, T2 uses 1:1.
T1 across both priorities uses 1:5, T2 uses 1:5.
T1 at priority 20 uses 0:1, T2 uses 1:5.
Zuerst bleibt nur 10.0.2.1 auf der niedrigsten erreichbaren Priorität. Erst bei gleicher Priorität zählen die Gewichte 20 und 100. Prüfe mit vielen neuen Flows die Verteilung von ungefähr einem Sechstel zu fünf Sechsteln.
"""),
    ("Troubleshooting and telemetry", """
R1# traceroute 192.0.2.10 source Loopback0
 1  10.0.12.2   1 ms x3
 2  * * *
 3  10.0.34.2   3 ms x3
 4  * * *
R1# show access-lists RETURN   (inbound, before -> after)
10 deny icmp host 10.0.23.3 any       8 -> 11
20 permit icmp 10.0.0.0 0.255.255.255 any  12 -> 18
30 deny icmp any any                 17 -> 20
UDP probes reach closed ports on 192.0.2.10 at TTL 4. No other traffic.
Which two ICMP exceptions (type/code) to Loopback0 reveal hop 2 and the destination?
Seq 5 permits 11/0 from 10.0.23.3, seq 25 permits 3/3 from 192.0.2.10.
Seq 15 permits 3/3 from 10.0.23.3, seq 25 permits 11/0 from 192.0.2.10.
Seq 15 permits 11/0 from 10.0.23.3, seq 25 permits 3/3 from 192.0.2.10.
Seq 5 permits 11/0 from 10.0.23.3, seq 25 permits 3/1 from 192.0.2.10.
Hop 2 meldet den TTL-Ablauf mit Typ 11, Code 0. Die Freigabe muss vor Sequenz 10 stehen. Am Ziel löst der geschlossene UDP-Port Typ 3, Code 3 aus. Code 1 würde einen unerreichbaren Host melden. Prüfe beim nächsten Trace je drei Treffer auf den neuen Regeln.

R3# show ip route
C 192.168.3.0/24 is directly connected, Gi0/1
S 192.168.3.99/32 [1/0] via 10.0.34.4
C 10.0.34.0/24 is directly connected, Gi0/2
S 10.0.34.4/32 [220/0] via 192.168.3.10
R3# show ip arp
192.168.3.10   0  0011.2233.4455  ARPA  Gi0/1
192.168.3.99   0  0011.2233.4499  ARPA  Gi0/1
10.0.34.4      0  Incomplete             Gi0/2
With both static routes installed, which Layer 2 adjacency does recursive CEF resolution select for 192.168.3.99?
The Layer 2 adjacency for 192.168.3.10 on Gi0/1.
The Layer 2 adjacency for 192.168.3.99 on Gi0/1.
The Layer 2 adjacency for 10.0.34.4 on Gi0/2.
The Layer 2 adjacency for 10.0.34.4 on Gi0/1.
Die erste /32 führt zu 10.0.34.4. Für diesen Next Hop gewinnt erneut eine /32 vor dem angeschlossenen /24. Erst .10 liegt direkt an Gi0/1. Prüfe die CEF-Rekursion und vergleiche die Ziel-MAC mit dem ARP-Eintrag für .10.

NMS# snmpget ... ifDescr.7
STRING: GigabitEthernet1
NMS# snmpget ... ifName.7
No Such Object available on this agent at this OID
R1# show snmp group
 readview: OPS     notifyview: EVENTS
R1# show snmp view
OPS     ifTable   included
OPS     ifXTable  excluded
EVENTS   ifXTable  included
MIB excerpt: ifName.7 = ifXTable.1.1.7, ifAlias.7 = ifXTable.1.18.7
The agent implements both objects. Which single view addition allows polling names for every interface while keeping aliases hidden?
Include ifXTable.1.1 in OPS.
Include ifXTable.1.1.7 in OPS.
Include ifXTable.1.1 in EVENTS.
Include ifXTable.1 in OPS.
Der spezifischere Einschluss in der Leseansicht OPS gibt die Spalte 1 für alle Indizes frei. Die Endung .7 beschränkt die Ausnahme auf ein Interface. EVENTS steuert Benachrichtigungen. Prüfe zwei Namen und die weiterhin gesperrte Spalte 18.

Collector# subscription status
ID  Filter              Mode          State
17  Gi1/oper-status     on-change     active
18  Gi1/in-octets       periodic 10s  active
Collector# message counts over 60 s
17  +0
18  +6   (in-octets increased each time)
Gi1 stayed up. No dampening or duplicate suppression is configured.
During the next minute, Gi1 goes down at second 12 and up at second 34. With no reconnects, how many new updates should arrive for each subscription?
17 sends 2 updates and 18 sends 6.
17 sends 2 updates and 18 sends 4.
17 sends 6 updates and 18 sends 6.
17 sends 1 update and 18 sends 6.
Beide Zustandswechsel lösen eine Meldung von 17 aus. Ein periodisches Abo ohne Unterdrückung gleicher Werte meldet auch bei ruhendem Zähler. Vergleiche die Zeitstempel bei Sekunde 20 und 30 mit den beiden Statusmeldungen.

SW# show interfaces Gi1/0/1
 Speed 1 Gbit/s, 5 minute output rate 180000000 bits/sec
 0 CRC, total output drops 624 -> 824
Queue trace: initially empty, capacity 100000 bytes
Aggregate arrival rate: 1.4 Gbit/s for 6 ms
Output served at line rate throughout the burst.
Ignoring overhead and packet rounding, what is the minimum additional queue space needed to absorb this burst without loss?
200000 bytes
300000 bytes
750000 bytes
950000 bytes
Die Spitze liegt um 0,4 Gbit/s über der Senderate. In 6 ms stauen sich 300000 Byte, davon passen 100000 in die Queue. Das Fünf-Minuten-Mittel verdeckt den Engpass. Prüfe die Drop-Differenz bei gleicher Datenmenge mit geglätteter Last.
"""),
    ("Routing policy and convergence", """
R2# show ip eigrp topology all-links
P 10.4.0.0/24, 1 successors, FD is 30720
 via 10.12.0.1 (30720/28160)
 via 10.23.0.3 (33280/30720)
 via 10.24.0.4 (35840/25600)
Which alternate path satisfies the feasibility condition?
10.24.0.4 because its reported distance is strictly below 30720.
10.23.0.3 because its reported distance equals 30720.
Neither because both total distances exceed the successor's metric.
Both because each reported distance is below its own total distance.
Vergleiche die zweite Zahl je Pfad mit der Feasible Distance. Nur 25600 ist strikt kleiner. Prüfe den Kandidaten in der regulären EIGRP-Topologieansicht.

R1# show ip route 172.16.0.0
Routing entry for 172.16.0.0/22
 Known via "eigrp 100", distance 90
 * 10.0.12.2
R1# show ip route 172.16.2.15
Routing entry for 172.16.2.0/24
 Known via "eigrp 100", distance 170
 * 10.0.13.3
Only the summary should be visible. What explains this destination taking the other link?
A leaked more specific external route overrides the internal summary for this /24.
The external path is preferred for every destination inside the /22.
The EIGRP process compares administrative distance before the destination mask.
The two prefixes support unequal-cost sharing through EIGRP variance.
Das externe /24 gewinnt innerhalb seines Bereichs. Prüfe den Weg für 172.16.1.15 und die Summary-Konfiguration am sendenden Ausgang.

ASBR# show ip route 10.1.0.0
 Known via "eigrp 100", distance 170, tag 1
ASBR# show route-map E2O
route-map E2O, deny, sequence 10
 Match clauses: tag 1
route-map E2O, permit, sequence 20
 Set clauses: tag 2
E2O controls EIGRP redistribution into OSPF. What happens to this route?
The route is withheld from this redistribution while remaining in the source RIB.
The route enters OSPF with tag 2 because the final sequence permits it.
The route is removed from EIGRP because redistribution denied it.
The route enters OSPF with tag 1 because sequence 10 denies retagging.
Die erste passende Sequenz beendet die Verarbeitung. Prüfe die fehlende Einspeisung dieses ASBR und vergleiche ein zugelassenes Quellpräfix mit anderem Tag.

R3# show ip route 0.0.0.0
O*IA 0.0.0.0/0 [110/2] via 10.23.0.1
ABR# show ip route 0.0.0.0
% Network not in table
ABR# show ip route 198.51.100.8
% Network not in table
ABR# show running-config | section router ospf
 area 1 stub
R3 is internal to area 1 and 10.23.0.1 is its only ABR. Why is 198.51.100.8 still unreachable?
The stub default can persist even when its ABR has lost upstream reachability.
The O*IA entry proves that an external Type 5 default reached R3.
An inter-area default cannot forward packets toward an ABR.
The stub area discards traffic to destinations outside the OSPF domain.
Die Stub-Standardroute und die externe Erreichbarkeit sind unabhängig. Prüfe den tatsächlichen Lookup für 198.51.100.8 am ABR und dessen Weg zum nächsten Backbone-Router.

R1# show interfaces Gi0/0
GigabitEthernet0/0 is up, line protocol is up
R1# show ip ospf interface Gi0/0
 Timer intervals configured, Hello 10, Dead 40
 BFD enabled
R1# show logging
12:00:01.100 BFD session 10.12.0.2 Down
12:00:01.105 OSPF neighbor 2.2.2.2 from FULL to DOWN
The last valid Hello arrived one second earlier from 10.12.0.2. There were no carrier transitions. What best explains the OSPF transition?
OSPF received the BFD failure indication.
The OSPF dead interval expired independently five milliseconds after BFD.
The physical port lost carrier and withdrew its connected route.
BFD reduced the OSPF dead interval to one second.
Eine Sekunde nach dem letzten Hello kann der 40-Sekunden-Dead-Timer noch nicht abgelaufen sein. Vergleiche den Zeitpunkt der BFD-Meldung mit dem Abbau der OSPF-Nachbarschaft.
"""),
    ("RESTCONF and NETCONF", """
Client> PATCH .../interface=GigabitEthernet1
Accept: application/yang-data+xml
Content-Type: application/yang-patch+json
{"ietf-interfaces:interface":[{"name":"GigabitEthernet1","enabled":true}]}
HTTP/1.1 415 Unsupported Media Type
Server supports plain RESTCONF PATCH in JSON and XML.
The client expects XML for any response body. Which header pair fits this request without re-encoding the payload?
Content-Type application/yang-data+json, Accept application/yang-data+xml.
Content-Type application/yang-data+xml, Accept application/yang-data+json.
Content-Type application/yang-data+json, Accept application/yang-data+json.
Content-Type application/yang-patch+json, Accept application/yang-patch+xml.
Der Body enthält Ressourcendaten in JSON. Ein YANG Patch bräuchte eine Liste von Edit-Operationen. Content-Type beschreibt die Nutzlast, Accept das gewünschte Antwortformat. Prüfe den Wert von enabled nach der Änderung per GET.

Client> GET .../interface=Loopback10
200 OK   ETag: "v17"   description: OLD   enabled: true
Client> PATCH .../interface=Loopback10
If-Match: "v17"   description: CORE
412 Precondition Failed
Client> GET .../interface=Loopback10
200 OK   ETag: "v18"   description: OLD   enabled: false
All requests address the same resource. Which retry applies the intended edit, preserves the other operator's change and detects a further concurrent edit?
PATCH description=CORE with If-Match: "v18".
PATCH description=CORE with If-Match: *.
PUT CORE, enabled=true with If-Match: "v18".
PATCH description=CORE with If-None-Match: "v18".
Der zweite GET zeigt eine fremde Änderung an enabled. Ein gezielter PATCH mit v18 schützt auch vor weiteren Versionswechseln. Der Stern prüft nur die Existenz. Prüfe danach description und enabled gemeinsam.

NETCONF capabilities: :candidate, :validate:1.1, :startup, :writable-running
Session 41 holds the candidate lock.
<edit-config> target candidate, Gi1 description CORE: <ok/>
<validate> source candidate: <ok/>
<get-config> running:   Gi1 description OLD
<get-config> startup:   Gi1 description OLD
Candidate contains no other changes. Which sequence activates the edit and preserves it across a reboot with separate startup storage?
Commit candidate, then copy running to startup.
Copy running to startup, then commit candidate.
Commit candidate, then copy startup to running.
Copy candidate to startup, then unlock candidate.
Die Bestätigungen betreffen Bearbeitung und Validierung des Candidate. Erst der Commit ändert Running. Eine vorherige Sicherung würde OLD speichern. Vergleiche nach dem Kopieren die Beschreibung in Running und Startup.

NETCONF server, ietf-interfaces model, subtree filters
<get-config> running: Gi1 enabled=true, Gi2 enabled=true
<get> before repair:
 Gi1  enabled=true  oper-status=down  description=UPLINK
 Gi2  enabled=true  oper-status=up    description=LAN
The technician restores Gi1 without changing its configuration.
Filters below show only the interface list entry. Namespaces and wrappers are omitted.
Which RPC and subtree filter verify recovery by returning only Gi1's name and current operational status?
get with <interface><name>Gi1</name><oper-status/></interface>
get-config running with <interface><name>Gi1</name><oper-status/></interface>
get with <interface><name>Gi1</name></interface>
get with <interface><name/><oper-status/></interface>
Der Betriebszustand ist kein Konfigurationswert. Bei get wählt der Inhalt von name den Eintrag Gi1 aus. Das leere Element oper-status begrenzt die weiteren Felder. Ohne diese Auswahl käme der ganze Eintrag zurück. Prüfe, dass nur Gi1 und dessen oper-status up erscheinen.

Session 31 saved a local snapshot: Gi1 description OLD
Session 31: <lock><target><candidate/></target></lock>
Server: <error-tag>lock-denied</error-tag>
        <error-info><session-id>27</session-id></error-info>
Session 27 commits Gi1 description CORE, then unlocks candidate.
Which plan gives session 31 exclusive candidate access for a Gi2 change while preserving the committed Gi1 edit?
Lock candidate, read it again, merge Gi2 and commit.
Lock candidate, replace it with the edited snapshot and commit.
Lock running, read candidate again, merge Gi2 and commit.
Lock candidate, merge Gi2, discard changes and then commit.
Sitzung 27 hat den Kandidaten freigegeben und Gi1 geändert. Die alte Kopie würde CORE überschreiben. Eine Sperre auf Running schützt Candidate nicht. Prüfe nach dem eigenen Candidate-Lock beide Beschreibungen vor dem Commit.
"""),
    ("Automation and EEM", """
Python console:
>>> rows = response.json()['ietf-interfaces:interfaces']['interface']
>>> rows
[{'name': 'Gi2', 'enabled': False}, {'name': 'Gi1', 'enabled': True}]
>>> target = 'Gi2'
>>> rows['name']
TypeError: list indices must be integers or slices, not str
Names are unique. Which expression returns the target's Boolean value in any order and None if the target is absent?
next((r['enabled'] for r in rows if r['name'] == target), None)
next((r['enabled'] for r in rows if target in r.keys()), None)
next((r['enabled'] or None for r in rows if r['name'] == target), None)
next((r['enabled'] for r in rows if r['name'] == target), False)
Der Vergleich muss den Wert von name treffen. keys() liefert die Schlüssel, während or None ein explizites False verwirft. Prüfe Gi2, Gi1 und einen fehlenden Namen bei umgekehrter Reihenfolge.

Python console:
>>> rows = [{'name':'Gi1','enabled':False,'oper':'down'},
...         {'name':'Gi2','oper':'down'},
...         {'name':'Gi3','enabled':True}]
>>> alarms = [i['name'] for i in rows if alarm(i)]
Missing enabled defaults to True. Missing oper means unknown.
Which expression in alarm(iface) flags enabled links known to be down, including rows with an explicit True?
iface.get('enabled', True) and iface.get('oper') == 'down'
(iface.get('enabled') or True) and iface.get('oper') == 'down'
iface.get('enabled', True) and iface.get('oper') != 'up'
iface.get('enabled') and iface.get('oper', 'down') == 'down'
Gi2 ist der einzige Alarm. Der Standardwert von get gilt nur bei fehlendem Schlüssel. or True überschreibt bei Gi1 ein explizites False. Bei Gi3 reicht ein fehlender Betriebszustand nicht für einen Alarm. Prüfe zusätzlich einen explizit aktivierten Port mit Status down.

Ansible task: Set interface description
register: result
changed_when: result.rc == 0
Run 1: rc=0, changed=1, before="OLD",  after="CORE"
Run 2: rc=0, changed=1, before="CORE", after="CORE"
Run 3: rc=1, changed=0, before="OLD",  after="CORE"
Run 4: rc=0, changed=1, before="OLD",  after="TEMP"
Which changed_when condition evaluates to true only for a successful transition to CORE?
result.rc == 0 and result.before != result.after and result.after == "CORE"
result.rc == 0 and result.before != result.after and result.before != "CORE"
result.rc == 0 and result.after == "CORE" and result.before != "TEMP"
result.before != result.after and result.after == "CORE"
Nur Lauf 1 erfüllt alle Bedingungen. Lauf 2 meldet trotz unverändertem Zustand changed, Lauf 3 hat einen Fehlercode und Lauf 4 erreicht das Ziel nicht. Vergleiche die vier Wahrheitswerte und prüfe den zweiten Lauf auf Idempotenz.

R1# show running-config | section event manager applet REPORT
event manager applet REPORT
 event none
 action 1.0 cli command "enable"
 action 2.0 cli command "show ip ospf neighbor"
 action 3.0 cli command "show clock"
 action 4.0 puts "$_cli_result"
R1# event manager run REPORT
12:00:04.112 UTC
Both show commands succeed. Which new label for puts prints the neighbor table instead of the result of another command?
Change the puts label to 20.0.
Change the puts label to 19.0.
Change the puts label to 30.0.
Change the puts label to 1.5.
EEM sortiert die Labels als Zeichenketten. 20.0 folgt auf 2.0 und steht vor 3.0. Bei 19.0 ist die Nachbartabelle noch nicht abgefragt, bei 30.0 ist der Wert schon überschrieben. Prüfe die Reihenfolge und die Ausgabe des Applets.

R1# show running-config | section event manager applet BACKUP
event manager applet BACKUP
 event cli pattern "^write memory$" sync yes
 action 1.0 cli command "enable"
 action 2.0 cli command "copy running-config flash:backup.cfg"
 action 3.0 set _exit_status "1"
R1# copy running-config startup-config
[OK]
Event history: no BACKUP invocation for this save.
During a lab rehearsal, both full save commands must create a flash copy but leave startup-config unchanged. File prompts are disabled. Which pattern and synchronous exit status meet both requirements?
Use pattern "^(write memory|copy running-config startup-config)$" and set status 0.
Use pattern "^(write memory|copy running-config startup-config)$" and keep status 1.
Use pattern "^(write memory|copy run start)$" and set status 0.
Use pattern "^(write memory|copy run start)$" and keep status 1.
Der Detektor prüft den Befehlstext. Beide ausgeschriebenen Varianten müssen passen. Bei sync yes unterdrückt Status 0 den ursprünglichen Befehl nach dem Kopieren. Prüfe im Übungslab die Flash-Datei und die unveränderte Startup-Konfiguration.
"""),
)


def questions() -> list[dict]:
    """Return fresh records so a caller can shuffle answers without shared state."""
    result = []
    for topic, records in _GROUPS:
        for record in records.strip().split("\n\n"):
            exhibit, question, correct, second, third, fourth, explanation = record.rsplit("\n", 6)
            result.append({
                "id": f"S{len(result) + 1:02d}",
                "topic": topic,
                "prompt": f"Exhibit\n{exhibit}\n\n{question}",
                "options": [correct, second, third, fourth],
                "explanation": explanation,
            })
    return result
