"""Prüfdefinition Lab 19 – Programmierbarkeit (RESTCONF, NETCONF) und EEM. Texte liest alt_labs aus den Lab-Dateien."""

LAB = dict(
    num="19", konsole_login=("admin", "Lab#2026!", "Lab#2026!"),
    checks=[
        ("CSR1", "show running-config | include ip http", r"ip http authentication local"),
        ("CSR1", "show running-config | include restconf|netconf-yang", r"(?m)^netconf-yang\s*$"),
        ("CSR1", "show running-config | include ip http", r"(?m)^ip http secure-server"),
        ("CSR1", "show running-config | section event manager applet LINKFLAP", r"GigabitEthernet2, changed state"),
        ("CSR1", "show track 1", r"Reachability is Up"),
    ],
    faults=[
        # Ticket 1: Die HTTP-Methode gehört zu CSR1. Den Clientvergleich 401/200 separat ausführen.
        dict(node="CSR1", probe=("CSR1", "show running-config | include ip http", r"ip http authentication local"),
             inject=["no ip http authentication local"], revert=["ip http authentication local"], settle=10),
        # Ticket 2: NETCONF-YANG ist abgeschaltet.
        dict(probe=("CSR1", "show running-config | include restconf|netconf-yang", r"(?m)^netconf-yang\s*$"),
             inject=["no netconf-yang"], revert=["netconf-yang"], settle=30),
        # Ticket 3: der HTTPS-Server ist abgeschaltet.
        dict(probe=("CSR1", "show running-config | include ip http", r"(?m)^ip http secure-server"),
             inject=["no ip http secure-server"], revert=["ip http secure-server"], settle=20),
        # Ticket 4: das Syslog-Muster im EEM-Applet nennt `Gi2` statt `GigabitEthernet2`.
        dict(probe=("CSR1", "show running-config | section event manager applet LINKFLAP",
                    r"GigabitEthernet2, changed state"),
             inject=["event manager applet LINKFLAP", 'event syslog pattern "Interface Gi2, changed state"'],
             revert=["event manager applet LINKFLAP", 'event syslog pattern "Interface GigabitEthernet2, changed state"'],
             settle=5),
        # Ticket 5: R2 hat die Default-Route zu einem falschen Next Hop, IP SLA zu 2.2.2.2 schlägt fehl.
        dict(probe=("CSR1", "show track 1", r"Reachability is Up"),
             inject=["no ip route 0.0.0.0 0.0.0.0 10.0.12.1", "ip route 0.0.0.0 0.0.0.0 10.0.12.11"],
             revert=["no ip route 0.0.0.0 0.0.0.0 10.0.12.11", "ip route 0.0.0.0 0.0.0.0 10.0.12.1"], settle=40),
    ],
)
