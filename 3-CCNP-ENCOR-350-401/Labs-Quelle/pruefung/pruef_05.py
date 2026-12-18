"""Prüfdefinition Lab 05 – VLAN, Trunk, EtherChannel. Texte liest alt_labs aus den Lab-Dateien."""

TRUNK = ["switchport trunk encapsulation dot1q", "switchport mode trunk", "switchport trunk native vlan 99",
         "switchport trunk allowed vlan 10,20"]
PING_OK = r"Success rate is (100|[2-9]\d) percent"

LAB = dict(
    num="05",
    cml_elternports=["R1"],
    checks=[
        ("SW1", "show etherchannel summary", r"Po1\(SU\)"),
        ("SW1", "show etherchannel summary", r"Po2\(SU\)"),
        ("SW3", "show run interface Port-channel2", r"allowed vlan 10,20"),
        ("H1", "ping 10.10.10.1 repeat 5", PING_OK),
        ("H2", "ping 10.10.20.1 repeat 5", PING_OK),
        ("H3", "ping 10.10.10.1 repeat 5", PING_OK),
    ],
    faults=[
        # Ticket 1: statisches `on` gegen LACP. Der Channel kommt nicht hoch.
        dict(probe=("SW1", "show etherchannel summary", r"Po1\(SU\)"),
             inject=["interface range GigabitEthernet0/0 - 1", "no channel-group 1 mode passive", "channel-group 1 mode on"],
             revert=["interface range GigabitEthernet0/0 - 1", "no channel-group 1 mode on", "channel-group 1 mode passive",
                     "shutdown", "no shutdown"],
             # Nach `on` gegen LACP können Ports und Port-Channel suspendiert oder err-disabled bleiben.
             auch=[("SW1", ["interface range GigabitEthernet0/0 - 1", "shutdown", "no shutdown"],
                    ["interface range GigabitEthernet0/0 - 1", "shutdown", "no shutdown"])],
             settle=60),
        # Ticket 2: VLAN 20 fehlt in der Allowed-Liste von Po2 auf SW3.
        dict(probe=("SW3", "show run interface Port-channel2", r"allowed vlan 10,20"),
             inject=["interface Port-channel2", "switchport trunk allowed vlan 10"],
             revert=["interface Port-channel2", "switchport trunk allowed vlan 10,20"], settle=5),
        # Ticket 3: das Subinterface .20 erwartet Tag 21.
        dict(probe=("R1", "show run interface GigabitEthernet0/0.20", r"encapsulation dot1Q 20\b"),
             inject=["interface GigabitEthernet0/0.20", "encapsulation dot1Q 21"],
             revert=["interface GigabitEthernet0/0.20", "encapsulation dot1Q 20"], settle=5),
        # Ticket 4: der Access-Port von H3 liegt in VLAN 20 statt 10.
        dict(probe=("SW3", "show interfaces GigabitEthernet1/1 switchport", r"Access Mode VLAN: 10 "),
             inject=["interface GigabitEthernet1/1", "switchport access vlan 20"],
             revert=["interface GigabitEthernet1/1", "switchport access vlan 10"], settle=5),
        # Ticket 5: der Port zu R1 steht auf `dynamic auto`, ein Router spricht kein DTP.
        dict(probe=("SW1", "show interfaces GigabitEthernet1/0 switchport", r"Operational Mode: trunk"),
             # Beim Wechsel vom festen Trunk zuerst den bisherigen Betriebszustand auflösen.
             inject=["interface GigabitEthernet1/0", "no switchport nonegotiate",
                     "switchport mode access", "switchport mode dynamic auto"],
             revert=["interface GigabitEthernet1/0", "switchport mode trunk", "switchport nonegotiate"], settle=10),
        # Ticket 6: Gi0/3 liegt in Channel-Gruppe 3 statt 2, Po2 bündelt nur noch Gi0/2.
        dict(probe=("SW1", "show etherchannel summary", r"(?m)^\s*2\s+Po2\(SU\)\s+PAgP\s+(?:Gi0/2\(P\)\s+Gi0/3\(P\)|Gi0/3\(P\)\s+Gi0/2\(P\))"),
             inject=["interface GigabitEthernet0/3", "no channel-group 2 mode desirable", "channel-group 3 mode desirable"],
             revert=["interface range GigabitEthernet0/2 - 3", "shutdown", "exit",
                     "interface GigabitEthernet0/3", "no channel-group 3 mode desirable"] + TRUNK
                    + ["channel-group 2 mode desirable", "exit", "no interface Port-channel3",
                       "interface range GigabitEthernet0/2 - 3", "no shutdown"],
             # Nach dem Gruppenwechsel kann auch das bisherige Mitglied Gi0/2 down bleiben.
             auch=[("SW3", ["interface range GigabitEthernet0/0 - 1", "shutdown", "no shutdown"],
                    ["interface GigabitEthernet0/1", "shutdown", "no shutdown"])],
             settle=60),
    ],
)
