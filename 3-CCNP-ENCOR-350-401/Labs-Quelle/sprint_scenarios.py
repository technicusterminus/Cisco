"""Architecture and assurance cases with two independent decisions."""

CASES = [
    ("X01", "SD-WAN · OMP and service VPNs",
     "A loses all Controller sessions at 09:00. OMP graceful restart retains the following routes until "
     "09:30. Both BFD sessions stay up. There are no defaults or leaks.\n"
     "VPN    Prefix           TLOC\n"
     "10     10.1.0.0/16      B\n"
     "10     10.1.4.0/25      C\n"
     "20     10.1.4.0/24      C\n"
     "20     10.1.4.128/26    B\n"
     "At 09:04 the Controller processes two changes from B, a new 10.1.4.128/25 in VPN 10 and withdrawal of "
     "the /26 in VPN 20. A resynchronizes at 09:12. Which two observations are correct on A?",
     ("At 09:05, VPN 10 sends 10.1.4.190 to B using a /16.",
      "At 09:13, VPN 20 sends 10.1.4.189 to C using a /24."),
     ("At 09:05, VPN 20 sends 10.1.4.193 to B using a /26.",
      "At 09:13, VPN 10 sends 10.1.4.126 to B using a /25.",
      "At 09:13, VPN 20 sends 10.1.4.180 to B using a /25."),
     "A erfährt die Änderungen erst um 09:12. Bis dahin deckt in VPN 10 nur das /16 die .190 ab. In VPN 20 "
     "endet das /26 bei .191, die .193 fällt an C. Danach bleibt .126 in der unteren Hälfte bei C. In VPN "
     "20 greift nach dem Rückzug wieder das /24."),

    ("X02", "SD-Access · Endpoint mobility",
     "One host in VN BLUE moves from E1 to E2. A second host in GREEN uses the same IP. The border receives "
     "return traffic for both. All RLOCs are reachable.\n"
     "VN       L3 VNI   EID          Positive cache   Control-plane /32\n"
     "BLUE     5010     10.8.1.9     10.0.0.1         10.0.0.2\n"
     "GREEN    5020     10.8.1.9     10.0.0.3         10.0.0.4\n"
     "Capture P precedes a successful refresh of BLUE's entry alone. Capture Q follows it. No other updates "
     "occur. Which two VXLAN packets can the border transmit for these replies?",
     ("P   VNI 5010   outer dst 10.0.0.1   inner dst 10.8.1.9",
      "Q   VNI 5020   outer dst 10.0.0.3   inner dst 10.8.1.9"),
     ("P   VNI 5020   outer dst 10.0.0.4   inner dst 10.8.1.9",
      "Q   VNI 5010   outer dst 10.0.0.2   inner dst 10.0.0.1",
      "Q   VNI 5010   outer dst 10.0.0.4   inner dst 10.8.1.9"),
     "Vor dem Refresh nutzt der Border die positiven Cache-Einträge .1 und .3. Nur VNI 5010 wechselt danach "
     "auf den Locator .2. Für 5020 bleibt .3 aktiv. Die innere Zieladresse ist in beiden Instanzen die "
     "Host-IP."),

    ("X03", "SSO · Failure domains",
     "A chassis in SSO has two synchronized supervisors. Either PSU carries the full load. An LACP bundle "
     "has four active 10 Gbit/s links. Each plan sets min-links as shown. Traffic balances ideally.\n"
     "PDU      P1   P2   P3   P4\n"
     "Feed     F1   F1   F2   F2\n"
     "Each proposed plan lists the PSU outlets and the line card of each bundle member. After loss of any "
     "one feed OR any one line card, at least 19 Gbit/s must remain. Which two plans pass independently?",
     ("PSUs P1/P3   cards 1,1,2,3   min-links 2",
      "PSUs P2/P4   cards 1,2,3,4   min-links 3"),
     ("PSUs P2/P3   cards 1,2,2,3   min-links 3",
      "PSUs P3/P4   cards 1,2,3,4   min-links 2",
      "PSUs P1/P4   cards 1,3,3,3   min-links 1"),
     "Die Netzteile müssen sich auf F1 und F2 verteilen. Bei P1/P3 bleiben nach Verlust von Karte 1 zwei "
     "aktive Links, bei P2/P4 stets drei. P2/P3 unterschreitet nach Ausfall von Karte 2 die Bündelschwelle. "
     "P3/P4 hängt ganz an F2. Bei P1/P4 bleiben im schlechtesten Fall nur 10 Gbit/s."),

    ("X04", "SD-WAN · SLA hysteresis",
     "Voice must use one common transport. In each direction loss <= 1%, delay <= 90 ms and jitter <= 15 "
     "ms. A failed window disqualifies a path immediately. Re-entry requires two consecutive good windows. "
     "MPLS is preferred when both qualify.\n"
     "Window   MPLS A>B    MPLS B>A    INET A>B    INET B>A   (loss/delay/jitter)\n"
     "1        .2/65/10    .2/85/19    .9/88/15    .8/60/10\n"
     "2        .2/66/10    .2/88/12    .8/90/14    .9/60/10\n"
     "3        .2/64/12    .2/84/15    .9/88/11   1.1/60/10\n"
     "Both qualify before window 1. In a separate replay only the MPLS B>A jitter in window 2 rises to 16 "
     "ms. Which two decisions are correct?",
     ("Original window 2   INET remains the only eligible path.",
      "Original window 3   MPLS returns as INET loses eligibility."),
     ("Replay window 2     neither path is eligible.",
      "Replay window 3     MPLS is the only eligible path.",
      "Original window 1   MPLS remains preferred over INET."),
     "MPLS fällt zunächst wegen 19 ms Jitter aus und braucht die beiden folgenden Fenster zur Rückkehr. "
     "INET scheitert erst im dritten Fenster am Rückwegverlust. Im zweiten Lauf unterbricht der Wert 16 die "
     "Erholung. Dann bleibt am Ende des dritten Fensters kein zulässiger Weg."),

    ("X05", "Campus · Routed access failover",
     "A routed access switch has three FULL OSPF neighbors. The table shows paths to the same /24, with "
     "costs from the link-state database. Maximum paths is two. CEF hashes per flow.\n"
     "Path    Access cost    Cost beyond neighbor    Route type\n"
     "D1          10                  30            intra-area\n"
     "D2          20                  20            intra-area\n"
     "D3           5                   5            inter-area\n"
     "One TCP transfer uses D1. Test A removes D1. Test B also removes D2. After each convergence, which "
     "two checks should pass?",
     ("The initial FIB has two next hops for the /24, both in the same area.",
      "During A the RIB shows O with metric 40 and a single next hop."),
     ("The initial RIB includes D3 alongside the path used by the transfer.",
      "During A the RIB shows O IA with metric 10 and a single next hop.",
      "During B the route via D3 has an OSPF metric of 5."),
     "Beide gebietsinternen Wege kosten 40 und gehen vor dem günstigeren Inter-Area-Weg. Ein einzelner Flow "
     "kann auf D1 bleiben. In A bleibt D2 mit 40, erst in B greift O IA über D3 mit 5 plus 5."),

    ("X06", "SD-WAN · Control versus transport",
     "East and West have authenticated with the Validator. East has no Controller session. West has learned "
     "the hub service prefix through OMP but has no BFD session to the hub. Manager sessions are up.\n"
     "Edge   VPN    Prefix             Next hop\n"
     "East     0    192.0.2.0/25       ISP1\n"
     "East     0    192.0.2.64/26      Null0\n"
     "East    10    192.0.2.64/26      LAN1\n"
     "West     0    192.0.2.0/24       ISP2\n"
     "West     0    192.0.2.128/25     Null0\n"
     "West    10    192.0.2.128/26     LAN2\n"
     "The Controller is .70 and the hub public TLOC is .150 in 192.0.2.0/24. Which two failed checks "
     "identify the blocking lookups?",
     ("East cannot forward Controller DTLS using VPN 0 because of the /26.",
      "West cannot forward hub IPsec using VPN 0 because of the /25."),
     ("East cannot forward Controller DTLS using VPN 10 because of the LAN1 route.",
      "West cannot forward hub IPsec using VPN 10 because of the LAN2 route.",
      "West cannot forward Controller DTLS using VPN 0 because of the /25."),
     "Die Steuerverbindung und die äußeren IPsec-Pakete nutzen VPN 0. Bei East trifft .70 das spezifischere "
     "/26 nach Null0. Bei West trifft .150 das /25 nach Null0, während .70 über ISP2 erreichbar bleibt. Die "
     "LAN-Routen gelten nur im Service-VPN."),

    ("X07", "QoS · Congested link",
     "A 1 Gbit/s port shapes a parent to 40 Mbit/s. Its child uses that base.\n"
     "VOICE priority percent 15\n"
     "VIDEO bandwidth percent 30\n"
     "class-default fair-queue\n"
     "Interval     VOICE    VIDEO    default     (offered Mbit/s)\n"
     "A              9       16        35\n"
     "B              8       16         8\n"
     "C              9       32         8\n"
     "The priority policer applies only during congestion. The scheduler is work-conserving and default can "
     "send its full 8 in C. Ignore bursts and overhead. Which two steady-state predictions hold?",
     ("A drops 3 Mbit/s in the priority class.",
      "C transmits 26 Mbit/s of video."),
     ("A guarantees 10.2 Mbit/s to VIDEO.",
      "B transmits 6 Mbit/s of voice.",
      "C drops 9 Mbit/s in the video class."),
     "Die LLQ erhält bei Überlast 15 % von 40, also 6 Mbit/s. B bietet nur 32 an und kann alle 8 Mbit/s "
     "Sprache übertragen. Die Videogarantie beträgt 12 Mbit/s. In C nutzt Video die verbleibenden 40 minus "
     "6 minus 8, also 26 Mbit/s."),

    ("X08", "Catalyst Center · Baselines and controls",
     "Catalyst Center reports onboarding times for matched test clients. Each time is a cumulative offset "
     "in ms from association start. A template changed only A. A and B use ISE1, C uses ISE2. A and C share "
     "a DHCP server.\n"
     "Site    Normal total    Associated   EAP success   DHCP ACK\n"
     "A        700-1000           90           940          1510\n"
     "B        650-1050          120          1010          1460\n"
     "C       1400-2000          310           760          1690\n"
     "Normal stage maxima in ms (association, authentication, address)\n"
     "A and B   150 / 400 / 600          C   350 / 500 / 1000\n"
     "A global issue opens above 1500 ms. Which two findings should guide the first investigation?",
     ("B reproduces A's authentication-stage anomaly without a global issue.",
      "C exceeds the global trigger with all three stages inside its limits."),
     ("A and C both exceed the address-stage limit on the shared server.",
      "B exceeds the association limit while authentication remains in range.",
      "A exceeds two stage limits and B exceeds one on the same ISE node."),
     "Ziehe aufeinanderfolgende Zeitmarken voneinander ab. Die Authentisierung dauert bei A 850 und bei B "
     "890 ms. Nur A überschreitet dabei auch den globalen Grenzwert. C liegt mit 310, 450 und 930 ms in "
     "allen drei Bereichen. Prüfe zuerst die gemeinsame Authentisierung von A und B."),

    ("X09", "Flexible NetFlow · Export pipeline",
     "Gi1 BLUE and Gi2 RED both export NetFlow v9 to a collector. The collector keys templates by exporter "
     "IP, source ID and template ID. It discards undecodable records. During the test each new flow ages "
     "once and produces one data record.\n"
     "Monitor    Added    Aged    Exporter IP    Source ID    Template\n"
     "BLUE         20       20    192.0.2.7          4           260\n"
     "RED          80       80    192.0.2.7          5           260\n"
     "Collector capture shows all 100 records. Its valid template cache contains only (.7,5,260) and "
     "(.8,4,260). No template arrives during the test. Which two observations are correct?",
     ("The collector can decode 80 records with the existing cache.",
      "Refreshing (.7,4,260) before replay lets the collector decode the Gi1 set."),
     ("A replay after refreshing (.8,4,260) restores 20 missing Gi1 records.",
      "Expiring (.7,5,260) before replay leaves 20 decodable records.",
      "A replay with a shorter BLUE idle timeout yields 100 decodable records."),
     "Nur RED passt in allen drei Schlüsselfeldern. Bei BLUE weicht je nach Cache-Eintrag die Exporter-IP "
     "oder die Source-ID ab. Die Daten erreichen den Empfänger bereits. Prüfe mit dem passenden Template "
     "von .7 für Quelle 4 und einem neuen Gi1-Test."),

    ("X10", "ERSPAN · Source and receiver",
     "A routed ERSPAN receiver must select one stream per test. Each source sends one outer packet per "
     "match. A lossless capture covers two intervals. Local source session numbers and on-wire IDs are "
     "shown separately.\n"
     "Session    Direction   Matches T1/T2\n"
     "17           rx            40/12\n"
     "71           tx             6/12\n"
     "Receiver capture counters\n"
     "Outer source    ERSPAN ID   Start    End T1    End T2\n"
     "192.0.2.7           71        600       640       652\n"
     "192.0.2.7           17        805       811       819\n"
     "192.0.2.8           71        860       900       906\n"
     "192.0.2.8           40        798       804       816\n"
     "Which two receiver filters match the specified source direction in both intervals?",
     ("rx   outer source 192.0.2.7   ERSPAN ID 71",
      "tx   outer source 192.0.2.8   ERSPAN ID 40"),
     ("tx   outer source 192.0.2.7   ERSPAN ID 17",
      "rx   outer source 192.0.2.8   ERSPAN ID 71",
      "rx   outer source 192.0.2.7   ERSPAN ID 17"),
     "Für rx passen zunächst zwei Ströme mit 40 Paketen. Nur .7 mit ID 71 legt danach um 12 zu. Für tx "
     "bleiben von zwei Kandidaten mit sechs Paketen nur .8 und ID 40 übrig. Die lokale Sitzungsnummer ist "
     "kein verlässliches Filterkriterium."),

    ("X11", "Catalyst Center · Change validation",
     "At 10:00 a template sets the access VLAN to 30 on A and B. C is excluded. Catalyst Center groups two "
     "failed probes at 10:04. All clients have authenticated. A RADIUS VLAN assignment overrides the port "
     "default.\n"
     "Port   Audit time   Access VLAN   Live RADIUS VLAN   Trunk   Probe\n"
     "A        09:41          20              20             U1     fail\n"
     "B        10:03          30               -             U1     fail\n"
     "C        10:03          30               -             U2     pass\n"
     "U1 allows 20,30 but STP forwards only 20. U2 allows and forwards both. No other paths exist. The probe "
     "requires VLAN 30. Which two isolated retests would restore a failing probe?",
     ("For B, restore STP forwarding for VLAN 30 on U1.",
      "For A, assign VLAN 30 by reauthorization and steer the probe through U2."),
     ("For A, reapply the access template and move the trunk path to U2.",
      "For B, reauthorize with VLAN 30 and add it to the allowed set on U1.",
      "For A, restore forwarding for both VLANs on U1 and refresh the audit."),
     "Die aktive Zuweisung hält A unabhängig vom alten Audit in VLAN 20. A braucht sowohl VLAN 30 in der "
     "Sitzung als auch einen weiterleitenden Pfad. Bei B fehlt nur die Weiterleitung. VLAN 30 ist auf U1 "
     "bereits erlaubt. C bestätigt den funktionierenden Kontrollpfad über U2."),
]
