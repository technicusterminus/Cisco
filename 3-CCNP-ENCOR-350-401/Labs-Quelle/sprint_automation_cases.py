"""Automation cases."""

CASES = [
    ("X38", "YANG · Candidate and list keys",
     "A YANG list uses the key pair (site, port). Cost is mandatory uint16 in 1..200 and active is boolean. "
     "No implicit type conversion. Running contains DAL/Gi1 and DAL/Gi2. The NETCONF client stages these "
     "successful operations.\n"
     "1   edit-config candidate   delete DAL/Gi2\n"
     "2   discard-changes\n"
     "3   edit-config candidate   create SEA/Gi1\n"
     "4   edit-config candidate   delete DAL/Gi1\n"
     "There is no commit. Which two create-only JSON records would each validate independently against the "
     "resulting candidate?",
     ("{\"site\":\"DAL\",\"port\":\"Gi1\",\"cost\":200,\"active\":false}",
      "{\"site\":\"SEA\",\"port\":\"Gi2\",\"cost\":80,\"active\":true}"),
     ("{\"site\":\"SEA\",\"port\":\"Gi1\",\"cost\":25,\"active\":true}",
      "{\"site\":\"DAL\",\"port\":\"Gi3\",\"cost\":90,\"active\":\"true\"}",
      "{\"site\":\"DAL\",\"port\":\"Gi2\",\"cost\":50,\"active\":false}"),
     "discard-changes stellt DAL/Gi2 wieder her. Danach enthält der Candidate DAL/Gi2 und SEA/Gi1. DAL/Gi1 "
     "ist frei, obwohl Running es noch führt. Für SEA/Gi2 ist das Schlüsselpaar neu. Bei DAL/Gi3 ist der "
     "Wahrheitswert als String kodiert."),

    ("X39", "Catalyst Center · Partial inventory results",
     "A Catalyst Center inventory snapshot is stable. Offsets start at 1. Each GET returns three raw rows "
     "or all remaining rows if fewer. The client requests pages until it gets an empty one.\n"
     "Row   ID  Family   Reachability\n"
     " 1    a1  switch   Up\n"
     " 2    b2  router   Unreachable\n"
     " 3    c3  switch   Unreachable\n"
     " 4    d4  switch   Up\n"
     " 5    e5  router   Up\n"
     " 6    f6  switch   Unreachable\n"
     " 7    g7  router   Up\n"
     "The current loop starts with offset = 1. export appends every ID supplied.\n"
     "page = get_devices(offset, limit=3)\n"
     "if not page: break\n"
     "hits = [x for x in page if x.status == 'Unreachable']\n"
     "export([x.id for x in hits if x.family == 'switch'])\n"
     "offset += len(hits)\n"
     "Which two traces are correct for the current loop or the stated edit?",
     ("Current loop   first three offsets are 1, 3, 4.",
      "Use len(page)   exported IDs are c3, f6 and the final GET uses offset 8."),
     ("Current loop   the first three exports append c3, f6, f6 in total.",
      "Use len(page)   the final GET uses offset 7 and returns no rows.",
      "Filter switch family inside hits as well   the third GET uses offset 4."),
     "Im ersten Durchlauf zählen b2 und c3 für den Sprung, aber nur c3 für die Ausgabe. Ab Offset 3 "
     "erscheint c3 erneut. Die dritte Seite ab 4 liefert f6. Der Sprung um die Rohzeilenzahl führt über 1, "
     "4 und 7 zur leeren Seite 8. Mit dem zusätzlichen Filter wären die ersten Offsets 1, 2 und 3."),

    ("X40", "EEM · Event window versus pattern",
     "Each EEM detector starts empty and counts matches across all interfaces in a rolling 30-second "
     "window. Run each proposed PORT expression independently in the pattern below.\n"
     "event syslog pattern \"Gi1/0/PORT, changed state to down\" occurs 2 period 30\n"
     "12:00:02 Interface Gi1/0/1, changed state to down\n"
     "12:00:07 Interface Gi1/0/1, changed state to up\n"
     "12:00:13 Interface Gi1/0/12, changed state to down\n"
     "12:00:35 Interface Gi1/0/2, changed state to down\n"
     "12:00:41 Interface Gi1/0/1, changed state to down\n"
     "Which two rows correctly pair PORT with its first trigger time?",
     ("[12]       12:00:41",
      "[0-9]+     12:00:13"),
     ("1[02]      12:00:35",
      "[12]+      12:00:35",
      "[0-9]      12:00:13"),
     "Bei einer einzelnen Ziffer muss direkt das Komma folgen. Port 12 scheidet aus und das erste Ereignis "
     "ist um 12:00:35 zu alt. Mit Plus passt auch Port 12, dadurch lösen beide Varianten mit Plus schon um "
     "12:00:13 aus. Das Muster 1[02] trifft hier nur einmal."),

    ("X41", "Python · Cumulative counters",
     "The poller receives cumulative per-site failure counters in time order. Its first sample per site is "
     "a baseline. A lower value means a reset to zero between samples.\n"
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
      "flagged == ['S1'] and sum(last.values()) == 6"),
     ("totals == {'S1':4, 'S2':4}",
      "flagged == ['S1', 'S2'] and delta == 4",
      "last == {'S1':2, 'S2':4} and prev == 3"),
     "Die erste Probe jedes Standorts trägt null bei. Für S1 kommen 4 und nach dem Reset 2 hinzu. S2 "
     "erreicht genau 4 und bleibt unter der Alarmschwelle. Der letzte Schritt beginnt bei 0 und erhöht auf "
     "4. In last stehen zum Schluss 2 und 4."),

    ("X42", "Orchestration · Timing and reachability",
     "A branch permits only outbound TCP/443 and its replies across the WAN. Routers provide NETCONF over "
     "SSH on TCP/830 inside the branch. Call Home, tunnels and resident router agents are disabled. The "
     "central intent service exposes HTTPS. A branch runner can poll it, apply two serial NETCONF batches "
     "and verify both devices locally.\n"
     "Times in seconds   HTTPS pull 15    each batch 35\n"
     "The eight-minute deadline starts when a change is published, even just after a poll. Poll periods are "
     "start-to-start. The readback shown is the total after both batches. Which two plans meet both the "
     "access policy and deadline?",
     ("Branch HTTPS pull, local NETCONF   period 360 s   readback 30 s",
      "Branch HTTPS pull, local NETCONF   period 320 s   readback 60 s"),
     ("Branch HTTPS pull, local NETCONF   period 360 s   readback 40 s",
      "Central HTTPS push, local NETCONF  period 300 s   readback 45 s",
      "Branch HTTPS pull, central NETCONF period 330 s   readback 45 s"),
     "Nur der lokale Runner kann HTTPS nach außen initiieren und die Router intern über TCP/830 erreichen. "
     "Zur Pollperiode kommen 15 plus zweimal 35 Sekunden und die Rücklesung. Das ergibt 475, 465 und 485 "
     "Sekunden für die drei lokal ausführbaren Pläne."),

    ("X43", "JSON Merge Patch · Successive edits",
     "Both requests use Content-Type application/merge-patch+json (RFC 7396). The server returns 204 twice "
     "and adds no defaults.\n"
     "Initial\n"
     "{\"site\":\"A\",\"snmp\":{\"enabled\":true,\"port\":161},\"tags\":[\"edge\",\"west\"]}\n"
     "PATCH 1\n"
     "{\"snmp\":{\"port\":null},\"tags\":[\"north\"],\"audit\":{\"id\":7}}\n"
     "PATCH 2\n"
     "{\"snmp\":{\"enabled\":false},\"tags\":[],\"audit\":{\"id\":null},\"zone\":null}\n"
     "A Python client decodes the final representation into doc. Which two checks pass?",
     ("doc['snmp'] == {'enabled': False}",
      "len(doc) == 4 and doc.get('audit') == {}"),
     ("'zone' in doc and doc['zone'] is None",
      "doc['tags'] == ['north']",
      "len(doc) == 3 and 'audit' not in doc"),
     "Der erste Patch entfernt port. Der zweite entfernt id aus audit und behält das nun leere Objekt. Das "
     "Array wird durch eine leere Liste ersetzt. zone entsteht nicht. Es bleiben site, snmp, tags und "
     "audit."),

    ("X44", "EEM · Saved CLI output",
     "Run the applet three times with a fresh context. All CLI actions succeed. The table shows the line "
     "protocol states in the two returned lines.\n"
     "action 1.0 cli command \"enable\"\n"
     "action 2.0 cli command \"show interfaces Gi1 | include line protocol\"\n"
     "action 2.1 set first \"$_cli_result\"\n"
     "action 3.0 cli command \"show interfaces Gi2 | include line protocol\"\n"
     "action 4.0 regexp \"line protocol is down\" \"$first\"\n"
     "action 5.0 if $_regexp_result eq \"1\"\n"
     "action 6.0  syslog msg \"Snapshot $_cli_result\"\n"
     "action 7.0 end\n"
     "Run   Gi1    Gi2\n"
     "1     down   up\n"
     "2     up     down\n"
     "3     down   down\n"
     "Which two observations match the resulting log?",
     ("Run 1 includes Gi2 with line protocol up.",
      "Run 3 includes Gi2 with line protocol down."),
     ("Run 1 includes Gi1 with line protocol down.",
      "Run 2 includes Gi2 with line protocol down.",
      "Run 3 includes Gi1 with line protocol down."),
     "Die Bedingung prüft die gespeicherte Ausgabe von Gi1 und trifft in den Läufen 1 und 3. Die Meldung "
     "enthält die jüngste CLI-Ausgabe und damit jeweils Gi2. Im zweiten Lauf ist Gi2 zwar down, der Test "
     "auf Gi1 schlägt aber fehl."),

    ("X45", "SD-WAN Manager · Reachability versus path health",
     "The SD-WAN Manager report joins inventory to hub BFD by system IP. A device goes on the outage list "
     "only if all its configured hub paths are down. For each (system IP, color) keep the highest sample "
     "sequence. Each device has both colors. The API pages overlap.\n"
     "UUID   Site   System IP    Management\n"
     "a7     110    10.0.0.7     unreachable\n"
     "b4     220    10.0.0.4     unreachable\n"
     "c8     110    10.0.0.8     reachable\n"
     "d6     220    10.0.0.6     reachable\n"
     "e3     330    10.0.0.3     reachable\n"
     "System IP suffix    .8       .7       .4       .6       .3\n"
     "MPLS seq 8          down     up       up       down     down\n"
     "INET seq 9          down     down     down     up       up\n"
     "Page 2 overrides by sequence\n"
     ".7 MPLS 7 down   .4 MPLS 10 down   .8 INET 7 up   .6 INET 8 down\n"
     "Which two inventory rows belong in the outage list?",
     ("Site 110   c8",
      "Site 220   b4"),
     ("Site 110   a7",
      "Site 220   d6",
      "Site 330   e3"),
     "Die zweite Seite liefert nur für .4 eine neuere Messung. Damit sind bei b4 und c8 beide Pfade "
     "ausgefallen. a7 behält MPLS, d6 und e3 behalten Internet. Der Managementstatus entscheidet nicht über "
     "den Zustand der Datenpfade."),

    ("X46", "Python · Ranking after deduplication",
     "A collector ranks each interface using chronological samples. Probe priority is higher utilization "
     "first and then lexicographic port name.\n"
     "rows = [('Gi2',95), ('Gi4',90), ('Gi3',80), ('Gi10',80), ('Gi2',70)]\n"
     "latest = dict(rows)\n"
     "ranked = sorted(latest.items(), key=lambda x: (-x[1], x[0]))\n"
     "poll = [name for name, load in ranked[:2]]\n"
     "later = dict(ranked[2:])\n"
     "Which two expressions evaluate to True?",
     ("poll == ['Gi4', 'Gi10']",
      "sum(later.values()) == 150"),
     ("list(later) == ['Gi10', 'Gi2']",
      "ranked[-1] == ('Gi3', 80)",
      "sum(latest.values()) == 345"),
     "Das Wörterbuch ersetzt 95 durch 70 für Gi2. Bei 80 steht Gi10 im Zeichenkettenvergleich vor Gi3. Gi4 "
     "und Gi10 werden abgefragt, Gi3 und Gi2 bleiben mit zusammen 150 übrig. Die vier letzten Werte ergeben "
     "320."),

    ("X47", "JSON telemetry · Counter continuity",
     "A telemetry interval counts as idle only if both samples for an ID are equal JSON integers. Missing "
     "values and resets are unknown. All rx values are nonnegative integers, null or missing.\n"
     "T0 [{\"id\":\"Gi1\",\"rx\":7},{\"id\":\"Gi2\",\"rx\":0},{\"id\":\"Gi3\",\"rx\":9},\n"
     "    {\"id\":\"Gi4\"},{\"id\":\"Gi5\",\"rx\":null}]\n"
     "T1 [{\"id\":\"Gi4\",\"rx\":0},{\"id\":\"Gi3\",\"rx\":0},{\"id\":\"Gi1\",\"rx\":7},\n"
     "    {\"id\":\"Gi5\"},{\"id\":\"Gi2\",\"rx\":0}]\n"
     "before = {p[\"id\"]: p.get(\"rx\") for p in T0}\n"
     "for p in T1:\n"
     "    a, b = before.get(p[\"id\"]), p.get(\"rx\")\n"
     "    if CHECK:\n"
     "        idle.append(p[\"id\"])\n"
     "Which two replacements for CHECK correctly classify arbitrary permitted samples?",
     ("a == b and a is not None",
      "isinstance(b, int) and b == a"),
     ("a == b and bool(b)",
      "(a or 0) == b and b is not None",
      "a == b and 'id' in p"),
     "Gi1 und Gi2 sind inaktiv. Ein Vergleich auf Gleichheit braucht zusätzlich einen gültigen Messwert, "
     "sonst erscheint Gi5 fälschlich in der Liste. bool verwirft den echten Nullwert bei Gi2. Ein "
     "Ersatzwert 0 macht aus der fehlenden Probe von Gi4 einen Treffer."),

    ("X48", "Catalyst Center · Asynchronous jobs",
     "A client resynchronizes devices using Catalyst Center tasks. The latest submission per device "
     "supersedes older ones even if an old task completes later. A terminal task has endTime. A timer "
     "retries status lookups on HTTP 503 with the same task ID. All events are in order.\n"
     "POST A -> 202 taskId t7        POST B -> 202 taskId t8\n"
     "POST A -> 202 taskId t9        POST C -> 202 taskId t6\n"
     "GET t8 -> 503\n"
     "GET t9 -> 200 {\"isError\":true,\"endTime\":17330}\n"
     "GET t6 -> 200 {\"isError\":false,\"progress\":\"Running\"}\n"
     "GET t8 -> 200 {\"isError\":false,\"endTime\":17331}\n"
     "GET t7 -> 200 {\"isError\":false,\"endTime\":17332}\n"
     "Which two audit entries follow from this trace?",
     ("A is failed on the latest submission despite the last completed task.",
      "The only synchronized device required two status lookups."),
     ("Two devices qualify for synchronization and one remains pending.",
      "C and B both qualify on their latest successful status lookups.",
      "The task audit contains two terminal failures and two terminal successes."),
     "Für A zählt t9, obwohl t7 später endet. Nur B wird nach dem zweiten GET auf t8 bestätigt. Bei C fehlt "
     "das Ende des Auftrags. Die 503 betrifft einen einzelnen HTTP-Abruf und ist kein weiterer "
     "gescheiterter Auftrag."),

    ("X49", "REST · Cache validation and backoff",
     "A client stores inventory v9 and sites s3. It must honor Retry-After independently for each resource. "
     "Retry times fall on scheduler ticks at 00, 10, 20, 30, 40 and 50 seconds of each minute. Use the "
     "first permitted tick. Failed validations cannot serve stale data.\n"
     "10:14:48 GET /inventory  If-None-Match: \"v9\" -> 304 ETag: \"v9\"\n"
     "10:14:52 GET /health -> 429 Retry-After: 35\n"
     "10:15:01 GET /sites  If-None-Match: \"s3\" -> 503 Retry-After: 12\n"
     "Which two client actions conform to both HTTP responses and scheduler rules?",
     ("Serve the cached v9 body for this inventory request.",
      "Retry sites at 10:15:20 and health at 10:15:30."),
     ("Retry sites at 10:15:10 and health at 10:15:30.",
      "Serve s3 for this request while scheduling revalidation at 10:15:20.",
      "Fetch an unconditional inventory body to complete validation."),
     "304 bestätigt den vorhandenen Body für v9. Die 503 bestätigt s3 dagegen nicht. Die Fristen enden um "
     "10:15:13 und 10:15:27. Für jede Ressource zählt der erste folgende Zehnsekundentakt."),

    ("X50", "EEM · Registration time and timers",
     "Both applets register at 09:00:00. At 09:03:30 an operator removes and immediately re-registers only "
     "BASELINE, restarting its timer. Logs are retained. Timing is exact and actions are instantaneous.\n"
     "event manager applet SAMPLE\n"
     " event timer watchdog time 90\n"
     " action 1.0 syslog msg \"Sample\"\n"
     "event manager applet BASELINE\n"
     " event timer countdown time 120\n"
     " action 1.0 syslog msg \"Baseline\"\n"
     "Which two log observations are correct?",
     ("At 09:04:30 the log records its third Sample.",
      "At 09:05:30 the log records its second Baseline."),
     ("At 09:03:15 the combined message count is two.",
      "At 09:04:15 the latest Baseline is 15 seconds old.",
      "At 09:05:45 the combined message count is six."),
     "Der Watchdog meldet sich um 09:01:30, 09:03:00 und 09:04:30. Der Countdown feuert pro Registrierung "
     "einmal, um 09:02:00 und 09:05:30. Damit liegen um 09:03:15 drei Einträge vor und um 09:05:45 fünf."),

    ("X51", "YANG · Atomic edit validation",
     "The configuration initially references gold at metric 90. Only profiles gold and silver exist. A "
     "leafref must resolve in the final tree. Edits are atomic. Each proposal starts from the initial "
     "state.\n"
     "leaf profile { type leafref { path '/profiles/profile/name'; } }\n"
     "leaf metric { type uint16 { range '10..100'; } }\n"
     "container state {\n"
     "  config false;\n"
     "  leaf selected { type string; }\n"
     "  leaf age { type uint32; }\n"
     "}\n"
     "Which two transactions can commit?",
     ("Delete gold, set profile to silver and set metric to 100.",
      "Create bronze, set profile to bronze and set metric to 10."),
     ("Delete silver, set profile to silver and set metric to 90.",
      "Create bronze, set state/selected to bronze and set metric to 10.",
      "Delete gold, create bronze and set metric to 100."),
     "Am Ende muss die Referenz auf ein vorhandenes Profil zeigen. Der Wechsel zu silver erlaubt das "
     "Löschen von gold. Ein neues bronze darf sofort referenziert werden. Beide Grenzwerte sind gültig. "
     "state/selected erbt config false und lässt sich nicht schreiben."),

    ("X52", "JSON · Parsing versus validation",
     "The receiver first parses strict JSON. A valid sample must match the baseline ID, have Boolean true "
     "for up and raise numeric load by at least five percentage points. No type conversion occurs.\n"
     "Baseline   {\"id\":\"R1\",\"load\":45,\"up\":true}\n"
     "Evaluate each record against the baseline independently. Which two records does the receiver accept?",
     ("{\"id\":\"R1\",\"load\":5e1,\"up\":true}",
      "{\"up\":true,\"load\":52.5,\"id\":\"R1\"}"),
     ("{\"id\":\"R1\",\"load\":\"52.5\",\"up\":true}",
      "{\"up\":1,\"id\":\"R1\",\"load\":51}",
      "{\"load\":4.99e1,\"id\":\"R1\",\"up\":true}"),
     "Alle Datensätze sind syntaktisch gültig. Der Grenzwert liegt bei 50. 5e1 erreicht ihn genau, 52.5 "
     "liegt darüber und 4.99e1 ergibt 49,9. Die Zeichenkette ist keine Zahl und der Zahlenwert 1 kein "
     "JSON-Wahrheitswert."),

    ("X53", "Orchestration · Stale desired state",
     "R1's agent polls at 11:00 and every five minutes. It enforces cached intent on a failed pull. R2 uses "
     "central agentless SSH at 11:02 and every five minutes. Failed jobs are skipped. Writes are immediate. "
     "No event triggers.\n"
     "11:02   Both devices and the R1 cache hold policy A.\n"
     "11:03   Management WAN fails.\n"
     "11:04   Local engineers set both devices to C.\n"
     "11:06   Central intent changes to B.\n"
     "11:11   WAN returns.\n"
     "11:12   R2 permits SSH login and rejects command authorization.\n"
     "11:14   R2 authorization restored.\n"
     "11:16   Central intent changes to D.\n"
     "11:18   Local engineers set only R1 to C.\n"
     "Which two readbacks give both active policies at the stated time?",
     ("11:13:30   R1 A   R2 C",
      "11:19:30   R1 C   R2 D"),
     ("11:08:30   R1 C   R2 C",
      "11:15:30   R1 B   R2 B",
      "11:17:30   R1 D   R2 D"),
     "R1 stellt um 11:05 und 11:10 die gespeicherte Version A her. R2 bleibt nach dem abgelehnten Befehl "
     "auf C. Um 11:15 übernimmt R1 noch B, um 11:17 holt R2 bereits D. Der lokale Eingriff um 11:18 bleibt "
     "auf R1 bis 11:20 bestehen."),

    ("X54", "SD-WAN Manager · Path versus site outage",
     "SD-WAN Manager returns overlapping BFD pages from one edge. Keep the highest sequence per (peer, "
     "local color). Voice requires an up BFD session, loss at most 1% and an eligible color. Voice may use "
     "either color for R8 but only biz-internet for R9. Data may use either up color without a loss check.\n"
     "Seq   Peer    Local color     BFD    Loss\n"
     " 18    R8     mpls            up     1.0%\n"
     " 14    R9     biz-internet    up     0.4%\n"
     " 17    R8     biz-internet    up     1.3%\n"
     " 20    R9     mpls            up     0.2%\n"
     "Page 2\n"
     " 16    R8     biz-internet    down    -\n"
     " 19    R9     biz-internet    down    -\n"
     " 15    R8     mpls            down    -\n"
     " 17    R9     mpls            up     1.4%\n"
     "Which two entries give the correct eligible path counts for the class and peer?",
     ("R8   data    2",
      "R9   voice   0"),
     ("R8   voice   2",
      "R9   data    2",
      "R8   voice   0"),
     "Für R8 sind die Meldungen 18 und 17 aktuell. Beide Pfade tragen Daten, nur MPLS hält die Voice-Grenze "
     "ein. Bei R9 bleibt MPLS für Daten verfügbar. Die Voice-Richtlinie lässt nur den ausgefallenen "
     "Internetpfad zu."),

    ("X55", "Python · Inventory reconciliation",
     "The monitoring report uses the last poll result per device, skips maintenance for missing-device "
     "alerts and checks unexpected devices against the full inventory. Input is chronological.\n"
     "expected = {'R1', 'R2', 'R3', 'R4', 'R5'}\n"
     "maintenance = {'R2', 'R4'}\n"
     "rows = [('r1',1), ('R3',1), ('R2',1), ('r3',0), ('R5',1), ('r6',1)]\n"
     "latest = {name.upper(): ok for name, ok in rows}\n"
     "seen = {name for name, ok in latest.items() if ok}\n"
     "missing = expected - maintenance - seen\n"
     "extra = seen - expected\n"
     "Which two assertions pass?",
     ("missing == {'R3'}",
      "extra == {'R6'} and len(seen) == 4"),
     ("missing == {'R3', 'R4'}",
      "extra == {'R2', 'R6'} and len(latest) == 5",
      "'R3' in seen and len(seen) == 5"),
     "Der spätere Eintrag r3 überschreibt den Erfolg von R3 mit 0. seen enthält R1, R2, R5 und R6. R4 fehlt "
     "in der Messung, ist aber in Wartung. Beim Abgleich auf unerwartete Geräte bleibt R2 Teil des "
     "Inventars, daher ist nur R6 zusätzlich."),

    ("X56", "REST · Two concurrent writers",
     "Each PUT replaces the entire policy. A matching strong ETag returns 204, a stale one 412. No other "
     "writes occur. A owns metric only. B owns label and enabled. A retries once with metric 30 and "
     "must preserve every successful edit by B.\n"
     "A GET -> 200 \"p4\"  {\"metric\":20,\"label\":\"A\",\"enabled\":true}\n"
     "B PUT \"p4\" {\"metric\":20,\"label\":\"B\",\"enabled\":true}  -> 204 \"p5\"\n"
     "A PUT \"p4\" {\"metric\":30,\"label\":\"A\",\"enabled\":true}  -> 412\n"
     "B PUT \"p5\" {\"metric\":20,\"label\":\"B\",\"enabled\":false} -> 204 \"p6\"\n"
     "Each candidate gives A's If-Match, full body as (metric,label,enabled), expected status and "
     "compliance of the resulting state with the goal. Which two predictions are correct?",
     ("\"p6\"    (30,B,false)    204    compliant",
      "\"p6\"    (30,B,true)     204    noncompliant"),
     ("\"p5\"    (30,B,false)    204    compliant",
      "\"p6\"    (30,A,false)    412    noncompliant",
      "\"p4\"    (30,A,true)     412    compliant"),
     "Nur p6 ist aktuell. Ein PUT mit p6 kann trotzdem fremde Änderungen überschreiben. Nur der Inhalt 30, "
     "B und false erfüllt das Ziel. Bei älteren ETags bleibt die Metrik nach 412 bei 20. Der Server prüft "
     "die Version unabhängig von der fachlichen Zuständigkeit."),

    ("X57", "Orchestration · Idempotent rollback",
     "A runner deploys v2 in batches AB, CD, EF. Only batches with both checks successful commit. On "
     "failure it requests rollback of that batch, then halts. Earlier commits stand. The recovery inventory "
     "also includes out-of-band edits.\n"
     "Checks     A pass   B pass   C fail   D pass\n"
     "Readback   A=2      B=1      C=1      D=2      E=1      F=2\n"
     "actual = dict(A=2,B=1,C=1,D=2,E=1,F=2)\n"
     "committed = set('AB')\n"
     "def plan():\n"
     "    return {d: 1 + (d in committed) for d,v in actual.items()\n"
     "            if v != 1 + (d in committed)}\n"
     "The runner applies plan() in key order. The first pass times out on D before writing it and stops. A "
     "fresh readback precedes each retry. The second pass succeeds. Which two audit checks pass?",
     ("The first plan contains three keys and its values sum to 4.",
      "After the timeout plan() returns {'D':1, 'F':1}."),
     ("The first plan contains two keys and both values are 1.",
      "After the timeout sum(actual.values()) is 8.",
      "After the second pass plan() returns {'B':2}."),
     "Der Sollzustand folgt der bestätigten Charge AB. B muss auf 2, D und F zurück auf 1. Nach dem "
     "erfolgreichen Schreiben von B bricht der erste Lauf bei D ab. Die Summe ist dann 10. Der zweite Lauf "
     "korrigiert nur D und F. Danach ist der Plan leer und die Summe 8."),
]
