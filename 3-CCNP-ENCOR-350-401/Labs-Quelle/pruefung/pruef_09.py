"""Prüfdefinition Lab 09 – NAT und PAT. Texte liest alt_labs aus den Lab-Dateien."""

PAT = r"ip nat inside source list 1 interface GigabitEthernet0/1 overload"

LAB = dict(
    num="09",
    checks=[
        ("R1", "show running-config interface GigabitEthernet0/0", r"ip nat inside"),
        ("R1", "show running-config interface GigabitEthernet0/1", r"ip nat outside"),
        ("R1", "show access-lists 1", r"permit 192\.168\.10\.0"),
        ("R1", "show running-config | include ip nat inside source", PAT),
        ("R1", "show running-config | include ip nat inside source", r"static 172\.16\.0\.10 203\.0\.113\.10"),
    ],
    faults=[
        # Ticket 1: `ip nat inside` fehlt auf Gi0/0.
        dict(probe=("R1", "show running-config interface GigabitEthernet0/0", r"ip nat inside"),
             inject=["interface GigabitEthernet0/0", "no ip nat inside"],
             revert=["interface GigabitEthernet0/0", "ip nat inside"], settle=5),
        # Ticket 2: ACL 1 nennt 192.168.1.0 statt 192.168.10.0.
        dict(probe=("R1", "show access-lists 1", r"permit 192\.168\.10\.0"),
             inject=["no access-list 1", "access-list 1 permit 192.168.1.0 0.0.0.255"],
             revert=["no access-list 1", "access-list 1 permit 192.168.10.0 0.0.0.255"], settle=5),
        # Ticket 3: `overload` fehlt, nur ein Host wird übersetzt.
        dict(probe=("R1", "show running-config | include ip nat inside source", PAT),
             inject=["no ip nat inside source list 1 interface GigabitEthernet0/1 overload",
                     "ip nat pool SINGLE 203.0.113.17 203.0.113.17 netmask 255.255.255.0", "ip nat inside source list 1 pool SINGLE"],
             revert=["no ip nat inside source list 1 pool SINGLE", "no ip nat pool SINGLE",
                     "ip nat inside source list 1 interface GigabitEthernet0/1 overload"], settle=5),
        # Ticket 4: statisches NAT zeigt auf .11 statt .10.
        dict(probe=("R1", "show running-config | include ip nat inside source", r"static 172\.16\.0\.10 203\.0\.113\.10"),
             inject=["no ip nat inside source static 172.16.0.10 203.0.113.10",
                     "ip nat inside source static 172.16.0.11 203.0.113.10"],
             revert=["no ip nat inside source static 172.16.0.11 203.0.113.10",
                     "ip nat inside source static 172.16.0.10 203.0.113.10"], settle=5),
    ],
)
