"""Prüfdefinition Lab 16 – VXLAN mit statischer Ingress-Replication (NX-OS). Texte liest alt_labs aus den Lab-Dateien."""

VLAN10 = "show running-config vlan 10"
NVE_VNI = ["interface nve1", "member vni 10010", "ingress-replication protocol static"]

LAB = dict(
    num="16",
    # NX-OS: Anmeldung an der Konsole mit dem Laborkonto aus der Startkonfiguration
    konsole_login=("admin", "Lab16Pass_2026", "Lab16Pass_2026"),
    checks=[
        ("LEAF1", "show nve interface", r"State: Up"),
        ("LEAF2", "show nve interface", r"State: Up"),
        ("LEAF2", "show ip route 10.255.0.1", r"ospf-1"),
        ("LEAF2", "show nve vni", r"nve1\s+10010\s"),
        ("LEAF2", VLAN10, r"(?m)vn-segment 10010\s*$"),
    ],
    faults=[
        # Ticket 1: LEAF2 ordnet VLAN 10 der VNI 10011 zu.
        # `show nve vni` zeigt die Member-VNI auch bei falschem Mapping, deshalb liest die Sonde das VLAN selbst.
        dict(probe=("LEAF2", VLAN10, r"(?m)vn-segment 10010\s*$"),
             inject=["vlan 10", "no vn-segment", "vn-segment 10011"],
             revert=["vlan 10", "no vn-segment", "vn-segment 10010"], settle=20),
        # Ticket 2: LEAF1 trägt als Peer 10.255.0.22 statt 10.255.0.2 ein.
        dict(probe=("LEAF1", "show running-config interface nve1", r"(?m)peer-ip 10\.255\.0\.2\s*$"),
             inject=NVE_VNI + ["no peer-ip 10.255.0.2", "peer-ip 10.255.0.22"],
             revert=NVE_VNI + ["no peer-ip 10.255.0.22", "peer-ip 10.255.0.2"], settle=20),
        # Ticket 3: nve1 ist auf LEAF2 administrativ abgeschaltet.
        dict(probe=("LEAF2", "show nve interface", r"State: Up"),
             inject=["interface nve1", "shutdown"], revert=["interface nve1", "no shutdown"], settle=20),
        # Ticket 4: die Loopback 0 von LEAF1 steht nicht in OSPF, die VTEP-Adresse ist nicht erreichbar.
        dict(probe=("LEAF2", "show ip route 10.255.0.1", r"ospf-1"),
             inject=["interface loopback0", "no ip router ospf 1 area 0.0.0.0"],
             revert=["interface loopback0", "ip router ospf 1 area 0.0.0.0"], settle=40),
        # Ticket 5: der Host-Port Eth1/2 von LEAF2 liegt nicht in VLAN 10.
        dict(probe=("LEAF2", "show running-config interface ethernet1/2", r"switchport access vlan 10"),
             inject=["interface Ethernet1/2", "no switchport access vlan"],
             revert=["interface Ethernet1/2", "switchport access vlan 10"], settle=10),
    ],
)
