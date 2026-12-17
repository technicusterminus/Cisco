"""Prüfdefinition Lab 03 – eBGP Dual-Homing und Policy. Titel, Tickets, Weg/Ursache/Fix liest alt_labs aus den Lab-Dateien."""

# Ausgangsfilter zu einem Peer, gleich in welcher Form (Route-Map, Prefix-List, Filter-List).
AUSGANGSFILTER = (r"(?i)(route map for outgoing advertisements is|outgoing update (prefix|network) filter list is"
                  r"|filter-list outgoing is|outbound path policy)")
# Lokale Präferenz 200 auf dem Pfad über ISP-A (AS 65010), gleich wie sie gesetzt wurde.
LP200_ISPA = r"(?s)65010 65100\s+10\.12\.0\.2.*?localpref 200"

LAB = dict(
    num="03",
    # Teil A: Endzustand nach dem Aufbau mit Policy.
    checks=[
        ("R1", "show ip bgp neighbors 10.12.0.2", r"BGP state = Established"),
        ("R1", "show ip bgp neighbors 10.13.0.2", r"BGP state = Established"),
        ("R3", "show ip bgp", r"(?<![\d.])203\.0\.113\.0(?:/24)?(?=\s|$)"),
        ("R3", "show ip bgp", r"(?<![\d.])198\.51\.100\.0(?:/24)?(?=\s|$)"),
        ("R1", "show ip bgp 198.51.100.0", LP200_ISPA),
        ("R1", "show ip bgp neighbors 10.12.0.2", AUSGANGSFILTER),
    ],
    faults=[
        # Ticket 1: falsche Remote-AS auf R1. Die Session zu ISP-A bleibt in Idle/Active.
        dict(probe=("R1", "show ip bgp neighbors 10.12.0.2", r"BGP state = Established"),
             inject=["router bgp 65001", "neighbor 10.12.0.2 remote-as 65011"],
             revert=["router bgp 65001", "neighbor 10.12.0.2 remote-as 65010"], settle=60),
        # Ticket 2: Eingangs-Route-Map fehlt am Peer. Sichtbar erst, wenn Session (1) und Präfix (4) da sind.
        dict(probe=("R1", "show ip bgp 198.51.100.0", LP200_ISPA), needs=[1, 4],
             inject=["router bgp 65001", "no neighbor 10.12.0.2 route-map FROM-ISPA in", "do clear ip bgp 10.12.0.2 soft in"],
             revert=["router bgp 65001", "neighbor 10.12.0.2 route-map FROM-ISPA in", "do clear ip bgp 10.12.0.2 soft in"],
             settle=20),
        # Ticket 3: Ausgangsfilter zu ISP-A fehlt. Geprüft wird die Bindung am Peer, denn das Leck selbst
        # zeigt sich nur, wenn der ISP-B-Pfad gewinnt (siehe Ticket-Text, R2-R4-Link getrennt).
        dict(probe=("R1", "show ip bgp neighbors 10.12.0.2", AUSGANGSFILTER),
             inject=["router bgp 65001", "no neighbor 10.12.0.2 route-map TO-ISPA out", "do clear ip bgp 10.12.0.2 soft out"],
             revert=["router bgp 65001", "neighbor 10.12.0.2 route-map TO-ISPA out", "do clear ip bgp 10.12.0.2 soft out"],
             settle=20),
        # Ticket 4: network-Statement auf R4 mit Maske /25, die Route in der RIB ist /24.
        dict(probe=("R3", "show ip bgp", r"(?<![\d.])198\.51\.100\.0(?:/24)?(?=\s|$)"),
             inject=["router bgp 65100", "no network 198.51.100.0 mask 255.255.255.0",
                     "network 198.51.100.0 mask 255.255.255.128"],
             revert=["router bgp 65100", "no network 198.51.100.0 mask 255.255.255.128",
                     "network 198.51.100.0 mask 255.255.255.0"], settle=60),
        # Ticket 5: Null0-Anker auf R1 mit /25 statt /24. R1 kündigt 203.0.113.0/24 nicht an.
        dict(probe=("R3", "show ip bgp", r"(?<![\d.])203\.0\.113\.0(?:/24)?(?=\s|$)"),
             inject=["no ip route 203.0.113.0 255.255.255.0 Null0", "ip route 203.0.113.0 255.255.255.128 Null0"],
             revert=["no ip route 203.0.113.0 255.255.255.128 Null0", "ip route 203.0.113.0 255.255.255.0 Null0"],
             settle=60),
    ],
)
