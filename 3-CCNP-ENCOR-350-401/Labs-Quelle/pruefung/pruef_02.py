"""Prüfdefinition Lab 02 – EIGRP (Named Mode) und OSPFv3. Titel, Tickets, Weg/Ursache/Fix liest alt_labs aus den Lab-Dateien."""

AF = "address-family ipv4 unicast autonomous-system "


def r2_eigrp(asn):
    """Die EIGRP-Konfiguration von R2 im Repair-Lab (Ticket 3 ist darin noch eingebaut: Gi0/1 ohne `no passive-interface`)."""
    return ["router eigrp LAB", AF + asn, "eigrp router-id 2.2.2.2",
            "af-interface default", "passive-interface", "exit-af-interface",
            "af-interface GigabitEthernet0/0", "no passive-interface", "authentication mode hmac-sha-256 0 LabKey123",
            "exit-af-interface",
            "af-interface GigabitEthernet0/1", "authentication mode hmac-sha-256 0 LabKey123", "exit-af-interface",
            "network 2.2.2.2 0.0.0.0", "network 10.0.12.0 0.0.0.3", "network 10.0.23.0 0.0.0.3", "exit-address-family"]


def gi01_r1(passwort):
    return ["router eigrp LAB", AF + "100", "af-interface GigabitEthernet0/1",
            f"authentication mode hmac-sha-256 0 {passwort}", "exit-af-interface", "exit-address-family"]


LAB = dict(
    num="02",
    # Teil A: Endzustand nach den Schritten 1 bis 5 und 7.
    checks=[
        ("R1", "show ip eigrp neighbors", r"10\.0\.12\.2\s+Gi0/0"),
        ("R1", "show ip eigrp neighbors", r"10\.0\.13\.2\s+Gi0/1"),
        ("R1", "show ip route eigrp", r"D\s+10\.3\.0\.0/22"),
        ("R3", "show ip route eigrp", r"10\.3\.0\.0/22 is a summary"),
        ("R1", "show ip eigrp interfaces detail GigabitEthernet0/1", r"(?i)hmac-sha-256"),
        ("R1", "show ospfv3 neighbor", r"2\.2\.2\.2\s+\d+\s+FULL"),
        ("R1", "show ospfv3 neighbor", r"3\.3\.3\.3\s+\d+\s+FULL"),
    ],
    faults=[
        # Ticket 1: R2 läuft in AS 101. Ohne gleiche AS gibt es keinen Nachbarn.
        dict(probe=("R2", "show ip eigrp neighbors", r"10\.0\.12\.1\s+Gi0/0"),
             inject=r2_eigrp("101")[:1] + ["no " + AF + "100"] + r2_eigrp("101")[1:],
             revert=r2_eigrp("100")[:1] + ["no " + AF + "101"] + r2_eigrp("100")[1:], settle=40),
        # Ticket 2: anderes HMAC-Passwort auf R1 Gi0/1. Der Direktlink R1-R3 bleibt ohne Nachbarn.
        dict(probe=("R1", "show ip eigrp neighbors", r"10\.0\.13\.2\s+Gi0/1"),
             inject=gi01_r1("FalschesPW"), revert=gi01_r1("LabKey123"), settle=40),
        # Ticket 3: Gi0/1 auf R2 bleibt passiv. Sichtbar erst, wenn Ticket 1 gelöst ist.
        dict(probe=("R2", "show ip eigrp neighbors", r"10\.0\.23\.2\s+Gi0/1"),
             inject=["router eigrp LAB", AF + "100", "af-interface GigabitEthernet0/1", "passive-interface",
                     "exit-af-interface", "exit-address-family"],
             revert=["router eigrp LAB", AF + "100", "af-interface GigabitEthernet0/1", "no passive-interface",
                     "exit-af-interface", "exit-address-family"], settle=40),
        # Ticket 4: Area-Mismatch bei OSPFv3 auf dem Link R2-R3.
        dict(probe=("R2", "show ospfv3 neighbor", r"3\.3\.3\.3\s+\d+\s+FULL"),
             inject=["interface GigabitEthernet0/1", "ospfv3 1 ipv6 area 1"],
             revert=["interface GigabitEthernet0/1", "ospfv3 1 ipv6 area 0"], settle=50),
    ],
)
