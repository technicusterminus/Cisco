"""Prüfdefinition Lab 28 – OSPF Area-Typen, Summarisierung, Authentifizierung.
Titel, Tickets, Weg/Ursache/Fix liest alt_labs aus den Lab-Dateien."""

LAB = dict(
    num="28",
    # Teil A: Endzustand. Alle Nachbarn FULL, R3 (Totally Stubby) hat keine O-IA-Routen ausser Default, Summary + extern da.
    checks=[
        ("R1", "show ip ospf neighbor", r"10\.255\.0\.2\s+\d+\s+FULL"),
        ("R2", "show ip ospf neighbor", r"(?m)^\s*\S+\s+\d+\s+FULL/\S+\s+\S+\s+10\.0\.23\.2\s"),
        ("R2", "show ip ospf neighbor", r"10\.255\.0\.4\s+\d+\s+FULL"),
        ("R1", "show ip route ospf", r"O IA\s+192\.168\.0\.0/22"),
        ("R1", "show ip route ospf", r"(?:O N2\s+172\.31\.0\.0/24\b|172\.31\.0\.0/24 is subnetted,[^\n]*\n\s*O N2\s+172\.31\.0\.0\s+\[)|(?:O E2\s+172\.31\.0\.0/24\b|172\.31\.0\.0/24 is subnetted,[^\n]*\n\s*O E2\s+172\.31\.0\.0\s+\[)"),
        ("R3", "show ip route ospf", r"O IA\s+10\.1\.0\.0", False),
    ],
    faults=[
        # Ticket 1: `area 1 stub` fehlt auf R3 (E-Bit passt nicht).
        dict(probe=("R2", "show ip ospf neighbor", r"(?m)^\s*\S+\s+\d+\s+FULL/\S+\s+\S+\s+10\.0\.23\.2\s"),
             inject=["router ospf 1", "no area 1 stub"],
             revert=["router ospf 1", "area 1 stub"], settle=50),
        # Ticket 2: area range /24 statt /22.
        dict(probe=("R1", "show ip route ospf", r"O IA\s+192\.168\.0\.0/22"), needs=[1, 3],
             inject=["router ospf 1", "no area 1 range 192.168.0.0 255.255.252.0",
                     "area 1 range 192.168.0.0 255.255.255.0"],
             revert=["router ospf 1", "no area 1 range 192.168.0.0 255.255.255.0",
                     "area 1 range 192.168.0.0 255.255.252.0"], settle=30),
        # Ticket 3: MD5-Passwort auf R1 weicht ab.
        dict(probe=("R1", "show ip ospf neighbor", r"10\.255\.0\.2\s+\d+\s+FULL"),
             inject=["interface GigabitEthernet0/0", "ip ospf message-digest-key 1 md5 OspfKez"],
             revert=["interface GigabitEthernet0/0", "ip ospf message-digest-key 1 md5 OspfKey"], settle=50),
        # Ticket 4: Redistribute static fehlt auf R4.
        dict(probe=("R2", "show ip route ospf", r"(?:O N2\s+172\.31\.0\.0/24\b|172\.31\.0\.0/24 is subnetted,[^\n]*\n\s*O N2\s+172\.31\.0\.0\s+\[)"), needs=[5],
             inject=["router ospf 1", "no redistribute static"],
             revert=["router ospf 1", "no redistribute static", "redistribute static subnets"], settle=30),
        # Ticket 5: Gi0/0 auf R4 ist passiv.
        dict(probe=("R2", "show ip ospf neighbor", r"10\.255\.0\.4\s+\d+\s+FULL"),
             inject=["router ospf 1", "passive-interface GigabitEthernet0/0"],
             revert=["router ospf 1", "no passive-interface GigabitEthernet0/0"], settle=50),
        # Ticket 6: `no-summary` fehlt auf dem ABR, R3 bekommt weiter O-IA-Routen.
        dict(probe=("R3", "show ip route ospf", r"O IA\s+10\.1\.0\.0/24", False), needs=[1, 3],
             inject=["router ospf 1", "area 1 stub"],
             revert=["router ospf 1", "area 1 stub no-summary"], settle=40),
    ],
)
