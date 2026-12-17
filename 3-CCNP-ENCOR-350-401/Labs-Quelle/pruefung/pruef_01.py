"""Prüfdefinition Lab 01 – OSPFv2 Multi-Area. Titel, Tickets, Weg/Ursache/Fix liest alt_labs aus den Lab-Dateien."""

LAB = dict(
    num="01",
    # Teil A: Endzustand nach den Schritten 1 bis 5 und 7 (Rolle der Nodes siehe README).
    checks=[
        ("R1", "show ip ospf neighbor", r"2\.2\.2\.2\s+\d+\s+FULL"),
        ("R1", "show ip ospf interface GigabitEthernet0/0", r"(?i)authentication enabled"),
        ("R2", "show ip ospf neighbor", r"3\.3\.3\.3\s+\d+\s+FULL/\s*DR\s"),
        ("R2", "show ip ospf neighbor", r"4\.4\.4\.4\s+\d+\s+FULL/\s*BDR\s"),
        ("R1", "show ip route ospf", r"O IA\s+10\.1\.16\.0/22"),
        ("R1", "show ip route ospf", r"O E1\s+198\.51\.100\.0/24"),
    ],
    faults=[
        # Ticket 1: Schlüssel der Key-Chain auf R1 weicht ab. Ohne Nachbar zu R2 gibt es keine Area-0-Verbindung.
        dict(probe=("R1", "show ip ospf neighbor", r"2\.2\.2\.2\s+\d+\s+FULL"),
             inject=["key chain OSPFKEY", "key 1", "key-string LabKey999"],
             revert=["key chain OSPFKEY", "key 1", "key-string LabKey123"], settle=30),
        # Ticket 2: R3 ist passiv auf Gi0/0 und sendet keine Hellos.
        dict(probe=("R2", "show ip ospf neighbor", r"3\.3\.3\.3\s+\d+\s+FULL"),
             inject=["router ospf 1", "passive-interface GigabitEthernet0/0"],
             revert=["router ospf 1", "no passive-interface GigabitEthernet0/0"], settle=60),
        # Ticket 3: area range beschreibt das falsche Netz. Sichtbar erst, wenn Ticket 1 und 2 gelöst sind.
        dict(probe=("R1", "show ip route ospf", r"O IA\s+10\.1\.16\.0/22"),
             inject=["router ospf 1", "no area 1 range 10.1.16.0 255.255.252.0", "area 1 range 10.1.20.0 255.255.252.0"],
             revert=["router ospf 1", "no area 1 range 10.1.20.0 255.255.252.0", "area 1 range 10.1.16.0 255.255.252.0"],
             settle=15),
        # Ticket 4: Hello-Intervall auf R4 weicht ab.
        dict(probe=("R2", "show ip ospf neighbor", r"4\.4\.4\.4\s+\d+\s+FULL"),
             inject=["interface GigabitEthernet0/0", "ip ospf hello-interval 5"],
             # R3 muss zuerst DR werden. Eine höhere Priorität verdrängt keinen aktiven DR.
             vorlauf=50,
             revert=["interface GigabitEthernet0/0", "shutdown", "no ip ospf hello-interval", "no shutdown"], settle=60),
    ],
)
