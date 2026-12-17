"""Prüfdefinition Lab 30 – Capstone Routing-Troubleshooting (BGP, OSPF, EIGRP). Texte liest alt_labs aus den Lab-Dateien."""

LAB = dict(
    num="30",
    checks=[
        ("R1", "show ip bgp neighbors 198.51.100.2", r"BGP state = Established"),
        ("R2", "show ip route ospf", r"O\*E2\s+0\.0\.0\.0/0"),
        ("R2", "show ip ospf neighbor", r"(?m)^\s*\S+\s+\d+\s+FULL/\S+\s+\S+\s+10\.0\.23\.2\s"),
        ("R1", "show ip route ospf", r"(?:O E2\s+172\.20\.4\.0/24\b|172\.20\.0\.0/24 is subnetted,[^\n]*\n\s*O E2\s+172\.20\.4\.0\s+\[)"),
        ("R4", "show ip route eigrp", r"D EX\s+10\.0\.12\.0/30"),
        ("R4", "show ip route 0.0.0.0", r"(?m)(?:\bvia |^\s*\* )10\.0\.24\.1\b"),
    ],
    faults=[
        # Ticket 1: falsche Remote-AS (65010) zum ISP auf R1.
        dict(probe=("R1", "show ip bgp neighbors 198.51.100.2", r"BGP state = Established"),
             inject=["router bgp 65001", "neighbor 198.51.100.2 remote-as 65010"],
             revert=["router bgp 65001", "neighbor 198.51.100.2 remote-as 65000"], settle=60),
        # Ticket 2: `default-information originate` fehlt in OSPF auf R1. Braucht die Default aus BGP (Ticket 1).
        dict(probe=("R2", "show ip route ospf", r"O\*E2\s+0\.0\.0\.0/0"), needs=[1],
             inject=["router ospf 1", "no default-information originate"],
             revert=["router ospf 1", "default-information originate"], settle=30),
        # Ticket 3: `area 1 stub` fehlt auf R2 (R3 hat es).
        dict(probe=("R2", "show ip ospf neighbor", r"(?m)^\s*\S+\s+\d+\s+FULL/\S+\s+\S+\s+10\.0\.23\.2\s"),
             inject=["router ospf 1", "no area 1 stub"], revert=["router ospf 1", "area 1 stub"], settle=50),
        # Ticket 4: AS 101 statt 100 beim Einspeisen von EIGRP in OSPF auf R2.
        dict(probe=("R1", "show ip route ospf", r"(?:O E2\s+172\.20\.4\.0/24\b|172\.20\.0\.0/24 is subnetted,[^\n]*\n\s*O E2\s+172\.20\.4\.0\s+\[)"),
             inject=["router ospf 1", "no redistribute eigrp 100", "redistribute eigrp 101 subnets"],
             revert=["router ospf 1", "no redistribute eigrp 101", "redistribute eigrp 100 subnets"], settle=30),
        # Ticket 5: Seed-Metrik fehlt beim Einspeisen von OSPF in EIGRP auf R2.
        dict(probe=("R4", "show ip route eigrp", r"D EX\s+10\.0\.12\.0/30"),
             inject=["router eigrp 100", "no redistribute ospf 1", "redistribute ospf 1"],
             revert=["router eigrp 100", "no redistribute ospf 1", "redistribute ospf 1 metric 10000 100 255 1 1500"],
             settle=30),
        # Ticket 6: die Default-Route auf R4 zeigt auf Loopback10 statt auf 10.0.24.1.
        dict(probe=("R4", "show ip route 0.0.0.0", r"(?m)(?:\bvia |^\s*\* )10\.0\.24\.1\b"),
             inject=["no ip route 0.0.0.0 0.0.0.0 10.0.24.1", "ip route 0.0.0.0 0.0.0.0 Loopback10"],
             revert=["no ip route 0.0.0.0 0.0.0.0 Loopback10", "ip route 0.0.0.0 0.0.0.0 10.0.24.1"], settle=10),
        # Ticket 7: das network-Statement für 192.168.3.0/24 fehlt auf R3.
        dict(probe=("R3", "show ip ospf interface brief", r"Lo10\s+1\s+1\s"),
             inject=["router ospf 1", "no network 192.168.3.0 0.0.0.255 area 1"],
             revert=["router ospf 1", "network 192.168.3.0 0.0.0.255 area 1"], settle=20),
        # Ticket 8: die Rückroute zu 10.0.0.0/8 auf dem ISP zeigt auf .5 statt .1.
        dict(probe=("ISP", "show ip route 10.0.0.0", r"(?m)(?:\bvia |^\s*\* )198\.51\.100\.1\b"),
             inject=["no ip route 10.0.0.0 255.0.0.0 198.51.100.1", "ip route 10.0.0.0 255.0.0.0 198.51.100.5"],
             revert=["no ip route 10.0.0.0 255.0.0.0 198.51.100.5", "ip route 10.0.0.0 255.0.0.0 198.51.100.1"],
             settle=10),
    ],
)
