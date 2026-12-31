"""Original architecture decisions. The caller shuffles the answer choices."""


_CASES = (
    ("SD-Access",
     "Site A    One fabric, one employee virtual network\n"
     "Floor 1   Edge E1, pool 10.44.8.0/23\n"
     "Floor 2   Edge E2, same pool, routed underlay",
     "Wired users move between floors. They must keep their addresses and route locally on either floor without extending a physical VLAN. Which gateway design fits?",
     ["Use the same anycast gateway IP and MAC on both fabric edges.",
      "Anchor the pool on E1 and tunnel all gateway traffic back to E1.",
      "Create a different gateway subnet on E2 and shorten DHCP leases.",
      "Use an HSRP pair at the border and stretch the access VLAN to it."],
     "Das gemeinsame Gateway ist auf beiden Edges lokal erreichbar. Beim Umzug ändert sich der Standort des Endpunkts. "
     "Vergleiche vor und nach dem Umzug IP und Gateway-MAC des Clients sowie den im Fabric registrierten Standort."),

    ("SD-Access",
     "One VN      Clinical devices, same /24 and gateway\n"
     "Policy      Scanners may reach the archive but not other scanners\n"
     "Constraint  No renumbering, identity follows the device to any floor",
     "The fabric supports group-based enforcement at every edge. Which change provides the required isolation with the least addressing impact?",
     ["Use role-based groups, permit scanner-to-archive traffic and deny scanner-to-scanner traffic.",
      "Split scanners into one VRF per floor and use inter-VRF policy at the border.",
      "Apply a routed ACL on the default gateway for the scanner subnet.",
      "Mark scanners with a separate DSCP value and filter only at the WAN edge."],
     "Scanner im selben Subnetz können direkt miteinander kommunizieren. Eine Gateway-ACL sieht diesen Verkehr unter Umständen nie. "
     "Prüfe vom gleichen Scanner den Archivzugriff und die gesperrte Direktverbindung zu einem zweiten Scanner nach einem Portwechsel."),

    ("SD-Access",
     "After one node fails   Existing cached flows between edges continue\n"
     "New endpoints          Local connectivity works, remote lookups time out\n"
     "Underlay               All edge loopbacks remain reachable",
     "The site has two external borders and a single endpoint mapping service. Which redundancy investment directly addresses this failure?",
     ["Add a fabric control-plane node and configure the edges to use both.",
      "Add another external border and increase the number of Internet default routes.",
      "Increase uplink capacity at every edge and enable per-flow load sharing.",
      "Deploy a second DHCP relay on each edge and extend the lease lifetime."],
     "Neue Standortabfragen scheitern, während vorhandene Einträge weiterleiten. Ein weiterer Control-Plane-Knoten schützt den Mapping-Dienst. "
     "Lasse einen Dienst ausfallen und prüfe eine noch unbekannte Zieladresse statt einer bereits zwischengespeicherten Verbindung."),

    ("SD-Access",
     "Virtual networks   LAB and FINANCE, disjoint address spaces\n"
     "Shared service     DNS 192.0.2.53 outside the fabric\n"
     "Security rule      No direct reachability between the two VNs",
     "Both VNs need DNS over UDP and TCP. No default route is permitted in either VN. Which border handoff meets the routing and security requirements?",
     ["Use VRF handoffs to a firewall, a DNS-only rule, a host route and return routes.",
      "Merge both VNs into one VRF at the border and advertise both client subnet summaries.",
      "Import both complete VN route tables into each other and protect only the DNS server port.",
      "Install the DNS host route on the external router and omit all client return routes."],
     "Getrennte Routingtabellen bleiben erhalten. Nur die DNS-Hostroute und die benötigten Rückwege sind erforderlich. Die Firewall begrenzt die Dienste. "
     "Teste eine DNS-Abfrage über UDP und TCP sowie einen verbotenen Verbindungsversuch zwischen den VNs."),

    ("Overlay design",
     "Inner packet     1500-byte IPv4 packet plus 14-byte Ethernet header\n"
     "Encapsulation    8-byte VXLAN, 8-byte UDP, 20-byte outer IPv4 header\n"
     "Link             No inner VLAN tag, no inner FCS, no fragmentation",
     "Excluding the outer Ethernet header, what is the minimum underlay IP MTU on every hop?",
     ["1550 bytes", "1536 bytes", "1564 bytes", "1514 bytes"],
     "Im äußeren IP-Paket liegen 1500 + 14 + 8 + 8 + 20 = 1550 Byte. Der äußere Ethernet-Header gehört nicht zur IP-MTU. "
     "Prüfe die ganze Strecke mit gesetztem DF-Bit unmittelbar an der Grenze und ein Byte darüber. Ein kleiner Ping deckt diesen Fehler nicht auf."),

    ("Security",
     "Access switch     Authenticates users and learns their IP-to-group bindings\n"
     "Transport         Legacy IP network cannot preserve inline group tags\n"
     "Firewall          Can learn dynamic IP-to-group bindings and sees original source IPs",
     "User roles change during the day. The transport must stay unchanged. How can the firewall enforce role-based policy without static per-user rules?",
     ["Exchange IP-to-security-group bindings with SXP and enforce policy at the firewall.",
      "Send inline group tags only on the first access link and trust them at the firewall.",
      "Derive each role from a fixed subnet ACL shared by all authenticated users.",
      "Translate all users to one common source address before the enforcement point."],
     "SXP verteilt die Zuordnung zwischen IP-Adresse und Sicherheitsgruppe über eine eigene Verbindung. Die unveränderte Quell-IP macht sie am Ziel nutzbar. "
     "Prüfe nach einem Rollenwechsel die aktualisierte Bindung und den Zugriff auf einen für die neue Rolle gesperrten Dienst."),

    ("SD-WAN",
     "WAN edges          Two transports operational at each branch\n"
     "Overlay            Existing encrypted tunnels continue forwarding\n"
     "New branch route   Present on its local edge, missing on all remote edges\n"
     "Controller state   Single OMP control peer unavailable",
     "Which design change restores route-distribution resilience without putting a central appliance in the data path?",
     ["Connect edges to redundant SD-WAN Controllers over independent paths.",
      "Add another SD-WAN Manager for template deployment and inventory collection.",
      "Deploy an additional SD-WAN Validator to authenticate devices during onboarding.",
      "Add an extra transport to every branch but keep the single OMP control peer."],
     "OMP verteilt die Overlay-Routen über die Controller. Bestehende Tunnel können noch Nutzdaten befördern, obwohl neue Routen fehlen. "
     "Unterbrich eine Steuerverbindung und prüfe, ob ein erst danach angekündigtes Präfix an einer anderen Filiale erscheint."),

    ("SD-WAN",
     "Voice objective    Loss <= 1%, latency <= 100 ms, jitter <= 25 ms\n"
     "Path             Loss      Latency     Jitter     Preference\n"
     "MPLS             0.3%        88 ms      31 ms         1\n"
     "Broadband        0.7%        92 ms      17 ms         2\n"
     "LTE              0.4%       108 ms      10 ms         3\n"
     "Metro            0.8%        95 ms      15 ms         4",
     "All measurements are stable. Discard paths failing any limit, then use the lowest preference number. Which path should the voice policy select?",
     ["Broadband", "Metro", "MPLS", "LTE"],
     "Broadband und Metro erfüllen alle drei Grenzwerte. Broadband gewinnt mit Präferenz 2. MPLS verletzt die Jittergrenze, LTE die Latenzgrenze. "
     "Erhöhe nur den Verlust auf Broadband über ein Prozent. Dann muss Metro übernehmen."),

    ("SD-WAN",
     "Branches     80 spokes, two regional inspection hubs\n"
     "Routing      Every spoke currently learns the other spokes' direct TLOCs\n"
     "Compliance   All branch-to-branch flows must traverse an inspection hub",
     "Spokes must still communicate if either hub fails. Which design prevents direct shortcuts while preserving failover?",
     ["Use centralized policy to advertise spoke paths only via the two inspection hubs.",
      "Keep all direct spoke routes and advertise lower-priority default routes from both hubs.",
      "Allow direct spoke tunnels and use application-aware routing to select the lowest-delay transport.",
      "Allow spokes to learn direct peer routes only as a fallback whenever the primary hub fails."],
     "Eine direkte spezifische Route zum Nachbarstandort gewinnt gegen eine Default-Route zum Hub. Die Topologie muss beide zulässigen Hub-Pfade erhalten und direkte Ausweichpfade ausschließen. "
     "Prüfe die tatsächlich gewählten TLOCs vor und nach Ausfall des bevorzugten Hubs in beiden Richtungen."),

    ("WAN",
     "Path IP MTU         1492 bytes in both directions\n"
     "Tunnel overhead     72 bytes including all outer headers and worst-case padding\n"
     "Inner TCP flow      IPv4 header 20 bytes, TCP header 20 bytes, no options",
     "What is the largest advertised TCP MSS that avoids fragmentation for this flow in either direction?",
     ["1380 bytes", "1420 bytes", "1452 bytes", "1360 bytes"],
     "Nach Abzug der Kapselung bleiben 1420 Byte für das innere IP-Paket. Weitere 40 Byte entfallen auf IP und TCP, damit bleiben 1380 Byte Nutzdaten. "
     "Prüfe SYN und SYN-ACK sowie die Größe der Datenpakete. MSS-Anpassung löst keine MTU-Probleme von UDP."),

    ("High availability",
     "Chassis        Two supervisors, synchronized standby, forwarding hardware retained\n"
     "Routing        OSPF neighbors support graceful-restart helper mode\n"
     "Objective      Preserve forwarding through a supervisor switchover with stable links",
     "Which combination protects both local forwarding state and the routing adjacency during a supported recovery?",
     ["Use stateful switchover with NSF-aware OSPF neighbors and validate the grace period.",
      "Use HSRP on the access VLANs and disable synchronization between supervisors.",
      "Reduce OSPF dead timers below the expected supervisor recovery time and disable helper mode.",
      "Run a cold standby supervisor and rely on a shorter configuration reload interval."],
     "SSO hält den Standby bereit. NSF mit unterstützenden Nachbarn erlaubt die Weiterleitung während des Wiederaufbaus der Routing-Steuerung. "
     "Miss bei einem geplanten Supervisorwechsel Paketverluste und Nachbarzustand getrennt. Ein kompletter Chassisausfall ist ein anderer Test."),

    ("High availability",
     "HSRP group 10    R1 priority 120, R2 priority 105, preemption enabled on both\n"
     "Failure          Provider path fails beyond the local Ethernet link\n"
     "Requirement      R2 must strictly outrank R1 during failure, R1 must recover its role",
     "R2 has an independent working exit. Which configuration is sufficient and avoids relying on an IP-address tie-break?",
     ["Track a probe pinned to R1's provider and decrement R1 by 20 on failure.",
      "Track a probe pinned to R1's provider and decrement R1 by 15 on failure.",
      "Track only R1's Ethernet line protocol and decrement R1 by 30 on failure.",
      "Probe through either available exit and disable preemption on R2."],
     "Bei einem Ausfall hinter dem Provider bleibt der lokale Link aktiv. Mit gebundenem Probeweg fällt R1 auf 100 und damit unter 105. Ein Abzug von 15 erzeugt nur Gleichstand. "
     "Lasse den lokalen Link aktiv, unterbrich ausschließlich den Fernweg und prüfe die Rückkehr von R1 nach Erholung."),

    ("Campus",
     "VLAN        STP root     HSRP active     Access uplink forwarding\n"
     "10             D1           D2                     D1\n"
     "20             D2           D1                     D2\n"
     "Constraint  STP design is fixed, both distributions have equal upstream capacity",
     "Most traffic is routed off campus. How should the design reduce normal traffic on the D1–D2 interconnect while using both distributions?",
     ["Make D1 active for VLAN 10 and D2 active for VLAN 20.",
      "Move both active gateways to D1 and keep the existing tree for VLAN 20.",
      "Leave the gateways in place and increase only the interconnect speed.",
      "Set identical HSRP priorities in both VLANs and let the highest interface IP win."],
     "Der jeweils aktive Gateway-Router liegt momentan gegenüber dem weiterleitenden Uplink. Durch die Zuordnung zum Root je VLAN entfällt der zusätzliche Weg. "
     "Vergleiche die Interconnect-Zähler bei gleichbleibendem Testverkehr und prüfe anschließend die Übernahme beim Verlust eines Verteilers."),

    ("Campus",
     "Building     Each user VLAN is confined to one access switch\n"
     "Uplinks      Two equal-speed fiber paths to independent distribution routers\n"
     "Goal         Both uplinks active for routed traffic, no STP domain across closets",
     "The access switches support Layer 3 and OSPF. Which design meets the goal without turning the distribution routers into a logical switch pair?",
     ["Place gateways at access and use equal-cost routed uplinks to both distribution routers.",
      "Place gateways at distribution and stretch every user VLAN over both uplinks with rapid STP.",
      "Build a single LACP channel across the two independent distribution routers.",
      "Use two routed uplinks but configure only a primary route and a floating backup."],
     "Lokale SVIs begrenzen die Layer-2-Domäne. Gleichwertige geroutete Wege ermöglichen ECMP über beide Verbindungen. "
     "Kontrolliere zwei Next Hops und verteile mehrere unterschiedliche Datenströme. Ein einzelner Flow muss nicht beide Leitungen nutzen."),

    ("Campus",
     "Server         Two NICs, supports a single IEEE 802.3ad bond only\n"
     "Switches       Two chassis, currently independent LACP system IDs\n"
     "Requirement    Both links collecting and distributing, one chassis may fail",
     "Which access design retains a single active-active server bond and survives loss of either chassis?",
     ["Use multichassis link aggregation with one shared LACP system ID.",
      "Build ordinary local port-channels on independent switches with the same channel number.",
      "Set both switch ports to static mode on and leave the server configured for LACP.",
      "Terminate both server links on separate line cards within one standalone chassis."],
     "Ein LACP-Bündel braucht einen konsistenten Partner. Eine gleiche Kanalnummer auf zwei unabhängigen Geräten schafft keine gemeinsame System-ID. "
     "Vergleiche die Partner-ID beider NICs und prüfe nach einem Chassisausfall, ob das verbleibende Mitglied weiter verteilt."),
    ("Campus",
     "Block A      Owns 10.64.0.0/24 through 10.64.3.0/24\n"
     "Block B      Owns 10.64.4.0/24 through 10.64.7.0/24\n"
     "Upstream     Accepts one summary from each block, no more specifics\n"
     "Constraint   No block may claim another block's addresses",
     "Which pair of summaries covers all eight subnets without creating overlapping ownership?",
     ["A advertises 10.64.0.0/22 and B advertises 10.64.4.0/22.",
      "A advertises 10.64.0.0/21 and B advertises 10.64.4.0/22.",
      "A advertises 10.64.0.0/23 and B advertises 10.64.4.0/23.",
      "A advertises 10.64.0.0/22 and B advertises 10.64.0.0/21."],
     "Ein /22 umfasst vier /24-Netze und beginnt hier bei 0 beziehungsweise 4 im dritten Oktett. Ein /21 würde auch das andere Gebäude beanspruchen. "
     "Entferne gedanklich die Ankündigung von B. Der Core darf für 10.64.7.1 keine verbleibende Route über A haben."),

    ("High availability",
     "Peak load          18 Gbit/s of well-distributed traffic\n"
     "Members            10 Gbit/s each, equal-cost paths, no protocol overhead assumed\n"
     "Failure objective  Any one member can fail, utilization then at most 75% per surviving link",
     "Assume ideal load distribution. What is the minimum number of active links needed before failure?",
     ["Four links", "Three links", "Five links", "Two links"],
     "Jedes verbleibende Mitglied darf 7,5 Gbit/s tragen. Für 18 Gbit/s müssen nach dem Ausfall mindestens drei Mitglieder verbleiben. "
     "Bei drei Ausgangslinks blieben nur zwei mit je 9 Gbit/s. Prüfe im Betrieb auch die tatsächliche Lastverteilung der Flows."),

    ("Cloud",
     "Cloud edge       Two zones, independent stateful firewalls, no session replication\n"
     "Current path     Client to app via FW-A, app to client sometimes via FW-B\n"
     "Evidence         FW-B drops return packets for unknown sessions",
     "New connections must succeed automatically during a zone outage. Established sessions may reconnect. Which design fixes the current failure and still uses both zones?",
     ["Use symmetric flow steering to the same healthy firewall in both directions.",
      "Use independent per-packet ECMP decisions in each direction across both firewalls.",
      "Hash both directions independently using the source address as the only selection key.",
      "Send both directions through FW-A and retain a manual-only failover procedure."],
     "Ohne Zustandssynchronisation muss jede Sitzung in beiden Richtungen dieselbe Firewall durchlaufen. Eine Zustandsprüfung nimmt ausgefallene Ziele aus der Auswahl. "
     "Vergleiche Hin- und Rückweg derselben Verbindung. Unterbrich dann eine Zone und prüfe ausdrücklich den Aufbau neuer Sitzungen."),

    ("Cloud",
     "Enterprise     Two data centers, separate carrier circuits to a cloud transit service\n"
     "Contract       No payload may cross the public Internet, encryption required in transit\n"
     "Capabilities   Both private circuits support routed IPsec overlays and dynamic routing",
     "Which architecture satisfies encryption, transport restrictions and single-circuit resilience?",
     ["Run IPsec and dynamic routing over each independent private circuit.",
      "Use both private circuits without encryption and prefer one with routing metrics.",
      "Encrypt the primary private circuit and use an encrypted public Internet backup.",
      "Build two encrypted tunnels on the first private circuit and leave the second unused."],
     "Private Leitungen gewährleisten allein keine Verschlüsselung. Zwei getrennte verschlüsselte Pfade erfüllen beide Vorgaben auch im Fehlerfall. "
     "Schalte eine Leitung ab und kontrolliere den verbleibenden Transportweg sowie steigende Verschlüsselungszähler in beiden Richtungen."),

    ("Cloud",
     "Tenant A        10.70.0.0/16, application 10.70.8.12\n"
     "Tenant B        10.70.0.0/16, application 10.70.8.12\n"
     "Operations      One monitoring VRF must reach both applications simultaneously\n"
     "Restriction     No renumbering and no tenant-to-tenant access",
     "Which service design lets the monitoring system address each application unambiguously?",
     ["Use separate VRFs and bidirectional NAT to unique monitoring-side addresses.",
      "Import both identical /16 routes into the monitoring VRF with equal cost.",
      "Leak both identical application /32 routes and prefer A using a lower administrative distance.",
      "Create two DNS aliases resolving to the original address in the same monitoring VRF."],
     "Eine einzelne Routingtabelle kann dieselbe Zieladresse ohne Zusatzinformation nicht zwei Mandanten zuordnen. Eindeutige Übersetzungsadressen lösen diese Mehrdeutigkeit an der VRF-Grenze. "
     "Rufe beide veröffentlichten Adressen gleichzeitig auf und prüfe anhand der Anwendungsidentität, welcher Mandant antwortet."),

    ("Virtualization",
     "Host H1       VM-A and VM-B, same port group on the same virtual switch\n"
     "Observation   VM-A reaches VM-B while the physical uplink capture is empty\n"
     "Requirement   Inspect their unicast traffic even when neither VM leaves H1",
     "Where should a monitoring design collect the missing packets without forcing detours through the physical network?",
     ["Mirror the relevant virtual ports to a hypervisor-based sensor.",
      "Configure a second physical SPAN session on H1's top-of-rack uplink.",
      "Export flow records only from the default gateway for the VM subnet.",
      "Mirror the routed spine links and filter on the two virtual MAC addresses."],
     "Der virtuelle Switch kann den Frame direkt zwischen beiden Ports weitergeben. Uplink und Default Gateway sind dann am Datenweg unbeteiligt. "
     "Vergleiche dieselbe Verbindung an einem virtuellen Port und am physischen Uplink. Verschiebe danach eine VM auf einen anderen Host."),

    ("Virtualization",
     "Compute host        16 usable vCPUs and 64 GiB RAM after platform reservations\n"
     "Virtual appliances  Six identical instances requiring 6 vCPUs and 16 GiB each\n"
     "Recovery rule       All six must run after loss of any one host, no oversubscription",
     "Instances may move freely between hosts. What is the smallest cluster that meets this requirement?",
     ["Four hosts", "Three hosts", "Five hosts", "Six hosts"],
     "Pro Host passen nur zwei vollständige Instanzen, weil drei bereits 18 vCPUs bräuchten. Nach einem Ausfall müssen drei Hosts für sechs Instanzen übrig bleiben. "
     "Prüfe den vermeintlichen Drei-Host-Entwurf nach Ausfall eines Hosts. Die verbleibenden 32 vCPUs reichen nicht für 36 angeforderte vCPUs."),

    ("Overlay design",
     "Fabric           VXLAN with MP-BGP EVPN already in place\n"
     "Underlay         Unicast IP only, multicast cannot be enabled\n"
     "Requirement      New VTEPs must join existing VNIs without manual remote-peer lists",
     "Which design supports broadcast, unknown-unicast and multicast delivery under these constraints?",
     ["Use EVPN-discovered VTEP membership and ingress replication per VNI.",
      "Use static ingress replication and enter every remote VTEP on each leaf.",
      "Map every VNI to a PIM multicast group in the routed underlay.",
      "Use only MAC/IP advertisements and suppress all broadcast and multicast delivery."],
     "EVPN kann die beteiligten VTEPs je VNI bekannt machen. Der sendende VTEP repliziert die Pakete über das Unicast-Underlay. "
     "Füge einen VTEP hinzu und kontrolliere dessen Mitgliedschaft sowie die Zustellung eines Broadcasts. Vergleiche die Zahl der Kopien am Eingang."),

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
     "Endpoints       Managed laptops have certificates, legacy printers have no supplicant\n"
     "Policy          Reject invalid laptop credentials, restrict printers to print and support services\n"
     "Constraint      A single port profile must support both device classes",
     "Which access design preserves strong laptop authentication without granting general network access to a spoofed printer MAC?",
     ["Require EAP-TLS for laptops, use MAB for non-supplicants only and restrict the printer role.",
      "Try MAB after every explicit certificate rejection and assign the ordinary employee role.",
      "Use MAB for all endpoints and authorize the full employee network for known hardware vendors.",
      "Place both classes in an unrestricted fallback VLAN whenever an authentication attempt fails."],
     "Eine ausdrückliche Zertifikatsablehnung darf keinen Ausweichweg zur normalen Benutzerrolle eröffnen. Geräte ohne Supplicant erhalten über MAB nur eng begrenzte Rechte. "
     "Teste ein ungültiges Laptop-Zertifikat sowie einen zugelassenen Drucker beim Zugriff auf den Druckdienst und auf einen gesperrten Benutzerhost."),

    ("Security",
     "Router CPU       High during bursts of ICMP addressed to the router itself\n"
     "Forwarding       Hardware-switched transit ICMP must remain available\n"
     "Operations       Preserve routing adjacencies and authorized management sessions",
     "Which enforcement point best limits CPU-bound ICMP across ingress links without a blanket transit restriction?",
     ["Police ICMP in CoPP separately from routing and management traffic.",
      "Apply a low-rate policer for all ICMP on every ingress interface before forwarding.",
      "Reduce the bandwidth of the WAN egress queue carrying forwarded ICMP traffic.",
      "Restrict the VTY lines to the management subnet and leave CPU-bound ICMP unchanged."],
     "Die Belastung entsteht durch Pakete zur Control Plane. Eine passende CoPP-Klasse kann diesen Verkehr begrenzen, während Transitpakete regulär weitergeleitet werden. "
     "Vergleiche die Klassenzähler bei Traffic zum Router und durch den Router. Beobachte parallel Nachbarschaften und Managementzugriff."),

    ("QoS",
     "Physical handoff     1 Gbit/s Ethernet\n"
     "Provider contract    100 Mbit/s, excess traffic discarded without regard to class\n"
     "Service objective    Voice needs bounded priority during sustained link congestion",
     "The edge supports hierarchical scheduling. Which design makes the enterprise router choose what waits before the provider starts discarding packets?",
     ["Shape at the service rate with a bounded voice priority queue in a child policy.",
      "Attach a voice priority queue to the unshaped 1-Gbit/s interface and rely on provider congestion.",
      "Police the entire aggregate at 100 Mbit/s with a single drop action for every traffic class.",
      "Mark voice as EF at ingress and leave the aggregate unshaped toward the class-blind provider."],
     "Ein 1-Gbit/s-Port kann den Vertrag überschreiten, ohne selbst einen Rückstau zu sehen. Der Parent-Shaper erzeugt den Engpass am eigenen Router, die Child-Policy steuert die Warteschlangen. "
     "Erzeuge gleichzeitig Sprach- und Hintergrundlast nahe der Vertragsgrenze. Vergleiche Queue-Zähler und Verluste am Übergang."),

    ("Assurance",
     "Symptom        Output queues fill for 6 to 10 seconds, about once per hour\n"
     "Current data   Five-minute interface averages, no link-state transitions\n"
     "Platform       Supports one-second streaming of queue depth and cumulative drops",
     "Which collection design best correlates short congestion events with observed packet loss without continuous packet capture?",
     ["Stream synchronized queue depth and drop counters every second and calculate deltas.",
      "Poll five-minute interface utilization twice as often while retaining the same averaging window.",
      "Collect link-up and link-down syslog messages and alarm only on carrier transitions.",
      "Export a daily destination-prefix inventory and compare it with the interface speed."],
     "Die Mittelwerte verdecken kurze Stauphasen. Zeitlich abgestimmte Messpunkte zeigen den Verlauf der Queue und den Zuwachs der Verluste. "
     "Vergleiche eine Messphase mit hoher Queue ohne zusätzliche Drops mit einer Phase, in der beide Werte steigen. Behandle Zähler-Resets getrennt."),

    ("Overlay design",
     "Mobile service     Stable endpoint IP across two routed sites\n"
     "Core limitation    Only site locator prefixes may enter the core routing table\n"
     "Platform           Both sites have xTRs and a redundant mapping system",
     "The service must move without stretching Layer 2 or advertising individual endpoint routes into the core. Which action preserves this separation?",
     ["Keep the EID, register its new RLOC and refresh stale ingress mappings.",
      "Retain the old RLOC mapping and advertise the EID as a more-specific core route.",
      "Change the EID to a new site-local address and keep the original mapping indefinitely.",
      "Bridge the service VLAN between both sites and remove the xTR mapping service."],
     "Die EID bezeichnet den Dienst, der RLOC dessen erreichbaren Standort. Nach dem Umzug müssen Registrierung und entfernte Cache-Einträge auf den neuen Standort zeigen. "
     "Prüfe den entfernten Map-Cache und die Kernroutingtabelle getrennt. Das Ziel muss erreichbar sein, obwohl der Core keine EID-Hostroute kennt."),
)


def questions():
    return [
        {"id": f"D{n:02}", "topic": topic, "prompt": f"Exhibit\n{exhibit}\n\n{question}",
         "options": list(options), "explanation": explanation}
        for n, (topic, exhibit, question, options, explanation) in enumerate(_CASES, 1)
    ]
