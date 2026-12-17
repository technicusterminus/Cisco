"""Prüfdefinition Lab 13 – VRF-Lite. Texte liest alt_labs aus den Lab-Dateien."""

LAB = dict(
    num="13", cml_elternports=["R1", "R2"], cml_parent_port="0/2",
    checks=[
        ("R1", "show running-config interface GigabitEthernet0/1", r"vrf forwarding BLUE"),
        ("R2", "show running-config interface GigabitEthernet0/2.200", r"encapsulation dot1Q 200\b"),
        ("R1", "show ip route vrf RED ospf", r"192\.168\.2\.0"),
        ("R1", "show ip route vrf BLUE ospf", r"192\.168\.2\.0"),
    ],
    faults=[
        # Ticket 1: Gi0/1 auf R1 liegt in RED statt BLUE (Adresse überlappt mit Gi0/0).
        dict(probe=("R1", "show running-config interface GigabitEthernet0/1", r"vrf forwarding BLUE"),
             inject=["interface GigabitEthernet0/1", "vrf forwarding RED"],
             revert=["interface GigabitEthernet0/1", "vrf forwarding BLUE",
                     "ip address 10.1.1.1 255.255.255.252", "no shutdown"], settle=40),
        # Ticket 2: Subinterface .200 auf R2 erwartet Tag 201.
        dict(probe=("R2", "show running-config interface GigabitEthernet0/2.200", r"encapsulation dot1Q 200\b"),
             inject=["interface GigabitEthernet0/2.200", "encapsulation dot1Q 201"],
             revert=["interface GigabitEthernet0/2.200", "encapsulation dot1Q 200"], settle=20),
        # Ticket 3: das network-Statement für den CB2-Link fehlt in OSPF 2 (VRF BLUE) auf R2.
        dict(probe=("R2", "show running-config | section router ospf 2", r"network 10\.2\.2\.0 0\.0\.0\.3 area 0"),
             inject=["router ospf 2 vrf BLUE", "no network 10.2.2.0 0.0.0.3 area 0"],
             revert=["router ospf 2 vrf BLUE", "network 10.2.2.0 0.0.0.3 area 0"], settle=40),
        # Ticket 4: CR2 kündigt 192.168.22.0/24 statt 192.168.2.0/24 an.
        dict(probe=("CR2", "show running-config | section router ospf", r"network 192\.168\.2\.0 0\.0\.0\.255 area 0"),
             inject=["router ospf 1", "no network 192.168.2.0 0.0.0.255 area 0",
                     "network 192.168.22.0 0.0.0.255 area 0"],
             revert=["router ospf 1", "no network 192.168.22.0 0.0.0.255 area 0",
                     "network 192.168.2.0 0.0.0.255 area 0"], settle=40),
    ],
)

LAB["diagnose"] = [(node, cmd) for node in ['R1', 'R2'] for cmd in ['show ip ospf neighbor', 'show ip interface brief', 'show vrf']]
