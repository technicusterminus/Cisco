"""Prüfdefinition Lab 06 – STP/MST und Schutzfunktionen. Texte liest alt_labs aus den Lab-Dateien."""

LAB = dict(
    num="06",
    checks=[
        ("SW4", "show spanning-tree mst configuration", r"Name\s+\[ENCOR\]"),
        ("SW1", "show spanning-tree mst 1", r"This bridge is the root|Root\s+this switch for MST1\b"),
        ("SW2", "show spanning-tree mst 2", r"This bridge is the root|Root\s+this switch for MST2\b"),
        ("SW3", "show run interface GigabitEthernet1/1", r"spanning-tree bpduguard enable"),
    ],
    faults=[
        # Ticket 1: Region-Name auf SW4 weicht ab (Gross-/Kleinschreibung).
        dict(probe=("SW4", "show spanning-tree mst configuration", r"Name\s+\[ENCOR\]"),
             inject=["spanning-tree mst configuration", "name Encor"],
             revert=["spanning-tree mst configuration", "name ENCOR"], settle=15),
        # Ticket 2: Priorität für Instanz 2 fehlt auf SW2, SW1 bleibt Root.
        dict(probe=("SW2", "show spanning-tree mst 2", r"This bridge is the root|Root\s+this switch for MST2\b"),
             inject=["no spanning-tree mst 2 priority"],
             revert=["spanning-tree mst 2 priority 4096"], settle=25),
        # Ticket 3: BPDU Guard fehlt am Edge-Port Gi1/1 von SW3.
        dict(probe=("SW3", "show run interface GigabitEthernet1/1", r"spanning-tree bpduguard enable"),
             inject=["interface GigabitEthernet1/1", "no spanning-tree bpduguard enable"],
             revert=["interface GigabitEthernet1/1", "spanning-tree bpduguard enable"], settle=5),
    ],
)
