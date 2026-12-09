"""Prüfdefinition Lab 11 – Zugriff und AAA. Texte liest alt_labs aus den Lab-Dateien.
Die Sonden lesen die Konfiguration, denn TACACS+ ist hier nie erreichbar."""

VTY = "show running-config | section line vty"

LAB = dict(
    num="11",
    # Die Konsole von R1 verlangt eine Anmeldung (aaa authentication login default local)
    konsole_login=("admin", "Adm1nSecret", "EnableSecret1"),
    checks=[
        ("R1", "show running-config | include aaa authentication login VTY_LIST", r"group TACGRP local"),
        ("R1", "show running-config | section aaa", r"aaa authorization exec VTY_LIST group TACGRP local"),
        ("R1", VTY, r"login authentication VTY_LIST\b"),
        ("R1", VTY, r"exec-timeout 5 0"),
    ],
    faults=[
        # Ticket 1: das Fallback `local` fehlt, ohne TACACS+ kommt niemand mehr hinein.
        dict(probe=("R1", "show running-config | include aaa authentication login VTY_LIST", r"group TACGRP local"),
             inject=["no aaa authentication login VTY_LIST group TACGRP local",
                     "aaa authentication login VTY_LIST group TACGRP"],
             revert=["no aaa authentication login VTY_LIST group TACGRP",
                     "aaa authentication login VTY_LIST group TACGRP local"], settle=5),
        # Ticket 2: die Exec-Autorisierung fehlt, `admin` landet auf Level 1.
        dict(probe=("R1", "show running-config | section aaa", r"aaa authorization exec VTY_LIST group TACGRP local"),
             inject=["no aaa authorization exec VTY_LIST group TACGRP local"],
             revert=["aaa authorization exec VTY_LIST group TACGRP local"], settle=5),
        # Ticket 3: die vty-Zeilen nennen die Liste `VTY-LIST` statt `VTY_LIST`.
        dict(probe=("R1", VTY, r"login authentication VTY_LIST\b"),
             inject=["line vty 0 4", "login authentication VTY-LIST"],
             revert=["line vty 0 4", "login authentication VTY_LIST"], settle=5),
        # Ticket 4: `exec-timeout 0 0` an den vty-Zeilen, Sitzungen laufen nie ab.
        dict(probe=("R1", VTY, r"exec-timeout 5 0"),
             inject=["line vty 0 4", "exec-timeout 0 0"],
             revert=["line vty 0 4", "exec-timeout 5 0"], settle=5),
        # Ticket 5: `show ip interface brief` ist nicht auf Privilege-Level 5 gesenkt.
        dict(probe=("R1", "show running-config | include privilege exec", r"privilege exec level 5 show ip interface brief"),
             inject=["no privilege exec level 5 show ip interface brief"],
             revert=["privilege exec level 5 show ip interface brief"], settle=5),
    ],
)
