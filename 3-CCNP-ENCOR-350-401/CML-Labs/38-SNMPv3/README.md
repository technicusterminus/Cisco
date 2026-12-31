# 38 · Ist der Router wirklich aus dem Monitoring verschwunden?

**15 min nach dem Start · Vorkenntnisse aus Lab 23 · isoliertes CML-Netz**

Nach einem Profilwechsel meldet der Leitstand fehlende Inventardaten. Prüfe, ob die Meldung noch stimmt. Nur das Abfrageprofil auf OPS darf sich ändern. Lass die Routerkonfiguration nach dem Start unverändert.

## Start

1. [topology.yaml](topology.yaml) importieren und beide Knoten starten. Warte auf den vollständigen IOS-XE-Start (im Test rund drei Minuten). Auf Ubuntu **OPS** mit `cisco` / `cisco` anmelden. `cloud-init status --wait`, dann `ping -c 3 192.0.2.1`. Der Ping prüft IP, die Abfrage nutzt UDP/161.
2. An **CSR1** mit `admin` / `Lab#2026!` anmelden, am Prompt `CSR1>` zuerst `enable`. Prüfe `show ip interface brief` und `show snmp user`. Gi1 muss up/up sein. Falls das Image den flüchtigen SNMP-Benutzer beim Erststart nicht angelegt hat, einmal in `configure terminal` mit `snmp-server user observer OBS v3 auth sha Monitor38` anlegen und mit `end` zurückkehren. Prüfe auch `show snmp group` auf OBS mit Lesezugriff auf LAB.
3. Auf **OPS** startet `python3 /opt/lab.py` einen neuen zufälligen Fall. Lies die aktive Kombination und die echten Antworten. Ein fehlerfreier Lauf ist möglich.

## Auswertung

- **GET** fragt genau ein Objekt ab. Der skalare Gerätename sysName hat die Instanz `.0` und muss CSR1 oder den vollständigen Namen CSR1.lab.local liefern. `none` lässt den Instanzteil weg. Eine Antwort ohne Wert ist etwas anderes als ausbleibende Pakete.
- **WALK** durchläuft mit GETNEXT eine Tabelle. Der Teilbaum ifDescr soll mindestens GigabitEthernet1, Loopback38 und Loopback39 enthalten. Vergleiche mit der Routerkonsole. Der Teilbaum system liefert Geräteinformationen.
- **USM** authentifiziert den SNMPv3-Benutzer. Profil A enthält den aktuellen, B den abgelösten Schlüssel desselben Benutzers. Der Laboragent nutzt authNoPriv mit SHA-1 zur Interoperabilität. Die Daten sind unverschlüsselt. Ein wrongDigest-Report deutet auf eine falsche Signatur. Ein Timeout allein erklärt die Ursache nicht. Vergleiche `show snmp` vor und nach dem Lauf und die erfolgreiche Kontrollabfrage. Eine Störung der Agentenerreichbarkeit zuerst beheben.

Gib zuerst das abweichende Feld oder `clean` ein. Bestätige danach das gewünschte Profil mit drei durch Leerzeichen getrennten Werten gemäß Eingabeaufforderung. Der Monitor fragt erneut ab und prüft Diagnose, Gerätename, Inventar, den wrongDigest-Report für das alte Profil und eine erfolgreiche Folgeabfrage. Bei einem Timeout bleibt die Gegenprobe offen. Bei `INCOMPLETE` Infrastruktur prüfen und neu starten. Wiederholung mit demselben Startbefehl, ohne Wipe.

**Lesehilfe** · `noSuchInstance` zeigt eine fehlende Instanz. Der REPORT `1.3.6.1.6.3.15.1.1.5.0` zählt falsche Signaturen (usmStatsWrongDigests). Er ist bei der Gegenprobe mit B erwartet. Mit A muss anschließend wieder ein Wert kommen.

## English · Inventory alert

On CSR1 sign in with `admin` / `Lab#2026!`, use `enable` if needed. Check `show ip interface brief`, `show snmp user` and `show snmp group`. If observer is absent, run `configure terminal`, `snmp-server user observer OBS v3 auth sha Monitor38`, `end`. A missing instance may return noSuchInstance. REPORT 1.3.6.1.6.3.15.1.1.5.0 indicates a wrong digest, expected only for the retired profile.

Import the topology. Sign in to OPS with `cisco` / `cisco`. Wait for cloud-init, ping 192.0.2.1 and verify Gi1 and observer on CSR1 as described above. Run `python3 /opt/lab.py`. Is the alert still valid? Compare a single sysName scalar with instance zero (CSR1 or CSR1.lab.local) and an ifDescr walk against the router's actual interfaces. Profile A is current, B is retired. Identify the mismatched field or choose clean, then enter the desired three settings separated by spaces. Change only OPS. Verify a wrongDigest report for the retired profile and a successful follow-up GET for the current one. A timeout leaves the check incomplete. Aim for 900 seconds.
