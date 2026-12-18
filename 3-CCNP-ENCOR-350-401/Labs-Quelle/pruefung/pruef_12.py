"""Prüfdefinition Lab 12 – Multicast mit PIM Sparse Mode. Texte liest alt_labs aus den Lab-Dateien."""

LAB = dict(
    num="12",
    checks=[
        ("R2", "show ip pim neighbor", r"10\.0\.12\.1"),
        ("R2", "show ip pim neighbor", r"10\.0\.23\.2"),
        ("R2", "show ip pim neighbor", r"10\.0\.24\.2"),
        ("R4", "show ip pim rp mapping", r"RP: 10\.255\.0\.2"),
        # Erst die Ende-zu-Ende-Probe, dann die Tabelle. PIM-Joins sind periodisch.
        ("SRC", "ping 239.1.1.1 repeat 5", r"Reply to request \d+ from 192\.168\.3\.10\b"),
        ("SRC", "ping 239.1.1.1 repeat 5", r"Reply to request \d+ from 192\.168\.4\.10\b"),
        ("R2", "show ip mroute 239.1.1.1", r"\(\*, 239\.1\.1\.1\)"),
    ],
    faults=[
        # Ticket 1: `ip pim sparse-mode` fehlt auf R3 Gi0/0, kein PIM-Nachbar zu R2.
        dict(probe=("R2", "show ip pim neighbor", r"10\.0\.23\.2"),
             inject=["interface GigabitEthernet0/0", "no ip pim sparse-mode"],
             revert=["interface GigabitEthernet0/0", "ip pim sparse-mode"], settle=35),
        # Ticket 2: R4 kennt einen anderen RP (10.255.0.9).
        dict(probe=("R4", "show ip pim rp mapping", r"RP: 10\.255\.0\.2"),
             inject=["no ip pim rp-address 10.255.0.2", "ip pim rp-address 10.255.0.9"],
             revert=["no ip pim rp-address 10.255.0.9", "ip pim rp-address 10.255.0.2"], settle=5),
        # Ticket 3: `ip pim sparse-mode` fehlt am Quellen-LAN von R1 (Gi0/1).
        dict(probe=("R1", "show ip pim interface", r"GigabitEthernet0/1\s+v2/S"),
             inject=["interface GigabitEthernet0/1", "no ip pim sparse-mode"],
             revert=["interface GigabitEthernet0/1", "ip pim sparse-mode"], settle=10),
        # Ticket 4: Multicast-Routing ist auf R2 (dem RP) abgeschaltet.
        dict(probe=("R2", "show running-config | include multicast-routing|ip pim rp-address", r"(?m)^ip multicast-routing"),
             inject=["no ip multicast-routing"], revert=["ip multicast-routing"], settle=150),
    ],
)
