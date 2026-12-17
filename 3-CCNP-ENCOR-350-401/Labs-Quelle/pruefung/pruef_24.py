"""Prüfdefinition Lab 24 – Capstone WAN und Overlay (BGP, GRE, IPsec, OSPF, VRF). Texte liest alt_labs aus den Lab-Dateien."""

TUN = "show running-config interface Tunnel0"
OSPF_SEC = "show running-config | section router ospf"

LAB = dict(
    num="24",
    checks=[
        ("R1", "show ip bgp neighbors 198.51.100.2", r"BGP state = Established"),
        ("R1", "show ip bgp", r"203\.0\.113\.0/30"),
        ("R1", "show crypto isakmp sa", r"QM_IDLE"),
        ("R1", "show ip ospf neighbor", r"\d+\.\d+\.\d+\.\d+\s+\d+\s+FULL"),
        ("R1", "show ip route ospf", r"192\.168\.2\.0(?:/24)?\s+\["),
    ],
    faults=[
        # Ticket 1: falsche Remote-AS (65010) zum ISP auf R1.
        dict(probe=("R1", "show ip bgp neighbors 198.51.100.2", r"BGP state = Established"),
             inject=["router bgp 65001", "neighbor 198.51.100.2 remote-as 65010"],
             revert=["router bgp 65001", "neighbor 198.51.100.2 remote-as 65000"], settle=150),
        # Ticket 2: das network-Statement für das Transportnetz fehlt auf R2. Braucht die BGP-Session von R1 (Ticket 1).
        dict(probe=("R1", "show ip bgp", r"203\.0\.113\.0/30"), needs=[1],
             inject=["router bgp 65002", "no network 203.0.113.0 mask 255.255.255.252"],
             revert=["router bgp 65002", "network 203.0.113.0 mask 255.255.255.252"], settle=45),
        # Ticket 3: die Prefix-Liste FROM-R1 auf dem ISP nennt 198.51.100.4/30 statt .0/30.
        dict(probe=("ISP", "show ip prefix-list FROM-R1", r"permit 198\.51\.100\.0/30"),
             inject=["no ip prefix-list FROM-R1 seq 5 permit 198.51.100.0/30", "ip prefix-list FROM-R1 seq 5 permit 198.51.100.4/30"],
             revert=["no ip prefix-list FROM-R1 seq 5 permit 198.51.100.4/30", "ip prefix-list FROM-R1 seq 5 permit 198.51.100.0/30"],
             settle=30),
        # Ticket 4: die Tunnel-Destination auf R1 zeigt auf 203.0.113.2 statt .1.
        dict(probe=("R1", TUN, r"(?m)tunnel destination 203\.0\.113\.1\s*$"),
             inject=["interface Tunnel0", "tunnel destination 203.0.113.2"],
             revert=["interface Tunnel0", "tunnel destination 203.0.113.1"], settle=40),
        # Ticket 5: der Pre-Shared-Key auf R2 weicht ab.
        dict(probe=("R2", "show running-config | include crypto isakmp key", r"key LabKey123 address 198\.51\.100\.1"),
             inject=["no crypto isakmp key LabKey123 address 198.51.100.1",
                     "crypto isakmp key LabKey321 address 198.51.100.1", "do clear crypto sa"],
             revert=["no crypto isakmp key LabKey321 address 198.51.100.1",
                     "crypto isakmp key LabKey123 address 198.51.100.1", "do clear crypto sa"], settle=40),
        # Ticket 6: `ip mtu 1400` fehlt auf R2 Tunnel0, OSPF bleibt in EXSTART.
        dict(probe=("R2", TUN, r"ip mtu 1400"),
             inject=["interface Tunnel0", "no ip mtu"], revert=["interface Tunnel0", "ip mtu 1400"], settle=40),
        # Ticket 7: der OSPF-MD5-Schlüssel auf R2 Tunnel0 heisst OspfKey2.
        dict(probe=("R2", TUN, r"(?m)md5 OspfKey\s*$"),
             inject=["interface Tunnel0", "ip ospf message-digest-key 1 md5 OspfKey2"],
             revert=["interface Tunnel0", "ip ospf message-digest-key 1 md5 OspfKey"], settle=40),
        # Ticket 8: das network-Statement für 192.168.2.0/24 fehlt in OSPF auf R2.
        dict(probe=("R2", OSPF_SEC, r"network 192\.168\.2\.0 0\.0\.0\.255 area 0"),
             inject=["router ospf 1", "no network 192.168.2.0 0.0.0.255 area 0"],
             revert=["router ospf 1", "network 192.168.2.0 0.0.0.255 area 0"], settle=30),
        # Ticket 9: `ip vrf forwarding GUEST` fehlt auf R1 Gi0/2, das Gastnetz liegt in der globalen Tabelle.
        dict(probe=("R1", "show running-config interface GigabitEthernet0/2", r"ip vrf forwarding GUEST"),
             inject=["interface GigabitEthernet0/2", "no ip vrf forwarding GUEST",
                     "ip address 192.168.3.1 255.255.255.0"],
             revert=["interface GigabitEthernet0/2", "ip vrf forwarding GUEST",
                     "ip address 192.168.3.1 255.255.255.0", "no shutdown"], settle=10),
    ],
)

LAB["diagnose"] = [(node, cmd) for node in ['R1', 'R2'] for cmd in ['show ip route', 'show crypto isakmp sa', 'show crypto ipsec sa', 'show running-config interface Tunnel0']]
