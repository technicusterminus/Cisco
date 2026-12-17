"""Prüfdefinition Lab 27 – Redistribution OSPF/EIGRP mit Tags und Filtern.
Titel, Tickets, Weg/Ursache/Fix liest alt_labs aus den Lab-Dateien."""

# Der Filter E2O auf R3 muss auf Tag 1 reagieren (Rückkopplung verhindern).
TAG_FILTER = r"Match clauses:\s+tag 1\b"

LAB = dict(
    num="27",
    # Teil A: Endzustand. Beide Domänen sehen sich, 10.4.1.0/24 bleibt lokal.
    checks=[
        ("R1", "show ip ospf neighbor", r"10\.255\.0\.2\s+\d+\s+FULL"),
        ("R1", "show ip ospf neighbor", r"10\.255\.0\.3\s+\d+\s+FULL"),
        ("R4", "show ip eigrp neighbors", r"10\.0\.24\.1\s+Gi0/0"),
        ("R4", "show ip eigrp neighbors", r"10\.0\.34\.1\s+Gi0/1"),
        ("R1", "show ip route ospf", r"O E2\s+10\.4\.0\.0/24"),
        ("R4", "show ip route eigrp", r"D EX\s+10\.1\.0\.0/24"),
        ("R1", "show ip route ospf", r"10\.4\.1\.0", False),
    ],
    faults=[
        # Ticket 1: beim Einspeisen von OSPF in EIGRP fehlt die Seed-Metrik, die Routen bleiben unendlich.
        dict(probe=("R4", "show ip eigrp topology 10.1.0.0/24", r"(?m)^\s*(?:via )?10\.0\.24\.1 \("),
             inject=["router eigrp 100", "no redistribute ospf 1", "redistribute ospf 1 route-map O2E"],
             revert=["router eigrp 100", "redistribute ospf 1 metric 10000 100 255 1 1500 route-map O2E"], settle=30),
        # Ticket 2: `subnets` fehlt beim Einspeisen von EIGRP in OSPF auf R3. Braucht die Adjazenzen (5, 6).
        dict(probe=("R1", "show ip ospf database external 10.4.0.0 adv-router 10.255.0.3",
                    r"Advertising Router: 10\.255\.0\.3"), needs=[5, 6],
             inject=["router ospf 1", "no redistribute eigrp 100", "redistribute eigrp 100 route-map E2O"],
             revert=["router ospf 1", "redistribute eigrp 100 subnets route-map E2O"], settle=30),
        # Ticket 3: E2O auf R3 prüft Tag 9 statt Tag 1.
        dict(probe=("R3", "show route-map E2O", TAG_FILTER),
             inject=["route-map E2O deny 10", "no match tag 1", "match tag 9"],
             revert=["route-map E2O deny 10", "no match tag 9", "match tag 1"], settle=5),
        # Ticket 4: die Prefix-Liste auf R2 nennt 10.4.2.0/24 statt 10.4.1.0/24.
        dict(probe=("R2", "show ip prefix-list LOCAL-ONLY", r"permit 10\.4\.1\.0/24"),
             inject=["no ip prefix-list LOCAL-ONLY seq 5 permit 10.4.1.0/24", "ip prefix-list LOCAL-ONLY seq 5 permit 10.4.2.0/24"],
             revert=["no ip prefix-list LOCAL-ONLY seq 5 permit 10.4.2.0/24", "ip prefix-list LOCAL-ONLY seq 5 permit 10.4.1.0/24"],
             settle=5),
        # Ticket 5: der Link R3-R4 fehlt im EIGRP-Prozess von R4.
        dict(probe=("R4", "show ip eigrp neighbors", r"10\.0\.34\.1\s+Gi0/1"),
             inject=["router eigrp 100", "no network 10.0.34.0 0.0.0.3"],
             revert=["router eigrp 100", "network 10.0.34.0 0.0.0.3"], settle=30),
        # Ticket 6: der Link R1-R3 liegt auf R3 in Area 1, auf R1 in Area 0.
        dict(probe=("R1", "show ip ospf neighbor", r"10\.255\.0\.3\s+\d+\s+FULL"),
             inject=["router ospf 1", "no network 10.0.13.0 0.0.0.3 area 0", "network 10.0.13.0 0.0.0.3 area 1"],
             revert=["router ospf 1", "no network 10.0.13.0 0.0.0.3 area 1", "network 10.0.13.0 0.0.0.3 area 0"],
             settle=50),
    ],
)
