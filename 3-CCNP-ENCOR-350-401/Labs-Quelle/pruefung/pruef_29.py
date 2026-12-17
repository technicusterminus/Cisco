"""Prüfdefinition Lab 29 – PBR nach Quelle und Anwendung. Texte liest alt_labs aus den Lab-Dateien."""

# Sequenz 10 muss auf Provider B (10.0.13.2) zeigen, ohne in Sequenz 20 hinüberzulesen.
SEQ10_HOP = r"(?s)permit, sequence 10(?:(?!sequence 20).)*?ip next-hop 10\.0\.13\.2"

LAB = dict(
    num="29",
    checks=[
        ("R1", "show ip policy", r"(?:Gi|GigabitEthernet)0/2\s+PBR\b"),
        ("R1", "show ip access-lists H2-ONLY", r"permit ip host 10\.1\.0\.12 any"),
        ("R1", "show route-map PBR", SEQ10_HOP),
        ("R3", "show ip route 192.0.2.44", r"(?m)(?:\bvia |^\s*\* )10\.0\.34\.2\b"),
        ("H2", "traceroute 192.0.2.44 numeric", r"10\.0\.13\.2"),
    ],
    faults=[
        # Ticket 1: die Policy hängt nicht mehr an R1 Gi0/2.
        dict(probe=("R1", "show ip policy", r"(?:Gi|GigabitEthernet)0/2\s+PBR\b"),
             inject=["interface GigabitEthernet0/2", "no ip policy route-map PBR"],
             revert=["interface GigabitEthernet0/2", "ip policy route-map PBR"], settle=5),
        # Ticket 2: die ACL nennt .21 statt .12.
        dict(probe=("R1", "show ip access-lists H2-ONLY", r"permit ip host 10\.1\.0\.12 any"),
             inject=["ip access-list extended H2-ONLY", "no permit ip host 10.1.0.12 any",
                     "permit ip host 10.1.0.21 any"],
             revert=["ip access-list extended H2-ONLY", "no permit ip host 10.1.0.21 any",
                     "permit ip host 10.1.0.12 any"], settle=5),
        # Ticket 3: der Next Hop in Sequenz 10 ist 10.0.31.2. Verdeckt, solange die Sequenz `deny` ist (Ticket 4).
        dict(probe=("R1", "show route-map PBR", SEQ10_HOP), needs=[4], nicht_mit=[4],
             inject=["route-map PBR permit 10", "no set ip next-hop 10.0.13.2", "set ip next-hop 10.0.31.2"],
             revert=["route-map PBR permit 10", "no set ip next-hop 10.0.31.2", "set ip next-hop 10.0.13.2"], settle=5),
        # Ticket 4: Sequenz 10 steht auf `deny`, der Verkehr wird normal geroutet.
        dict(probe=("R1", "show route-map PBR", r"route-map PBR, permit, sequence 10"),
             inject=["no route-map PBR permit 10", "route-map PBR deny 10", "match ip address H2-ONLY"],
             revert=["no route-map PBR deny 10", "route-map PBR permit 10", "match ip address H2-ONLY",
                     "set ip next-hop 10.0.13.2"], settle=5),
        # Ticket 5: R3 hat keine Route zum Server 192.0.2.44.
        dict(probe=("R3", "show ip route 192.0.2.44", r"(?m)(?:\bvia |^\s*\* )10\.0\.34\.2\b"),
             inject=["no ip route 192.0.2.44 255.255.255.255 10.0.34.2"],
             revert=["ip route 192.0.2.44 255.255.255.255 10.0.34.2"], settle=5),
    ],
)
