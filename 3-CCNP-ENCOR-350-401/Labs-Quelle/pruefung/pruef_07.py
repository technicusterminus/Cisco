"""Prüfdefinition Lab 07 – FHRP (HSRP, VRRP, GLBP). Texte liest alt_labs aus den Lab-Dateien."""

HSRP_VIP = r"(?m)standby 10 ip 10\.10\.10\.1\s*$"

LAB = dict(
    num="07",
    cml_elternports=["R1", "R2"],
    checks=[
        ("R1", "show standby brief", r"Gi0/0\.10\s+10\s+110\s+P\s+Active"),
        ("R2", "show standby brief", r"Gi0/0\.10\s+10\s+100\s+P\s+Standby"),
        ("R2", "show vrrp brief", r"Gi0/0\.20\s+20\s+110.*Master"),
        ("R1", "show vrrp brief", r"Gi0/0\.20\s+20\s+100.*Backup"),
    ],
    faults=[
        # Ticket 1: virtuelle IP der HSRP-Gruppe 10 weicht auf R2 ab.
        dict(probe=("R2", "show run interface GigabitEthernet0/0.10", HSRP_VIP),
             inject=["interface GigabitEthernet0/0.10", "standby 10 ip 10.10.10.10"],
             revert=["interface GigabitEthernet0/0.10", "standby 10 ip 10.10.10.1"], settle=15),
        # Ticket 2: Tracking-Decrement 5 senkt die Priorität nicht unter R2.
        dict(probe=("R1", "show run interface GigabitEthernet0/0.10", r"standby 10 track 1 decrement 20"),
             inject=["interface GigabitEthernet0/0.10", "standby 10 track 1 decrement 5"],
             revert=["interface GigabitEthernet0/0.10", "standby 10 track 1 decrement 20"], settle=5),
        # Ticket 3: VRRP-Gruppe 21 statt 20 auf R2.
        dict(probe=("R2", "show run interface GigabitEthernet0/0.20", r"vrrp 20 ip 10\.10\.20\.1"),
             inject=["interface GigabitEthernet0/0.20", "no vrrp 20 ip 10.10.20.1", "vrrp 21 ip 10.10.20.1"],
             revert=["interface GigabitEthernet0/0.20", "no vrrp 21 ip 10.10.20.1", "vrrp 20 ip 10.10.20.1",
                     "vrrp 20 priority 110"], settle=20),
        # Ticket 4: `standby 10 preempt` fehlt auf R1.
        dict(probe=("R1", "show run interface GigabitEthernet0/0.10", r"standby 10 preempt"),
             inject=["interface GigabitEthernet0/0.10", "no standby 10 preempt"],
             revert=["interface GigabitEthernet0/0.10", "standby 10 preempt"], settle=5),
    ],
)
