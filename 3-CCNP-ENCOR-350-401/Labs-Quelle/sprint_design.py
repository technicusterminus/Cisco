"""Original architecture decisions. The caller shuffles the answer choices."""


_CASES = (
    ("SD-Access",
     "Wired move   E1 to E2 within one site, VN and /23, gateway 10.44.8.1\n"
     "After move   Remote edges resolve the client's IP and MAC to E2\n"
     "Capture      Frames to the cached gateway MAC fail at E2\n"
     "After ARP    A different gateway MAC is learned and routing works",
     "The client must route locally on either floor with its existing ARP entry. Which change fixes the failure in both directions of travel?",
     ["Configure 10.44.8.1 with a shared anycast MAC on the two edge SVIs.",
      "Keep per-edge gateway MACs and refresh the client's LISP registration.",
      "Keep per-edge gateway MACs and enable proxy ARP on both edge SVIs.",
      "Move 10.44.8.1 and its original MAC to a gateway at the fabric border."],
     "Der Client ist bereits an E2 registriert. Sein erster Frame geht aber noch an die Gateway-MAC von E1. "
     "Beide Edges müssen dieselbe IP und MAC lokal annehmen. Proxy ARP hilft erst bei einer Anfrage. "
     "Wechsle die Etage in beide Richtungen mit gefülltem ARP-Cache und prüfe den ersten gerouteten Frame."),

    ("SD-Access",
     "One VN and /24     Scanners and archive servers share access ports in rotation\n"
     "Policy matrix      SGT 14 to 14 denied, 14 to 30 permitted, 30 to 30 permitted\n"
     "Original port      Scanner S1 assigned 14 by a static port rule\n"
     "After a move       S1 assigned 30, S2 still 14, archive 30, S1 reaches both\n"
     "Enforcement        Every edge supports SGACLs, unmatched pairs are permitted",
     "The group matrix must stay in place. Which change preserves archive access and blocks direct scanner traffic after arbitrary port moves?",
     ["Assign SGT 14 to scanners and 30 to servers from device authentication.",
      "Assign SGT 14 to the shared subnet and 30 to the archive's gateway SVI.",
      "Assign SGT 14 to the original scanner jacks and 30 to the server jacks.",
      "Apply a scanner-to-scanner IP deny at the SVI and retain the port tags."],
     "S1 sendet nach dem Wechsel mit Tag 30. Für 30 nach 14 greift die Freigabe für unbekannte Paare. "
     "Die authentifizierte Geräteidentität muss den Tag bestimmen. Eine SVI-ACL sieht direkte Frames im selben Subnetz nicht. "
     "Tausche die Ports von Scanner und Archiv, prüfe beide Tags und die Treffer für 14 nach 14 und 14 nach 30."),

    ("SD-Access",
     "Site       CP1 and CP2 provide LISP map-server and map-resolver services\n"
     "Failover   CP1 offline, edge loopbacks and CP2 reachable, cached flows work\n"
     "New host   E2 receives a positive Map-Notify from CP2 for host H\n"
     "Cold test  E1 sends three Map-Requests to CP1 for H, none to CP2",
     "A manual lookup on CP2 returns E2. Which provisioning change closes the redundancy gap on a repeat failure?",
     ["Include CP2 in the map-resolver list used by E1 for the affected VN.",
      "Add CP2 to the map-server list used by E1 for local registrations.",
      "Increase the map-cache lifetime for remote endpoints learned by E1.",
      "Shorten E2's registration interval for endpoints registered with CP2."],
     "Das Map-Notify bestätigt die Registrierung von H bei CP2. E1 fragt bei einem Cache-Miss aber nur CP1. "
     "Ein weiterer Map-Server für die eigenen Endpunkte von E1 ändert die Zieladresse dieser Abfrage nicht. "
     "Registriere bei abgeschaltetem CP1 einen neuen Host und verfolge die erste Abfrage von E1 an CP2."),

    ("SD-Access",
     "Handoff    Separate LAB and FIN VRFs through a stateful firewall to DNS 192.0.2.53\n"
     "Routes     Both VNs import the DNS /32. Services VRF has LAB routes and no default\n"
     "LAB test   UDP replies arrive with TC=1. The firewall denies the following SYN\n"
     "FIN test   UDP queries reach DNS. The services router drops replies on lookup",
     "No client routes may cross between VNs. Which pair of changes restores small and truncated DNS lookups from both VNs?",
     ["Import FIN client routes into Services and allow both VNs TCP to DNS port 53.",
      "Import FIN client routes into Services and allow TCP from client source port 53.",
      "Import FIN client routes into LAB and allow TCP to DNS port 53 from both VNs.",
      "Import the DNS subnet into FIN and allow TCP to DNS port 53 from both VNs."],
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
      "Use the PAT gateway as SXP speaker for the shared address and retain upstream PAT."],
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
     "Supervisor test   Standby is SSO hot, forwarding entries survive the switchover\n"
     "OSPF neighbors    Both enter helper mode for the requested 30 s, dead interval 40 s\n"
     "At 30 s           Helpers exit on grace expiry and withdraw routes through this node\n"
     "At 38 s           OSPF finishes rebuilding. Links and topology stayed stable",
     "Helpers accept up to 60 s. Which adjustment preserves transit forwarding for a repeat of this recovery without slowing detection of ordinary link failures?",
     ["Request a 45-second OSPF grace period and keep the 40-second dead interval.",
      "Raise the OSPF dead interval to 60 seconds and keep the 30-second grace period.",
      "Reduce the OSPF dead interval to 20 seconds and keep the 30-second grace period.",
      "Raise both helpers' grace limits to 90 seconds and keep the request at 30."],
     "SSO erhält die lokale Weiterleitung. Die Nachbarn ziehen den Weg nach Ablauf der angeforderten 30 Sekunden zurück, "
     "noch vor dem Ende des OSPF-Neuaufbaus. Ein längeres Dead-Intervall verlängert die Hilfsphase nicht. "
     "Wiederhole den Wechsel mit 45 Sekunden und prüfe auf beiden Nachbarn die Route bis Sekunde 38."),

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
     "VLAN   Forwarding uplink after STP settles   D1 priority   D2 priority\n"
     "10                    D1                         120           100\n"
     "20                    D2                         100           120\n"
     "HSRP   Preemption disabled on both devices in both groups\n"
     "Test   After D1 recovers, D2 stays active for both VLANs. Interconnect load rises",
     "STP and priorities are fixed. Which pair of HSRP preemption settings restores the shortest outbound path after either distribution switch fails and returns?",
     ["Enable preemption on D1 for VLAN 10 and on D2 for VLAN 20.",
      "Enable preemption on D2 for VLAN 10 and on D1 for VLAN 20.",
      "Enable preemption on D1 for VLAN 10 and on D1 for VLAN 20.",
      "Enable preemption on D2 for VLAN 10 and on D2 for VLAN 20."],
     "D1 muss VLAN 10 nach seiner Rückkehr zurückholen, D2 entsprechend VLAN 20. Die höhere Priorität allein verdrängt "
     "einen aktiven HSRP-Router nicht. Ein Test nur mit D1 übersieht die zweite Ausfallrichtung. "
     "Starte beide Verteiler einzeln neu und vergleiche aktives Gateway, STP-Uplink und Verkehr auf der Querverbindung."),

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
     "Before split   A originates 10.64.0.0/21. B originates no routes\n"
     "After split    A retains third octets 0 through 3, B owns 4 through 7, all /24s\n"
     "Core policy    One summary per block, no default, no more-specific advertisements\n"
     "Failure test   With B withdrawn, packets for 10.64.7.9 still reach A",
     "Which advertisements cover all eight networks and leave no route to a failed block via the surviving block?",
     ["A advertises 10.64.0.0/22 and B advertises 10.64.4.0/22.",
      "A advertises 10.64.0.0/21 and B advertises 10.64.4.0/22.",
      "A advertises 10.64.0.0/22 and B advertises 10.64.0.0/21.",
      "A advertises 10.64.0.0/23 and B advertises 10.64.4.0/23."],
     "Je vier ausgerichtete /24 ergeben eine /22. Eine beibehaltene /21 fällt bei intaktem Netz wegen der längeren "
     "Gegenroute kaum auf, übernimmt aber nach deren Rückzug fremde Ziele. "
     "Ziehe jede Zusammenfassung einzeln zurück und prüfe die Lookups für 10.64.3.9 und 10.64.7.9."),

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
     "Distances are local to the receiving router. All paths are tracked and return routing mirrors this policy. If A fails, which change keeps 10.80.4.0/24 encrypted on private transport B?",
     ["Add the /24 via B's IPsec tunnel with local distance 20.",
      "Lower the distance of B's tunneled /16 from 20 to 5.",
      "Remove the /24 learned over the Internet IPsec tunnel.",
      "Raise the distance of the Internet /24 from 150 to 210."],
     "Nach Ausfall von A gewinnt zunächst die öffentliche /24. Für die private verschlüsselte Alternative muss B "
     "ebenfalls die /24 liefern und unter Distanz 150 bleiben. Eine bessere Distanz der /16 überstimmt keine /24. "
     "Entferne A testweise und prüfe für 10.80.4.12 den Next Hop und die IPsec-Zähler auf B."),

    ("Cloud",
     "Tenant A     VRF A, RD 65000:1, HTTPS server 10.70.8.12\n"
     "Tenant B     VRF B, RD 65000:2, HTTPS server 10.70.8.12\n"
     "Monitoring   One IPv4 VRF, one source address, both VPNv4 routes imported\n"
     "Test         Both DNS names resolve to 10.70.8.12 and return tenant A's certificate",
     "The servers cannot be renumbered. Which change lets the monitor select either tenant concurrently while keeping their routing tables isolated?",
     ["Publish a distinct static NAT address for each server at its VRF boundary and update DNS.",
      "Assign a distinct import route target per tenant and import both into the monitor VRF.",
      "Install both tenant /32 routes with equal cost and balance sessions by TCP source port.",
      "Translate the monitor source per tenant and keep both DNS records at the shared address."],
     "Die RDs unterscheiden VPNv4-Routen. Der Monitor sendet jedoch zweimal an dieselbe IPv4-Adresse in derselben VRF. "
     "ECMP kann die Anfragen verteilen, aber keinem Namen gezielt einen Mandanten zuordnen. "
     "Prüfe nach der Übersetzung beide Zieladressen gleichzeitig anhand der erwarteten Zertifikate und der NAT-Einträge."),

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
     "New VTEP    V3 advertises MAC/IP and inclusive multicast routes. Unicast works\n"
     "Broadcast   V3 reaches V1 and V2. V1 reaches V2 but misses V3\n"
     "On V1       The EVPN import filter for V3 accepts MAC/IP advertisements",
     "New peers must join automatically. Which policy change restores the missing broadcast copies for this VNI?",
     ["Allow V1 to import V3's type 3 routes into the affected VNI.",
      "Allow V3 to import V1's type 3 routes into the affected VNI.",
      "Allow V1 to import V3's type 5 routes into the tenant IP VRF.",
      "Allow V3 to import V1's type 2 routes into the affected VNI."],
     "Bekannter Unicast zu V3 belegt den funktionierenden Transport. Für die Flutliste fehlt die IMET-Route vom Typ 3. "
     "MAC-Routen vom Typ 2 liefern einzelne Ziele, aber keine vollständige VNI-Mitgliedschaft. "
     "Prüfe nach dem Import die Liste auf V1 und je eine Broadcast-Kopie für V2 und V3."),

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
     "RADIUS is reachable. Which switch policy prevents the laptop in test 2 from gaining access after rejection while preserving test 1?",
     ["Advance to MAB on supplicant timeout and terminate the session on EAP failure.",
      "Prioritize 802.1X over MAB and advance to MAB on both timeout and EAP failure.",
      "Run MAB first and replace printer access when EAP-TLS subsequently succeeds.",
      "Advance to MAB on timeout and move failed EAP sessions into the critical VLAN."],
     "Der Drucker antwortet auf EAP nicht. Der Laptop antwortet und wird ausdrücklich abgelehnt. "
     "Auch die Druckerrolle wäre nach Ablehnung noch ein Zugang. MAB erkennt keine gefälschte MAC bei stummen Geräten. "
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
     ["Queue 2 gained nine drops. Correlate probe classification with queue 2.",
      "Queue 1 gained five drops. Correlate probe classification with queue 1.",
      "Queue 2 gained thirteen drops. Correlate probe classification with queue 2.",
      "Both queues gained drops. Correlate with the reset before selecting a queue."],
     "Im Messzeitraum steigen die Drops von Queue 2 um 103 − 94 = 9, die von Queue 1 um null. "
     "Die größte Tiefe belegt keinen Verlust. Der spätere Reset entwertet nur das Intervall über die Epochengrenze. "
     "Prüfe die Klassenzuordnung des Messstroms, bevor du diese Drops der Probe zuschreibst."),

    ("Overlay design",
     "LISP move    EID 10.77.1.8 moves from site A to B. Both RLOCs remain reachable\n"
     "Map system   Authoritative reply for 10.77.1.8/32 lists RLOC-B\n"
     "Ingress X    Map-cache /32 points to RLOC-A for another 19 min. Connections fail\n"
     "Ingress Y    Cold lookup returns RLOC-B and connections succeed",
     "The core carries locator prefixes. Which action restores X immediately without changing the service address or disturbing other EIDs at site A?",
     ["Invalidate X's cached /32 and resolve that EID again through the map system.",
      "Repeat B's Map-Register and retain the current /32 entry on ingress X.",
      "Withdraw RLOC-A from the core and let X reconverge on the remaining locator.",
      "Prefer X's underlay path to RLOC-B and retain both ingress cache entries."],
     "Y und die autoritative Antwort bestätigen die neue Registrierung. X kapselt dagegen noch zum alten RLOC. "
     "Eine wiederholte Registrierung allein ersetzt diesen gültigen Cache-Eintrag nicht. Der Rückzug von A träfe weitere Dienste. "
     "Prüfe nach der gezielten Aktualisierung auf X die äußere Ziel-IP und parallel einen anderen Dienst an A."),
)


def questions():
    return [
        {"id": f"D{n:02}", "topic": topic, "prompt": f"Exhibit\n{exhibit}\n\n{question}",
         "options": list(options), "explanation": explanation}
        for n, (topic, exhibit, question, options, explanation) in enumerate(_CASES, 1)
    ]
