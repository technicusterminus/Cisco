"""Prüfdefinition Lab 15 – LISP. Texte liest alt_labs aus den Lab-Dateien."""

LISP_SEC = "show running-config | section router lisp"
EID = ["router lisp", "eid-table default instance-id 0"]

LAB = dict(
    num="15",
    checks=[
        ("MSMR", "show lisp site", r"SITE1\s+\d\S+\s+yes"),
        ("MSMR", "show lisp site", r"SITE2\s+\d\S+\s+yes"),
        ("xTR1", LISP_SEC, r"ipv4 itr map-resolver 10\.0\.99\.1"),
    ],
    faults=[
        # Ticket 1: der Schlüssel auf xTR2 weicht vom MSMR ab. Sichtbar erst, wenn das EID-Präfix stimmt (Ticket 3).
        dict(probe=("MSMR", "show lisp site", r"SITE2\s+\d\S+\s+yes"), needs=[3],
             inject=EID + ["ipv4 etr map-server 10.0.99.1 key LispFalsch"],
             revert=EID + ["ipv4 etr map-server 10.0.99.1 key LispKey123"], settle=70),
        # Ticket 2: `ipv4 etr` fehlt auf xTR1, SITE1 registriert sich nicht.
        dict(probe=("MSMR", "show lisp site", r"SITE1\s+\d\S+\s+yes"),
             inject=EID + ["no ipv4 etr"],
             revert=EID + ["ipv4 etr", "ipv4 etr map-server 10.0.99.1 key LispKey123"], settle=70),
        # Ticket 3: database-mapping auf xTR2 nennt 192.168.22.0/24 statt 192.168.2.0/24.
        dict(probe=("xTR2", LISP_SEC, r"database-mapping 192\.168\.2\.0/24"),
             inject=EID + ["no database-mapping 192.168.2.0/24 locator-set RLOC",
                           "database-mapping 192.168.22.0/24 locator-set RLOC"],
             revert=EID + ["no database-mapping 192.168.22.0/24 locator-set RLOC",
                           "database-mapping 192.168.2.0/24 locator-set RLOC"], settle=40),
        # Ticket 4: der Map-Resolver fehlt auf xTR1, keine Map-Requests.
        dict(probe=("xTR1", LISP_SEC, r"ipv4 itr map-resolver 10\.0\.99\.1"),
             inject=EID + ["no ipv4 itr map-resolver 10.0.99.1"],
             revert=EID + ["ipv4 itr map-resolver 10.0.99.1"], settle=10),
        # Ticket 5: dem MSMR fehlt `ipv4 map-resolver`, Registrierung geht, Auflösung nicht.
        dict(probe=("MSMR", LISP_SEC, r"(?m)^\s*ipv4 map-resolver"),
             inject=["router lisp", "no ipv4 map-resolver"],
             revert=["router lisp", "ipv4 map-resolver"], settle=10),
    ],
)
