"""Prüfdefinition Lab 08 – NTP, Syslog, SNMP. Texte liest alt_labs aus den Lab-Dateien.
NTP braucht Minuten zum Synchronisieren, darum die langen settle-Zeiten."""

SYNC = r"Clock is synchronized"

LAB = dict(
    num="08", ntp_kette=("R1", "R2", "R3"),
    checks=[
        ("R1", "show ntp status", SYNC),
        ("R2", "show ntp status", SYNC),
        ("R3", "show ntp status", SYNC),
        ("R2", "show ntp associations detail", r"(?m)^10\.0\.12\.1 configured, (?:ipv4, )?authenticated, (?!insane|invalid).*"),
        ("R1", "show snmp user", r"User name: monitor"),
    ],
    faults=[
        # Ticket 1: `ntp master 3` fehlt auf R1, die Kette hat keine Quelle.
        dict(probe=("R1", "show ntp status", SYNC),
             inject=["no ntp master"], revert=["ntp master 3"], settle=30),
        # Ticket 2: `ntp trusted-key 1` fehlt auf R2, die Assoziation bleibt unauthentifiziert.
        dict(probe=("R2", "show running-config | include ntp trusted-key", r"(?m)^ntp trusted-key 1\s*$"), needs=[1],
             inject=["no ntp trusted-key 1"], revert=["ntp trusted-key 1"], settle=60),
        # Ticket 3: R3 zeigt auf 10.0.23.10 statt 10.0.23.1.
        dict(probe=("R3", "show running-config | include ntp server", r"ntp server 10\.0\.23\.1 key 1"),
             inject=["no ntp server 10.0.23.1 key 1", "ntp server 10.0.23.10 key 1"],
             revert=["no ntp server 10.0.23.10 key 1", "ntp server 10.0.23.1 key 1"], settle=60),
        # Ticket 4: Log-Puffer auf R2 nur bis `errors`.
        dict(probe=("R2", "show logging", r"Buffer logging: level informational"),
             inject=["logging buffered 16384 errors"], revert=["logging buffered 16384 informational"], settle=5),
    ],
)

LAB["diagnose"] = [(node, cmd) for node in ['R1', 'R2', 'R3'] for cmd in ['show ntp associations detail', 'show ntp status']]
