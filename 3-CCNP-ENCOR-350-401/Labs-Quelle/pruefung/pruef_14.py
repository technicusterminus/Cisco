"""Prüfdefinition Lab 14 – GRE und IPsec. Texte liest alt_labs aus den Lab-Dateien."""

OSPF_SEC = "show running-config | section router ospf"
# Die Underlay-Adresse darf nicht in OSPF stehen, sonst läuft der Tunnel in rekursives Routing.
OHNE_UNDERLAY = r"(?s)\A(?!.*network 203\.0\.113\.0).*router ospf"

LAB = dict(
    num="14",
    checks=[
        ("CE1", "show crypto isakmp sa", r"QM_IDLE"),
        ("CE1", "show ip ospf neighbor", r"2\.2\.2\.2\s+\d+\s+FULL"),
        ("CE2", "show ip ospf neighbor", r"1\.1\.1\.1\s+\d+\s+FULL"),
        ("CE1", "show running-config interface Tunnel0", r"tunnel protection ipsec profile PROF"),
    ],
    faults=[
        # Ticket 1: der Pre-Shared-Key auf CE2 weicht ab.
        dict(probe=("CE2", "show running-config | include crypto isakmp key", r"key CiscoLab123 address 198\.51\.100\.1"),
             inject=["no crypto isakmp key CiscoLab123 address 198.51.100.1",
                     "crypto isakmp key CiscoLab999 address 198.51.100.1", "do clear crypto sa"],
             revert=["no crypto isakmp key CiscoLab999 address 198.51.100.1",
                     "crypto isakmp key CiscoLab123 address 198.51.100.1", "do clear crypto sa"], settle=100),
        # Ticket 2: das Transform-Set auf CE1 nutzt AES-128 statt AES-256.
        dict(probe=("CE1", "show running-config | include transform-set TS", r"transform-set TS esp-aes 256"),
             inject=["do clear crypto sa", "crypto ipsec transform-set TS esp-aes esp-sha256-hmac", "mode transport"],
             revert=["do clear crypto sa", "crypto ipsec transform-set TS esp-aes 256 esp-sha256-hmac", "mode transport"],
             settle=100),
        # Ticket 3: die Tunnel-Destination auf CE1 zeigt auf 203.0.113.11 statt .1.
        dict(probe=("CE1", "show running-config interface Tunnel0", r"(?m)tunnel destination 203\.0\.113\.1\s*$"),
             inject=["interface Tunnel0", "tunnel destination 203.0.113.11"],
             revert=["interface Tunnel0", "tunnel destination 203.0.113.1"], settle=100),
        # Ticket 4: das network-Statement für das Tunnelnetz fehlt in OSPF auf CE2.
        dict(probe=("CE2", OSPF_SEC, r"network 172\.16\.0\.0 0\.0\.0\.3 area 0"),
             inject=["router ospf 1", "no network 172.16.0.0 0.0.0.3 area 0"],
             revert=["router ospf 1", "network 172.16.0.0 0.0.0.3 area 0"], settle=100),
        # Ticket 5: die Underlay-Adresse steht in OSPF, der Tunnel läuft in rekursives Routing.
        dict(probe=("CE2", OSPF_SEC, OHNE_UNDERLAY),
             inject=["router ospf 1", "network 203.0.113.0 0.0.0.3 area 0"],
             revert=["router ospf 1", "no network 203.0.113.0 0.0.0.3 area 0"], settle=30),
    ],
)

LAB["diagnose"] = [(node, cmd) for node in ['CE1', 'CE2'] for cmd in ['show crypto isakmp policy', 'show crypto ipsec profile', 'show interfaces Tunnel0', 'show crypto ipsec sa', 'show ip route']]
