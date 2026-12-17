"""Prüfdefinition Lab 04 – PBR mit IP SLA. Titel, Tickets, Weg/Ursache/Fix liest alt_labs aus den Lab-Dateien."""

# Die PBR-ACL muss H1 (192.168.1.11) treffen, als Host oder als ganzes LAN.
ACL_H1 = r"permit ip (host 192\.168\.1\.11|192\.168\.1\.0 0\.0\.0\.255) any"

LAB = dict(
    num="04",
    # Teil A: Endzustand. H1 geht über ISP2 (R3, 10.0.13.2), H2 weiter über ISP1 (R2, 10.0.12.2).
    checks=[
        ("R1", "show ip interface GigabitEthernet0/0", r"Policy routing is enabled, using route[- ]map PBR(?=\s|$)"),
        ("R1", "show track 1", r"Reachability is Up"),
        ("H1", "traceroute 8.8.8.8", r"10\.0\.13\.2"),
        ("H2", "traceroute 8.8.8.8", r"10\.0\.12\.2"),
    ],
    faults=[
        # Ticket 1: ip policy hängt am WAN-Interface Gi0/1 statt am LAN-Interface Gi0/0.
        dict(probe=("R1", "show ip interface GigabitEthernet0/0", r"Policy routing is enabled, using route[- ]map PBR(?=\s|$)"),
             inject=["interface GigabitEthernet0/0", "no ip policy route-map PBR",
                     "interface GigabitEthernet0/1", "ip policy route-map PBR"],
             revert=["interface GigabitEthernet0/1", "no ip policy route-map PBR",
                     "interface GigabitEthernet0/0", "ip policy route-map PBR"], settle=5),
        # Ticket 2: die ACL nennt .21 statt .11.
        dict(probe=("R1", "show ip access-lists H1-ONLY", ACL_H1),
             inject=["ip access-list extended H1-ONLY", "no permit ip host 192.168.1.11 any",
                     "permit ip host 192.168.1.21 any"],
             revert=["ip access-list extended H1-ONLY", "no permit ip host 192.168.1.21 any",
                     "permit ip host 192.168.1.11 any"], settle=5),
        # Ticket 3: die IP-SLA-Messung wurde nie gestartet, track 1 bleibt Down.
        dict(probe=("R1", "show track 1", r"Reachability is Up"),
             inject=["no ip sla schedule 1"], revert=["ip sla schedule 1 life forever start-time now"], settle=25),
        # Ticket 4: R3 (ISP2) hat keine Default-Route zu R4.
        dict(probe=("R3", "show ip route 0.0.0.0", r"(?s)Known via.*10\.0\.34\.2"),
             inject=["no ip route 0.0.0.0 0.0.0.0 10.0.34.2"], revert=["ip route 0.0.0.0 0.0.0.0 10.0.34.2"], settle=5),
    ],
)
