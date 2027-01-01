"""Architecture and assurance cases with two independent decisions."""

CASES = [
    ("X01", "SD-WAN · OMP and service VPNs",
     "A and B have service VPNs 10 and 20. A lost both controllers at 09:00.\n"
     "09:05  A-B BFD up, IPsec SAs usable, OMP retention active until 09:30\n"
     "A VPN 10   10.1.0.0/16 via B, cached\n"
     "A VPN 20   10.1.4.0/24 via C, cached\n"
     "09:04  B advertised 10.1.4.0/24 in VPN 10 and 10.2.0.0/16 in VPN 20.\n"
     "No leaks, defaults or other routes. Which two lookups on A are correct at 09:05?",
     ("VPN 10 forwards 10.1.4.9 to B on the retained /16.",
      "VPN 20 has no match for 10.2.4.9."),
     ("VPN 10 forwards 10.1.4.9 to C on the retained /24.",
      "VPN 20 forwards 10.1.4.9 to B on the retained /16.",
      "VPN 20 forwards 10.2.4.9 to B on the new /16."),
     "Beide neuen Ankündigungen fehlen auf A. BFD bestätigt den Tunnel, ersetzt aber keine OMP-Sitzung. "
     "Vergleiche die längste passende Route innerhalb jeder VPN. Die /24 über C gilt nur in VPN 20."),

    ("X02", "SD-Access · Endpoint mobility",
     "A host in VN BLUE moves from E1 to E2 at 12:00. Its IP and gateway stay fixed.\n"
     "Border B receives replies from an external server for this host.\n"
     "12:01   E2 local database     host present, RLOC 10.0.0.2\n"
     "12:01   control-plane lookup  host /32 -> 10.0.0.2\n"
     "12:01   B positive map cache  host /32 -> 10.0.0.1 (E1)\n"
     "Both RLOCs are reachable. E1 no longer has the host or a redirect.\n"
     "Which two observations should bracket a successful targeted cache refresh on B?",
     ("Before refresh B sends the reply toward 10.0.0.1 despite the new registration.",
      "After refresh the outer destination changes while the inner destination stays fixed."),
     ("Before refresh B sends the reply toward 10.0.0.2 because registration takes precedence over its cache.",
      "After refresh the outer destination stays fixed while the gateway rewrites the inner destination.",
      "After refresh B needs a new external route for the host before forwarding to E2."),
     "Die neue Registrierung ist schon korrekt. Der Border verwendet noch den alten Locator aus seinem "
     "Cache. Vergleiche im Mitschnitt das äußere Ziel vor und nach dem Refresh. Die innere Zieladresse "
     "bleibt die des Hosts."),

    ("X03", "SSO · Failure domains",
     "A chassis in SSO has two synchronized supervisors. All interfaces have independent upstream peers.\n"
     "PSU-A  PDU1  feed F1    PSU-B  PDU2  feed F1    spare PDU3 on F2\n"
     "Link    Card    Capacity\n"
     "U1      1       10 Gbit/s\n"
     "U2      1       10 Gbit/s\n"
     "U3      2        5 Gbit/s\n"
     "Each PSU can carry the chassis. Traffic splits ideally. Preserve at least 14 Gbit/s after losing any "
     "one feed or any one card. Which two changes together suffice?",
     ("Move PSU-B to PDU3.",
      "Move U2 to an available 10 Gbit/s port on card 3 without changing U3."),
     ("Move PSU-B to a separate circuit on PDU1.",
      "Move U2 to a 10 Gbit/s port on card 2 and upgrade U3 to 10 Gbit/s.",
      "Keep both 10 Gbit/s links on card 1 and upgrade U3 to 10 Gbit/s."),
     "Eine zweite PDU am selben Feed schützt nicht vor Verlust von F1. Bei zwei Karten bleiben nach einem "
     "Ausfall in den angebotenen Designs teils nur 10 Gbit/s. Prüfe jede Karte einzeln, mit drei Karten "
     "bleiben mindestens 15 Gbit/s."),

    ("X04", "SD-WAN · SLA hysteresis",
     "Voice must use one common transport. In each direction loss <= 1%, delay <= 90 ms and jitter <= 15 "
     "ms. A failed window disqualifies a path immediately. Re-entry requires two consecutive good windows. "
     "MPLS is preferred when both qualify.\n"
     "Window   MPLS A>B    MPLS B>A    INET A>B    INET B>A   (loss/delay/jitter)\n"
     "1        .2/65/10    .2/85/19    .9/88/15    .8/60/10\n"
     "2        .2/66/10    .2/88/12    .8/90/14    .9/60/10\n"
     "3        .2/64/12    .2/84/15    .9/88/11   1.1/60/10\n"
     "Both qualify before window 1. Which two decisions apply at window end?",
     ("After window 2, INET remains the only eligible path.",
      "After window 3, MPLS returns as INET loses eligibility."),
     ("After window 1, both paths are ineligible on jitter.",
      "After window 2, MPLS preempts INET on preference.",
      "After window 3, INET remains eligible on average loss."),
     "Ein Wert am Grenzwert ist zulässig. MPLS scheitert im ersten Rückfenster am Jitter und braucht "
     "danach zwei gute Fenster. INET scheitert im dritten an 1,1 % Verlust im Rückweg. Der Mittelwert "
     "beider Richtungen wäre irreführend."),

    ("X05", "Campus · Routed access failover",
     "An access switch now routes locally. Both /31 uplinks have FULL OSPF neighbors.\n"
     "To campus prefix P, same area, intra-area only\n"
     "             access cost     remaining cost advertised by neighbor\n"
     "via D1            10                      30\n"
     "via D2            20                      20\n"
     "Maximum paths 2. CEF hashes per flow. A single test session uses D1 only.\n"
     "Which two observations distinguish expected operation from a missing backup?",
     ("The routing table should contain two next hops at metric 40 before failure.",
      "After loss of D1, P should remain at metric 40 via D2 with the same local gateway."),
     ("The routing table should prefer D1 at metric 10 until failure.",
      "A long single flow should alternate uplinks once both neighbors reach FULL.",
      "After loss of D1, P should remain at metric 20 via D2 with the same local gateway."),
     "Für beide Wege ergibt die Summe 40. Ein einzelner Flow kann auf D1 bleiben. Vergleiche beide Next "
     "Hops in der FIB und prüfe nach einem simulierten Ausfall den unveränderten Gesamtwert über D2."),

    ("X06", "SD-WAN · Control versus transport",
     "Two new sites run in the same service VPN. Both have completed initial authentication and received "
     "the Controller list. East and West share a hub. Assume no route filters.\n"
     "Edge   Manager   Controller DTLS   Hub OMP prefix    Hub BFD\n"
     "East   up        down              absent            down\n"
     "West   up        up                learned           down\n"
     "West transport lookup for the hub public TLOC IP\n"
     "192.0.2.0/24 via Null0\n"
     "0.0.0.0/0 via ISP gateway\n"
     "The public TLOC IP in this lab is 192.0.2.42. Which two checks target the earliest failure supported "
     "by each site's evidence?",
     ("At East, trace the secure control session to a learned Controller address.",
      "At West, verify the specific transport route selected for the hub locator."),
     ("At East, inspect service VPN redistribution before testing the control session.",
      "At West, inspect the service VPN route policy before verifying the transport lookup.",
      "At West, trace the transport default next hop as the selected route for the hub locator."),
     "East hat die Controller-Adressen, aber keine funktionsfähige Steuerverbindung. West kennt das "
     "Dienstpräfix. Die spezifischere Nullroute verwirft den Weg zur Transportadresse. Prüfe deshalb die "
     "Weiterleitung für die genaue Locator-IP."),

    ("X07", "QoS · Congested link",
     "A 1 Gbit/s port shapes a parent to 40 Mbit/s. Its child uses that base.\n"
     "VOICE priority percent 15, VIDEO bandwidth percent 30, default fair-queue.\n"
     "Sustained demand in Mbit/s       VOICE   VIDEO   default\n"
     "Interval A                         9      16      35\n"
     "Interval B                         5      16       8\n"
     "No other policies. Queues have settled in each interval. Ignore bursts and overhead. Which two "
     "outcomes are consistent with this policy?",
     ("A limits priority traffic to 6 Mbit/s with 3 Mbit/s of excess.",
      "B can carry all 16 Mbit/s of video once all three offered loads have settled."),
     ("A guarantees 9 Mbit/s to voice before serving either other class.",
      "A caps video at 10.2 Mbit/s based on the rate remaining after priority.",
      "B limits video to 12 Mbit/s and leaves the remaining capacity idle."),
     "Unter Überlast begrenzt die Prioritätsklasse auf 15 % von 40. Die Videogarantie beträgt 12 Mbit/s "
     "der Elternrate und ist keine Obergrenze. In B liegt die Summe 29 unter 40. Vergleiche Drops und "
     "angebotene Rate in beiden Fenstern."),

    ("X08", "Catalyst Center · Baselines and controls",
     "A global alert fires above 2 s. Baselines below are the normal weekday bands for the same hour. All "
     "sites use the same identity service.\n"
     "Site      Baseline s    09:00   09:10   09:20   Change at 09:05\n"
     "Local A   0.4-0.9        0.6     1.8     1.7    template T\n"
     "Local B   0.4-0.9        0.6     1.7     1.8    none\n"
     "Remote    2.4-3.1        2.7     2.6     2.8    none\n"
     "Which two conclusions follow before deciding whether to roll back T?",
     ("A per-site baseline flags both local sites while the fixed threshold misses them.",
      "The unmodified peer weakens a T-only explanation. Compare authentication-stage timings."),
     ("The fixed threshold identifies Remote as the only site with new degradation.",
      "The rise at A but not at Remote isolates T as the common cause at both local sites.",
      "Using the highest historical upper bound as a global limit would detect both local anomalies."),
     "Der feste Alarm trifft nur Remote, dessen Zeit im normalen Band liegt. Beide lokalen Standorte "
     "weichen ab. Prüfe gemeinsame Dienste und deren Laufzeiten. Das gleichzeitige Verhalten der "
     "Kontrollgruppe schwächt die alleinige Zuordnung zu T."),

    ("X09", "Flexible NetFlow · Export pipeline",
     "Two ingress monitors should feed exporter EXP1. The idle timeout is 10 seconds. Only the test flow "
     "set is new on Gi1. Measurements span 30 seconds after the last packet.\n"
     "Interface   Monitor   Entries added   Aged   Exporter list\n"
     "Gi1         BLUE         +20          +20    EXP2\n"
     "Gi2         RED          +80          +80    EXP1\n"
     "EXP1 sent +80 data records. EXP2 sent +20. Both use UDP 2055 but only EXP1 targets the audit "
     "collector. Retain the existing destinations. Which two steps restore and verify the missing feed?",
     ("Add EXP1 to BLUE while retaining EXP2.",
      "Correlate fresh Gi1 test tuples at the audit collector with BLUE aging counts."),
     ("Change the EXP2 UDP source port to match the EXP1 destination port.",
      "Replace EXP2 with EXP1 on BLUE and compare both collectors after the test.",
      "Use an increase in the global EXP1 record count during concurrent Gi2 traffic as proof of BLUE delivery."),
     "Nur RED erklärt den Zuwachs auf EXP1. BLUE braucht zusätzlich die Bindung an EXP1. Vergleiche "
     "eindeutige neue Gi1-Flows am Empfänger, weil Summenzähler weder den Monitor noch den Empfang "
     "eindeutig belegen."),

    ("X10", "ERSPAN · Source and receiver",
     "A switch receives ERSPAN on a routed link. It requires a matching outer source and ERSPAN ID. Only "
     "the receiver can change. Identify the intended stream by correlating deltas across a test window.\n"
     "Source session 17   Gi1/0/4 rx   matched 820 -> 860\n"
     "Other session  71   Gi1/0/4 tx   matched 105 -> 111\n"
     "Lossless receiver capture          Before   After\n"
     "GRE from 192.0.2.7  ERSPAN ID 71      600     640\n"
     "GRE from 192.0.2.7  ERSPAN ID 17      805     811\n"
     "GRE from 192.0.2.8  ERSPAN ID 71      860     860\n"
     "GRE from 192.0.2.7  ERSPAN ID 40      798     820\n"
     "Each session generates one outer packet per match. The analyzer needs the ingress stream. Which two "
     "settings identify that stream?",
     ("Match the outer source 192.0.2.7.",
      "Match ERSPAN ID 71."),
     ("Match the outer source 192.0.2.8.",
      "Match ERSPAN ID 17.",
      "Match ERSPAN ID 40."),
     "Nur der Strom von .7 mit ID 71 steigt um 40. Der andere Strom von .7 passt mit sechs Frames zur "
     "Gegenrichtung. Vergleiche die inneren Testframes am Analyseport. Die lokale Sitzungsnummer muss "
     "nicht der ERSPAN-ID entsprechen."),

    ("X11", "Catalyst Center · Change validation",
     "A template job finishes at 10:00. An AI-assisted issue groups five clients at 10:04. The VLAN column "
     "is from the last audit, not a live query.\n"
     "Switch    Job       Latest audit   Audited VLAN   Live client probe\n"
     "A         success   09:41          20             fails\n"
     "B         success   10:03          30             fails\n"
     "C         excluded  10:03          30             passes\n"
     "Target VLAN is 30. A and B use uplink U1, C uses U2. Which two tests best distinguish local drift "
     "from a shared forwarding defect?",
     ("Refresh A and compare its effective port configuration with the intended VLAN.",
      "Compare VLAN 30 forwarding and allowed sets on U1 and U2 during matched probes."),
     ("Compare the archived 09:41 access VLAN on A with the 10:03 VLAN on B.",
      "Compare successful deployment task IDs on A and B against C's job history.",
      "Compare the management IP reachability of A and C over a separate management VRF."),
     "Der Audit von A liegt vor dem Auftrag. B hat VLAN 30 bereits und fällt trotzdem aus. Prüfe A erneut "
     "und vergleiche die Uplinks mit einem identischen Test. Das korrelierte Ereignis ist nur ein Hinweis "
     "auf eine gemeinsame Ursache."),
]
