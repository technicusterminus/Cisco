"""Automation cases."""

CASES = [
    ("X38", "YANG · Candidate and list keys",
     "A list keyed by the pair (site, port) has a mandatory uint16 cost 1..200 and boolean active. No "
     "implicit type conversion. An operator stages a deletion of DAL/Gi1 and a create of SEA/Gi1. Running "
     "remains unchanged.\n"
     "Running    DAL/Gi1    DAL/Gi2\n"
     "All following requests are create-only against the resulting candidate. Which two could each succeed "
     "independently?",
     ("{\"site\":\"DAL\",\"port\":\"Gi1\",\"cost\":200,\"active\":false}",
      "{\"site\":\"SEA\",\"port\":\"Gi2\",\"cost\":80,\"active\":true}"),
     ("{\"site\":\"SEA\",\"port\":\"Gi1\",\"cost\":25,\"active\":true}",
      "{\"site\":\"DAL\",\"port\":\"Gi3\",\"cost\":90,\"active\":\"true\"}",
      "{\"site\":\"DAL\",\"port\":\"Gi2\",\"cost\":50,\"active\":false}"),
     "Prüfe zuerst die Schlüssel im Candidate. Dort stehen DAL/Gi2 und SEA/Gi1, selbst wenn Running noch "
     "andere Daten zeigt. Ein anderer Kostenwert ändert keinen Schlüssel. Bei DAL/Gi3 ist der "
     "Wahrheitswert als String kodiert."),

    ("X39", "Catalyst Center · Partial inventory results",
     "An inventory client requests a stable six-device snapshot, offsets start at 1. Its export must "
     "contain each unreachable switch exactly once. The endpoint returns at most three rows, and its total "
     "counts every device before local filtering.\n"
     "GET /dna/intent/api/v1/network-device?offset=1&limit=3\n"
     "a1 switch Unreachable | b2 router Unreachable | c3 switch Unreachable\n"
     "Current client\n"
     "page = response[\"response\"]\n"
     "matches = [d for d in page if d[\"reachabilityStatus\"] == \"Unreachable\"]\n"
     "next_offset = offset + len(matches)\n"
     "The second page contains one unreachable switch. Which two changes together correct the client for "
     "arbitrary pages, including pages with no matches?",
     ("Filter matches by both switch family and reachability before exporting.",
      "Advance by len(page) while raw inventory rows remain, stopping on an empty page."),
     ("Advance by len(matches) after filtering by switch family to exclude routers.",
      "Match switch family or unreachable status so a reachable switch advances paging.",
      "Stop paging when the filtered length is smaller than the requested limit."),
     "Die erste Seite kaschiert den Fehler, weil alle drei Zeilen unerreichbar sind. Für den Bericht "
     "braucht es beide Bedingungen. Die Position richtet sich nach den Rohdaten. Prüfe mit einer Seite "
     "ohne Treffer vor einer Seite mit Treffern."),

    ("X40", "EEM · Event window versus pattern",
     "The detector starts empty, counts matching messages across interfaces in a rolling 30 s window and "
     "triggers on the second match.\n"
     "event syslog pattern \"Interface Gi1/0/[12], changed state to down\" occurs 2 period 30\n"
     "12:00:02 Interface Gi1/0/1, changed state to down\n"
     "12:00:07 Interface Gi1/0/1, changed state to up\n"
     "12:00:13 Interface Gi1/0/12, changed state to down\n"
     "12:00:35 Interface Gi1/0/2, changed state to down\n"
     "12:00:41 Interface Gi1/0/1, changed state to down\n"
     "A second run replaces [12] with [0-9]+ and starts empty. Which two first-trigger times are correct?",
     ("Original detector at 12:00:41.",
      "Modified detector at 12:00:13."),
     ("Original detector at 12:00:35.",
      "Modified detector at 12:00:35.",
      "Original detector at 12:00:13."),
     "Der ursprüngliche Ausdruck erwartet nach einer Ziffer das Komma. Um 12:00:35 ist das erste Ereignis "
     "zu alt. Erst sechs Sekunden später passt ein zweites. Vergleiche mit dem erweiterten Muster, das "
     "auch Port 12 erkennt."),

    ("X41", "Python · Cumulative counters",
     "The poller receives cumulative per-site failure counters, in time order. Its first sample per site "
     "is a baseline. A lower value means a reset to zero between samples.\n"
     "rows = [('S1',7), ('S2',3), ('S1',11), ('S2',0), ('S1',2), ('S2',4)]\n"
     "last, totals = {}, {}\n"
     "for site, n in rows:\n"
     "    prev = last.get(site, n)\n"
     "    delta = n - prev if n >= prev else n\n"
     "    totals[site] = totals.get(site, 0) + delta\n"
     "    last[site] = n\n"
     "flagged = sorted(s for s in totals if totals[s] > 4)\n"
     "Which two checks pass at the end of the run?",
     ("totals == {'S1':6, 'S2':4}",
      "flagged == ['S1']"),
     ("totals == {'S1':4, 'S2':4}",
      "flagged == ['S1', 'S2']",
      "last == {'S1':11, 'S2':4}"),
     "Die erste Probe jedes Standorts trägt null bei. Für S1 kommen 4 und nach dem Reset 2 hinzu. S2 "
     "erreicht genau 4. Prüfe den strikten Vergleich und unterscheide den letzten Zähler vom aufsummierten "
     "Zuwachs."),

    ("X42", "Orchestration · Timing and reachability",
     "A branch permits only outbound HTTPS across the WAN. Local NETCONF over SSH is enabled. No resident "
     "software may be installed on routers. A Linux runner inside the branch can poll a central intent "
     "service every six minutes. Each pull takes 15 seconds, each of two serial NETCONF batches takes 35 "
     "seconds. The deadline is eight minutes even for a change just after polling. Only a separate local "
     "readback proves convergence.\n"
     "Which two statements describe a compliant execution model?",
     ("Use the runner as the HTTPS client and manage the routers agentlessly over NETCONF.",
      "A 30-second local readback after both batches fits within the worst-case deadline."),
     ("Open central NETCONF sessions through the outbound HTTPS allowance and perform a 30-second readback.",
      "Use resident HTTPS pull agents on the network devices to avoid NETCONF sessions.",
      "A 45-second local readback after both batches fits within the worst-case deadline."),
     "Der Runner initiiert die WAN-Verbindung und verwendet lokal den vorhandenen NETCONF-Dienst. Aus 360 "
     "plus 15 plus zweimal 35 Sekunden ergeben sich 445 Sekunden. Für den unabhängigen Nachweis bleiben 35 "
     "Sekunden. Prüfe zusätzlich, wo der Agent laufen dürfte."),

    ("X43", "JSON Merge Patch · Successive edits",
     "Both requests use Content-Type application/merge-patch+json (RFC 7396). "
     "The server returns 204 twice and adds no defaults. Apply the patches in order.\n"
     "Initial\n"
     "{\"site\":\"A\",\"snmp\":{\"enabled\":true,\"port\":161},\"tags\":[\"edge\",\"west\"]}\n"
     "PATCH 1\n"
     "{\"snmp\":{\"port\":null},\"tags\":[\"north\"]}\n"
     "PATCH 2\n"
     "{\"snmp\":{\"enabled\":false},\"tags\":[],\"zone\":null}\n"
     "Which two checks pass on the final document?",
     ("snmp contains just enabled with Boolean value false.",
      "The root has three members including an empty tags array."),
     ("snmp includes the original numeric port alongside enabled.",
      "The root has four members including zone with value null.",
      "The tags array still contains north because the second array is empty."),
     "Der erste Patch entfernt port. Der zweite ergänzt diesen Wert nicht wieder. Prüfe die verbleibenden "
     "Schlüssel site, snmp und tags. Das leere Array ersetzt north und null erzeugt keinen Schlüssel zone."),

    ("X44", "EEM · Saved CLI output",
     "Both CLI commands succeed. Run the applet twice with a fresh context. The first run uses the outputs "
     "below. On the second run Gi1 and Gi2 swap line protocol states.\n"
     "action 1.0 cli command \"enable\"\n"
     "action 2.0 cli command \"show interfaces Gi1 | include line protocol\"\n"
     "action 2.1 set first \"$_cli_result\"\n"
     "action 3.0 cli command \"show interfaces Gi2 | include line protocol\"\n"
     "action 4.0 regexp \"line protocol is down\" \"$first\"\n"
     "action 5.0 if $_regexp_result eq \"1\"\n"
     "action 6.0  syslog msg \"Snapshot $_cli_result\"\n"
     "action 7.0 end\n"
     "Gi1 is up, line protocol is down\n"
     "Gi2 is up, line protocol is up\n"
     "Which two predictions about Snapshot are correct?",
     ("Run 1 logs the Gi2 output with line protocol up.",
      "Run 2 produces no Snapshot message."),
     ("Run 1 logs the Gi1 output with line protocol down.",
      "Run 2 logs the Gi2 output with line protocol down.",
      "Run 1 produces no Snapshot message."),
     "Die Prüfung liest den gesicherten Gi1-Text, die Meldung aber die letzte CLI-Ausgabe von Gi2. Im "
     "zweiten Lauf steht Gi1 auf up. Prüfe die getestete Variable getrennt von der ausgegebenen."),

    ("X45", "SD-WAN Manager · Reachability versus path health",
     "An SD-WAN Manager client joins device inventory and BFD status on system-ip. The inventory status "
     "covers management connectivity. A device qualifies for the data-path incident list only if every "
     "configured transport to the hub is down. Samples are current and complete.\n"
     "UUID   Site   System IP    Inventory\n"
     "a7     110    10.0.0.7     unreachable\n"
     "b4     220    10.0.0.4     reachable\n"
     "c8     110    10.0.0.8     reachable\n"
     "BFD to hub     MPLS     Internet\n"
     "10.0.0.8       down     down\n"
     "10.0.0.7       up       down\n"
     "10.0.0.4       down     down\n"
     "Which two findings belong in the data-path incident report?",
     ("Site 110 contributes one incident row for c8.",
      "Device b4 contributes one outage at site 220."),
     ("Site 110 contributes one incident row for a7.",
      "Site 110 contributes two rows for a7 and c8.",
      "Device b4 is excluded from the site 220 incident count."),
     "Ordne zuerst die System-IP dem Gerät zu und vergleiche dann beide BFD-Pfade. Bei a7 funktioniert "
     "MPLS trotz fehlender Management-Erreichbarkeit. Prüfe für c8 und b4 die Datenebene unabhängig vom "
     "Inventarzustand."),

    ("X46", "Python · Ranking after deduplication",
     "A collector ranks the most recent sample for each interface. Input order is chronological. Probe "
     "priority is higher utilization first and then lexicographic port name.\n"
     "rows = [('Gi2',95), ('Gi4',90), ('Gi3',80), ('Gi10',80), ('Gi2',70)]\n"
     "latest = dict(rows)\n"
     "ranked = sorted(latest.items(), key=lambda x: (-x[1], x[0]))\n"
     "poll = [name for name, load in ranked[:2]]\n"
     "Which two expressions evaluate to True?",
     ("poll == ['Gi4', 'Gi10']",
      "ranked[-1] == ('Gi2', 70)"),
     ("poll == ['Gi2', 'Gi4']",
      "poll == ['Gi4', 'Gi3']",
      "len(ranked) == len(rows)"),
     "Der letzte Wert pro Schlüssel überschreibt die alte Messung für Gi2. Bei 80 steht Gi10 im "
     "Zeichenkettenvergleich vor Gi3. Prüfe die vier Einträge des Wörterbuchs vor dem Sortieren."),

    ("X47", "JSON telemetry · Counter continuity",
     "An interval counts as idle only if both samples for the same ID are equal JSON integers. Missing "
     "values and resets are unknown. All rx values are nonnegative integers, null or missing.\n"
     "T0 [{\"id\":\"Gi1\",\"rx\":7},{\"id\":\"Gi2\",\"rx\":0},{\"id\":\"Gi3\",\"rx\":9},\n"
     "    {\"id\":\"Gi4\"},{\"id\":\"Gi5\",\"rx\":3}]\n"
     "T1 [{\"id\":\"Gi4\",\"rx\":0},{\"id\":\"Gi3\",\"rx\":0},{\"id\":\"Gi1\",\"rx\":7},\n"
     "    {\"id\":\"Gi5\",\"rx\":null},{\"id\":\"Gi2\",\"rx\":0}]\n"
     "before = {p[\"id\"]: p.get(\"rx\") for p in T0}\n"
     "idle = [p[\"id\"] for p in T1 if p.get(\"rx\") and\n"
     "        p.get(\"rx\") == before.get(p[\"id\"])]\n"
     "Which two statements identify the actual result and a safe correction?",
     ("The current list contains Gi1 alone.",
      "Replacing the first truth test with p.get(\"rx\") is not None restores Gi2 safely."),
     ("The current list contains both Gi1 and Gi2.",
      "Defaulting missing rx to 0 in both samples preserves the required meaning for Gi4.",
      "Joining T0 and T1 by array position instead of ID restores the two idle interfaces."),
     "Der Zahlenwert 0 ist in Python falsch im Wahrheitskontext. Die erste Bedingung verwirft so Gi2. "
     "Prüfe auf einen vorhandenen Zahlenwert und vergleiche über die ID. Ein fiktiver Nullzähler bei Gi4 "
     "erzeugt einen falschen Treffer."),

    ("X48", "Catalyst Center · Asynchronous jobs",
     "The client submits two independent resync jobs. It polls by task ID and marks a device synchronized "
     "only when its own task ends successfully. Responses arrive out of submission order.\n"
     "POST A -> 202 {\"response\":{\"taskId\":\"t7\"}}\n"
     "POST B -> 202 {\"response\":{\"taskId\":\"t8\"}}\n"
     "GET t8 -> 200 {\"response\":{\"isError\":false,\"endTime\":17326}}\n"
     "GET t7 -> 200 {\"response\":{\"isError\":false,\"progress\":\"Running\"}}\n"
     "GET t7 -> 200 {\"response\":{\"isError\":true,\"endTime\":17330,\n"
     "                            \"failureReason\":\"Device unreachable\"}}\n"
     "Which two conclusions belong in the final audit?",
     ("Only B qualifies for the synchronized count.",
      "All three status requests succeeded while one resync job failed."),
     ("A qualified immediately after the first successful GET for t7.",
      "Only A qualifies because the first completed response belongs to the first submission.",
      "The last task lookup failed at HTTP level and needs a transport retry."),
     "Die Zuordnung erfolgt nach taskId. t8 bestätigt B. Das erste isError=false bei t7 liefert noch kein "
     "Ende. Vergleiche den letzten HTTP-Status mit dem Fehler im Body, denn Abruf und Auftrag haben "
     "verschiedene Ergebnisse."),

    ("X49", "REST · Cache validation and backoff",
     "A client caches inventory v9. It must honor Retry-After independently for each resource. Retry times "
     "fall on scheduler ticks at 00, 10, 20, 30, 40 and 50 seconds of each minute. Use the first permitted "
     "tick.\n"
     "10:14:48 GET /inventory  If-None-Match: \"v9\" -> 304 ETag: \"v9\"\n"
     "10:14:52 GET /health -> 429 Retry-After: 35\n"
     "10:15:01 GET /sites  -> 503 Retry-After: 12\n"
     "Which two client actions conform to both HTTP responses and scheduler rules?",
     ("Serve the cached v9 body for this inventory request.",
      "Retry sites at 10:15:20 and health at 10:15:30."),
     ("Retry sites at 10:15:10 and health at 10:15:30.",
      "Defer both retries to 10:15:30 because the health backoff is longer.",
      "Remove the v9 body because the validation response supplied no payload."),
     "304 bestätigt den vorhandenen Body. Die Fristen enden um 10:15:13 und 10:15:27. Prüfe je Ressource "
     "den ersten folgenden Zehnsekundentakt. Eine gemeinsame Sperre würde sites unnötig verzögern."),

    ("X50", "EEM · Registration time and timers",
     "Both applets register at 09:00:00. At 09:03:30 an operator removes and immediately re-registers only "
     "BASELINE, restarting its timer. Logs are retained. Timing is exact and actions are instantaneous.\n"
     "event manager applet SAMPLE\n"
     " event timer watchdog time 90\n"
     " action 1.0 syslog msg \"Sample\"\n"
     "event manager applet BASELINE\n"
     " event timer countdown time 120\n"
     " action 1.0 syslog msg \"Baseline\"\n"
     "Which two observations apply at 09:05:45?",
     ("Three Sample messages are present, most recently at 09:04:30.",
      "Two Baseline messages are present, most recently at 09:05:30."),
     ("Two Sample messages are present because the registration reset both timers.",
      "Two Baseline messages are present, most recently at 09:04:00.",
      "Only one Baseline message is present because a countdown cannot fire again after re-registration."),
     "Der Watchdog behält sein Raster ab 09:00. Der Countdown feuert pro Registrierung einmal. Vergleiche "
     "die Zeitpunkte 09:02 und 09:05:30 mit der falschen Annahme eines dauerhaft wiederkehrenden "
     "Countdowns."),

    ("X51", "YANG · Atomic edit validation",
     "The configuration initially references profile gold at metric 90. Only profiles gold and silver "
     "exist. A leafref must resolve in the final tree. A transaction changes all listed leaves together or "
     "none. Assume each transaction starts from the initial state.\n"
     "leaf profile { type leafref { path '/profiles/profile/name'; } }\n"
     "leaf metric { type uint16 { range '10..100'; } }\n"
     "container state {\n"
     "  config false;\n"
     "  leaf selected { type string; }\n"
     "  leaf age { type uint32; }\n"
     "}\n"
     "Which two transactions can commit?",
     ("Set profile to silver and metric to 100.",
      "Set metric to 10 and remove the unreferenced profile silver."),
     ("Set profile to silver and state/selected to silver.",
      "Set metric to 90 and remove the referenced profile gold.",
      "Set profile to gold and state/age to 10."),
     "Die Grenzen 10 und 100 sind eingeschlossen. Beim Löschen muss die Referenz auf gold gültig bleiben. "
     "Prüfe auch das geerbte config false, ein schreibgeschütztes Kind verhindert die gesamte Änderung."),

    ("X52", "JSON · Parsing versus validation",
     "The receiver first parses strict JSON, then checks the device ID, numeric type and link state. It "
     "accepts a load increase of at least 5 percentage points from the last successful sample. Failed "
     "submissions leave the baseline unchanged.\n"
     "Baseline   {\"id\":\"R1\",\"load\":45,\"up\":true}\n"
     "Each independent candidate must identify the same device, contain a JSON number for load and keep up "
     "as Boolean true. Which two candidates are accepted?",
     ("{\"id\":\"R1\",\"load\":5e1,\"up\":true}",
      "{\"up\":true,\"load\":50.0,\"id\":\"R1\"}"),
     ("{\"id\":\"R1\",\"load\":\"50\",\"up\":true}",
      "{\"up\":1,\"id\":\"R1\",\"load\":51}",
      "{\"load\":49.9,\"id\":\"R1\",\"up\":true}"),
     "Alle Kandidaten sind syntaktisch lesbar. Erst die Validierung trennt String und Zahl sowie 1 und "
     "true. Vergleiche 45 plus fünf Prozentpunkte mit 5e1 und 50.0, beide erreichen den Grenzwert."),

    ("X53", "Orchestration · Stale desired state",
     "An agent on R1 polls every 5 minutes from 11:00 and enforces cached intent if the WAN is down. R2 is "
     "managed agentlessly by a central SSH runner every 5 minutes from 11:02. Missed remote jobs are "
     "skipped. Corrections take effect at polling time.\n"
     "11:02 Both devices have policy A.\n"
     "11:03 Management WAN fails.\n"
     "11:04 A local edit sets both to C.\n"
     "11:06 Central intent changes from A to B.\n"
     "11:11 WAN recovers. No event-triggered checks.\n"
     "11:12 SSH session to R2 opens, authorization rejects the write.\n"
     "11:14 Authorization restored.\n"
     "Which two observations will an independent configuration audit show?",
     ("At 11:13 R1 runs cached A and R2 still runs C.",
      "At 11:16 only R1 has applied B."),
     ("At 11:13 R1 runs B while R2 still runs C.",
      "At 11:14 R2 applies B as soon as authorization is restored.",
      "At 11:16 both devices run B after their first connected polls."),
     "R1 korrigiert auf die alte lokale Version und erhält B um 11:15. Bei R2 belegt die SSH-Sitzung keine "
     "erfolgreiche Änderung. Prüfe das Autorisierungsprotokoll. Die nächste Chance auf dem Router ohne "
     "Agent ist 11:17."),

    ("X54", "SD-WAN Manager · Path versus site outage",
     "Two SD-WAN Manager API pages describe tunnels from the same local edge. Keep the latest BFD state "
     "per peer and color. The service uses only eligible paths. Both transports are eligible for R8, but "
     "R9 voice must use biz-internet. Assume no fallback.\n"
     "Page 1 (time, peer, local color, state)\n"
     "14:06  R8  mpls          up\n"
     "14:05  R9  biz-internet  down\n"
     "14:02  R8  biz-internet  up\n"
     "Page 2\n"
     "14:04  R8  biz-internet  down\n"
     "14:03  R9  biz-internet  up\n"
     "14:05  R8  mpls          down\n"
     "14:06  R9  mpls          up\n"
     "Which two audit findings distinguish a failed path from a complete service outage?",
     ("R8 keeps an eligible path despite losing biz-internet.",
      "R9 has an up BFD session but no eligible path for voice."),
     ("R8 loses service because its last row on page 2 supersedes the earlier page.",
      "R9 keeps voice on MPLS because its timestamp is newer than the Internet failure.",
      "R8 can use both transports because the latest per-peer observation is up."),
     "Für R8 ist die MPLS-Meldung von 14:06 neuer als der Down-Eintrag der zweiten Seite. Bei R9 bleibt "
     "MPLS aktiv, ist aber für Voice nicht zulässig. Vergleiche je TLOC zuerst den Zeitstempel, dann den "
     "zulässigen Pfad."),

    ("X55", "Python · Inventory reconciliation",
     "The monitoring report should skip planned maintenance for missing-device alerts, preserve the entire "
     "inventory for unexpected-device alerts and count each device once. Device names are "
     "case-insensitive.\n"
     "expected = {'R1', 'R2', 'R3', 'R4', 'R5'}\n"
     "maintenance = {'R2', 'R4'}\n"
     "rows = [('r1',1), ('R1',1), ('R2',1), ('R3',0), ('R5',1), ('r6',1)]\n"
     "seen = {name.upper() for name, ok in rows if ok}\n"
     "missing = expected - maintenance - seen\n"
     "extra = seen - expected\n"
     "Which two assertions pass?",
     ("missing == {'R3'}",
      "extra == {'R6'}"),
     ("missing == {'R3', 'R4'}",
      "extra == {'R2', 'R6'}",
      "len(seen) == 5"),
     "Nur erfolgreiche Zeilen gelangen in seen. Die Großschreibung und die Menge vereinigen beide "
     "R1-Einträge. R3 bleibt offen. Vergleiche für extra den vollständigen Bestand, dadurch zählt R2 trotz "
     "Wartung weiter zum Inventar."),

    ("X56", "REST · Two concurrent writers",
     "Each PUT replaces the whole policy and requires the current If-Match. No writes occur except the "
     "ones shown. Client A owns metric only and must preserve every later change by others.\n"
     "A GET /policy/7 -> 200 ETag \"p4\"  {\"metric\":20,\"label\":\"A\",\"enabled\":true}\n"
     "B PUT If-Match \"p4\" {\"metric\":20,\"label\":\"B\",\"enabled\":true} -> 204 \"p5\"\n"
     "A PUT If-Match \"p4\" {\"metric\":30,\"label\":\"A\",\"enabled\":true} -> 412\n"
     "B PUT If-Match \"p5\" {\"metric\":20,\"label\":\"B\",\"enabled\":false} -> 204 \"p6\"\n"
     "Which two statements describe the stored state and a retry that preserves the other writer's "
     "changes?",
     ("Before retry the metric is 20 and the service is disabled.",
      "A can send metric 30, label B, enabled false and If-Match \"p6\"."),
     ("Before retry the metric is 30 and the service is disabled.",
      "A can send metric 30, label B, enabled false and If-Match \"p5\".",
      "A can send metric 30, label B, enabled true and If-Match \"p6\"."),
     "Der abgelehnte PUT von A schreibt nichts. Der zweite erfolgreiche PUT von B erzeugt p6 und "
     "deaktiviert den Dienst. Prüfe neben der Versionsbedingung auch den Inhalt. Ein altes enabled mit "
     "aktuellem ETag könnte Änderungen überschreiben."),

    ("X57", "Orchestration · Idempotent rollback",
     "A runner deploys v2 to batches [A,B], [C,D], [E,F] from v1. A batch commits only after both "
     "postchecks. On failure it rolls back both members, then halts. Earlier batches stay committed.\n"
     "A and B pass. C fails. D passes. Rollback completes on C but fails on D.\n"
     "actual = dict(A=2,B=2,C=1,D=2,E=1,F=1)\n"
     "committed = {\"A\",\"B\"}\n"
     "desired = {d: 2 if d in committed else 1 for d in actual}\n"
     "writes = [d for d in actual if actual[d] != desired[d]]\n"
     "The recovery runner applies desired only to writes. After a successful readback it recomputes "
     "writes. Which two assertions should pass?",
     ("Before recovery, writes == [\"D\"].",
      "After recovery, writes == [] and sum(actual.values()) == 8."),
     ("Before recovery, writes == [\"C\",\"D\"].",
      "After recovery, writes == [] and sum(actual.values()) == 9.",
      "After recovery, writes == [\"D\"] and sum(actual.values()) == 8."),
     "Das Soll enthält nur A und B auf v2. C wurde bereits zurückgesetzt, D trotz erfolgreichem Einzeltest "
     "nicht. Prüfe nach Korrektur von D erneut die Differenz. Zwei Geräte mit Version 2 und vier mit "
     "Version 1 ergeben acht."),
]
