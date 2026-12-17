"""Prüfdefinition Lab 26 – iBGP mit Route Reflector, Local Preference und Communities.
Titel, Tickets, Weg/Ursache/Fix liest alt_labs aus den Lab-Dateien."""

ESTAB = r"BGP state = Established"
# R1 hat den eBGP-Pfad von R2 mit erreichbarem Next Hop (10.255.0.2) als Best Path.
PFAD_VON_R2 = r"(?s)10\.255\.0\.2 \(metric \d+\).*internal, best"
# Auf R2 hat der Pfad über ISP1 Local Preference 200.
LP200_ISP1 = r"(?s)65100\s+192\.0\.2\.2.*?localpref 200"

LAB = dict(
    num="26",
    # Teil A: Endzustand. Alle iBGP- und eBGP-Sitzungen stehen, die Policy wirkt, Communities kommen bis R3.
    checks=[
        ("R1", "show ip bgp neighbors 10.255.0.2", ESTAB),
        ("R1", "show ip bgp neighbors 10.255.0.3", ESTAB),
        ("R3", "show ip bgp neighbors 192.0.2.6", ESTAB),
        ("R1", "show ip bgp 198.51.100.0", PFAD_VON_R2),
        ("R2", "show ip bgp 203.0.113.0", LP200_ISP1),
        ("R3", "show ip bgp community 65001:100", r"(?<![\d.])198\.51\.100\.0(?:/24)?(?=\s|$)"),
    ],
    faults=[
        # Ticket 1: `update-source Loopback0` fehlt auf R1 und R3. Die iBGP-Sitzung R1-R3 bleibt unten.
        dict(probe=("R1", "show ip bgp neighbors 10.255.0.3", ESTAB),
             inject=["router bgp 65001", "no neighbor 10.255.0.3 update-source Loopback0"],
             revert=["router bgp 65001", "neighbor 10.255.0.3 update-source Loopback0"],
             auch=[("R3", ["router bgp 65001", "neighbor 10.255.0.1 update-source Loopback0"],
                    ["router bgp 65001", "no neighbor 10.255.0.1 update-source Loopback0"])], settle=70),
        # Ticket 2: `next-hop-self` fehlt auf R2 Richtung R1. Sichtbar erst, wenn die Sitzung R1-R2 steht (Ticket 6).
        dict(probe=("R1", "show ip bgp 198.51.100.0", PFAD_VON_R2), needs=[6],
             inject=["router bgp 65001", "no neighbor 10.255.0.1 next-hop-self", "do clear ip bgp 10.255.0.1 soft out"],
             revert=["router bgp 65001", "neighbor 10.255.0.1 next-hop-self", "do clear ip bgp 10.255.0.1 soft out"],
             settle=40),
        # Ticket 3: Local Preference 50 statt 200 in der Route-Map ISP1-IN.
        dict(probe=("R2", "show ip bgp 203.0.113.0", LP200_ISP1),
             inject=["route-map ISP1-IN permit 10", "set local-preference 50", "do clear ip bgp 192.0.2.2 soft in"],
             revert=["route-map ISP1-IN permit 10", "set local-preference 200", "do clear ip bgp 192.0.2.2 soft in"],
             settle=30),
        # Ticket 4: R1 sendet keine Communities an R3. Der Weg bis dahin muss stehen (Tickets 1, 2, 6).
        dict(probe=("R3", "show ip bgp community 65001:100", r"(?<![\d.])198\.51\.100\.0(?:/24)?(?=\s|$)"), needs=[1, 2, 6],
             inject=["router bgp 65001", "no neighbor 10.255.0.3 send-community", "do clear ip bgp 10.255.0.3 soft out"],
             revert=["router bgp 65001", "neighbor 10.255.0.3 send-community", "do clear ip bgp 10.255.0.3 soft out"],
             settle=40),
        # Ticket 5: falsche Remote-AS für ISP2 auf R3.
        dict(probe=("R3", "show ip bgp neighbors 192.0.2.6", ESTAB),
             inject=["router bgp 65001", "neighbor 192.0.2.6 remote-as 65201"],
             revert=["router bgp 65001", "neighbor 192.0.2.6 remote-as 65200"], settle=60),
        # Ticket 6: Die OSPF-Wildcard auf R2 erfasst die Loopback 10.255.0.2 nicht.
        dict(probe=("R1", "show ip route 10.255.0.2", r'Known via "ospf'),
             inject=["router ospf 1", "no network 10.0.0.0 0.255.255.255 area 0", "network 10.0.0.0 0.0.255.255 area 0"],
             revert=["router ospf 1", "no network 10.0.0.0 0.0.255.255 area 0", "network 10.0.0.0 0.255.255.255 area 0"],
             settle=40),
    ],
)
