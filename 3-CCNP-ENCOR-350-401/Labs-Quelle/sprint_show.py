"""Standalone ENCOR console exercises. Options are in authoring order."""

# Exhibits are condensed teaching examples, including summaries of selected fields.
# A record starts with an exhibit. Its last five lines are the question,
# three possible conclusions and a German explanation with a follow-up check.
_GROUPS = (
    ("Spanning Tree", """
SW3# show spanning-tree vlan 10
Root ID    Priority 4106   Address 0010.0000.0001
Bridge ID  Priority 8202   Address 0010.0000.0003
Gi0/1  Root FWD  4
Gi0/2  Altn BLK  4
Different upstream bridges advertise the same root and path cost. Which tie-breaker can select Gi0/1 next?
A lower upstream bridge ID can break the tie before local port IDs.
A lower sender port ID can break the tie before upstream bridge IDs.
A lower local port ID can break the tie before sender port IDs.
Beide Links haben gleiche Kosten. Vor der lokalen Port-ID zählen Sender-Bridge und Senderport. Prüfe mit show spanning-tree vlan 10 detail die Designated Bridge beider Ports.

SW1# show spanning-tree inconsistentports
VLAN0010  Gi0/8  Root Inconsistent
SW1# show running-config interface Gi0/8
 spanning-tree guard root
SW1# show interfaces status
Gi0/8  connected  trunk
What must change for VLAN 10 to resume forwarding automatically?
Superior BPDUs must stop arriving on Gi0/8.
The port must receive its first BPDU after a period of silence.
An operator must recover the err-disabled physical interface.
Root Guard sperrt bei überlegenen BPDUs die betroffene Instanz. Prüfe nach Korrektur der Root-Priorität die Inkonsistenzen und die Portrolle erneut.

D1# show spanning-tree mst configuration
Name [HQ] Revision 7
1  10,20
A1# show spanning-tree mst configuration
Name [HQ] Revision 7
1  10
2  20
Both ends run MST. What prevents a single region on this trunk?
The VLAN-to-instance mappings produce different configuration digests.
The two switches need different revision numbers to elect a regional root.
The region name must include the native VLAN ID on each switch.
Name und Revision stimmen überein, die Zuordnung für VLAN 20 weicht ab. Vergleiche nach dem Abgleich die Digests und den Boundary-Status.

SW2# show spanning-tree inconsistentports
VLAN0020  Gi0/2  Loop Inconsistent
SW2# show interfaces Gi0/2
GigabitEthernet0/2 is up, line protocol is up
SW2# show spanning-tree interface Gi0/2 detail
 BPDU: sent 14, received 903
The receive count has been frozen for 90 seconds. Which failure fits?
A previously receiving port lost expected BPDUs while the link stayed up.
A new superior BPDU forced Root Guard to protect the distribution root.
PortFast received its first BPDU and shut down the physical interface.
Loop Guard verhindert den Wechsel in den Designated-Zustand, wenn erwartete BPDUs ausbleiben. Vergleiche den Sendezähler der Gegenseite mit dem Empfang am lokalen Port.

AS1# show spanning-tree vlan 30
Root ID    Priority 4126   Address 0010.0000.0001
Gi0/1  Root FWD  4
Gi0/2  Altn BLK  4
AS1# show spanning-tree vlan 40
Root ID    Priority 4136   Address 0010.0000.0002
Gi0/1  Altn BLK  4
Gi0/2  Root FWD  4
What does this prove about the use of these two uplinks?
Different VLANs use different root ports without per-flow balancing inside either VLAN.
Both uplinks actively forward VLAN 30 because they have equal path cost.
VLAN 40 lacks a path to its root until Gi0/1 leaves the blocking state.
Jedes VLAN hat genau einen aktiven Root-Port. Prüfe mit MAC-Tabelleneinträgen für beide VLANs, über welchen Uplink die jeweilige Gateway-MAC gelernt wurde.
"""),
    ("EtherChannel and VLANs", """
SW1# show etherchannel summary
1  Po1(SD)  LACP  Gi0/1(I) Gi0/2(I)
SW1# show running-config interface Gi0/1
 channel-group 1 mode passive
SW2# show running-config interface Gi0/1
 channel-group 1 mode passive
The second link uses the same modes. Which change initiates negotiation on both links?
Make both members on SW1 LACP active and leave SW2 passive.
Change both members on SW1 to PAgP desirable and leave SW2 passive.
Set both port-channel interfaces to trunk and leave all member modes unchanged.
Zwei passive LACP-Partner starten keine Aushandlung. Prüfe nach der Umstellung show lacp neighbor und das Flag P für beide Mitglieder.

SW1# show etherchannel summary
1  Po1(SU)  LACP  Gi0/1(P) Gi0/2(s)
SW1# show logging
%EC-5-CANNOT_BUNDLE2: Gi0/2 is not compatible with Po1 (vlan mask is different)
SW1# show interfaces trunk
Po1  on  802.1q  trunking  99
What is the narrowest justified repair?
Align the allowed VLAN set of Gi0/2 with the local bundle.
Change the native VLAN on the remote switch to VLAN 1.
Replace LACP with a static channel to admit the second link.
Die lokale VLAN-Maske des suspendierten Mitglieds weicht ab. Vergleiche die erlaubten VLANs am Einzelport und am Bündel und prüfe anschließend beide P-Flags.

D1# show interfaces trunk
Port   Vlans allowed on trunk
Po2    10,20,30
Port   Vlans allowed and active in management domain
Po2    10,30
Port   Vlans in spanning tree forwarding state and not pruned
Po2    10,30
Where should the engineer investigate VLAN 20 first?
Check whether VLAN 20 exists locally and is active.
Add VLAN 20 to the currently configured trunk allow-list.
Reduce the STP path cost for VLAN 20 on Po2.
VLAN 20 fehlt schon in der zweiten Liste und ist administrativ erlaubt. Prüfe den lokalen VLAN-Status mit show vlan id 20 vor jeder STP-Änderung.

D1# show etherchannel summary
5  Po5(SU)  LACP  Gi0/1(P) Gi0/2(P)
D1# show etherchannel load-balance
src-dst-ip
Test window: 12 TCP sessions, same IP pair, different ports
Output deltas: Gi0/1 +940 MB, Gi0/2 +0 MB
Which follow-up test best distinguishes the configured hash from a defective member?
Use several source and destination IP pairs and compare member deltas.
Keep the IP pair and vary only the TCP destination ports.
Keep the IP pair and open more parallel TCP sessions with random source ports.
Der Hash verwendet hier nur IP-Adressen. Prüfe mehrere Adresspaare und kontrolliere pro Mitglied die Zählerdifferenz. Einzelne Paare können erneut kollidieren.

D1# show interfaces Gi0/1 switchport
Operational Mode: trunk
Trunking Native Mode VLAN: 99
D2# show interfaces Gi0/1 switchport
Operational Mode: trunk
Trunking Native Mode VLAN: 1
Native VLAN tagging is disabled on both ends. How does D2 classify an untagged data frame received from D1?
D2 assigns the frame to its own native VLAN 1.
D2 inherits VLAN 99 from the sending port through DTP.
D2 drops every untagged data frame because the link is a trunk.
Ein ungetaggter Frame enthält keine VLAN-ID. Der Empfänger verwendet seine lokale Native VLAN. Prüfe nach dem Abgleich, in welchem VLAN die Quell-MAC gelernt wird.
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
Die BGP-Bestpfadauswahl und die Installation in der Routingtabelle sind getrennt. Prüfe show ip bgp rib-failure auf höhere Distanz des iBGP-Pfads.

R3# show ip route
S* 0.0.0.0/0 [1/0] via 10.1.1.1
D  172.20.8.0/21 is a summary, Null0
D  172.20.10.0/24 [90/30720] via 10.1.2.2
The /24 disappears and the summary stays. What happens to traffic for 172.20.10.8?
The remaining summary discards it locally.
The default route wins because its distance is 1.
The packet is sent to 10.1.2.2 until the summary expires.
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
Ein zu hoher MTU-Wert im DBD kann den Austausch stoppen. Prüfe die IP-MTU beider Enden und nach dem Abgleich den Übergang zu FULL.

R5# show ip ospf interface Gi0/0
 Network Type BROADCAST, State DROTHER, Priority 0
R5# show ip ospf neighbor
1.1.1.1  100  FULL/DR
2.2.2.2   80  FULL/BDR
3.3.3.3    0  2WAY/DROTHER
Which action is justified by this output?
Keep the existing adjacencies because the two DROTHERs need only bidirectional Hellos.
Raise R5's priority to force a full mesh without changing the DR.
Treat the 2WAY state as proof that the third router has an MTU mismatch.
Im Broadcast-Netz bauen DROTHERs volle Nachbarschaften zu DR und BDR auf. Prüfe auf dem DR, ob beide DROTHERs dort FULL erreichen.

R1# show ip ospf interface Gi0/1
 Area 0, Network Type POINT_TO_POINT
 Timer intervals configured, Hello 10, Dead 40
R2# show ip ospf interface Gi0/1
 Area 0, Network Type POINT_TO_POINT
 Timer intervals configured, Hello 5, Dead 40
R1# show ip ospf neighbor
<no entries>
Both routers share an Ethernet segment. Which setting causes them to reject each other's Hellos?
The configured Hello intervals are incompatible.
R2's dead interval exceeds four times its Hello interval.
The point-to-point network type conflicts with the Ethernet link.
Die Hello-Intervalle müssen übereinstimmen. Ein festes Verhältnis zum Dead-Intervall ist dafür nicht vorgeschrieben. Vergleiche nach der Korrektur die Timer und die Nachbarschaft auf beiden Seiten.

R1# show ip ospf database external 198.51.100.0
 Advertising Router: 2.2.2.2  Metric Type: 2  Metric: 10
 Advertising Router: 3.3.3.3  Metric Type: 2  Metric: 10
Both forwarding addresses are 0.0.0.0.
R1# show ip ospf border-routers
i 2.2.2.2 [35] via 10.12.0.2, ASBR, Area 0
i 3.3.3.3 [15] via 10.13.0.3, ASBR, Area 0
Which route should R1 install for the external prefix?
An E2 route via 10.13.0.3 with displayed external metric 10.
An E2 route via 10.13.0.3 with displayed external metric 25.
Two equal-cost paths because the advertised E2 metrics match.
Bei gleichem E2-Wert entscheidet hier der interne Weg zum ASBR. Prüfe den ausgewählten Next-Hop und die angezeigte externe Metrik getrennt in show ip route.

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
Der NSSA-ABR erzeugt bei der Übersetzung ein neues LSA. Vergleiche Präfix, Metrik und Forwarding Address im Typ 7 und Typ 5 auf R2.
"""),
    ("OSPF filtering and summarization", """
ABR# show running-config | section router ospfv3
router ospfv3 10
 address-family ipv6 unicast
  area 1 range 2001:DB8:100::/62
ABR# show ipv6 route ospf
O 2001:DB8:100:1::/64
O 2001:DB8:100:3::/64
O 2001:DB8:100:4::/64
All three routes belong to area 1. Which prefix still needs a separate inter-area advertisement?
2001:DB8:100:4::/64
2001:DB8:100:3::/64
2001:DB8:100:1::/64
Das /62 deckt im vierten Hextett 0 bis 3 ab. Vergleiche auf der Backbone-Seite das Inter-Area-Prefix-LSA der Summe mit dem separaten /64 für 4.

ABR# show running-config | section router ospfv3
 address-family ipv6 unicast
  area 2 filter-list prefix HIDE in
ABR# show ipv6 prefix-list HIDE
seq 5 deny 2001:db8:20:7::/64
seq 10 permit ::/0 le 128
This ABR connects areas 0, 1 and 2. The denied prefix originates in area 1. To which advertisements does the filter apply?
To inter-area prefix advertisements entering area 2.
To inter-area prefix advertisements leaving area 2.
To inter-area prefix advertisements entering area 0 from area 1.
In bezieht sich hier auf das Zielgebiet. Vergleiche das Inter-Area-Prefix-LSA in Area 0 und 2 sowie ein erlaubtes Nachbarpräfix.

R3# show ospfv3 database
 Inter Area Prefix Link States (Area 1)
 Prefix Address: 2001:DB8:44:1::
 Prefix Length: 64
R3# show ipv6 route 2001:DB8:44:1::8
% Route not found
R3# show running-config | section router ospfv3
 address-family ipv6 unicast
  distribute-list prefix-list LOCAL in
R3# show ipv6 prefix-list LOCAL
seq 5 deny 2001:db8:44:1::/64
seq 10 permit ::/0 le 128
LOCAL is R3's only route filter. Why is the LSA visible despite the failed route lookup?
The local inbound policy suppresses route installation while leaving the LSA in the database.
The inbound list tests the next-hop address and prevents R3 from resolving the ABR.
The inbound list suppresses flooding to other routers until R3 can install the prefix.
Die lokale Distribute-List beeinflusst die Installation. Prüfe dasselbe /64 auf einem ungefilterten Router derselben Area und vergleiche beide Datenbanken.

ABR# show ipv6 prefix-list BLOCK
seq 5 deny 2001:db8:400::/48
seq 10 permit ::/0 le 128
ABR# show running-config | section router ospfv3
 address-family ipv6 unicast
  area 3 filter-list prefix BLOCK out
R1# show ipv6 route ospf
OI 2001:DB8:400:12::/64
The /64 originated in area 3. Which change blocks the /48 and every more specific prefix under it?
Extend the deny for 2001:db8:400::/48 with le 128.
Extend the deny for 2001:db8:400::/48 with ge 64 only.
Move the broad permit ahead of the existing exact deny.
Ohne Längenbereich trifft der Eintrag exakt das /48. Prüfe nach le 128 das /48, ein /64 darin und ein Präfix außerhalb des Blocks.

ABR# show running-config | section router ospf
 area 1 filter-list prefix KEEP out
ABR# show ip prefix-list KEEP
seq 10 permit 10.1.16.0/24
R1# show ip route ospf
O IA 10.1.16.0/24 via 10.12.0.2
Area 1 also contains 10.1.17.0/24. Only the two /24s may cross the boundary, even if a covering /23 appears. Which edit satisfies the policy?
Add a second exact permit for 10.1.17.0/24.
Replace the permit with an exact permit for 10.1.16.0/23.
Replace the permit with a permit for 10.1.16.0/23 le 24.
Die implizite Sperre trifft das zweite /24. Ein exakter /23-Eintrag erfasst keines der beiden /24. Mit le 24 wäre auch das /23 erlaubt. Prüfe beide /24 und das gesperrte /23.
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
Die Peer-Adresse ist erreichbar, der weitergegebene Next-Hop nicht. Prüfe nach next-hop-self am Edge die neue Next-Hop-Adresse und deren IGP-Auflösung.

EDGE# show running-config | section router bgp
 network 203.0.113.0 mask 255.255.255.0
EDGE# show ip route
C 203.0.113.0/25 is directly connected, Gi0/0
C 203.0.113.128/25 is directly connected, Gi0/1
EDGE# show ip bgp 203.0.113.0/24
% Network not in table
Why does the network statement fail to originate the /24?
Neither connected route is an exact RIB match for the configured prefix.
Both /25s must first enter BGP before the network statement can combine them.
The two component routes must use the same exit interface to qualify.
Für network fehlt der exakte /24-Eintrag. Prüfe nach Einrichtung einer begründeten Aggregatroute den lokalen BGP-Ursprung und den Erhalt beider /25.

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
No-export begrenzt die Weitergabe an der AS-Grenze. Prüfe die ausgehenden Präfixe beider Nachbarn und unterscheide no-advertise.
"""),
    ("First-hop redundancy and tracking", """
R1# show standby brief
Gi0/0.10  10  110 P  Active   local       10.10.10.3  10.10.10.1
R1# show standby Gi0/0.10
 Track object 1 state Up decrement 20
R2# show standby Gi0/0.10
 Priority 100
 Preemption disabled
Track 1 fails while R1 keeps sending Hellos. What follows after convergence?
R1 can remain active at priority 90 because R2 does not preempt.
R2 takes over automatically as soon as its priority exceeds 90.
R1 keeps priority 110 because the tracked link is unrelated to the LAN.
Der Abzug senkt R1 auf 90. Die Übernahme trotz weiterhin aktiver Hellos erfordert Preemption auf R2. Prüfe Priorität und Rolle auf beiden Routern.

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
Der Adressinhaber nutzt Priorität 255. Vergleiche die virtuelle IP mit der realen Interface-Adresse und prüfe die Übernahme bei vollständigem Ausfall des Masters.

R1# show glbp brief
Gi0/0  30  -  110  Active   10.30.0.1   local
Gi0/0  30  1  -    Active   0007.b400.1e01  local
Gi0/0  30  2  -    Listen   0007.b400.1e02  10.30.0.3
H1 and H2 resolve 10.30.0.1 to different MACs ending in 01 and 02. What does this indicate?
One virtual gateway can distribute hosts across two active virtual forwarders.
The gateway address is duplicated because each GLBP group permits only one virtual MAC.
Both hosts must send every packet through the active virtual gateway itself.
Der AVG beantwortet ARP mit virtuellen MACs verschiedener Forwarder. Prüfe auf dem zweiten Router die Rolle für Forwarder 2 und vergleiche die ARP-Caches.

R1# show ip sla configuration 1
 ICMP Echo, Target address: 10.255.1.4
 Start Time: Pending trigger
R1# show ip sla statistics 1
 Number of successes: 0
 Number of failures: 0
R1# ping 10.255.1.4
Success rate is 100 percent (5/5)
Which step addresses the reason neither probe counter has advanced?
Verify and start the operation's schedule.
Increase the timeout to accept delayed echo replies.
Match the probe's source address to the manual ping.
Der Auftrag wartet auf den Start und hat noch keinen Versuch gezählt. Prüfe nach Aktivierung des Zeitplans die erste Messung und den zugehörigen Track.

R1# show ip cef 10.255.1.4
0.0.0.0/0
 nexthop 10.0.13.2 GigabitEthernet0/1
R1# show running-config | include ^ip route
ip route 0.0.0.0 0.0.0.0 10.0.12.2 track 1
ip route 0.0.0.0 0.0.0.0 10.0.13.2 10
Track 1 probes 10.255.1.4. Only the path beyond 10.0.12.2 has failed. The target still replies via the backup. Why does the default route oscillate?
The probe follows the backup default and reports a false recovery.
The backup route has a lower distance than the healthy primary route.
A tracked static route always preempts its backup on a fixed timer.
Die Probe folgt der Umschaltung. Binde ihr Ziel an den primären Next-Hop und prüfe bei entferntem Ausfall getrennt den Messpfad und den weiter erreichbaren Dienst.
"""),
    ("VRF and address translation", """
PE# show ip route vrf BLUE 192.168.2.10
% Network not in table
PE# show ip route vrf RED 192.168.2.10
Routing entry for 192.168.2.0/24 via 10.1.1.2
PE# show ip route 192.168.2.10
Routing entry for 192.168.2.0/24 via 10.9.9.2
Which lookup matters for ordinary traffic entering an interface assigned to BLUE?
The BLUE lookup fails even though both other tables contain the prefix.
The global table supplies a fallback whenever a VRF lacks a route.
The RED route wins if its administrative distance is below the global route's distance.
Ohne expliziten Austausch bleiben die Tabellen getrennt. Prüfe mit show ip cef vrf BLUE das Ziel und vergleiche denselben Lookup in RED.

PE# show running-config interface Gi0/0
interface GigabitEthernet0/0
 ip vrf forwarding RED
 no ip address
PE# show ip interface brief
Gi0/0  unassigned  YES unset  up  up
On classic IOS, Gi0/0 had an address immediately before the move to RED. Which action restores the connected prefix in RED?
Reapply the intended IP address in the new VRF context.
Import the former connected route from the global table.
Add a static route for the former subnet via Gi0/0 in RED.
Die klassische VRF-Zuordnung entfernt die bisherige IP-Adresse. Prüfe nach erneuter Adressvergabe das Connected-Netz in RED und dessen Abwesenheit in der globalen Tabelle.

PE# show ip ospf neighbor
Process 10, VRF RED
Neighbor ID  State     Address     Interface
2.2.2.2      FULL/-    10.1.1.2    Gi0/2.100
PE# show running-config interface Gi0/2.200
 encapsulation dot1Q 201
 ip vrf forwarding BLUE
 ip address 10.1.1.1 255.255.255.252
The directly attached peer tags BLUE frames with VLAN 200. Why can RED be healthy while BLUE fails?
The encapsulation tag differs from the peer despite the local subinterface suffix.
Different VRFs cannot use the same subnet on separate subinterfaces.
OSPF requires one unique area number for each VRF sharing a trunk.
Die Endung .200 legt das Tag nicht fest. Prüfe nach dem Tag-Abgleich BLUE per ARP und OSPF und kontrolliere die unveränderte RED-Nachbarschaft.

EDGE# show ip nat translations
Pro Inside global       Inside local        Outside global
--- 203.0.113.10        172.16.0.10         ---
tcp 203.0.113.1:53101   192.168.10.11:5100  198.51.100.8:443
tcp 203.0.113.1:53102   192.168.10.12:5100  198.51.100.8:443
Which observation demonstrates port overloading?
Two private sources share one global address through different translated ports.
The permanent entry has no protocol or port values.
Both clients use the same destination port on the external server.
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
Die Auswahl umfasst nur acht Quelladressen. Prüfe nach dem Abgleich mit dem vorgesehenen Netz neue Treffer für .11 und kontrolliere eine ausgeschlossene Quelle.
"""),
    ("Multicast", """
R4# show ip igmp groups detail
Group: 232.1.1.1, Interface: Gi0/1
 Group mode: INCLUDE
 Source list: 192.168.1.10
R4# show ip mroute 232.1.1.1
(192.168.1.10, 232.1.1.1)
 Incoming interface: Gi0/0
 Outgoing interface list: Gi0/1, Forward/Sparse
Traffic actually originates from 192.168.1.11. Why is delivery absent with SSM enabled?
The receiver requested a different source for the same group.
The router needs a rendezvous point for all groups in 232/8.
The receiver must switch to an IGMPv2 group-only join.
Bei SSM ist das Paar aus Quelle und Gruppe entscheidend. Sende testweise von .10 und vergleiche die Paketdifferenzen für beide Quellen.

R2# show ip rpf 192.168.1.10
 RPF interface: Gi0/0
 RPF neighbor: 10.12.0.1
R2# show ip mroute 239.1.1.1
(192.168.1.10, 239.1.1.1)
 Incoming interface: Gi0/0
 Outgoing interface list: Gi0/2, Forward/Sparse
Gi0/1 is the path toward the RP. A capture sees this source's stream arriving only on Gi0/1. Why does Gi0/2 stay silent?
Packets arrive on the wrong RPF interface for this source tree.
The RPF neighbor address differs from the packet's source address.
The RP must join the source tree before Gi0/2 can forward the stream.
Auf dem Quellbaum zählt der Rückweg zur Quelle. Vergleiche den tatsächlichen Eingang mit show ip rpf und beobachte nach Pfadkorrektur den Ausgangszähler.

R3# show ip pim rp mapping
Group(s) 239.1.0.0/16
 RP 10.255.0.100, Static
R3# show ip msdp peer
MSDP Peer 10.255.0.2, State: Up
R3# show ip msdp sa-cache
<empty>
No source was active during the observation. What remains unproven?
Whether a newly active source behind the other RP reaches this SA cache.
Whether the static RP mapping covers 239.1.1.1.
Whether the MSDP session is established at this instant.
Eine aktive Sitzung belegt noch keine Übermittlung von Source-Active-Meldungen. Starte am anderen RP eine ASM-Quelle und prüfe den SA-Eintrag samt Ursprung.

R4# show ip mroute 239.2.1.1
(*, 239.2.1.1), RP 10.255.0.200, flags: B
 Outgoing interface list: Gi0/1, Forward/Sparse
R4# show running-config | include bidir
ip pim bidir-enable
ip pim rp-address 10.255.0.200 20 bidir
The receiver reports increasing packet counts. Why is there no source-specific tree?
Bidirectional PIM uses a shared tree for this group.
The stream has yet to exceed the SPT switchover threshold.
A Register-Stop from the RP has pruned the source tree.
Bidirektionales PIM leitet über den gemeinsamen Baum weiter. Prüfe die DF-Wahl am betreffenden Link und den Empfang bei einer zweiten Quelle.

R4# show ip igmp groups
239.3.3.3  Gi0/1  00:01:10  00:02:22  192.168.4.10
R4# show ip pim neighbor
<no entries>
R4# show ip ospf neighbor
3.3.3.3  1  FULL/DR  00:00:34  10.34.0.1  Gi0/0
The upstream link is ordinary Ethernet with no proxy. Which check best isolates the missing control-plane step?
Verify PIM operation and Hello reception on both ends of Gi0/0.
Increase the IGMP group timeout on the receiver-facing interface.
Change OSPF DR priority to force a new PIM neighbor election.
Der lokale Join liegt vor. OSPF FULL belegt keine PIM-Nachbarschaft. Prüfe die PIM-Interfaces und den Eingang von PIM-Hellos am Transit.
"""),
    ("GRE and IPsec", """
CE1# show interfaces Tunnel0
Tunnel0 is up, line protocol is down
 Tunnel source 198.51.100.1, destination 203.0.113.1
CE1# show ip route 203.0.113.1
Routing entry for 203.0.113.1/32
 * via Tunnel0
CE1# show logging
%TUN-5-RECURDOWN: Tunnel0 temporarily disabled due to recursive routing
CE1 also has a default route via its WAN neighbor. Which change removes the recursive dependency?
Resolve the outer destination through an independent physical underlay route.
Raise the tunnel route's distance above that of the WAN default route.
Install a WAN host route for the remote tunnel's inner IP address.
Das äußere Ziel hängt vom eigenen Tunnel ab. Prüfe die Auflösung über den WAN-Nachbarn auch bei deaktiviertem Tunnel und danach erneut mit aktivem Overlay.

CE1# show interfaces Tunnel0
Tunnel0 is up, line protocol is up
 Tunnel protocol/transport GRE/IP
CE1# show crypto ipsec sa
 #pkts encaps: 480, #pkts decaps: 73
After 20 new site-to-site echo requests:
 #pkts encaps: 500, #pkts decaps: 73
Which conclusion is supported on CE1?
Outbound encapsulation advanced but no additional packets were decapsulated locally.
Both directions are healthy because each lifetime counter is nonzero.
The remote site definitely discarded every request before decryption.
Nur die ausgehende Kapselung ist gestiegen. Vergleiche den Decap-Zuwachs und den Rückweg auf CE2, bevor du den Fehler lokalisierst.

CE1# show ip interface Tunnel0
 MTU is 1400 bytes
CE1# show running-config interface Tunnel0
 ip tcp adjust-mss 1360
Routed test through Tunnel0, IPv4 with DF:
1400-byte IP packet: !!!!!   1401-byte IP packet: MMMMM
Why does changing TCP MSS alone leave this ICMP test unchanged?
MSS adjustment applies to TCP SYN negotiation and does not resize ICMP packets.
MSS adjustment modifies only encrypted packets after outer fragmentation.
The tunnel ignores its configured IP MTU whenever the DF bit is set.
Die MSS wirkt auf TCP beim Verbindungsaufbau. Vergleiche einen neuen TCP-SYN-Mitschnitt mit dem unveränderten DF-Grenztest für ICMP.

CE1# show interfaces Tunnel0
Tunnel0 is up, line protocol is up
 Keepalive not set
 Tunnel source 198.51.100.1, destination 203.0.113.2
ISP# show ip interface brief
Gi0/1  203.0.113.2  YES manual  up  up
CE2# show ip interface brief
Gi0/0  203.0.113.1  YES manual  up  up
Why does local tunnel state fail to prove that CE2 is reached?
The configured outer destination points at the provider instead of CE2.
The provider must share the remote site's tunnel IP as a secondary address.
An up GRE line protocol confirms that the remote GRE endpoint acknowledged a keepalive.
Das Ziel ist die Provider-Adresse. Ohne Keepalive kann GRE lokal aktiv wirken. Prüfe nach Korrektur den entfernten Tunnelendpunkt und die Overlay-Nachbarschaft.

CE1# show crypto isakmp sa
203.0.113.1  198.51.100.1  QM_IDLE  1001  ACTIVE
CE1# show crypto ipsec sa
 #pkts encaps: 0, #pkts decaps: 0
CE1# show ip route 192.168.2.10
Routing entry for 192.168.2.0/24 via 198.51.100.2, Gi0/0
Only Tunnel0 has IPsec protection. What explains zero counters during repeated LAN probes?
The selected LAN route bypasses the protected tunnel.
QM_IDLE requires rekeying before any data packet can be encrypted.
IPsec increments encapsulation counters only after receiving an echo reply.
Der Datenpfad läuft direkt über das WAN. Prüfe die FIB für das LAN-Ziel und vergleiche nach Pfadkorrektur die Zählerdifferenzen der passenden SA.
"""),
    ("NTP and PTP", """
R2# show ntp associations
 address         ref clock    st  when  poll  reach
*~10.0.12.1     127.127.1.1   3    10    64    377
+~10.0.23.2     10.1.1.1      2    20    64    377
Which local state is consistent with the currently selected peer?
R2 is at stratum 4 using 10.0.12.1.
R2 is at stratum 3 using 10.0.23.2.
R2 is at stratum 3 using 10.0.12.1.
Der Stern kennzeichnet die gewählte Quelle. Das lokale Stratum liegt um eins höher. Prüfe Referenz und Stratum zusammen mit show ntp status.

R3# show ntp associations
 address        ref clock   st  when  poll  reach
 ~10.0.23.1    .INIT.       16    20    64      0
R3# ping 10.0.23.1 source Loopback0
Success rate is 100 percent (5/5)
What does the combination establish?
ICMP works but this association has no recent successful NTP samples.
A reach value of zero proves that the server transmitted no UDP packets.
The configured peer is selected because its address has a tilde.
ICMP-Erreichbarkeit und NTP-Annahme sind getrennt. Prüfe Empfang und verworfene Antworten in show ntp associations detail über mehrere Polls.

R1# show ntp associations
 address         ref clock  st  when  poll  reach
*~192.0.2.10    10.1.1.1    2    73    64    376
Previous poll: reach 377. The latest response window has closed.
How should the change in the octal reach register be interpreted?
The latest poll failed after seven retained successful polls.
The oldest retained poll failed and the seven latest polls succeeded.
The two latest polls failed after six retained successful polls.
376 oktal entspricht binär 11111110. Das jüngste Bit ist null. Prüfe beim nächsten Poll die neue Bitfolge und den Zeitpunkt der letzten gültigen Antwort.

SW1# show ptp clock
 Domain Number: 24
 Port state: LISTENING
SW2# show ptp clock
 Domain Number: 0
 Port state: MASTER
A capture at SW1 shows SW2 Announce messages in domain 0. Both use the same profile and transport. Which mismatch explains the symptom?
The local PTP instance participates in a different domain.
The slave port must advertise a better clock class than the master.
The Announce messages must use NTP stratum 1 before selection.
Die PTP-Domänen trennen die Auswahl der Zeitquelle. Prüfe nach dem Abgleich die Grandmaster-Identität und den Portzustand auf SW1.

SW3# show ptp parent
 Grandmaster Identity: 00:11:22:ff:fe:33:44:55
SW3# show ptp port
 Gi1/0/1  SLAVE
 Gi1/0/2  MASTER
 Gi1/0/3  MASTER
The switch terminates synchronization upstream and originates Sync downstream. Which role fits?
A boundary clock serving two downstream segments.
A transparent clock only updating transit correction fields.
An ordinary clock with one active PTP port.
Eine Boundary Clock synchronisiert sich eingehend und arbeitet ausgehend selbst als Master. Vergleiche die Portidentitäten in den Sync-Nachrichten vor und hinter dem Switch.
"""),
    ("Quality of service", """
R1# show policy-map interface Gi0/1
 Service-policy output: WAN
  shape (average) cir 12000000
  Service-policy: QUEUE
   Class-map: VOICE
    Priority: 15 %
    30 second offered rate 2400000 bps
R1# show interfaces Gi0/1
 BW 1000000 Kbit/sec
The priority allocation uses the shaped rate. At sustained congestion, ignoring bursts and overhead, how much of the offered voice rate exceeds this allocation?
600 kbit/s
1800 kbit/s
0 kbit/s
15 Prozent von 12 Mbit/s ergeben 1,8 Mbit/s. Von 2,4 Mbit/s liegen 600 kbit/s darüber. Prüfe unter anhaltender Überlast die Verluste in der Voice-Klasse.

R1# show policy-map interface Gi0/0 input
 Class-map: GUEST
  120 packets
  QoS Set: dscp default
  Packets marked 120
R1# show policy-map interface Gi0/1 output
 Class-map: VOICE (match dscp ef)   0 packets
 Class-map: class-default         120 packets
Counters started at zero. Only guest EF packets were sent. Why is VOICE empty?
Ingress remarking changed the classification seen at egress.
The WAN shaper drops all EF packets before classification.
The voice queue cannot receive packets while class-default is active.
Am Eingang wird EF entfernt. Vergleiche die Änderungen beider Klassen mit einer zweiten EF-Serie aus einer vertrauenswürdigen Quelle.

R1# show policy-map interface Gi0/0 input
 police rate 256000 bps
  conformed 450 packets, action transmit
  exceeded 180 packets, action drop
Second reading:
  conformed 510 packets, action transmit
  exceeded 190 packets, action drop
How many packets did this policer discard during the interval?
10
70
190
Der Exceed-Zähler stieg um 10. Die 60 zusätzlichen konformen Pakete wurden gesendet. Prüfe die Summe gegen den Zuwachs der Eingangsklasse.

WAN# show policy-map interface Gi0/1
 Class-map: class-default
  shape (average) cir 10000000
  (queue depth/total drops/no-buffer drops) 80/0/0
WAN# show interfaces Gi0/1
 5 minute input rate 0 bits/sec
During an outbound burst, which observation supports shaping rather than immediate policing?
Excess outbound packets are waiting in a queue with no recorded drops.
The five-minute input rate proves that the output path is idle.
A zero drop count guarantees that every packet was transmitted without delay.
Die Queue enthält wartende Pakete. Prüfe nach Ende des Bursts den Rückgang der Queue-Tiefe und vergleiche die Ausgangsrate mit der CIR.

R2# show class-map
 Class Map match-all MEDIA
  Match dscp af41
  Match access-group name VIDEO
R2# show access-lists VIDEO
 permit udp host 192.0.2.10 any
Probe A: TCP from 192.0.2.10, DSCP AF41
Probe B: UDP from 192.0.2.10, DSCP EF
Which probe matches MEDIA?
Neither probe meets both conditions.
Only A matches because the DSCP test appears first.
Only B matches because the ACL permits the UDP source.
Match-all verlangt beide Kriterien. Prüfe als positive Kontrolle UDP von .10 mit AF41 und vergleiche die Klassenzähler vor und nach jedem Strom.
"""),
    ("Network assurance", """
R1# show flow monitor MON statistics     before    after
 Flows added                                83       103
 Flows aged                                 80       100
R1# show flow exporter EXP statistics
 MON data records successfully sent         80       100
Collector ingress capture, UDP 2055, lossless
 Records from R1 with template ID 256        0        20
 Decoder errors, unknown template 256        0        20
After a collector restart, only the 20 test flows were sent. Which test isolates the first observed failure?
Capture a fresh template from the same observation domain and check decoding of the next batch.
Increase the monitor's active timeout and check whether more records age out before capture.
Correct the exporter's destination port and check whether the collector receives the 20 records.
Die Differenzen zeigen Erfassung, Export und Empfang aller 20 Datensätze. Dem Decoder fehlt das passende Schema. Prüfe nach einem Template-Refresh die nächste Testserie und die Fehlerdifferenz.

SW1# show monitor session 1
 Type: Local Session
 Source Ports:
     RX Only: Gi1/0/7
 Destination Ports: Gi1/0/24
A server is attached to Gi1/0/7. The analyzer sees replies from the server but no client requests. What change captures both?
Mirror both directions on the server-facing source port.
Use transmit-only mirroring on the same source port.
Reverse the source and destination port roles.
RX bezeichnet den Eingang am Switch. Die Anfragen verlassen den Serverport. Prüfe eine neue Anfrage samt Antwort anhand derselben TCP-Verbindung.

SW1# show monitor session 2
 Type: Remote Source Session
 Destination RSPAN VLAN: 900
SW2# show monitor session 3
 Type: Remote Destination Session
 Source RSPAN VLAN: 900
SW2# show interfaces trunk
Port   Vlans allowed on trunk
Po1    10,20,90
Po1 is the only interswitch path. What blocks transport of mirrored frames?
VLAN 900 is excluded from the trunk.
The session IDs differ between the source and destination switches.
Both switches need a local analyzer port for every remote source.
Die Kopien benötigen durchgehend das RSPAN-VLAN. Prüfe nach Freigabe den aktiven und weiterleitenden VLAN-Satz an beiden Enden von Po1.

R1# show logging
 Console logging: level warnings
 Buffer logging: level debugging
 Trap logging: level notifications
 Logging to 192.0.2.50
A new severity 6 event is generated. Which listed destination should receive it under these settings?
The local log buffer only.
The buffer and the remote syslog server.
The console and the buffer but not the remote server.
Stufe 6 liegt über den Schwellen 4 und 5. Prüfe dieselben Ziele mit einem kontrollierten Ereignis der Stufe 5 und vergleiche den Empfang.

R1# show ip sla statistics 2
 Latest operation return code: OK
 Packet Loss SD: 0
 Packet Loss DS: 8
R1# show ip sla configuration 2
 Type of operation: udp-jitter
 Target address: 192.0.2.20
Which investigation follows directly from these measurements?
Examine the return direction from the responder toward R1.
Examine only the outbound direction because SD indicates destination-to-source.
Close the incident because an OK return code rules out packet loss.
DS bezeichnet Destination to Source. Prüfe Rückweg und Ausgangsqueues am Responder und wiederhole die Messung über mehrere Intervalle.
"""),
    ("Access control and CoPP", """
EDGE# show access-lists WAN-IN
10 permit tcp any any established (80 matches)
20 permit tcp any host 172.16.0.10 eq www (12 matches)
30 deny ip any any log (7 matches)
A new inbound TCP SYN without ACK or RST targets 172.16.0.10:80. Which entry handles it?
Sequence 20 because the SYN fails the established test.
Sequence 10 because the server already has other active connections.
Sequence 30 because inbound TCP needs an explicit SYN keyword.
Established prüft ACK oder RST und führt keine Sitzungstabelle. Vergleiche die Trefferzuwächse eines neuen SYN und eines zugehörigen ACK.

R1# show ip interface Gi0/0
 Inbound access list is USERS
R1# show access-lists USERS
10 permit ip 10.1.0.0 0.0.255.255 any (320 matches)
20 deny tcp host 10.1.2.3 host 192.0.2.5 eq 23 (0 matches)
The exception must block only this Telnet flow. What is the smallest effective policy change?
Move the specific deny above the broad permit.
Append the same deny after sequence 20 with logging enabled.
Replace the first permit with a deny for the entire source range.
Der allgemeine Treffer beendet die Prüfung vor Sequenz 20. Prüfe nach dem Umordnen Telnet und einen weiterhin erlaubten Dienst derselben Quelle.

R1# show policy-map control-plane
 Service-policy input: COPP
  Class-map: ICMP
   conformed 500 packets, exceeded 120 packets, action drop
A host sends two isolated bursts. Only pings to R1 increase the exceeded counter. Why do transit pings still pass?
Normally forwarded transit packets do not enter this control-plane policer.
CoPP classifies only ICMP replies generated by the router.
The exceeded counter marks packets for a higher data-plane queue.
Die Policy schützt zur CPU gelieferte Pakete. Vergleiche die Differenzen bei Verkehr zur Routeradresse und durch den Router bei gleichem Eingang.

R1# show running-config | section line vty
line vty 0 4
 access-class MGMT in
 transport input ssh
line vty 5 15
 transport input ssh
R1# show users
  2 vty 0   ...   5 vty 3   ...   6 vty 4
An address outside MGMT can connect when the first five lines are occupied. Which gap is visible?
The remaining VTY lines lack the source access-class.
The transport setting disables access-class checks whenever SSH is used.
The access-class must be applied outbound to filter incoming administrators.
Die Liste gilt nur auf den ersten fünf Leitungen. Prüfe nach einheitlicher Bindung eine erlaubte und eine gesperrte Quelle bei weiterhin offener Konsole.

R1# show access-lists WEB
10 deny tcp host 10.0.0.9 any eq www
20 permit tcp any any eq www
R1# show route-map PBR
route-map PBR, permit, sequence 10
 Match clauses: ip address WEB
 Set clauses: ip next-hop 10.0.13.2
There are no other sequences or filtering ACLs. How is HTTP from 10.0.0.9 handled?
It misses the PBR match and follows ordinary routing.
The ACL deny discards the packet at the ingress interface.
The broad permit still overrides the first matching ACL entry.
Die ACL dient hier der Auswahl für PBR. Die Ausnahme folgt dem normalen Routing. Vergleiche die Wegwahl mit HTTP eines anderen Hosts und den PBR-Zähler.
"""),
    ("SD-WAN and fabric operations", """
BR1# show sdwan control connections
PEER TYPE   SYSTEM IP    STATE
vsmart      10.255.0.2   up
vmanage     10.255.0.3   up
BR1# show sdwan bfd sessions
SYSTEM IP    LOCAL COLOR   REMOTE COLOR   STATE
10.255.0.9   biz-internet  biz-internet   down
Which issue remains despite the established controller sessions?
The displayed edge-to-edge data-plane path lacks a healthy BFD session.
The branch has lost every controller connection.
The remote edge has been removed from the management inventory.
Controller-Sitzungen und Tunnelzustand sind getrennt. Prüfe BFD am Gegenende und vergleiche die Erreichbarkeit über eine zweite Transportfarbe.

BR2# show sdwan omp peers
PEER          STATE
10.255.0.2    up
BR2# show sdwan omp routes vpn 10
10.44.0.0/16   10.255.0.9   C,I,R
BR2# show ip route vrf 20 10.44.0.5
% Network not in table
The client belongs to service VPN 20. Which conclusion is justified?
A route installed in VPN 10 does not establish reachability from VPN 20.
An established OMP session automatically installs the route into every service VPN.
The transport VPN must absorb the customer prefix before either service VPN can use it.
Die VPN-ID bestimmt den Weiterleitungskontext. Prüfe das Präfix im OMP-Bestand für VPN 20 und die genehmigte Segmentierung vor jeder Freigabe.

BR3# show sdwan app-route stats
COLOR          LOSS %  LATENCY ms  JITTER ms
mpls             0.2       42         19
biz-internet     0.6       64          8
public-internet  1.5       37          4
Voice requires loss at most 1%, latency at most 80 ms and jitter at most 10 ms in this window. Which path qualifies?
biz-internet
mpls
public-internet
Nur biz-internet erfüllt alle drei Grenzwerte. Prüfe die Messung im nächsten Auswertungsfenster und den tatsächlich gewählten Anwendungspfad.

EDGE1# show access-session interface Gi1/0/8 details
 Status: Authorized
 VLAN: 130
 Security Group Tag: 17
EDGE1# show cts role-based counters
Source SGT  Destination SGT  Denied
17          30               18 -> 28
Ten new probes to a server tagged 30 all fail. Which check should come first?
Inspect the effective group policy from SGT 17 to SGT 30.
Reissue client authentication because an authorized session cannot have a policy denial.
Change the reverse policy from SGT 30 to 17 because those counters increased.
Die Sitzung ist autorisiert, der gerichtete Deny-Zähler steigt passend zum Test. Prüfe die wirksame Gruppenrichtlinie und einen erlaubten Vergleichsdienst.

EDGE2# show lisp instance-id 4099 ipv4 map-cache
10.8.8.23/32, via map-reply
 Locator 10.255.0.8, State up
EDGE2# show ip route 10.255.0.8
% Network not in table
The second command queries the underlay table. Which failure can still prevent encapsulated traffic from arriving?
The edge has a mapping but cannot forward to the remote locator.
The client is missing from the map cache because it is a host prefix.
The locator is reachable because a cached map-reply guarantees underlay forwarding.
Der Mapping-Eintrag ersetzt die Route zum Locator nicht. Prüfe die FIB für den RLOC und die Erreichbarkeit mit der lokalen Tunnelquelle.
"""),
    ("VXLAN and LISP", """
LEAF1# show mac address-table
  10   0011.2233.4401  dynamic  Eth1/2
LEAF2# show mac address-table
  20   0011.2233.4402  dynamic  Eth1/3
LEAF1# show nve vni
nve1 10010  UnicastStatic  Up  L2  [10]
nve1 10020  UnicastStatic  Up  L2  [20]
LEAF2# show nve vni
nve1 10010  UnicastStatic  Up  L2  [30]
nve1 10020  UnicastStatic  Up  L2  [20]
The bracketed values are local VLANs. Both hosts must share one L2 segment. Host 01 and all VNI bindings are fixed. Which single change places host 02 in that segment?
Move LEAF2 Eth1/3 to local access VLAN 30.
Move LEAF2 Eth1/3 to local access VLAN 10.
Keep LEAF2 Eth1/3 in VLAN 20 and add LEAF1 as a replication peer for VNI 10020.
Host 01 gehört auf LEAF1 über VLAN 10 zur VNI 10010. Auf LEAF2 führt VLAN 30 in diese VNI. Vergleiche die lokalen Bindungen und prüfe die entfernte MAC-Adresse nach einem neuen ARP-Versuch.

LEAF1# show nve peers
nve1  10.255.0.2  Up  CP
LEAF1# show interface ethernet1/1
 MTU 1500 bytes
LEAF1# ping 10.255.0.2 packet-size 100
Success rate is 100 percent
Ethernet1/1 is the only underlay uplink. VXLAN over IPv4 adds 50 bytes to a 1500-byte inner IP packet in this design. Fragmentation is prohibited. Which conclusion follows?
Small probes can succeed while the full encapsulated packet exceeds the uplink MTU.
An up NVE peer guarantees delivery for all tenant frame sizes.
The outer headers replace the inner IP header and reduce the required MTU.
Der äußere IP-Datagrammumfang beträgt hier 1550 Byte. Prüfe die effektive MTU auf allen Hops mit passend dimensionierten DF-Paketen.

LEAF1# show running-config interface nve1
 member vni 10010
  ingress-replication protocol static
  peer-ip 10.255.0.2
LEAF1# show ip route 10.255.0.3
10.255.0.3/32, via 10.12.0.2
LEAF3 uses 10.255.0.3 for VNI 10010. Why is it missing LEAF1's broadcast ARP requests?
The static replication list omits the third VTEP.
The underlay lacks a route for LEAF3's VTEP address.
Static ingress replication requires a multicast RP before it can copy broadcasts.
Die Unicast-Route ist vorhanden, die Kopie an .3 fehlt. Prüfe die Replikationslisten beider Richtungen und löse eine neue ARP-Anfrage aus.

xTR1# show ip lisp database
192.168.1.0/24, locator-set RLOC
xTR1# show ip lisp map-cache
192.168.2.0/24, negative cache entry, action drop
xTR1# ping 10.0.99.1
Success rate is 100 percent (5/5)
10.0.99.1 is the map resolver. What should be verified before changing local LAN routing?
Registration of the remote EID prefix and the answer from the mapping system.
Whether the local EID must be removed to allow remote cache entries.
Whether the successful resolver ping already installed a usable remote locator.
Die lokale Datenbank und die Erreichbarkeit des Resolvers belegen keine entfernte Registrierung. Prüfe das entfernte EID-Präfix am Map-Server und anschließend eine frische Auflösung.

xTR# show ip lisp map-cache
192.168.2.0/24, via map-reply
 Locator       State  Pri/Wgt
 10.0.2.1      up     10/20
 10.0.3.1      up     10/80
 10.0.4.1      up     20/100
Which locator set is eligible for normal unicast forwarding while all three are reachable?
10.0.2.1 and 10.0.3.1, with relative weighting within priority 10.
Only 10.0.4.1 because it has the highest numeric priority and weight.
All three locators with distribution proportional to all listed weights.
Die niedrigste zulässige Priorität gewinnt. Erst danach greift die Gewichtung. Prüfe mehrere Flüsse und die Wahl bei Verlust beider primären RLOCs.
"""),
    ("Troubleshooting and telemetry", """
R1# traceroute 192.0.2.10
 1  10.0.12.2   1 msec  1 msec  1 msec
 2  * * *
 3  10.0.34.2   3 msec  4 msec  3 msec
 4  192.0.2.10  5 msec  4 msec  4 msec
Which conclusion is supported without assuming identical paths for all probes?
No usable reply returned for TTL 2, yet higher-TTL probes reached the target.
The second router dropped all transit traffic during the test.
The third router must be directly attached to the source network.
Sterne belegen eine fehlende Antwort für die betreffenden Proben. Prüfe Rückweg und ICMP-Behandlung des Hops und vergleiche eine zweite Messmethode.

H1# ping 192.168.3.10
!!!!!
H1# ping 192.168.3.99
.U.U.
R3# show ip arp
192.168.3.10   0  0011.2233.4455  ARPA  Gi0/1
192.168.3.99   0  Incomplete             Gi0/1
Both addresses share R3's connected /24. What is the most specific demonstrated failure?
R3 has no resolved Layer 2 adjacency for .99.
H1 has no route to the entire server subnet.
R3 has rejected all ICMP to the server VLAN.
Die Auflösung für .99 bleibt unvollständig. Prüfe Hostbelegung und VLAN-Zugehörigkeit und vergleiche frische ARP-Antworten für .10 und .99.

NMS# snmpget ... sysUpTime.0
Timeticks: (810000) 2:15:00.00
NMS# snmpget ... ifName.7
No Such Object available on this agent at this OID
R1# show snmp view
LIMITED  system      included
LIMITED  interfaces  excluded
The user's read view includes only the system subtree. The agent supports ifName.7. Which change enables polling that object?
Include the required ifXTable subtree in the authorized read view.
Include the legacy ifTable subtree in the authorized read view.
Include the ifXTable subtree in the user's notification view.
ifName liegt in der ifXTable außerhalb der klassischen ifTable. Für Abfragen zählt die Leseansicht. Prüfe anschließend ifName.7 und ein weiterhin ausgeschlossenes Objekt.

Collector# subscription status
ID  Filter              Mode       State
17  interface-state     on-change  active
18  interface-counters  periodic   active
Collector# message counts over 60 s
17  +0
18  +6
No interface changed state during this window. What is the best controlled test for subscription 17?
Change the state of a dedicated test interface and watch for that specific update.
Increase the counter sampling frequency and expect subscription 17 to match it.
Declare the collector unreachable because one active subscription was silent.
On-change benötigt eine Änderung am überwachten Wert. Prüfe am Testport die Meldungen für beide Übergänge und vergleiche die periodische Übermittlung.

SW# show interfaces Gi1/0/1
 0 input errors, 0 CRC, 624 total output drops
Second reading during a 30-second burst:
 0 input errors, 0 CRC, 824 total output drops
 5 minute output rate 180000000 bits/sec
Port speed is 1 Gbit/s. What is the most defensible next step?
Investigate egress queue occupancy at a shorter sampling interval.
Replace the incoming fiber because the CRC counter increased by 200.
Exclude congestion because five-minute utilization is below line rate.
Die 200 neuen Ausgangsverluste können durch kurze Lastspitzen entstehen. Prüfe die Änderung der Queue-Zähler im Burst und wiederhole denselben Test mit geglätteter Last.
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
Eine Sekunde nach dem letzten Hello kann der 40-Sekunden-Dead-Timer noch nicht abgelaufen sein. Vergleiche den Zeitpunkt der BFD-Meldung mit dem Abbau der OSPF-Nachbarschaft.
"""),
    ("RESTCONF and NETCONF", """
Client> GET /restconf/data/ietf-interfaces:interfaces
Accept: application/yang-data+json
HTTP/1.1 200 OK
Client> PATCH /restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet1
Content-Type: text/plain
HTTP/1.1 415 Unsupported Media Type
The payload is valid YANG JSON. What should the client change first?
Set the PATCH Content-Type to application/yang-data+json.
Set only the PATCH Accept header to application/yang-data+json.
Switch from PATCH to PUT while retaining text/plain.
415 betrifft das Format des gesendeten Inhalts. Prüfe mit passendem Content-Type denselben PATCH im Lab und lies das betroffene Blatt anschließend erneut aus.

Client> GET /restconf/data/ietf-interfaces:interfaces/interface=Loopback10
HTTP/1.1 200 OK
ETag: "v17"
Client> PATCH .../interface=Loopback10
If-Match: "v17"
HTTP/1.1 412 Precondition Failed
A second operator changed the resource between requests. Which action preserves concurrent edits?
Read the latest representation and reconcile changes before a new conditional request.
Remove If-Match and resend the original complete object unchanged.
Repeat the same request with the old ETag until the precondition succeeds.
Die frühere Version trifft nicht mehr zu. Prüfe den neuen ETag, vergleiche die Felder und kontrolliere nach dem bedingten Schreiben beide Änderungen.

NETCONF server hello, capabilities excerpt:
 urn:ietf:params:netconf:base:1.0
 urn:ietf:params:netconf:capability:candidate:1.0
Client RPC: <edit-config><target><candidate/></target>...</edit-config>
Server: <rpc-reply message-id="41"><ok/></rpc-reply>
A subsequent get-config of running still shows the old value. Which operation applies the staged edits?
Commit the verified candidate to running.
Validate the candidate using the validate RPC.
Copy running into the candidate datastore.
Die Bestätigung betrifft den Candidate-Datastore. Vergleiche vor dem Commit beide Datastores und lies danach running erneut aus.

Client RPC: <get-config><source><running/></source>...</get-config>
Reply: <interface><name>Gi1</name><enabled>true</enabled></interface>
Client RPC: <get>...</get>
Reply: <interface><name>Gi1</name><oper-status>down</oper-status></interface>
Both filtered replies describe the same interface. What is the correct interpretation?
The interface is administratively enabled but operationally down.
The later RPC disabled the interface as part of the read operation.
The enabled flag proves carrier presence despite the operational status.
Sollkonfiguration und Betriebszustand können auseinanderfallen. Prüfe den Link mit show interfaces und kontrolliere nach der Wiederherstellung beide Datenquellen.

NETCONF client: <lock><target><candidate/></target></lock>
Server:
 <error-tag>lock-denied</error-tag>
 <error-info><session-id>27</session-id></error-info>
Client session ID: 31
How can session 31 obtain exclusive access to candidate without interrupting the current edit?
Coordinate with session 27 and retry after the datastore is released.
Send an unlock for candidate from session 31 before retrying the lock.
Acquire a lock on running from session 31 before editing candidate.
Der genannte Besitzer ist Sitzung 27. Stimme die Freigabe ab und prüfe vor dem eigenen Edit den aktuellen Candidate auf fremde Änderungen.
"""),
    ("Automation and EEM", """
Python console:
>>> response.status_code
200
>>> list(response.json())
['ietf-interfaces:interfaces']
>>> type(response.json()['ietf-interfaces:interfaces']['interface']).__name__
'list'
>>> rows['name']
TypeError: list indices must be integers or slices, not str
Each dictionary in rows has a unique name value. Which lookup finds the interface named target_name regardless of order?
Iterate over rows and compare each dictionary's name with the requested interface.
Use rows.index(target_name) to locate the dictionary by its name field.
Select the first dictionary for which target_name in row evaluates to True.
Die Methode index vergleicht ganze Listenelemente. Der Ausdruck target_name in row prüft die Schlüssel des Dictionarys. Prüfe die Auswahl mit vertauschter Reihenfolge und einem fehlenden Namen.

Python console:
>>> iface
{'name': 'Gi1', 'enabled': False}
>>> iface.get('enabled') or True
True
The model defaults to enabled only when the key is absent. Which expression preserves explicit False?
iface.get('enabled', True)
bool(iface.get('enabled')) or True
iface['enabled'] if iface.get('enabled') else True
Der Operator or verwirft auch ein explizites False. Prüfe die Funktion getrennt mit fehlendem Schlüssel sowie den Werten False und True.

Automation console, run 1:
TASK [Set interface description] changed: [R1]
PLAY RECAP R1 ok=1 changed=1 failed=0
Run 2 with unchanged input:
TASK [Set interface description] changed: [R1]
PLAY RECAP R1 ok=1 changed=1 failed=0
Which check distinguishes real configuration drift from inaccurate change reporting?
Compare before and after configuration diffs and the task's changed_when behavior.
Assume the configuration changed because the return code was successful.
Disable change reporting unconditionally and treat the next recap as proof of idempotence.
Der Status allein belegt keine tatsächliche Änderung. Vergleiche die Konfiguration vor und nach dem zweiten Lauf und prüfe die Rückmeldelogik des Moduls.

R1# show running-config | section event manager applet REPORT
event manager applet REPORT
 event none
 action 1.0 cli command "enable"
 action 10.0 puts "$_cli_result"
 action 2.0 cli command "show ip ospf neighbor"
R1# event manager run REPORT
<no neighbor table printed>
Neighbors are FULL. Which change ensures that puts displays the requested table?
Relabel the puts action as 3.0 so it sorts after action 2.0.
Relabel the show action as 9.0 to place it just before action 10.0.
Insert a wait at action 1.5 to let the CLI finish before puts runs.
EEM sortiert die Labels alphanumerisch. 10.0 läuft vor 2.0. Prüfe nach der Umnummerierung die Reihenfolge und vergleiche die Ausgabe mit dem direkten Show-Befehl.

R1# show running-config | section event manager applet BACKUP
event manager applet BACKUP
 event cli pattern "^write memory" sync yes
 action 1.0 cli command "enable"
 action 2.0 cli command "copy running-config flash:backup.cfg"
 action 3.0 set _exit_status "1"
R1# copy running-config startup-config
[OK]
No new BACKUP entry appears in the event history. Why?
The entered command does not match the anchored CLI pattern.
The final exit status prevents the event detector from matching.
The successful save proves the separate flash backup was refreshed.
Der Trigger passt auf write memory. Prüfe nach diesem Befehl Ereignishistorie, Zeitstempel und Inhalt der zusätzlichen Datei getrennt.
"""),
)


def questions() -> list[dict]:
    """Return fresh records so a caller can shuffle answers without shared state."""
    result = []
    for topic, records in _GROUPS:
        for record in records.strip().split("\n\n"):
            exhibit, question, correct, other, last, explanation = record.rsplit("\n", 5)
            result.append({
                "id": f"S{len(result) + 1:02d}",
                "topic": topic,
                "prompt": f"Exhibit\n{exhibit}\n\n{question}",
                "options": [correct, other, last],
                "explanation": explanation,
            })
    return result
