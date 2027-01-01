"""Security cases."""

CASES = [
    ("X12", "CoPP · Isolating background load",
     "1000 new echo requests arrive on Gi1 for R1 and 2400 cross R1 to a server. A monitoring job sends "
     "another 100 echoes to R1 during the same minute. No other ICMP is present.\n"
     "CP-IN / echo class        Before    After\n"
     "  matched packets           8100     9200\n"
     "  exceeded, dropped         1050     1170\n"
     "The class transmits conforming packets. A capture confirms 90 monitoring probes passed. Which two "
     "conclusions follow?",
     ("The control plane admitted 890 of the 1000 new requests.",
      "None of the transit probes contributed to the match delta."),
     ("The control plane admitted 880 of the 1000 new requests.",
      "The control plane admitted 980 of the 1000 new requests.",
      "The 120 drops include 20 requests bound for the transit server."),
     "1100 Treffer minus 120 Drops ergeben 980 zugelassene Echos. Davon gehören 90 zur Überwachung. Die "
     "lokal adressierten Pakete erklären bereits den gesamten Trefferzuwachs. Prüfe den Transit separat am "
     "Ausgang."),

    ("X13", "MACsec · Link boundaries",
     "A sends 1300 frames through B to C. B terminates MACsec per port and forwards each accepted frame "
     "once. No other traffic or loss.\n"
     "Link  MKA       Confidentiality   Validated   Invalid and discarded\n"
     "A-B   secured   on                1292        8\n"
     "B-C   secured   off               1288        4\n"
     "Both links validate integrity. Which two findings follow for the captured batch?",
     ("A tap on B-C can read payloads even though C discards four damaged frames.",
      "B generated integrity protection for 1292 frames on the second link."),
     ("C validated 1288 integrity tags originally generated on A.",
      "B encrypted 1292 frames on B-C because MKA was secured.",
      "B forwarded 1300 frames to C and delegated all twelve integrity failures."),
     "B verwirft acht Frames und schützt 1292 erneut. Die zweite Verbindung prüft Integrität ohne "
     "Verschlüsselung. Vergleiche die lokalen Fehlerzähler, C prüft die von B erzeugten Tags."),

    ("X14", "NGFW · Application reclassification",
     "After identifying an application, a firewall evaluates the rules again from the top. The first "
     "matching action wins. A provisional TLS permit allows identification only.\n"
     "Seq  Action   Source   Application   Service\n"
     "10   block    Guest    FileSync      any\n"
     "20   allow    any      Voice         TCP/443\n"
     "30   allow    Staff    any           TCP/443\n"
     "40   block    any      any           any\n"
     "Flow   Source  Initial   Final      Service\n"
     "A      Guest   TLS       FileSync   TCP/443\n"
     "B      Staff   TLS       FileSync   TCP/443\n"
     "C      Guest   TLS       Voice      TCP/443\n"
     "D      Staff   QUIC      Voice      UDP/443\n"
     "Which two proposed final rule-to-flow mappings are correct?",
     ("Rule 20 for C.",
      "Rule 30 for B."),
     ("Rule 10 for B.",
      "Rule 20 for D.",
      "Rule 30 for A."),
     "Die vorläufige TLS-Entscheidung bindet die endgültige Auswertung nicht. A trifft 10, B trifft 30, C "
     "trifft 20 und D trifft 40. Prüfe bei D insbesondere das Transportprotokoll und bei B die "
     "Quellgruppe."),

    ("X15", "Endpoint posture · Enforcement after remediation",
     "First matching rule assigns the authorization profile. Failed EDR means isolate, failed encryption "
     "means repair, otherwise full. A switch keeps its current downloadable ACL until a successful "
     "reauthorization. All four clients started in isolate. EDR was repaired on all four.\n"
     "Endpoint   Encryption   CoA request   Subsequent access result\n"
     "A          valid        ACK           Access-Accept, full\n"
     "B          valid        timeout       none\n"
     "C          failed       ACK           Access-Accept, repair\n"
     "D          failed       NAK           none\n"
     "Only the repair profile permits the patch repository while denying business applications. The "
     "isolate profile denies both. Which two observations are expected before periodic reauthentication?",
     ("B still cannot reach the business application despite both health checks passing.",
      "Only C can reach the repository while still being denied the application."),
     ("B now reaches the application using the profile calculated by the posture service.",
      "Both C and D can reach the repository with the repair profile.",
      "A and C both receive full application access because their CoA requests succeeded."),
     "Prüfe zuerst die gewünschte Rolle und anschließend die tatsächlich am Port wirksame ACL. Bei B und D "
     "fehlt die erfolgreiche Neuautorisierung. C erhält Repair, bei A bestätigen Antwort und Zustand die "
     "Freigabe beider Dienste."),

    ("X16", "Extended ACL · First match",
     "Gi0/0 input toward 192.0.2.9, each probe arrives once, no other traffic.\n"
     "10 permit tcp 10.1.8.32 0.0.0.15 host 192.0.2.9 eq 443\n"
     "20 deny ip 10.1.8.0 0.0.0.63 host 192.0.2.9\n"
     "30 permit ip any any\n"
     "Source last octet   .47       .31       .42       .64\n"
     "Destination port    TCP/443   TCP/443   UDP/443   TCP/443\n"
     "A proposed change replaces the wildcard on 10 with 0.0.0.31. Repeat the probes. Which two "
     "predictions are correct?",
     ("On the repeat, sequence 20 still gains two hits.",
      "Adding a TCP/443 probe from .59 would now increment 10 instead of 20."),
     ("The repeat moves .31 from sequence 20 to sequence 10.",
      "The repeat moves .64 from sequence 30 to sequence 10.",
      "Adding a UDP/443 probe from .59 would now increment 10 instead of 20."),
     "Der neue Bereich umfasst .32 bis .63. Von den ursprünglichen Proben bleiben .31 und .42 an der "
     "Sperre hängen, bei .42 wegen UDP. Vergleiche TCP und UDP aus .59 als gezielte Gegenprobe für den neu "
     "erfassten Bereich."),

    ("X17", "REST authorization · Retry semantics",
     "POST /devices requires audience inventory and scope devices.write. The service checks audience and "
     "expiration before authorization. Invalid credentials give 401 and missing scope gives 403. No clock "
     "skew.\n"
     "Token   Audience    Expiry UTC   Scope\n"
     "A       inventory   12:15        devices.read\n"
     "B       telemetry   12:10        devices.write\n"
     "C       inventory   11:55        devices.read\n"
     "At 12:00 a client retries only 401 responses once. It renews expiry to 12:30, preserving audience "
     "and scope. Which two traces are correct?",
     ("A ends at 403 without a renewal.",
      "C changes from 401 to 403 on retry."),
     ("B changes from 401 to 201 on retry.",
      "C ends at 403 without a renewal.",
      "A changes from 401 to 403 on retry."),
     "Die Erneuerung korrigiert nur die Zeit. A fehlt bereits beim ersten Versuch das Schreibrecht. C "
     "erreicht die Rechteprüfung erst beim zweiten. Prüfe B getrennt, dessen Audience auch nach Erneuerung "
     "falsch bleibt."),

    ("X18", "Threat defense · Locating enforcement",
     "A passive IDS monitors the ingress SPAN source before an inline IPS. A lossless capture on the "
     "egress side of the IPS covers both directions. IDs below identify distinct requests. A server log "
     "contains accepted requests only.\n"
     "ID    IDS alert   IPS action    Egress request   Server accept\n"
     "42    yes         alert         yes              no\n"
     "43    yes         drop          no               no\n"
     "44    no          allow         yes              yes\n"
     "45    yes         allow         yes              yes\n"
     "The analyst suspects every IDS alert caused a block. Which two actions best test the failure "
     "boundaries?",
     ("For 42, inspect downstream policy and server-side traces before changing the IPS signature.",
      "For 43, compare the inline drop event with the missing egress packet during a controlled replay."),
     ("For 42, tune the inline signature because the missing server record localizes the drop to the IPS.",
      "For 43, remove the ingress SPAN filter to let the original request reach the server.",
      "For 45, change the IPS to alert-only mode to recover a request blocked upstream."),
     "Die Aufzeichnung hinter dem IPS entlastet es für 42. Das fehlende Serverprotokoll grenzt die weitere "
     "Ursache noch nicht ein. Bei 43 passen Aktion und Mitschnitt zusammen. Prüfe 45 als Gegenbeispiel zur "
     "Gleichsetzung von Alarm und Sperre."),

    ("X19", "VTY · Line selection",
     "SSH and Telnet are available on the test image. No AAA, no enable, all passwords differ. Each trial "
     "is pinned to the stated free VTY by the test harness.\n"
     "username dana privilege 5 secret <redacted>\n"
     "username omar privilege 1 secret <redacted>\n"
     "line vty 0 4\n"
     " password <line-A>\n"
     " login\n"
     " transport input telnet\n"
     "line vty 5 15\n"
     " password <line-B>\n"
     " login local\n"
     " transport input ssh\n"
     "Which two outcomes follow without changing the user database?",
     ("VTY 6 accepts dana's local secret and starts the session at privilege 5.",
      "VTY 8 rejects omar's SSH login with the line-B password."),
     ("VTY 2 accepts dana's local secret over Telnet at privilege 5.",
      "VTY 7 accepts omar's local secret over Telnet at privilege 1.",
      "VTY 10 accepts dana's line-B password and starts the session at privilege 1."),
     "Auf den oberen VTYs verwendet login local die Benutzerkonten. Das Leitungspasswort bleibt "
     "wirkungslos. Vergleiche eine untere Leitung mit login, dort ersetzt das lokale Secret das "
     "Leitungspasswort nicht. Auf VTY 7 bleibt Telnet gesperrt."),

    ("X20", "AAA · Authentication and authorization",
     "Both logins use VTY 5. Local credentials match. EXEC authorization must succeed before a shell is "
     "granted.\n"
     "aaa authentication login default group radius local\n"
     "aaa authentication login NOC group tacacs+ local\n"
     "aaa authorization exec SHELL group tacacs+ local\n"
     "line vty 0 15\n"
     " login authentication NOC\n"
     " authorization exec SHELL\n"
     "Trial   TACACS+ login result     EXEC result if queried\n"
     "A       ERROR (all timed out)    FAIL (service restored)\n"
     "B       FAIL                     ERROR\n"
     "Which two statements describe the audit trail?",
     ("A passes local authentication but obtains no EXEC shell.",
      "B terminates before an EXEC authorization request is sent."),
     ("A uses local EXEC authorization automatically after local login.",
      "B falls through to the local account after the login rejection.",
      "A retries login through the default RADIUS group before EXEC."),
     "Bei A folgt auf ERROR die lokale Anmeldung. Die separate EXEC-Prüfung beginnt erneut mit TACACS+ und "
     "ihr FAIL stoppt den Zugriff. Bei B scheitert schon das Login. Vergleiche die beiden "
     "AAA-Ereignistypen getrennt."),

    ("X21", "API transport · Identity and audience",
     "All names below resolve to 192.0.2.24. The trusted certificate has DNS SANs ctrl.lab.example and "
     "*.ops.lab.example, no IP SAN. A wildcard covers one label.\n"
     "The gateway validates a token for audience inventory only on ctrl.lab.example. Other virtual hosts "
     "require audience operations. Both return 401 for a wrong audience. Each request uses a valid "
     "inventory token.\n"
     "Which two observations will the client record?",
     ("api.ops.lab.example completes TLS and receives 401.",
      "ctrl.lab.example completes TLS and passes the audience check."),
     ("api.west.ops.lab.example completes TLS and receives 401.",
      "ops.lab.example completes TLS and passes the audience check.",
      "192.0.2.24 completes TLS and receives 401."),
     "Prüfe zuerst die Identität des angesprochenen Hosts. Nur der exakte Name und das einzelne Label api "
     "passen. Beim zweiten Dienst scheitert dann die Audience. Die gemeinsame IP ersetzt keinen IP-SAN."),

    ("X22", "TrustSec · Effective bindings",
     "At this enforcement point a trusted inline source tag takes precedence over an IP mapping. The "
     "destination tag comes from the current IP table. No inherited permissions.\n"
     "IP mapping   10.8.4.11 -> 6    10.8.4.12 -> 7    10.8.9.20 -> 12\n"
     "Policy       6 to 12 TCP/443    7 to 12 TCP/22    otherwise deny\n"
     "Flow   Source     Inline SGT   Destination   Port\n"
     "A      10.8.4.11      7        10.8.9.20     TCP/443\n"
     "B      10.8.4.11      7        10.8.9.20     TCP/22\n"
     "C      10.8.4.12      -        10.8.9.20     TCP/22\n"
     "Which two predictions apply if A and B are repeated without their inline tags while C is unchanged?",
     ("A moves from deny to permit.",
      "C remains permitted through its IP mapping."),
     ("B remains permitted through its IP mapping.",
      "A remains denied because the destination SGT is unchanged.",
      "C changes to deny when the inline tag is removed from B."),
     "Vorher kommen A und B mit SGT 7 an. Danach gilt bei beiden SGT 6, wodurch HTTPS erlaubt und SSH "
     "gesperrt wird. Prüfe C als Kontrollfluss, die Zuordnung von .12 bleibt unverändert."),

    ("X23", "EDR · Identity across address changes",
     "At 14:00 hash H9 is reclassified. Isolate endpoints that executed H9 after 12:00 UTC even if the "
     "file is gone. All event times use UTC. File path alone is not unique. The identity table is "
     "authoritative.\n"
     "Address     Until 12:20    From 12:20 onward\n"
     "10.0.0.7    A              B\n"
     "10.0.0.8    C              D\n"
     "10.0.0.9    E              E\n"
     "Time    Address      File   Hash   Event\n"
     "12:11   10.0.0.7     app    H9     process started\n"
     "12:25   10.0.0.7     app    H9     prevention before launch\n"
     "12:13   10.0.0.8     app    H8     process started\n"
     "12:23   10.0.0.8     tool   H9     process started, later deleted\n"
     "12:30   10.0.0.9     app    H9     quarantined before launch\n"
     "Which two endpoints require isolation?",
     ("Host A",
      "Host D"),
     ("Host B",
      "Host C",
      "Host E"),
     "Ordne das Ereignis dem Gerät zum Ausführungszeitpunkt zu. Für H9 gibt es Prozessstarts auf A und D. "
     "B übernimmt später die Adresse von A. Vergleiche bei C den Hash statt des Dateinamens und bei E den "
     "verhinderten Start."),

    ("X24", "ACL · Policy repair with controls",
     "The inbound policy below is the only filter. Probe pairs are TCP/443 from .17 and .18, TCP/22 from "
     ".18 and .19, all from 10.20.0.0/24 to 192.0.2.50.\n"
     "10 permit tcp 10.20.0.0 0.0.0.255 host 192.0.2.50 eq 443\n"
     "30 deny ip 10.20.0.0 0.0.0.255 host 192.0.2.50\n"
     "40 permit ip any any\n"
     "The target results in the order listed are deny, permit, permit, deny. Preserve every other flow. "
     "Which two insertions meet the requirement?",
     ("5 deny tcp host 10.20.0.17 host 192.0.2.50 eq 443",
      "20 permit tcp host 10.20.0.18 host 192.0.2.50 eq 22"),
     ("15 deny tcp host 10.20.0.17 host 192.0.2.50 eq 443",
      "35 permit tcp host 10.20.0.18 host 192.0.2.50 eq 22",
      "25 permit tcp 10.20.0.18 0.0.0.1 host 192.0.2.50 eq 22"),
     "Aktuell sind beide HTTPS-Proben erlaubt und beide SSH-Proben gesperrt. Die Ausnahmen müssen vor der "
     "jeweils ersten passenden Regel stehen. Prüfe SSH aus .19 als Gegenprobe zur zu breiten Wildcard."),

    ("X25", "TACACS+ · Command audit",
     "R1 sends EXEC accounting to a healthy server and authorizes level 15 commands there. No other "
     "accounting is enabled.\n"
     "aaa authorization commands 15 default group tacacs+\n"
     "aaa accounting exec default start-stop group tacacs+\n"
     "Session 42    login PASS   exec PASS priv-lvl=15\n"
     "Server authz  cmd A PASS   cmd B FAIL\n"
     "Server acct   EXEC START   EXEC STOP\n"
     "A change adds start-stop accounting for commands at level 15. Both commands are level 15. The same "
     "session sequence repeats and A completes successfully. Which two expectations are justified?",
     ("A can now be audited separately from the EXEC lifetime.",
      "B is still denied despite the additional accounting method."),
     ("B now falls back to local authorization after the server denial.",
      "A was already recorded as a separate command in the EXEC stop record.",
      "The new command accounting replaces both EXEC boundary records."),
     "Die neue Liste protokolliert ausgeführte Befehle separat. Vergleiche die Session-ID von A mit EXEC "
     "START und STOP. Die Autorisierung von B bleibt eine eigenständige Entscheidung, ein "
     "Accounting-Eintrag erteilt keine Rechte."),

    ("X26", "REST API · Least privilege",
     "A job reads sites 7 and 8 but must update descriptions only at 7. A service identity already "
     "inherits read access at 8. Roles combine additively. Audit with that inherited access only\n"
     "GET inventory/7    403     GET inventory/8    200\n"
     "PATCH desc/7       403     PATCH desc/8       403\n"
     "R1   GET inventory at 7, PATCH desc at 8\n"
     "R2   PATCH desc at 7 and 8\n"
     "R3   GET inventory at 7\n"
     "R4   PATCH desc at 7\n"
     "R5   PUT inventory at 7\n"
     "Which two roles together satisfy the job and preserve every intended denial?",
     ("R3",
      "R4"),
     ("R1",
      "R2",
      "R5"),
     "Der vererbte Lesezugriff deckt Standort 8 bereits ab. R3 und R4 ergänzen nur die zwei fehlenden "
     "Rechte. Wiederhole PATCH für 8 als Negativtest. Bei R1 oder R2 wäre dieser Zugriff zu weit."),

    ("X27", "MACsec · Fail-closed validation",
     "The peers share CAK material and cipher. Link and MKA counters cover the same interval. Both "
     "directions must carry protected traffic when healthy and block user frames during a future key "
     "mismatch. Only B may change.\n"
     "Port  Policy          Active CKN   Key-server priority   MKA peer  Clear TX\n"
     "A     must-secure     0701                 16            absent        0\n"
     "B     should-secure   0801                 32            absent      860\n"
     "B supports multiple key profiles. Which two changes are required on B?",
     ("Choose the connectivity association with CKN 0701.",
      "Require must-secure for data traffic on the link."),
     ("Set key-server priority to 16 to allow peer discovery.",
      "Use CKN 0801 with the narrower replay window.",
      "Keep should-secure and enable confidentiality on the secured channel."),
     "Der CKN identifiziert das gemeinsame Schlüsselmaterial. Unterschiedliche Prioritäten entscheiden die "
     "Wahl des Key Servers. Die Sicherheitsrichtlinie bestimmt den Fallback. Prüfe bei einem erneuten "
     "MKA-Fehler auch den Klartextzähler."),

    ("X28", "NGFW · Inspecting application paths",
     "Two requests have the same TLS SNI files.example, TCP/443, client group and server. No endpoint "
     "metadata is available. The approved inspection profile can decrypt this origin. First matching rule "
     "wins in each stage.\n"
     "TLS stage       10 bypass files.example     20 inspect other sites\n"
     "URL stage       10 allow files.example/*    20 deny files.example/export\n"
     "Trace           /reports allowed           /export allowed\n"
     "The device sees the host but no URL path on bypass. Which two changes together deny /export while "
     "preserving /reports and all unrelated traffic?",
     ("Replace the TLS exception for this host with the approved inspection profile.",
      "Move the specific URL deny above the site permit."),
     ("Place the URL deny immediately after the host permit with logging enabled.",
      "Move inspection of other sites above the unchanged TLS bypass.",
      "Add files.example/export as a second exact SNI match above the bypass."),
     "Der Pfad wird erst nach der Entschlüsselung sichtbar. Danach verdeckt die erste URL-Regel weiterhin "
     "die Sperre. Vergleiche beide Testanfragen und die getrennten Treffer in der TLS- und URL-Phase."),

    ("X29", "Endpoint containment · Time alignment",
     "Containment must be confirmed by an active switch restriction within five minutes of detection. API "
     "acceptance only queues a request. Detection times are from endpoint clocks. Offset equals endpoint "
     "time minus controller time. All other times are controller time. It is now 10:15.\n"
     "Host  Detected  Offset min   API 202    Switch restriction active\n"
     "A     10:02        +2         10:02      10:05\n"
     "B     10:05        +2         10:04      10:09\n"
     "C     10:07        -1         10:08      pending\n"
     "D     10:12        +1         10:12      pending\n"
     "E     10:08        -1         10:10      10:12\n"
     "Which two hosts have missed the deadline even though all requests were accepted?",
     ("Host B",
      "Host C"),
     ("Host A",
      "Host D",
      "Host E"),
     "Die Annahme der Anfrage bestätigt noch keine Isolation am Port. Ziehe bei der Erkennung den Offset "
     "ab. Bei B greift die Sperre erst nach sechs Minuten. C wartet bereits sieben Minuten. Vergleiche A "
     "als Grenzfall mit genau fünf Minuten."),

    ("X30", "VTY · Access policy and transport",
     "SSH works. VTY 0 through 4 pass the required tests. With these lines busy, every test below reaches "
     "a login prompt on VTY 5 through 15.\n"
     "Source       SSH required   Telnet required\n"
     "10.8.0.50    permit         deny\n"
     "10.8.1.50    permit         deny\n"
     "10.8.2.50    deny           deny\n"
     "10.8.3.50    deny           deny\n"
     "access-list 12 permit 10.8.0.0 0.0.1.255\n"
     "access-list 13 permit 10.8.0.0 0.0.3.255\n"
     "line vty 5 15\n"
     " login local\n"
     " transport input all\n"
     "Which two commands on the upper VTY range enforce the matrix for all hosts in the four /24s?",
     ("access-class 12 in",
      "transport input ssh"),
     ("access-class 12 out",
      "access-class 13 in",
      "transport output ssh"),
     "Die Wildcard 1 lässt das niedrigste Bit im dritten Oktett variieren. Liste 12 erfasst die Netze 0 "
     "und 1. Prüfe den Eingang der oberen Leitungen mit einer gesperrten Quelle und mit Telnet aus einem "
     "erlaubten Netz. Die Richtung output wirkt auf ausgehende Sitzungen."),

    ("X31", "RADIUS · One-way accounting failure",
     "Login succeeds, but no accounting responses arrive. RADIUS uses UDP 1812 for authentication and 1813 "
     "for accounting. The firewall has stateless directional ACLs. The NAS sends from UDP 52000. Server "
     "replies target the original source port. This isolated trace includes retries.\n"
     "NAS sends     Start 28, Stop 27, retries 9\n"
     "Forward ACL   permit destination UDP/1813     delta 64\n"
     "Server        requests received 64, replies sent 64\n"
     "Return ACL    permit destination UDP/1813     delta 0\n"
     "Return ACL    implicit deny                   delta 64\n"
     "Which two changes or checks address the first unverified delivery boundary?",
     ("Permit replies from the RADIUS server UDP source 1813 to the NAS UDP destination 52000.",
      "Repeat one session and correlate the two original accounting requests with replies at the NAS."),
     ("Permit replies from UDP source 52000 on the server to NAS UDP destination 1813.",
      "Increase the NAS retry limit to recover replies already matching the return permit.",
      "Replace the forward permit with a source 1813 match to correct the request direction."),
     "Der Server hat die 55 Originale und neun Wiederholungen beantwortet. Beim Rückweg wird 1813 zum "
     "Quellport. Prüfe den Eingang am NAS mit einem neuen Start und Stop, Login über 1812 ist eine "
     "getrennte Messung."),

    ("X32", "ACL · Noncontiguous sources",
     "The final entry is 90 permit ip any any. A proposed permit uses 10.24.8.0 0.0.3.255. Tests with TCP "
     "destination 22 to 192.0.2.40 give these results for every source in each /24\n"
     "Third octet      8       9      10      11      12\n"
     "Observed        pass    pass    pass    pass    pass\n"
     "Required        pass    deny    pass    deny    deny\n"
     "Deny all other SSH to this host with one counter. Keep other services and SSH to other hosts "
     "unchanged. Replace the proposal with which two entries?",
     ("10 permit tcp 10.24.8.0 0.0.2.255 host 192.0.2.40 eq 22",
      "20 deny tcp any host 192.0.2.40 eq 22"),
     ("10 permit tcp 10.24.8.0 0.0.1.255 host 192.0.2.40 eq 22",
      "20 deny tcp any eq 22 host 192.0.2.40",
      "20 deny tcp any host 192.0.2.40 range 22 23"),
     "Die Wildcard 2 erfasst 8 und 10, die Wildcard 1 dagegen 8 und 9. Ohne Sperre davor erlaubt Sequenz "
     "90 auch die übrigen Quellen. Prüfe zusätzlich Zielport 23 und SSH zu einem anderen Server als "
     "Gegenproben."),

    ("X33", "CoPP · Bucket refill across bursts",
     "A CoPP bucket starts with 12000 bytes, its capacity. It refills at 64000 bits/s. Each admitted "
     "packet consumes 400 bytes. Excess packets drop without consuming credit. No other traffic.\n"
     "Time 0.00 s   27 simultaneous packets\n"
     "Time 0.35 s   12 simultaneous packets\n"
     "Time 0.60 s    8 simultaneous packets\n"
     "The operator claims the last burst should pass because the line rate is low. Which two counter "
     "changes actually follow?",
     ("The last burst adds three dropped packets.",
      "A total of 16800 bytes conforms over all three bursts."),
     ("The last burst adds one dropped packet.",
      "A total of 18800 bytes conforms over all three bursts.",
      "The middle burst adds five dropped packets."),
     "Nach dem ersten Burst bleiben 1200 Byte. 2800 weitere reichen zusammen für zehn Pakete im zweiten "
     "Burst. Vor dem letzten stehen 2000 Byte für fünf Pakete bereit. Prüfe die Gesamtbilanz von 42 "
     "zugelassenen und fünf verworfenen Paketen."),

    ("X34", "REST API · Separating rate and authorization failures",
     "The gateway counts every request per client ID in a fixed minute. A token refresh preserves ID and "
     "roles. Two jobs share an ID and read the same inventory. B also attempts one logical update "
     "with one PATCH retry. Inspect the responses.\n"
     "10:01:08 B PATCH 403  insufficient_scope\n"
     "10:01:50 A GET   200  X-RateLimit-Remaining: 0\n"
     "10:01:51 B GET   429  Retry-After: 9\n"
     "10:02:01 B GET   200  after waiting, same token\n"
     "10:02:02 B PATCH 403  insufficient_scope\n"
     "B is approved to update descriptions at one site only. Which two changes address both problems with "
     "minimum privilege?",
     ("Coordinate the GET schedule across A and B and honor the shared retry window.",
      "Grant B a separately scoped identity for description writes at that site only."),
     ("Refresh the shared token on every 429 and repeat the GET immediately.",
      "Grant description-write access to the shared identity for the same site.",
      "Retry B's PATCH at the start of each new minute using its current scope."),
     "Der erfolgreiche GET nach der Wartezeit belegt das Ende der Drosselung. Die Schreibberechtigung "
     "fehlt weiterhin. Prüfe B mit einer getrennten, eng begrenzten Berechtigung und bestätige, dass A "
     "weiterhin ausschließlich lesen darf."),

    ("X35", "Threat defense · Event attribution",
     "The DHCP and IPS clocks agree. DNS log timestamps are three minutes ahead of DHCP. Blocked DNS names "
     "resolve to a local sinkhole, 192.0.2.90. DHCP bindings are authoritative.\n"
     "09:00-10:00   10.6.1.8 bound to host A\n"
     "10:00-11:00   10.6.1.8 bound to host B\n"
     "10:01 DNS     reply to 10.6.1.8 for bad.example, address 192.0.2.90\n"
     "10:03 IPS     10.6.1.8 to 192.0.2.90 TCP/443 SYN, dropped\n"
     "Which two observations belong in the incident record?",
     ("The DNS response was sent to the address while assigned to A.",
      "B initiated a blocked connection toward the sinkhole."),
     ("The DNS response was sent to the address while assigned to B.",
      "A initiated the connection recorded by the IPS.",
      "The events link B's dropped SYN to a completed lookup by B."),
     "Nach Uhrkorrektur fällt die Antwort auf 09:58 und damit in die Bindung von A. Um 10:03 gehört die "
     "Adresse B. Vergleiche den Zielhost des SYN mit dem Sinkhole. Die gemeinsame IP allein beweist keine "
     "zusammenhängende Sitzung."),

    ("X36", "Endpoint posture · Stale network authorization",
     "Policy grants FULL only to agent 5.2 or newer with tamper protection on and heartbeat age at most 15 "
     "minutes. A failed authorization update leaves the last successful switch role active. At 15:00, "
     "correlate both snapshots by session ID.\n"
     "EDR     Agent   Heartbeat   Tamper   Switch   Last role   Update\n"
     "s42     5.2     14:45       on       s45      FULL        RESTRICTED NAK\n"
     "s43     5.1     14:48       on       s46      RESTRICTED  FULL NAK\n"
     "s44     5.3     14:44       off      s42      FULL        none\n"
     "s45     5.2     14:46       off      s43      FULL        RESTRICTED timeout\n"
     "s46     5.3     14:49       on       s44      FULL        RESTRICTED ACK\n"
     "An ACK confirms the new role is active. Which two sessions still have excessive access after these "
     "updates?",
     ("Session s43",
      "Session s45"),
     ("Session s42",
      "Session s44",
      "Session s46"),
     "Ordne die Tabellen über die Sitzungs-ID zu. s43 und s45 scheitern an unterschiedlichen Prüfungen und "
     "behalten wegen des fehlgeschlagenen Updates die volle Freigabe. Prüfe s44 als Gegenbeispiel. Bei s46 "
     "ist der Zugang zu eng."),

    ("X37", "NGFW · State and destination NAT",
     "A firewall maps 198.51.100.40 to 10.1.5.40 in the DMZ, keeping ports. Rules use the original "
     "destination and translated destination zone. Session state is not replicated between F1 and F2. Both "
     "have the same policy.\n"
     "10 allow WAN to DMZ dst 198.51.100.40 TCP/443\n"
     "20 deny any to any\n"
     "The client SYN enters F1, the server SYN-ACK returns through F2. Out-of-state replies follow the "
     "listed policy without state pickup. Which two observations explain the trace?",
     ("F1 accepts the SYN under rule 10 using the translated zone.",
      "F2 denies the SYN-ACK under rule 20 because it has no matching session."),
     ("F1 denies the SYN because rule 10 does not list the translated address.",
      "F2 accepts the SYN-ACK as reverse traffic for F1's static mapping.",
      "F2 accepts the SYN-ACK under rule 10 after reverse source translation."),
     "F1 verwendet die öffentliche Zieladresse und die DMZ-Zone. F2 besitzt nur dieselbe Regelbasis, aber "
     "keinen Sitzungszustand. Prüfe die Sitzungstabellen beider Geräte und leite die Antwort testweise "
     "über F1 zurück."),
]
