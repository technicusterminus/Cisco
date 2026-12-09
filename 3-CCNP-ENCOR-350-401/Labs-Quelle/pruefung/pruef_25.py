"""Prüfdefinition Lab 25 – EIGRP klassisch. Titel, Tickets, Weg/Ursache/Fix liest alt_labs aus den Lab-Dateien."""

# Auf R3 darf nur die /22-Summary stehen, nicht zusätzlich die zu kleine /23.
NUR_SUMMARY_22 = r"(?s)\A(?!.*172\.16\.0\.0/23).*172\.16\.0\.0/22"

# R4 im Repair-Lab: Prozess 101 mit receive-only. `stub` setzt die Reparatur je Ticket.
R4_BODY = ["eigrp router-id 10.255.0.4", "network 10.0.24.0 0.0.0.3", "network 10.255.0.4 0.0.0.0",
           "network 192.168.4.0 0.0.0.255", "no auto-summary", "passive-interface default",
           "no passive-interface GigabitEthernet0/0"]

LAB = dict(
    num="25",
    # Teil A: Endzustand. R1 und R2 sehen sich, R1 und R3 ebenso, R2 sieht R4, die Summary und das R4-Netz kommen an.
    checks=[
        ("R1", "show ip eigrp neighbors", r"10\.0\.12\.2\s+Gi0/0"),
        ("R1", "show ip eigrp neighbors", r"10\.0\.13\.2\s+Gi0/1"),
        ("R2", "show ip eigrp neighbors", r"10\.0\.24\.2\s+Gi0/2"),
        ("R3", "show ip route eigrp", r"172\.16\.0\.0/22"),
        ("R2", "show ip route eigrp", r"D\s+192\.168\.4\.0/24"),
    ],
    faults=[
        # Ticket 1: der Schlüssel in der Key-Chain von R2 weicht ab.
        dict(probe=("R1", "show ip eigrp neighbors", r"10\.0\.12\.2\s+Gi0/0"),
             inject=["key chain KC", "key 1", "key-string EigrpKez"],
             revert=["key chain KC", "key 1", "key-string EigrpKey"], settle=30),
        # Ticket 2: andere K-Werte auf R3. Der Direktlink zu R1 bleibt ohne Nachbar.
        dict(probe=("R3", "show ip eigrp neighbors", r"10\.0\.13\.1\s+Gi0/0"),
             inject=["router eigrp 100", "metric weights 0 1 1 1 0 0"],
             revert=["router eigrp 100", "no metric weights"], settle=30),
        # Ticket 3: R4 läuft in AS 101.
        dict(probe=("R2", "show ip eigrp neighbors", r"10\.0\.24\.2\s+Gi0/2"),
             inject=["no router eigrp 100", "router eigrp 101"] + R4_BODY + ["eigrp stub receive-only"],
             revert=["no router eigrp 101", "router eigrp 100"] + R4_BODY + ["eigrp stub receive-only"], settle=40),
        # Ticket 4: Summary-Maske /23 statt /22 auf R1 Gi0/1. Sichtbar erst, wenn R3 Nachbarn hat (Ticket 2).
        dict(probe=("R3", "show ip route eigrp", NUR_SUMMARY_22), needs=[2],
             inject=["interface GigabitEthernet0/1", "no ip summary-address eigrp 100 172.16.0.0 255.255.252.0",
                     "ip summary-address eigrp 100 172.16.0.0 255.255.254.0"],
             revert=["interface GigabitEthernet0/1", "no ip summary-address eigrp 100 172.16.0.0 255.255.254.0",
                     "ip summary-address eigrp 100 172.16.0.0 255.255.252.0"], settle=30),
        # Ticket 5: receive-only auf R4 unterdrückt auch das eigene Netz. Sichtbar erst mit Nachbar (Ticket 3).
        dict(probe=("R2", "show ip route eigrp", r"D\s+192\.168\.4\.0/24"), needs=[3],
             inject=["router eigrp 100", "eigrp stub receive-only"],
             revert=["router eigrp 100", "eigrp stub connected"], settle=30),
        # Ticket 6: Gi0/1 auf R2 ist passiv. Der Nachbar R3 kann erst erscheinen, wenn Ticket 2 gelöst ist.
        dict(probe=("R2", "show ip eigrp neighbors", r"10\.0\.23\.2\s+Gi0/1"), needs=[2],
             inject=["router eigrp 100", "passive-interface GigabitEthernet0/1"],
             revert=["router eigrp 100", "no passive-interface GigabitEthernet0/1"], settle=30),
    ],
)
