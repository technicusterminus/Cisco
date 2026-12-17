"""Prüfdefinition Lab 31 – MST-Regionen und PVST-Interoperabilität. Texte liest alt_labs aus den Lab-Dateien."""

# LEG1 darf für VLAN 10 nicht Root sein.
LEG1_KEIN_ROOT = r"(?s)\A(?!.*This bridge is the root).*VLAN0010"
AS1_GI00 = "show running-config interface GigabitEthernet0/0"

LAB = dict(
    num="31",
    checks=[
        ("AS2", "show spanning-tree mst configuration", r"Revision\s+1\b"),
        ("DS1", "show spanning-tree mst 1", r"This bridge is the root|Root\s+this switch for MST1\b"),
        ("DS2", "show spanning-tree mst 2", r"This bridge is the root|Root\s+this switch for MST2\b"),
        ("LEG1", "show spanning-tree vlan 10", LEG1_KEIN_ROOT),
    ],
    faults=[
        # Ticket 1: Revision 2 auf AS2, AS2 bildet eine eigene Region.
        dict(probe=("AS2", "show spanning-tree mst configuration", r"Revision\s+1\b"),
             inject=["spanning-tree mst configuration", "revision 2"],
             revert=["spanning-tree mst configuration", "revision 1"], settle=20),
        # Ticket 2: Priorität für Instanz 2 fehlt auf DS2, DS1 bleibt Root.
        dict(probe=("DS2", "show spanning-tree mst 2", r"This bridge is the root|Root\s+this switch for MST2\b"),
             inject=["no spanning-tree mst 2 priority"], revert=["spanning-tree mst 2 priority 4096"], settle=25),
        # Ticket 3: Kosten 200000 für Instanz 1 an AS1 Gi0/0 lenken VLAN 10 über den Umweg.
        dict(probe=("AS1", AS1_GI00, r"(?s)\A(?!.*mst 1 cost).*interface GigabitEthernet0/0"),
             inject=["interface GigabitEthernet0/0", "spanning-tree mst 1 cost 200000"],
             revert=["interface GigabitEthernet0/0", "no spanning-tree mst 1 cost"], settle=25),
        # Ticket 4: LEG1 hat Priorität 0 für VLAN 10 und wird Root.
        dict(probe=("LEG1", "show spanning-tree vlan 10", LEG1_KEIN_ROOT),
             inject=["spanning-tree vlan 10 priority 0"], revert=["no spanning-tree vlan 10 priority"], settle=40),
    ],
)
