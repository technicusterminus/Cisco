"""Architecture and assurance cases with two independent decisions."""

CASES = [
    ("X01", "SD-WAN · Control and forwarding",
     "After an outage, edge A still has IPsec SAs, BFD up and usable cached routes to B.\n"
     "Its sessions to both SD-WAN Controllers are down. Manager remains reachable.\n"
     "B has just advertised a new /24 via OMP. No aggregate, default or alternate routing exists.\n"
     "Which two predictions apply while A retains its old routes?",
     ("A can still forward traffic to the cached prefixes over the existing tunnel.",
      "A lacks a control-plane path to learn the new /24."),
     ("The Manager session supplies the new OMP prefix to A.",
      "BFD supplies the missing prefix once its next interval expires.",
      "Loss of both controller sessions immediately removes all active IPsec SAs."),
     "Der Controller verteilt OMP-Routen. Der bestehende Datenpfad kann während der Haltezeit weiterarbeiten. "
     "BFD prüft den Pfad und der Manager verwaltet die Lösung. Keiner der beiden verteilt die neue Route."),
    ("X02", "SD-Access · Fabric handoff",
     "A user moves from fabric edge E1 to E2 in the same VN. The IP and anycast gateway stay unchanged.\n"
     "E2 sees the host locally. The control-plane node still returns E1 for that IP.\n"
     "Both edge loopbacks are reachable. A traditional campus sends replies through border B.\n"
     "Which two checks isolate stale forwarding before changing the external routing?",
     ("Check the registration of the endpoint from E2 at the control-plane node.",
      "Compare B's endpoint map cache with the locator of E2."),
     ("Check whether the traditional core learned the endpoint's new default gateway via DHCP.",
      "Check whether E2 lost the route to the external campus before refreshing B's endpoint map.",
      "Check whether a different VNI was allocated for the same segment after the move."),
     "Der Rückweg führt vom Border zum registrierten Edge. Eine veraltete Registrierung und ein veralteter "
     "Cache können getrennt auftreten. Beim Umzug im selben Segment bleiben Gateway und VNI erhalten."),
    ("X03", "SSO · Failure domains",
     "One chassis has synchronized supervisors, SSO ready and two power supplies on the same PDU.\n"
     "Both uplinks terminate on one line card. Budget allows one power change and one cabling change.\n"
     "Service must survive a single PDU failure or a single line-card failure. Each PSU can power the chassis.\n"
     "Which two changes together meet the requirement?",
     ("Connect the second power supply to an independent power feed and PDU.",
      "Move one operational uplink to a different line card with equivalent forwarding."),
     ("Move both uplinks to different ports of their existing card.",
      "Enable nonstop forwarding helpers for both routing neighbors.",
      "Plug the second supply into a separate outlet of the existing PDU."),
     "SSO sichert den Supervisorwechsel ab. Eine gemeinsame Stromverteilung und eine gemeinsame Linecard "
     "bleiben einzelne Ausfallpunkte. Für beide braucht es einen getrennten Pfad."),
    ("X04", "SD-WAN · Application-aware routing",
     "Voice objective in both directions is loss <= 1%, latency <= 90 ms and jitter <= 15 ms.\n"
     "Last complete window, loss/latency/jitter\n"
     "            A to B       B to A\n"
     "MPLS        0.1/65/10    0.2/85/19\n"
     "Internet    0.9/88/15    1.1/60/10\n"
     "Both tunnels are up. The policy requires a single common transport for the call.\n"
     "Which two individual measurements prevent a compliant call?",
     ("MPLS jitter from B to A", "Internet loss from B to A"),
     ("Internet jitter from A to B", "MPLS latency from B to A", "Internet latency from A to B"),
     "Die Grenzwerte gelten je Richtung und schließen Gleichheit ein. 19 ms Jitter auf MPLS und "
     "1,1 % Verlust im Internet liegen darüber. Ein intakter Tunnel belegt keine SLA-Erfüllung."),
    ("X05", "Campus · Routed access",
     "A building uses two distribution switches. Every access VLAN is confined to one access switch.\n"
     "A redesign terminates the VLAN gateways on that local switch and replaces both trunks with /31 links.\n"
     "OSPF costs to the core are equal and two paths are supported. Which two acceptance tests fit the design?",
     ("Verify both equal-cost next hops towards the core in the access switch forwarding table.",
      "Verify that losing one routed uplink preserves the local gateway and remote connectivity after convergence."),
     ("Verify that a distribution SVI wins HSRP for each access VLAN.",
      "Verify that spanning tree places one of the routed uplinks in alternate state.",
      "Verify that both /31 interfaces negotiate dynamic trunking after convergence."),
     "Der lokale Switch routet. Zwei gleichwertige Next Hops und der Failover nach Ausfall eines Links "
     "sind die entscheidenden Nachweise. STP und HSRP über die alten Trunks passen hier nicht mehr."),
    ("X06", "SD-WAN · Component roles",
     "Existing sites forward normally and exchange fresh OMP routes. Only new edges fail onboarding.\n"
     "The new edges have correct identity, DNS and time. A firewall log shows their first contact to the\n"
     "configured SD-WAN Validator address being dropped. No controller addresses have been learned.\n"
     "Which two conclusions follow?",
     ("Restore reachability to the Validator to unblock initial orchestration.",
      "Existing Controller sessions can continue distributing routes independently of that first contact."),
     ("Restore OMP directly between each new edge and the Manager.",
      "The working sites prove that all new sites can reach the Validator.",
      "The Validator must be inserted in the packet path between existing sites."),
     "Der Validator unterstützt die Erstaufnahme. Bereits aufgebaute Verbindungen zu den Controllern "
     "erklären die laufenden OMP-Updates und sagen wenig über die Firewall am neuen Standort aus."),
    ("X07", "QoS · Congested link",
     "A 1 Gbit/s port shapes one parent class to 40 Mbit/s. Its child uses the shaped rate as the base.\n"
     "VOICE priority percent 15, VIDEO bandwidth percent 30, class-default fair-queue.\n"
     "Sustained offered loads in Mbit/s are VOICE 9, VIDEO 16 and default 35. All classes are backlogged.\n"
     "Ignore overhead and bursts. Which two interpretations apply during congestion?",
     ("The nominal priority allocation is 6 Mbit/s.", "VIDEO has a 12 Mbit/s guarantee and can use spare capacity."),
     ("VOICE is guaranteed its full offered rate of 9 Mbit/s.", "VIDEO is shaped to a maximum of 12 Mbit/s.",
      "The nominal priority allocation is 150 Mbit/s."),
     "15 % und 30 % beziehen sich hier auf 40 Mbit/s. Die Bandbreitengarantie für Video ist keine "
     "Obergrenze. Die Prioritätsklasse wird bei Überlast auf ihre Zuteilung begrenzt."),
    ("X08", "Catalyst Center · Baseline and evidence",
     "For 12 sites the usual association time is 0.4 to 0.9 s. For a satellite site it is 2.4 to 3.1 s.\n"
     "A global alarm fires above 2 s. Today one local site rises to 1.8 s after a change, while the\n"
     "satellite site stays at 2.6 s. Which two actions best detect deviations and test the change hypothesis?",
     ("Use per-site historical baselines to flag unusual local degradation.",
      "Correlate the local time series with the change log and an unaffected peer site."),
     ("Raise the global threshold to 3.1 s and rely on threshold crossings alone.",
      "Treat the satellite alert as evidence of a regression at that site today.",
      "Use the anomaly score alone to attribute the problem to the last change."),
     "Der lokale Standort weicht von seiner Historie ab, obwohl er die feste Schwelle unterschreitet. "
     "Zeitlicher Vergleich und Kontrollstandort prüfen die Hypothese. Ein Anomaliewert beweist keine Ursache."),
    ("X09", "Flexible NetFlow · Export pipeline",
     "A monitor samples every packet at ingress. An isolated test sends 20 unique new flows.\n"
     "After idle expiry, cache entries added +20, flows aged +20, exporter data records sent +0.\n"
     "Exporter statistics belong to EXP1. The monitor detail lists no exporter. No other monitor uses EXP1.\n"
     "Which two steps address and verify the first broken stage?",
     ("Add EXP1 to the monitor's exporter list.",
      "Repeat the test with new flows, age them out and compare the EXP1 data-record counter."),
     ("Reduce the active timeout until the existing 20 expired records reappear in the cache.",
      "Move observation to egress because the ingress cache did not classify the test.",
      "Use an increase in template packets alone as proof that the flow data was exported."),
     "Die Messung erreicht den Cache und die Einträge altern aus. Es fehlt die Bindung an EXP1. "
     "Ein neuer Zähleranstieg bei Datenrecords belegt den Versand. Der Empfang erfordert noch einen Nachweis am Collector."),
    ("X10", "ERSPAN · Source and receiver",
     "A unidirectional ERSPAN test mirrors packets entering Gi1/0/4. The test increments the source match\n"
     "counter by 40. An IP capture immediately before the receiver sees 40 GRE packets with ERSPAN ID 71.\n"
     "The dedicated receiver session filters for ID 17 and forwards zero packets to the analyzer.\n"
     "Keep the source and routing unchanged. Which two actions establish a working mirror?",
     ("Align the receiver's expected ERSPAN ID with 71.",
      "Repeat the ingress test and compare the new inner frames at the analyzer with the test flow."),
     ("Configure the receiver to select the source interface's local SPAN session number instead of the ERSPAN ID.",
      "Add the mirrored VLAN to a Layer 2 trunk across the routed transport.",
      "Treat receipt of 40 outer GRE packets as proof of successful decapsulation."),
     "Der Transport liefert den Tunnelverkehr bis zum Empfänger. Die ID muss zur Sitzung passen. "
     "Erst die inneren Testframes am Analyseport bestätigen auch die Entkapselung."),
    ("X11", "Catalyst Center · Change validation",
     "A template job reports successful deployment to 18 switches. An AI-assisted issue groups five\n"
     "client failures at one of them. The last inventory snapshot predates the job by 20 minutes.\n"
     "Which two observations best distinguish configuration drift from a shared upstream incident?",
     ("Refresh device state and compare the affected switch's effective configuration with the intended template.",
      "Compare affected and healthy client paths and their time-aligned upstream events."),
     ("Use the pre-job snapshot to determine which commands are currently active.",
      "Treat the issue group as confirmation that all five clients have one root cause.",
      "Use job completion as proof that end-to-end forwarding is correct at all sites."),
     "Der Auftrag meldet die Ausbringung. Ein frischer Ist-Vergleich prüft Abweichungen. "
     "Der Vergleich betroffener und gesunder Pfade hilft bei der Eingrenzung des gemeinsamen Abschnitts."),
]
