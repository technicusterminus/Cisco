"""Original architecture decisions. The caller shuffles the answer choices."""


_CASES = (
    ("SD-Access",
     "Client H     Moves from E1 to E2 in one VN and /23, retains 10.44.8.1 in ARP\n"
     "Gateway      E1 answers as MAC M1, E2 as M2. Both use IP 10.44.8.1\n"
     "Local test   H reaches a routed printer at E2 after flushing ARP, not before\n"
     "Remote test  A fresh LISP lookup for H still returns E1. E2 never sends Map-Register",
     "H must route locally with its existing ARP entry and receive traffic from remote edges after either move. Which design meets both goals?",
     ["Use M1 as the anycast gateway MAC and register H from the edge that learns H.",
      "Use M1 as the anycast gateway MAC and shorten remote map-cache lifetimes for H.",
      "Enable proxy ARP on each gateway and register H from the edge that learns H.",
      "Enable proxy ARP on each gateway and refresh H's registration from E1."],
     "Der erste Frame nach dem Wechsel geht noch an M1. Proxy ARP käme erst bei einer neuen Anfrage ins Spiel. "
     "Für den Rückweg muss E2 den neuen Standort von H registrieren. Kürzere Cachezeiten ändern die falsche Auskunft nicht. "
     "Prüfe bei beiden Umzügen den ersten Frame und die Locator-Adresse einer frischen Abfrage."),

    ("SD-Access",
     "Ports       Scanners and archive servers trade ports in one VN and /24\n"
     "Tags        Static per port. Scanner S1 now has SGT 30, S2 has 14, archive has 30\n"
     "SGACLs      14 to 14 denied, 14 to 30 permitted, unmatched pairs permitted\n"
     "Tests       S1 reaches S2. With both tagged 14 on the same edge, traffic still passes\n"
     "Counters    Enforcement at the border only. All edges support local SGACLs",
     "Keep the matrix and subnet. Which combination preserves archive access and isolates scanners after any port exchange?",
     ["Assign 14 and 30 by authenticated device role and enforce on destination edges.",
      "Assign 14 and 30 by authenticated device role and enforce at the fabric border.",
      "Keep scanner and archive port profiles and enforce on destination edges.",
      "Map the client /24 to 14 and enforce a scanner IP ACL on the gateway SVI."],
     "Portgebundene Tags folgen dem Gerät nicht. Selbst mit passenden Tags erreicht lokaler Verkehr den Border oder die SVI nicht. "
     "Die Ziel-Edge muss die Matrix auch beim lokalen Switching anwenden. "
     "Tausche die Ports und prüfe Tags und Zähler für 14 nach 14 und 14 nach 30."),

    ("SD-Access",
     "Site       CP1 and CP2 provide LISP map-server and map-resolver services\n"
     "Failover   CP1 offline, edge loopbacks and CP2 reachable, cached flows work\n"
     "New hosts  E2 receives Map-Notify from CP2 for H. E1 sends Map-Register for J to CP1 only\n"
     "Cold tests E1 queries CP1 only for H. E2 queries CP2 for J and gets a negative reply",
     "Each edge must find the other edge's new hosts during the outage. Which CP2 roles must be added to the edges' existing VN settings?",
     ["Map-resolver on E1 and map-server on E1.",
      "Map-resolver on E1 and map-server on E2.",
      "Map-resolver on E2 and map-server on E1.",
      "Map-resolver on E2 and map-server on E2."],
     "E2 registriert H und fragt J bereits über CP2 ab. E1 muss sowohl Anfragen an den zweiten Resolver senden "
     "als auch J beim zweiten Map-Server registrieren. Prüfe bei abgeschaltetem CP1 für beide neuen Hosts die "
     "Registrierung und die erste Abfrage von der jeweils anderen Edge."),

    ("SD-Access",
     "Handoff    Separate LAB and FIN VRFs through a stateful firewall to DNS 192.0.2.53\n"
     "Routes     Both VNs import the DNS /32. Services VRF has LAB routes and no default\n"
     "LAB test   UDP replies arrive with TC=1. The firewall denies the following SYN\n"
     "FIN test   UDP queries reach DNS. The services router drops replies on lookup",
     "No client routes may cross between VNs. Which pair of changes restores small and truncated DNS lookups from both VNs?",
     ["Import FIN client routes into Services and allow both VNs TCP to DNS port 53.",
      "Import FIN client routes into Services and allow TCP from client source port 53.",
      "Import the DNS subnet into FIN and allow both VNs TCP to DNS port 53.",
      "Import the DNS subnet into FIN and allow TCP from client source port 53."],
     "TC=1 veranlasst den Client zum erneuten Abruf über TCP an Zielport 53. Für FIN fehlt außerdem der Rückweg in Services. "
     "Ein weiteres DNS-Präfix in FIN ändert diesen Lookup nicht. Prüfe je VN eine kleine und eine abgeschnittene Antwort "
     "sowie das Fehlen der jeweils fremden Clientrouten."),

    ("Overlay design",
     "VNI 101   Largest untagged inner frame carries a 1500-byte IP packet\n"
     "VNI 202   Largest inner IP packet is 1492 bytes, one inner 802.1Q tag retained\n"
     "VXLAN     Inner Ethernet header 14 bytes before tags, no inner FCS\n"
     "Outer     IPv4 without options, UDP and VXLAN each 8 bytes, tagged Ethernet",
     "Both VNIs move to a shared backup path. What minimum IP MTU must every underlay hop support to avoid fragmentation?",
     ["1550 bytes", "1554 bytes", "1546 bytes", "1568 bytes"],
     "Für VNI 101 sind es 1500 + 14 + 8 + 8 + 20 = 1550 Byte, für VNI 202 trotz Tag nur 1492 + 18 + 36 = 1546. "
     "Der äußere Ethernet-Header zählt zur Framegröße, nicht zur IP-MTU. Prüfe beide Maximalpakete mit DF im äußeren Header. "
     "Bei MTU 1549 scheitert nur das größere."),

    ("Security",
     "Access       RADIUS assigns SGT 11 or 22. The switch learns each IP-to-SGT binding\n"
     "Transport    Inline tags are stripped. A PAT gateway precedes the firewall\n"
     "Firewall     Both roles arrive as 203.0.113.8. Source policy uses IP-to-SGT lookups\n"
     "Available    Switch and firewall support SXP. The firewall can apply PAT after policy",
     "Roles change on reauthentication. Which arrangement lets the firewall distinguish simultaneous users and apply the new role?",
     ["Use the switch as SXP speaker, the firewall as listener and PAT after enforcement.",
      "Use the switch as SXP listener, the firewall as speaker and PAT after enforcement.",
      "Use the switch as SXP speaker, the firewall as listener and PAT before enforcement.",
      "Use the switch as SXP listener, the firewall as speaker and PAT before enforcement."],
     "Der Switch kennt die Bindungen und muss sie als SXP-Sprecher an die Firewall senden. Vor der Prüfung würde PAT "
     "beide Benutzer auf dieselbe Quell-IP abbilden. SXP überträgt keinen Tag pro TCP-Port. "
     "Erzeuge zwei gleichzeitige Verbindungen und prüfe nach erneuter Anmeldung die geänderte Bindung und die Regelzähler."),

    ("SD-WAN",
     "Controllers   C1 and C2 in DC-East, C3 and C4 in DC-West, same OMP policy\n"
     "Transports    MPLS and Fiber share last mile A. LTE uses last mile B\n"
     "Outage        Loss of DC-East takes down the MPLS-to-C1 and LTE-to-C2 sessions\n"
     "Observation   BFD stays up and existing flows pass, but new OMP prefixes are missing",
     "Each transport reaches every controller. Which pair of control connections per spoke preserves OMP updates after loss of any one last mile or data center?",
     ["Use Fiber to C2 and LTE to C3.",
      "Use Fiber to C1 and MPLS to C4.",
      "Use MPLS to C2 and LTE to C1.",
      "Use MPLS to C3 and LTE to C4."],
     "C2 über Fiber und C3 über LTE verteilen die OMP-Sitzungen auf zwei Standorte und zwei Anschlusswege. "
     "MPLS und Fiber teilen sich dagegen die letzte Meile. BFD bestätigt die Tunnel, verteilt aber keine neuen Präfixe. "
     "Trenne nacheinander je ein Rechenzentrum oder einen Anschlussweg und kündige pro Test ein neues Präfix an."),

    ("SD-WAN",
     "Voice SLA       Loss <= 1%, latency <= 100 ms, jitter <= 25 ms\n"
     "Path             Loss      Latency     Jitter     Preference\n"
     "MPLS             0.3%        88 ms      26 ms         1\n"
     "Fiber            0.7%       100 ms      25 ms         2\n"
     "Radio            0.4%       101 ms      10 ms         3\n"
     "Metro            0.8%        95 ms      15 ms         4\n"
     "Previous window  Metro eligible. Fiber in recovery at 0.9%, 98 ms, 24 ms",
     "A breach excludes a path immediately. Two consecutive good windows reinstate it. If the lowest eligible preference number wins, which path is selected after this window?",
     ["Fiber", "Metro", "MPLS", "Radio"],
     "Fiber erfüllt die Grenzen im zweiten Fenster in Folge. Auch exakt 100 ms und 25 ms sind zulässig. "
     "MPLS verfehlt die Jittergrenze, Radio die Latenzgrenze. Gegen Metro gewinnt Fiber mit Rang 2. "
     "Setze den Verlust im vorigen Fiber-Fenster auf 1,1 Prozent. Dann bliebe Fiber gesperrt und Metro würde gewinnen."),

    ("SD-WAN",
     "Spoke routes   Direct peer /24s plus a 10.0.0.0/8 summary via each inspection hub\n"
     "Hubs           H1 and H2 know all spoke /24s and do not share session state\n"
     "Observation    A is closer to H1, B to H2. Traffic between A and B goes direct\n"
     "Requirement    Both directions through one hub, automatic fallback if either hub fails",
     "Both hubs can forward between spokes. Which centralized routing policy meets the requirement for new sessions after convergence?",
     ["Suppress direct peer /24s at spokes and prefer H1's /8 over H2's at every spoke.",
      "Retain direct peer /24s at spokes and raise both /8 preferences above all /24s.",
      "Suppress direct peer /24s at spokes and prefer the nearest hub's /8 at each site.",
      "Replace direct peer /24s with /24s via H1 and keep the direct paths as backup to H1."],
     "Die direkte /24 ist spezifischer als die /8. Eine höhere Präferenz des Summenpräfixes ändert das nicht. "
     "Ohne direkte /24 müssen alle Standorte dieselbe Hub-Reihenfolge verwenden, da die Firewalls keinen Zustand teilen. "
     "Prüfe beide Richtungen einer neuen Sitzung vor und nach Ausfall von H1."),

    ("WAN",
     "Path             Outer IP MTU     Tunnel overhead including padding\n"
     "Primary             1500                       76 bytes\n"
     "Backup outbound     1492                       64 bytes\n"
     "Backup return       1492                       72 bytes\n"
     "Flow             Inner IPv4 and TCP without options, no fragmentation",
     "One MSS clamp applies to SYN and SYN-ACK. A session can switch paths after the handshake. What is the largest safe TCP MSS?",
     ["1380 bytes", "1384 bytes", "1388 bytes", "1420 bytes"],
     "Die inneren IP-Grenzen liegen bei 1424, 1428 und 1420 Byte. Der Rückweg über das Backup begrenzt die Sitzung. "
     "1420 ist die IP-MTU, davon gehen noch je 20 Byte für IPv4 und TCP ab. "
     "Prüfe beide MSS-Werte im Handshake und sende nach dem Umschalten 1380 Byte TCP-Nutzlast in beide Richtungen."),

    ("High availability",
     "00:00:00   Both OSPF helpers start a requested 30 s grace period\n"
     "00:00:12   SSO completes. Forwarding entries survive and OSPF Hellos resume\n"
     "00:00:30   Helpers withdraw transit routes. Topology and interfaces stayed stable\n"
     "00:00:43   OSPF finishes rebuilding\n"
     "Policy     A accepts requests up to 60 s, B up to 40 s. Longer requests are rejected",
     "Dead intervals stay at 40 s. Which change keeps both neighbors in helper mode until recovery on a repeat of this planned restart?",
     ["Request 45 seconds and raise B's limit to 50 seconds.",
      "Request 35 seconds and raise B's limit to 50 seconds.",
      "Request 45 seconds and raise A's limit to 75 seconds.",
      "Request 60 seconds and raise B's limit to 50 seconds."],
     "Die Hilfsphase beginnt zwölf Sekunden vor dem OSPF-Neustart und muss insgesamt 43 Sekunden abdecken. "
     "A akzeptiert 45 Sekunden bereits, B erst nach der Anpassung. Ein Antrag über 60 Sekunden scheitert bei B auch dann. "
     "Prüfe beim Wechsel auf beiden Nachbarn die Route bis zum Ende des Neuaufbaus."),

    ("High availability",
     "HSRP group 10    R1 priority 120, R2 priority 105, preemption enabled on both\n"
     "Provider fault   R1 Ethernet stays up. Probes sent through its own provider fail\n"
     "Routing          R1 learns a working alternate path to the same target via R2\n"
     "Service          R2 has an independent exit. R1 should resume when its path recovers",
     "Which tracking design gives R2 strictly higher priority throughout the fault, including after the alternate route appears?",
     ["Force the probe through R1's provider with no fallback and decrement R1 by 20.",
      "Force the probe through R1's provider with no fallback and decrement R1 by 15.",
      "Source the probe on R1's LAN, use the routing table and decrement R1 by 20.",
      "Track line protocol on R1's provider-facing Ethernet and decrement R1 by 25."],
     "Nur ein an den Provider gebundener Test bleibt trotz Ausweichroute über R2 erfolglos. 120 minus 20 ergibt 100, "
     "ein Abzug von 15 nur Gleichstand. Die Quelladresse allein legt den Ausgang nicht fest. "
     "Lass die Ausweichroute aktiv und prüfe Priorität und aktive Rolle bei Ausfall und Wiederkehr des Providerwegs."),

    ("Campus",
     "VLAN   STP root   D1 HSRP base   D2 HSRP base\n"
     "10        D1          120           100\n"
     "20        D2          100           128\n"
     "Each distribution switch has two routed uplinks. Both peers preempt.\n"
     "Track each uplink once. Decrements add and are identical on both switches for a given VLAN.\n"
     "Only one switch loses uplinks at a time. Both LAN interfaces stay up.",
     "The root must be active with either uplink working and yield only when both fail. On a reboot it must not reclaim the group before one uplink recovers. Which per-uplink decrements meet every test without ties?",
     ["VLAN 10 subtracts 16, VLAN 20 subtracts 18.",
      "VLAN 10 subtracts 12, VLAN 20 subtracts 13.",
      "VLAN 10 subtracts 21, VLAN 20 subtracts 17.",
      "VLAN 10 subtracts 18, VLAN 20 subtracts 29."],
     "Der Abstand zum gesunden Partner beträgt 20 bzw. 28 Punkte. Ein Abzug muss kleiner sein als der Abstand, zwei Abzüge zusammen größer. "
     "Mit 16 und 18 fallen die Prioritäten erst auf 104 und 110, dann auf 88 und 92. Bei der Rückkehr eines Uplinks ermöglicht Preemption die erneute Übernahme."),

    ("Campus",
     "Access switch    Local user SVIs, routed uplinks, OSPF maximum-paths 1\n"
     "To 10.80.0.0/16  Access-to-D1 cost 5,  D1-to-prefix cost 15\n"
     "                 Access-to-D2 cost 10, D2-to-prefix cost 5\n"
     "Topology         Same area and route type, independent links with equal capacity",
     "The access switch must use both next hops for this prefix. Downstream costs are fixed. Which change provides equal-cost forwarding?",
     ["Set the access link to D2 to cost 15 and configure maximum-paths 2.",
      "Set the access link to D1 to cost 10 and configure maximum-paths 2.",
      "Set the access link to D2 to cost 15 and retain maximum-paths 1.",
      "Set the access link to D2 to cost 5 and configure maximum-paths 2."],
     "Über D1 kostet der Weg 5 + 15 = 20, über D2 bisher 10 + 5 = 15. Mit Zugangskosten 15 zu D2 ergeben sich zwei Wege zu 20. "
     "Gleiche Uplink-Kosten reichen ebenso wenig wie ein Gleichstand bei nur einem erlaubten Pfad. "
     "Kontrolliere zwei Next Hops in RIB und FIB und verteile mehrere Flows."),

    ("Campus",
     "Server bond     One LACP aggregator, minimum active links 2, both local keys 7\n"
     "Partner data    NIC1 sees system S and key 41, NIC2 sees system S and key 42\n"
     "Switch pair     One multichassis system, one member per chassis, minimum links 1\n"
     "Observation     Speed, duplex and VLANs match. One NIC is selected, the bond is down",
     "Each switch bundle uses its number as the key. Which change activates both NICs and keeps the bond up after either chassis fails?",
     ["Join both switch ports to bundle 41 and lower the server minimum to one.",
      "Join both switch ports to bundle 41 and keep the server minimum at two.",
      "Match each server key to its partner key and lower the minimum to one.",
      "Set both server keys to 41, retain bundles 41 and 42 and require one link."],
     "Die gemeinsame System-ID reicht bei unterschiedlichen Partner-Keys nicht. Beide Switchports gehören in dasselbe Bündel. "
     "Die lokale Zahl 7 darf von der Partnerzahl abweichen. Bei zwei Mindestlinks fiele der Bond schon mit einer NIC aus. "
     "Prüfe beide Mitglieder im Zustand Collecting/Distributing und danach den Betrieb mit jeweils nur einem Chassis."),

    ("Campus",
     "Campus       A originally served all eight /24s in 10.64.0.0/21\n"
     "Migration    B takes over the two /24s containing 10.64.2.1 and 10.64.3.254\n"
     "Core         No default or alternate paths. Each block withdraws its routes on failure\n"
     "Trial        All sites work. When B fails, traffic for 10.64.3.9 falls back to A",
     "Which replacement advertisements keep all sites reachable in normal operation and leave no matching route for either failed block?",
     ["A announces 10.64.0.0/23, B announces 10.64.2.0/23, A announces 10.64.4.0/22.",
      "A announces 10.64.0.0/22, B announces 10.64.2.0/23, A announces 10.64.4.0/22.",
      "A announces 10.64.0.0/23, B announces 10.64.0.0/22, A announces 10.64.4.0/22.",
      "A announces 10.64.0.0/22, B announces 10.64.2.0/23, A announces 10.64.4.0/23."],
     "A braucht zwei Summen für die dritten Oktette 0 bis 1 und 4 bis 7. B fasst 2 und 3 zusammen. "
     "Eine /22 ab 0 überdeckt bei A oder B fremde Netze, obwohl im Normalbetrieb die längere /23 gewinnt. "
     "Prüfe 10.64.1.9 und 10.64.3.9 bei jedem Einzelausfall sowie 10.64.7.9 im Normalbetrieb."),

    ("High availability",
     "Simultaneous peak       Eastbound    Westbound\n"
     "Existing traffic         12 Gbit/s    14 Gbit/s\n"
     "New service               6 Gbit/s     3 Gbit/s\n"
     "Bundle                  10 Gbit/s full duplex per link, ideal distribution\n"
     "Post-failure target     At most 75% per surviving link in either direction",
     "Rates include overhead. What is the minimum active bundle size before the loss of any one member?",
     ["Four links", "Three links", "Five links", "Six links"],
     "Pro Richtung stehen je Link 7,5 Gbit/s zur Verfügung. 18 Gbit/s nach Osten erfordern drei verbleibende Links, "
     "17 nach Westen ebenfalls. Vollduplex erlaubt gleichzeitigen Betrieb, die Richtungen werden nicht addiert. "
     "Mit nur drei Ausgangslinks müssten nach Ausfall zwei Links je 9 Gbit/s nach Osten tragen."),

    ("Cloud",
     "Firewalls    A and B in separate zones, no NAT or state sharing\n"
     "Steering     Both directions hash the same unordered endpoint pair to a slot\n"
     "Slot order   Client side [A, B], application side [B, A]\n"
     "Trace        SYN through A, SYN-ACK dropped by B for missing session state",
     "Both zones must carry traffic. New sessions must work automatically after a zone fails. Which steering change meets both goals?",
     ["Use a shared, ordered list of healthy targets and retain the symmetric hash.",
      "Use one ordered health-checked target list and hash each packet's source IP.",
      "Retain both local slot orders and synchronize the health state of A and B.",
      "Retain both local slot orders and pin each direction to its first selection."],
     "Der Hash ergibt denselben Index, aber der Index bezeichnet auf beiden Seiten verschiedene Firewalls. "
     "Eine gemeinsame Reihenfolge samt Zustandsprüfung ordnet beide Richtungen derselben erreichbaren Firewall zu. "
     "Vergleiche den Zielknoten für SYN und SYN-ACK und baue nach Ausfall einer Zone neue Verbindungen auf."),

    ("Cloud",
     "Enterprise route to app    Next hop                     Distance\n"
     "10.80.4.0/24               IPsec over private A              10\n"
     "10.80.4.0/24               IPsec over public Internet       150\n"
     "10.80.0.0/16               IPsec over private B              20\n"
     "10.80.4.0/24               Private B underlay, cleartext    200",
     "All paths are tracked. Internet IPsec stays up. For 10.80.4.12 the required order is private A, private B, then Internet, always encrypted. Which change survives either or both private tunnels failing?",
     ["Add 10.80.4.0/24 over B's IPsec tunnel at distance 120.",
      "Add 10.80.4.0/24 over B's IPsec tunnel at distance 160.",
      "Add 10.80.4.0/25 over B's IPsec tunnel at distance 120.",
      "Add 10.80.4.0/23 over B's IPsec tunnel at distance 15."],
     "Die neue /24 mit Distanz 120 liegt zwischen A mit 10 und Internet mit 150. Die /25 würde für .12 sogar vor A gewinnen, "
     "die /23 bliebe hinter der öffentlichen /24. Bei Ausfall beider Tunnel bleibt Internet vor dem Klartextpfad mit 200. "
     "Prüfe den Next Hop und die IPsec-Zähler nach jedem Ausfall."),

    ("Cloud",
     "Tenant A     VRF A, RD 65000:1, HTTPS server 10.70.8.12\n"
     "Tenant B     VRF B, RD 65000:2, HTTPS server 10.70.8.12\n"
     "Monitor      One source in one IPv4 VRF, both VPNv4 routes imported, HTTPS on TCP 443\n"
     "Test         Both DNS names resolve to 10.70.8.12 and return tenant A's certificate\n"
     "Firewall     Can translate in each tenant VRF. Both tenants have a return route",
     "The servers and TCP port must stay unchanged. Which design lets the monitor choose either tenant by DNS name without merging the tenant VRFs?",
     ["Publish distinct IPs and translate each destination inside its tenant VRF.",
      "Publish distinct IPs and translate both destinations before a shared IPv4 lookup.",
      "Keep the shared DNS address and import both routes with distinct route targets.",
      "Keep the shared DNS address and translate the monitor source at each tenant boundary."],
     "Die DNS-Namen müssen im Monitor zu verschiedenen Zieladressen führen. Löst die Firewall beide Adressen schon "
     "vor dem gemeinsamen IPv4-Lookup in 10.70.8.12 auf, geht die Unterscheidung wieder verloren. RDs trennen die VPNv4-Routen. "
     "Prüfe die erwarteten Zertifikate und die Übersetzung je Mandanten-VRF."),

    ("Virtualization",
     "Placement    VM-A and VM-B start on H1 in the same VLAN. B later moves to H2\n"
     "Evidence     A-to-B unicast appears on H1's physical uplink after the move\n"
     "Platform     Distributed switch supports remote mirroring that follows virtual ports\n"
     "Collector    No deduplication, one copy needed for every packet in both directions",
     "The collector filters on the application pair. Which mirror sources cover both placements without duplicate copies?",
     ["Use ingress and egress on A's virtual port as the two sources.",
      "Use ingress on A's virtual port and egress on B's virtual port.",
      "Use ingress and egress on the physical uplinks of host H1.",
      "Use ingress and egress on both A's and B's virtual ports."],
     "Jedes Paket der Verbindung passiert den virtuellen Port von A genau einmal, auch beim lokalen Switching auf H1. "
     "Ingress an A und Egress an B erfassen dieselbe Richtung doppelt. Der physische Uplink sieht den lokalen Verkehr gar nicht. "
     "Vergleiche vor und nach der Migration die TCP-Sequenznummern beider Richtungen mit dem Mitschnitt."),

    ("Virtualization",
     "Host capacity    24 vCPUs, 80 GiB RAM. Reserve 8 vCPUs and 16 GiB on each host\n"
     "Service          Three HA pairs, each member reserves 6 vCPUs and 16 GiB even on standby\n"
     "Placement        Members of the same pair must run on different hosts\n"
     "Recovery         Restart lost members on survivors, no overcommit, placement may change",
     "What is the smallest cluster that can run all members and preserve separation after losing any one host?",
     ["Four hosts", "Three hosts", "Five hosts", "Six hosts"],
     "Nutzbar sind 16 vCPUs und 64 GiB pro Host. Der Speicher reicht für vier, die CPU aber nur für zwei Mitglieder. "
     "Für sechs Mitglieder müssen drei Hosts übrig bleiben. Getrennte Paare erfordern keinen eigenen Host je Mitglied. "
     "Prüfe für die Paare A, B und C die Verteilung A1/B1, B2/C1 und C2/A2 auf die drei verbliebenen Hosts."),

    ("Overlay design",
     "VXLAN       VNI 10400 uses ingress replication over a unicast IP underlay\n"
     "Peers       V1 and V3 advertise MAC/IP and inclusive multicast routes to each other\n"
     "Broadcast   V3 reaches V1 and V2. V1 reaches V2 but misses V3\n"
     "Unicast     V1 learns V3's host MACs. V3 rejects V1's host routes at import\n"
     "Learning    EVPN only. The underlay delivers every transmitted VXLAN copy",
     "Which pair of import permissions restores V1's missing broadcast copy and V3's missing host MACs in this VNI?",
     ["V1 imports type 3 from V3 and V3 imports type 2 from V1.",
      "V1 imports type 2 from V3 and V3 imports type 3 from V1.",
      "V1 imports type 3 from V3 and V3 imports type 5 from V1.",
      "V1 imports type 2 from V3 and V3 imports type 2 from V1."],
     "V1 braucht die IMET-Route vom Typ 3 für die Flutliste. V3 benötigt die MAC/IP-Routen vom Typ 2 aus V1. "
     "Typ 5 liefert IP-Präfixe ohne die gesuchten Host-MACs. Prüfe am Ausgang von V1 die Kopie für V3 und auf V3 die MAC-Tabelle."),

    ("Wireless",
     "Branch           Central controller across a WAN, local gateways and DHCP servers\n"
     "Outage goal       Existing sessions and new corporate logins must work without the WAN\n"
     "Local service     Supported branch RADIUS server with local identity data",
     "Local services must stay reachable. Management must remain centralized during normal operation. Which design meets the outage goal?",
     ["Use FlexConnect with local switching and configured local authentication against branch RADIUS.",
      "Use FlexConnect with local switching and authentication exclusively at the central controller.",
      "Use centrally switched WLANs and point only DHCP at the local branch server.",
      "Keep all switching and authentication central and add a second controller in the same remote site."],
     "Lokales Switching erhält den Datenpfad. Neue Benutzer brauchen zusätzlich eine erreichbare Authentifizierung in der Filiale. "
     "Trenne das WAN und prüfe getrennt eine laufende Sitzung, eine vollständige Neuanmeldung und den Bezug einer lokalen IP-Adresse."),

    ("Wireless",
     "RF survey        Four adjacent APs share the same contention area\n"
     "Available band   One aligned 160-MHz block of eight usable 20-MHz channels, no other spectrum\n"
     "Design goal      Maximum equal width with no channel overlap among these four APs",
     "Each AP uses one radio in this band. All aligned channel combinations are supported. Which channel plan meets the goal?",
     ["Four separate 40-MHz channels", "Two 80-MHz channels reused once each",
      "Four separate 20-MHz channels", "One 160-MHz channel shared by all APs"],
     "Acht Blöcke reichen für vier voneinander getrennte Paare mit 40 MHz. 20 MHz vermeidet Überlappung, nutzt aber die zulässige Breite nicht aus. "
     "Zeichne die vier Frequenzbereiche ein. Bei 80 MHz bleiben nur zwei voneinander getrennte Kanäle."),

    ("Security",
     "Shared port profile   EAP-TLS first, MAB for registered printers, printer ACL in RADIUS\n"
     "Test 1                Silent printer times out on 802.1X and receives the printer ACL\n"
     "Test 2                Laptop using a registered printer MAC gets a certificate reject\n"
     "Next event            MAB succeeds for that MAC and the laptop receives the printer ACL",
     "RADIUS is reachable. A reject must leave the port unauthorized for that endpoint. Which policy preserves test 1 and prevents access in test 2?",
     ["Run MAB on EAPOL silence and end the attempt on an EAP reject.",
      "Run MAB on RADIUS timeout and end the attempt on an EAP reject.",
      "Run MAB on EAPOL silence and retry with MAB on an EAP reject.",
      "Run MAB on RADIUS timeout and retry with MAB on an EAP reject."],
     "Der Drucker antwortet auf EAP nicht. Der Laptop antwortet und wird ausdrücklich abgelehnt. "
     "Ein RADIUS-Timeout beträfe die Verbindung zum Server. MAB erkennt keine gefälschte MAC bei stummen Geräten. "
     "Wiederhole beide Tests mit derselben MAC und prüfe, ob nur der stumme Drucker einen MAB-Versuch auslöst."),

    ("Security",
     "Ingress        Four links, each receiving 600 ICMP echo requests/s to router addresses\n"
     "CPU budget     1000 such requests/s total, usable from any one link when others are idle\n"
     "Other traffic  Transit pings are hardware switched. Local PMTUD depends on ICMP errors\n"
     "CoPP           First matching class wins. An existing broad ICMP class precedes default",
     "Which policy enforces the aggregate CPU budget while preserving transit forwarding and the current treatment of ICMP errors?",
     ["Place a 1000 pps echo-request class before the broad ICMP class in CoPP.",
      "Place a 1000 pps echo-request class after the broad ICMP class in CoPP.",
      "Set the existing broad ICMP class in CoPP to an aggregate rate of 1000 pps.",
      "Police local echo requests at 250 pps on each of the four ingress links."],
     "Die spezifische CoPP-Klasse muss vor der allgemeinen ICMP-Klasse stehen. Sonst erfasst sie keine Echo-Anfragen. "
     "Ein gemeinsamer ICMP-Policer trifft auch Fehlermeldungen, vier feste Kontingente begrenzen einen einzelnen Link zu stark. "
     "Prüfe die Zähler mit Last auf einem und auf vier Links sowie mit Transit-Pings und ICMP-Fehlern."),

    ("QoS",
     "Handoff      1 Gbit/s port, provider drops above 105 Mbit/s without class awareness\n"
     "Accounting   For this fixed mix the provider counts 5% more bytes than the router\n"
     "Offered      8 Mbit/s voice plus 130 Mbit/s data at the router, sustained\n"
     "Policy       Give voice bounded priority up to 12 Mbit/s during congestion",
     "Using router byte counts and ignoring burst effects, which design queues excess traffic locally at the highest conforming aggregate rate?",
     ["Shape the parent to 100 Mbit/s and use a 12 Mbit/s child priority queue.",
      "Shape the parent to 105 Mbit/s and use a 12 Mbit/s child priority queue.",
      "Police the parent to 100 Mbit/s and use a 12 Mbit/s child priority queue.",
      "Shape the data class to 100 Mbit/s and give voice 12 Mbit/s of priority."],
     "Der Provider zählt 100 × 1,05 = 105 Mbit/s. Der Shaper muss die Summe begrenzen, damit die untergeordnete "
     "Prioritätswarteschlange den Engpass steuert. Ein Policer puffert nicht, ein Datenlimit lässt Sprache zusätzlich passieren. "
     "Prüfe unter Last den Gesamtdurchsatz, die Sprachverluste und die Drops beim Provider."),

    ("Assurance",
     "Time      Queue 1 depth/drops    Queue 2 depth/drops    Counter epoch\n"
     "10:00:00        2 / 8010               0 / 90                7\n"
     "10:00:01      120 / 8015              94 / 94                7\n"
     "10:00:02      128 / 8015              99 / 99                7\n"
     "10:00:03      110 / 8015              89 / 103               7\n"
     "10:00:04        1 /    0               0 /  0                8\n"
     "Telemetry   Instantaneous depth, cumulative drops per queue, new epoch on reset",
     "A probe reports loss between 10:00:01 and 10:00:03. Which finding should the incident report use for this interval?",
     ["Queue 2 gained nine drops. Verify the probe's queue assignment.",
      "Queue 2 gained nine drops. Attribute all nine to the probe flow.",
      "Queue 2 gained thirteen drops. Verify the probe's queue assignment.",
      "Queue 1 gained five drops. Verify the probe's queue assignment."],
     "Im Messzeitraum steigen die Drops von Queue 2 um 103 − 94 = 9, die von Queue 1 um null. "
     "Die größte Tiefe belegt keinen Verlust. Der spätere Reset entwertet nur das Intervall über die Epochengrenze. "
     "Prüfe die Klassenzuordnung des Messstroms, bevor du diese Drops der Probe zuschreibst."),

    ("Overlay design",
     "LISP move    EID 10.77.1.8 moves from site A to B. Both RLOCs remain reachable\n"
     "Map system   Authoritative reply for 10.77.1.8/32 lists RLOC-B\n"
     "Ingress X    10.77.1.0/24 via A, 10.77.1.8/32 via A for 19 min, 10.77.1.9/32 via A\n"
     "Ingress Y    Cold lookup returns RLOC-B and connections succeed",
     "X uses the longest cached match and supports forced per-EID refresh. Automatic invalidation is off. Which action restores X now while retaining every other cached mapping?",
     ["Force a lookup on X for 10.77.1.8 and install the returned /32.",
      "Delete just the 10.77.1.8/32 entry on X and retry the data flow.",
      "Force a lookup on Y for 10.77.1.8 and repeat B's Map-Register.",
      "Install a lower-cost underlay route on X toward RLOC-B."],
     "X hat sowohl eine veraltete Hostzuordnung als auch eine passende /24 für A. Löschen der /32 allein lässt "
     "die /24 greifen und löst bei deaktivierter Aktualisierung keine neue Anfrage aus. "
     "Prüfe nach der erzwungenen Auflösung die äußeren Ziele für .8 und .9 und den Bestand der /24."),
)


def questions():
    return [
        {"id": f"D{n:02}", "topic": topic, "prompt": f"Exhibit\n{exhibit}\n\n{question}",
         "options": list(options), "explanation": explanation}
        for n, (topic, exhibit, question, options, explanation) in enumerate(_CASES, 1)
    ]
