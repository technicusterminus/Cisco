"""Prüfdefinition Lab 23 – Capstone Campus und Edge. Texte liest alt_labs aus den Lab-Dateien."""

ACL_V20 = (r"(?s)10 deny ip 10\.10\.20\.0 0\.0\.0\.255 10\.10\.10\.0 0\.0\.0\.255.*20 permit ip any any")
V20_NEU = ["ip access-list extended V20-IN", "no deny ip 10.10.20.0 0.0.0.255 10.10.10.0 0.0.0.255",
           "no permit ip any any"]

LAB = dict(
    num="23",
    cml_elternports=["R1", "R2"],
    checks=[
        ("SW1", "show etherchannel summary", r"Po1\(SU\)"),
        ("SW1", "show running-config interface GigabitEthernet0/0", r"allowed vlan 10,20"),
        ("R1", "show standby brief", r"Gi0/0\.10\s+10\s+110\s+P\s+Active"),
        ("R1", "show ip route ospf", r"O\*E2\s+0\.0\.0\.0/0"),
        ("EDGE", "show access-lists 1", r"permit 10\.10\.0\.0"),
    ],
    faults=[
        # Ticket 1: VLAN 20 fehlt auf dem Trunk SW1 Gi0/0.
        dict(probe=("SW1", "show running-config interface GigabitEthernet0/0", r"allowed vlan 10,20"),
             inject=["interface GigabitEthernet0/0", "switchport trunk allowed vlan 10"],
             revert=["interface GigabitEthernet0/0", "switchport trunk allowed vlan 10,20"], settle=10),
        # Ticket 2: HSRP-Version 1 auf R2 Gi0/0.10, die Gruppen finden sich nicht. Braucht den Trunk (Ticket 1).
        dict(probe=("R2", "show standby brief", r"Gi0/0\.10\s+10\s+100\s+P\s+Standby"), needs=[1],
             inject=["interface GigabitEthernet0/0.10", "standby version 1"],
             revert=["interface GigabitEthernet0/0.10", "standby version 2"], settle=30),
        # Ticket 3: der Link zu R1 ist auf EDGE passiv (`no passive-interface Gi0/1` fehlt).
        dict(probe=("EDGE", "show running-config | section router ospf", r"no passive-interface GigabitEthernet0/1"),
             inject=["router ospf 1", "passive-interface GigabitEthernet0/1"],
             revert=["router ospf 1", "no passive-interface GigabitEthernet0/1"], settle=40),
        # Ticket 4: ACL 1 für NAT erlaubt nur 10.10.10.0/24.
        dict(probe=("EDGE", "show access-lists 1", r"permit 10\.10\.0\.0"),
             inject=["no access-list 1", "access-list 1 permit 10.10.10.0 0.0.0.255"],
             revert=["no access-list 1", "access-list 1 permit 10.10.0.0 0.0.255.255"], settle=5),
        # Ticket 5: in V20-IN steht `permit ip any any` vor dem `deny`.
        dict(probe=("R1", "show ip access-lists V20-IN", ACL_V20),
             inject=V20_NEU + ["permit ip any any", "deny ip 10.10.20.0 0.0.0.255 10.10.10.0 0.0.0.255"],
             revert=V20_NEU + ["deny ip 10.10.20.0 0.0.0.255 10.10.10.0 0.0.0.255", "permit ip any any"], settle=5),
        # Ticket 6: SW2 hat Priorität 0 und wird Root.
        dict(probe=("SW2", "show running-config | include spanning-tree vlan", r"priority 61440"),
             inject=["spanning-tree vlan 10,20 priority 0"],
             revert=["spanning-tree vlan 10,20 priority 61440"], settle=30),
        # Ticket 7: statisches `on` auf SW2 gegen LACP active auf SW1.
        dict(probe=("SW1", "show etherchannel summary", r"Po1\(SU\)"),
             inject=["interface range GigabitEthernet0/2 - 3", "no channel-group 1 mode passive", "channel-group 1 mode on"],
             revert=["interface range GigabitEthernet0/2 - 3", "no channel-group 1 mode on", "channel-group 1 mode passive", "shutdown", "no shutdown"],
             settle=45),
        # Ticket 8: R2 zeigt auf 10.255.0.33 statt 10.255.0.3.
        dict(probe=("R2", "show running-config | include ntp server", r"(?m)ntp server 10\.255\.0\.3\s*$"),
             inject=["no ntp server 10.255.0.3", "ntp server 10.255.0.33"],
             revert=["no ntp server 10.255.0.33", "ntp server 10.255.0.3"], settle=5),
        # Ticket 9: die vty-Zeilen von R2 erlauben nur Telnet.
        dict(probe=("R2", "show running-config | section line vty", r"transport input ssh"),
             inject=["line vty 0 4", "transport input telnet"],
             revert=["line vty 0 4", "transport input ssh"], settle=5),
        # Ticket 10: `default-information originate` fehlt auf EDGE. Braucht beide OSPF-Nachbarn (Ticket 3).
        dict(probe=("R1", "show ip route ospf", r"O\*E2\s+0\.0\.0\.0/0"), needs=[3],
             inject=["router ospf 1", "no default-information originate"],
             revert=["router ospf 1", "default-information originate"], settle=30),
    ],
)
