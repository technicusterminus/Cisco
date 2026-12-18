"""Prüfdefinition Lab 10 – ACL und CoPP. Texte liest alt_labs aus den Lab-Dateien."""

# OUTSIDE-IN darf nicht mit einem `deny ip any any` an Stelle 5 beginnen.
OUTSIDE_OK = r"(?s)\A(?!.*\n\s*5 deny ip any any).*10 permit icmp any any echo-reply.*\n\s*50 deny ip any any log\b"

LAB = dict(
    num="10",
    checks=[
        ("R1", "show ip access-lists OUTSIDE-IN", OUTSIDE_OK),
        ("R1", "show running-config interface GigabitEthernet0/2", r"ip access-group DMZ-IN in"),
        ("R1", "show ip access-lists ICMP-ACL", r"permit icmp any any"),
        ("R1", "show ip access-lists MGMT", r"permit 192\.168\.10\.0"),
        ("R1", "show policy-map control-plane", r"Class-map: CM-ICMP"),
    ],
    faults=[
        # Ticket 1: ein `deny ip any any` an Stelle 5 sperrt alles vor den permit-Zeilen.
        dict(probe=("R1", "show ip access-lists OUTSIDE-IN", OUTSIDE_OK),
             inject=["ip access-list extended OUTSIDE-IN", "no 50", "5 deny ip any any log"],
             revert=["ip access-list extended OUTSIDE-IN", "no 5", "50 deny ip any any log"], settle=5),
        # Ticket 2: DMZ-IN hängt in Richtung `out` statt `in`.
        dict(probe=("R1", "show running-config interface GigabitEthernet0/2", r"ip access-group DMZ-IN in"),
             inject=["interface GigabitEthernet0/2", "no ip access-group DMZ-IN in", "ip access-group DMZ-IN out"],
             revert=["interface GigabitEthernet0/2", "no ip access-group DMZ-IN out", "ip access-group DMZ-IN in"],
             settle=5),
        # Ticket 3: ICMP-ACL matcht udp statt icmp, CM-ICMP trifft nie.
        dict(probe=("R1", "show ip access-lists ICMP-ACL", r"permit icmp any any"),
             inject=["ip access-list extended ICMP-ACL", "no permit icmp any any", "permit udp any any"],
             revert=["ip access-list extended ICMP-ACL", "no permit udp any any", "permit icmp any any"], settle=5),
        # Ticket 4: MGMT erlaubt 192.168.1.0 statt 192.168.10.0.
        dict(probe=("R1", "show ip access-lists MGMT", r"permit 192\.168\.10\.0"),
             inject=["ip access-list standard MGMT", "no permit 192.168.10.0 0.0.0.255", "permit 192.168.1.0 0.0.0.255"],
             revert=["ip access-list standard MGMT", "no permit 192.168.1.0 0.0.0.255", "permit 192.168.10.0 0.0.0.255"],
             settle=5),
        # Ticket 5: die Policy COPP ist nicht an die Control-Plane gebunden.
        dict(probe=("R1", "show running-config | section control-plane", r"service-policy input COPP"),
             inject=["control-plane", "no service-policy input COPP"],
             revert=["control-plane", "service-policy input COPP"], settle=5),
    ],
)
