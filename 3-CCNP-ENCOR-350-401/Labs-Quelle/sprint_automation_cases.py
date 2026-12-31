"""Automation cases."""

CASES = [
    ("X38", "YANG list keys and JSON types",
     "A YANG list uses the key \"site port\". Both keys are strings. Each entry also requires a uint16 cost "
     "in the range 1..200 and a boolean active flag. The list currently contains one entry.\n"
     '{"site":"DAL","port":"Gi1","cost":80,"active":true}\n'
     "Which two entries could each be appended independently without violating the model?",
     ('{"site":"SEA","port":"Gi1","cost":200,"active":false}',
      '{"site":"DAL","port":"Gi2","cost":25,"active":true}'),
     ('{"site":"DAL","port":"Gi1","cost":40,"active":false}',
      '{"site":"SEA","port":"Gi2","cost":90,"active":"true"}',
      '{"site":"DAL","port":"Gi3","cost":201,"active":true}'),
     "Erst das Paar aus Standort und Port muss eindeutig sein. Ein anderer Kostenwert ändert den Schlüssel nicht. "
     "Die Obergrenze 200 ist zulässig, und ein boolescher Wert steht in JSON ohne Anführungszeichen."),

    ("X39", "Catalyst Center inventory pagination",
     "A Catalyst Center inventory snapshot contains five devices in stable order. The API numbers the first "
     "record as offset 1 and limits each response to two devices. The report counts unreachable switches only.\n"
     "GET /dna/intent/api/v1/network-device?offset=1&limit=2\n"
     "SW1 switch Unreachable | R1 router Unreachable\n"
     "GET /dna/intent/api/v1/network-device?offset=3&limit=2\n"
     "SW2 switch Reachable | SW3 switch Unreachable\n"
     "Which two statements describe the report and the next request?",
     ("Two devices in the retrieved pages qualify for the report.",
      "A request with offset=5&limit=2 retrieves the last device alone."),
     ("Three devices in the retrieved pages qualify for the report.",
      "A request with offset=4&limit=2 retrieves the last device alone.",
      "The final count must be exactly three unreachable switches."),
     "SW1 und SW3 erfüllen beide Bedingungen. R1 ist ein Router. Die zweite Seite umfasst die Positionen 3 und 4. "
     "Erst der Abruf ab Position 5 zeigt, ob ein weiterer Switch in den Bericht gehört."),

    ("X40", "EEM syslog event detection",
     "An EEM detector starts with an empty counter. It evaluates one stream of interface messages.\n"
     'event syslog pattern "Interface Gi1/0/[12], changed state to down" occurs 2 period 30\n'
     'action 1.0 syslog msg "Check access links"\n'
     "12:00:02 Interface Gi1/0/1, changed state to down\n"
     "12:00:07 Interface Gi1/0/1, changed state to up\n"
     "12:00:13 Interface Gi1/0/12, changed state to down\n"
     "12:00:24 Interface Gi1/0/2, changed state to down\n"
     "Which two conclusions follow from this sequence?",
     ("The message at 12:00:24 causes the first alert.",
      "The comma after the character class excludes Gi1/0/12."),
     ("The message at 12:00:13 causes the first alert.",
      "The up transition clears the detector's occurrence count.",
      "The detector needs two down events on the same port."),
     "Auf [12] muss sofort ein Komma folgen. Damit zählen die Down-Meldungen für Port 1 und Port 2 im Abstand "
     "von 22 Sekunden. Die Up-Meldung erfüllt das Muster nicht und setzt den Zähler auch nicht zurück."),

    ("X41", "Python aggregation by site",
     "A script reports the number of failed checks in the most recent polling window.\n"
     "rows = [('S1', 2), ('S2', 0), ('S1', 3), ('S3', 4), ('S2', 2)]\n"
     "totals = {}\n"
     "for site, n in rows:\n"
     "    if n:\n"
     "        totals[site] = totals.get(site, 0) + n\n"
     "flagged = [s for s in totals if totals[s] > 4]\n"
     "Which two expressions evaluate to True after this code runs?",
     ("totals['S1'] == 5", "flagged == ['S1']"),
     ("len(totals) == 2", "totals.get('S2', 0) == 0", "flagged == ['S1', 'S3']"),
     "S1 kommt durch Addition auf 5. Für S2 wird die erste Zeile mit 0 übersprungen, die spätere 2 aber übernommen. "
     "S3 erreicht genau 4 und verfehlt damit die strikte Bedingung > 4."),

    ("X42", "Agent and agentless connectivity",
     "A branch firewall permits outbound HTTPS and return traffic only. A local runner can reach all routers "
     "over NETCONF. Each router can also run a resident HTTPS pull agent. A new approved policy must take "
     "effect within 8 minutes even if published just after a poll. Polling and applying together take at most "
     "45 seconds. Links remain healthy.\n"
     "Which two designs meet both the traffic rule and the deadline?",
     ("Each router agent pulls the policy over HTTPS every 6 minutes.",
      "The branch runner polls over HTTPS every 7 minutes and uses local NETCONF."),
     ("The central server opens NETCONF sessions to the routers every 5 minutes.",
      "Each router agent pulls the policy over HTTPS every 8 minutes.",
      "The central server pushes over HTTPS to the branch runner every 6 minutes."),
     "Beide zulässigen Abläufe beginnen in der Filiale. Der lokale Runner verwaltet die Router agentenlos. "
     "Bei einem Intervall von sieben Minuten dauert es maximal 7 Minuten und 45 Sekunden bis zur Umsetzung. "
     "Ein Acht-Minuten-Intervall kann die Frist überschreiten."),

    ("X43", "JSON Merge Patch",
     "An inventory service processes application/merge-patch+json. Object members merge recursively, a null "
     "member removes that key, and a supplied array replaces the old array. The service adds no defaults.\n"
     'Current document\n{"site":"A","snmp":{"enabled":true,"port":161},"tags":["edge","west"]}\n'
     'Patch\n{"snmp":{"port":null},"tags":["north"]}\n'
     "Which two checks pass on the resulting document?",
     ("The snmp object contains only the member enabled with value true.",
      "The tags array has length one and contains the string north."),
     ("The snmp object contains a port member with the value null.",
      "The tags array contains edge, west and north in that order.",
      "The root object has only the two members snmp and tags."),
     "Der Patch entfernt gezielt port. Die nicht genannten Felder enabled und site bleiben bestehen. "
     "Das Array wird als Ganzes ersetzt, sodass nur north übrig bleibt."),

    ("X44", "EEM CLI output and regular expressions",
     "An EEM watchdog runs the following actions. Both show commands succeed.\n"
     'action 1.0 cli command "enable"\n'
     'action 2.0 cli command "show interfaces Gi1 | include line protocol"\n'
     'action 2.1 set first "$_cli_result"\n'
     'action 3.0 cli command "show interfaces Gi2 | include line protocol"\n'
     'action 4.0 regexp "line protocol is down" "$first"\n'
     'action 5.0 if $_regexp_result eq "1"\n'
     'action 6.0  syslog msg "Snapshot $_cli_result"\n'
     "action 7.0 end\n"
     "Gi1 is up, line protocol is down\n"
     "Gi2 is up, line protocol is up\n"
     "Which two statements describe this run?",
     ("The test succeeds because the saved Gi1 output matches.",
      "The Snapshot message includes the current Gi2 output."),
     ("The test fails because Gi2 reports its line protocol up.",
      "The Snapshot message includes only the saved Gi1 output.",
      "The regular expression replaces $_cli_result with the matched text."),
     "first bewahrt die Ausgabe von Gi1 für den Test auf. Der zweite CLI-Befehl überschreibt $_cli_result "
     "mit der Ausgabe von Gi2. Die Logmeldung liest diese Variable und zeigt deshalb Gi2."),

    ("X45", "SD-WAN Manager API device correlation",
     "A Cisco SD-WAN Manager report joins two API responses using system-ip. The inventory includes two "
     "routers at the same site. The report lists each site with at least one unreachable device and counts "
     "only the unreachable devices there.\n"
     "Inventory (uuid, site-id, system-ip)\n"
     "a7  110  10.0.0.7\nb4  220  10.0.0.4\nc8  110  10.0.0.8\n"
     "Status (system-ip, reachability)\n"
     "10.0.0.8  unreachable\n10.0.0.7  reachable\n10.0.0.4  unreachable\n"
     "Which two entries belong in the report?",
     ("Site 110 has one unreachable device, c8.",
      "Site 220 has one unreachable device, b4."),
     ("Site 110 has one unreachable device, a7.",
      "Site 220 has no unreachable devices.",
      "Site 110 has two unreachable devices, a7 and c8."),
     "Die Zeilen stehen in unterschiedlicher Reihenfolge. Die System-IP 10.0.0.8 gehört zu c8, die 10.0.0.4 "
     "zu b4. Am Standort 110 ist a7 weiterhin erreichbar."),

    ("X46", "Python sorting and slicing",
     "A collector ranks links by utilization and selects two links for detailed polling.\n"
     "links = [('Gi2', 70), ('Gi4', 95), ('Gi3', 80), ('Gi1', 80)]\n"
     "ranked = sorted(links, key=lambda x: (-x[1], x[0]))\n"
     "poll = [name for name, load in ranked[:2]]\n"
     "Which two expressions evaluate to True?",
     ("poll == ['Gi4', 'Gi1']", "links[0] == ('Gi2', 70)"),
     ("poll == ['Gi4', 'Gi3']", "ranked[-1] == ('Gi4', 95)", "len(ranked) == len(poll)"),
     "Das negative erste Sortierkriterium bringt die höchste Auslastung nach vorn. Bei 80 entscheidet der Name "
     "zugunsten von Gi1. sorted erzeugt eine neue Liste, und der Ausschnitt begrenzt nur poll."),

    ("X47", "Nested JSON and missing values",
     "A dashboard reads this JSON document. Array indexes start at zero. A port is confirmed idle only if "
     "its counters object contains an integer rx equal to zero. Missing values and null mean unknown.\n"
     '{"ports":[{"id":"Gi3","counters":{"rx":null}},\n'
     '          {"id":"Gi1","counters":{"rx":0}},\n'
     '          {"id":"Gi4","counters":{}},\n'
     '          {"id":"Gi2","counters":{"rx":"0"}}]}\n'
     "Which two statements describe the decoded data?",
     ("ports[1].counters.rx supplies the only confirmed idle reading.",
      "The counters object for Gi4 has no member named rx."),
     ("ports[0].counters has no member named rx.",
      "The counters object for Gi2 supplies an integer zero.",
      "ports[2].id identifies the port whose rx value is null."),
     "Nur Gi1 an Index 1 hat die Zahl 0. Bei Gi3 ist der Schlüssel vorhanden und sein Wert ist null. "
     "Bei Gi4 fehlt der Schlüssel vollständig, und bei Gi2 enthält er eine Zeichenkette."),

    ("X48", "Catalyst Center asynchronous tasks",
     "A Catalyst Center API client records a device resynchronization and two task lookups. The workflow "
     "marks a device as synchronized only after a successful task completion.\n"
     'POST resync -> 202 {"response":{"taskId":"t7","url":"/dna/intent/api/v1/task/t7"}}\n'
     'GET /dna/intent/api/v1/task/t7 -> 200 {"response":{"isError":false,"progress":"Running"}}\n'
     'GET /dna/intent/api/v1/task/t7 -> 200 {"response":{"isError":true,"endTime":17330,\n'
     '  "failureReason":"Device unreachable"}}\n'
     "Which two entries should appear in the client's audit log?",
     ("After the first lookup, task t7 was still in progress.",
      "After the second lookup, the device remained unconfirmed because t7 failed."),
     ("After the POST, the device was confirmed synchronized by status 202.",
      "After the first lookup, t7 completed because isError was false.",
      "After the second lookup, the HTTP task lookup itself failed."),
     "202 bestätigt die Annahme. Running kennzeichnet den laufenden Auftrag auch bei isError gleich false. "
     "Beide Abfragen waren erfolgreich, doch das zweite Ergebnis meldet den Fehler des Auftrags."),

    ("X49", "REST response codes and polling",
     "Two independent API resources return these responses. The client has a cached inventory body for "
     "ETag v9 and must honor Retry-After on the affected resource. Times show response arrival in UTC.\n"
     '10:14:48 GET /inventory  If-None-Match: "v9"\n'
     '         HTTP 304  ETag: "v9"\n'
     "10:14:52 GET /health\n"
     "         HTTP 429  Retry-After: 35\n"
     "Which two actions follow from these responses?",
     ("Reuse the cached v9 body for this inventory request.",
      "Schedule the earliest permitted health retry for 10:15:27."),
     ("Replace the cached inventory with the empty 304 response body.",
      "Schedule the earliest permitted health retry for 10:15:23.",
      "Fetch a new access token because the health response indicates expiry."),
     "304 bestätigt die Gültigkeit der gespeicherten Version. Die Wartefrist gehört zur 429-Antwort für /health. "
     "35 Sekunden ab 10:14:52 ergeben 10:15:27. Ein abgelaufenes Token lässt sich daraus nicht ableiten."),

    ("X50", "EEM timer scheduling",
     "Two EEM applets register at 09:00:00 and remain registered. Their actions finish immediately. "
     "The event log starts empty. No applet is reloaded or manually invoked.\n"
     "event manager applet SAMPLE\n"
     " event timer watchdog time 90\n"
     ' action 1.0 syslog msg "Sample"\n'
     "event manager applet BASELINE\n"
     " event timer countdown time 120\n"
     ' action 1.0 syslog msg "Baseline"\n'
     "Which two statements are true at 09:05:10, assuming exact timer intervals?",
     ("The log contains three Sample messages.",
      "The only Baseline message was issued at 09:02:00."),
     ("The log contains four Sample messages.",
      "The second Baseline message was issued at 09:04:00.",
      "The next Sample message is due at 09:05:30."),
     "Der Watchdog löst nach 90, 180 und 270 Sekunden aus. Die nächste Ausführung folgt nach 360 Sekunden "
     "um 09:06:00. Der Countdown läuft einmal ab und erzeugt nach 120 Sekunden eine Meldung."),

    ("X51", "YANG configuration and operational data",
     "The following YANG nodes are siblings. Only profiles gold and silver exist. A leafref requires its "
     "target to exist. An edit changes only the named leaf and the server applies the model strictly.\n"
     "leaf profile { type leafref { path '/profiles/profile/name'; } }\n"
     "leaf metric { type uint16 { range '10..100'; } }\n"
     "container state {\n"
     "  config false;\n"
     "  leaf selected { type string; }\n"
     "  leaf age { type uint32; }\n"
     "}\n"
     "Which two independent edits can the configuration datastore accept?",
     ("Set profile to the string silver.", "Set metric to the integer 100."),
     ("Set state/selected to the string gold.", "Set profile to the string bronze.", "Set state/age to the integer 10."),
     "silver verweist auf ein vorhandenes Profil, und 100 liegt noch im erlaubten Bereich. Die Kinder von state "
     "erben config false. Auch ein typgerechter Wert macht diese Zustandsdaten nicht beschreibbar."),

    ("X52", "JSON syntax and value types",
     "A strict JSON parser feeds a telemetry validator. A valid sample is an object containing a string id, "
     "a JSON number load with numeric value 50, and a boolean up with value true. The id must equal R1.\n"
     "Which two samples pass both stages?",
     ('{"id":"R1","load":5e1,"up":true}',
      '{"up":true,"load":50.0,"id":"R1"}'),
     ('{"id":"R1","load":"50","up":true}',
      '{"up":true,"id":"R1","load":050}',
      '{"load":50,"id":"R1","up":True}'),
     "5e1 und 50.0 bezeichnen denselben Zahlenwert. Die Reihenfolge der Objektfelder ist unerheblich. "
     "Anführungszeichen ändern den Typ, eine führende Null vor 50 ist unzulässig und true muss kleingeschrieben sein."),

    ("X53", "Drift correction during controller loss",
     "R1 runs an agent that enforces its cached policy every 5 minutes, including during WAN outages. "
     "R2 has no local enforcement and a central agentless runner checks it over SSH every 5 minutes. "
     "Both schedules start at 11:00. Missed remote runs are skipped. Corrections are instantaneous.\n"
     "11:00  Both routers comply with policy A.\n"
     "11:02  The management WAN fails.\n"
     "11:03  The same local change violates policy A on both routers.\n"
     "11:09  The management WAN recovers. Policy A is still current.\n"
     "Which two observations will the audit show?",
     ("At 11:06, R1 complies with its cached policy.",
      "At 11:10, the central runner corrects R2 over SSH."),
     ("At 11:05, the central runner corrects R2 over SSH.",
      "At 11:08, both routers still have the local change.",
      "At 11:09, WAN recovery immediately triggers a check on R2."),
     "Der lokale Agent kann die Abweichung um 11:05 trotz WAN-Ausfall beheben. Der zentrale Lauf für R2 "
     "fällt aus. Nach der Wiederkehr des WAN um 11:09 greift erst der nächste Termin um 11:10."),

    ("X54", "SD-WAN Manager API session history",
     "Two pages from an SD-WAN Manager API export contain BFD samples for one local router. "
     "The report tracks each (peer, local color) pair separately. It keeps the newest timestamp for "
     "each pair across both pages and lists pairs whose latest state is down.\n"
     "Page 1 (time, peer, local color, state)\n"
     "14:06  R8  mpls          up\n"
     "14:05  R9  biz-internet  down\n"
     "14:02  R8  biz-internet  up\n"
     "Page 2\n"
     "14:04  R8  biz-internet  down\n"
     "14:03  R9  biz-internet  up\n"
     "14:01  R8  mpls          down\n"
     "Which two samples supply the rows in the report?",
     ("R8 on biz-internet at 14:04", "R9 on biz-internet at 14:05"),
     ("R8 on mpls at 14:01", "R8 on biz-internet at 14:02", "R9 on biz-internet at 14:03"),
     "Für R8 sind die beiden Transportwege getrennt auszuwerten. Die MPLS-Verbindung ist um 14:06 wieder aktiv. "
     "Für biz-internet gilt bei R8 der Eintrag von 14:04 und bei R9 der von 14:05, unabhängig von der Seitenfolge."),

    ("X55", "Python inventory reconciliation",
     "A script compares a polling result with a maintenance schedule.\n"
     "expected = {'R1', 'R2', 'R3', 'R4', 'R5'}\n"
     "maintenance = {'R2', 'R4'}\n"
     "seen = ['R1', 'R1', 'R2', 'R5', 'R6']\n"
     "missing = (expected - maintenance) - set(seen)\n"
     "extra = set(seen) - expected\n"
     "Which two expressions evaluate to True?",
     ("missing == {'R3'}", "extra == {'R6'}"),
     ("missing == {'R3', 'R4'}", "extra == {'R2', 'R6'}", "len(set(seen)) == 5"),
     "Nach Abzug der Wartungsgeräte bleiben R1, R3 und R5 als Pflichtbestand. Nur R3 fehlt. Für extra gilt der "
     "gesamte Sollbestand einschließlich R2. Das doppelt erfasste R1 zählt in der Menge einmal."),

    ("X56", "REST conditional updates",
     "A service requires If-Match for every PUT. A successful PUT returns the new ETag. No other writes "
     "occur during this trace. The client must preserve concurrent edits when retrying a rejected change.\n"
     'Client A  GET /policy/7 -> 200  ETag: "p4"  {"metric":20,"label":"A"}\n'
     'Client B  PUT /policy/7  If-Match: "p4"  {"metric":20,"label":"B"} -> 204  ETag: "p5"\n'
     'Client A  PUT /policy/7  If-Match: "p4"  {"metric":30,"label":"A"} -> 412\n'
     "Which two statements describe the stored state and a valid retry for client A?",
     ("The stored policy still has metric 20 and label B.",
      'A retry with metric 30, label B and If-Match "p5" will succeed.'),
     ("The stored policy now has metric 30 and label A.",
      'A retry with metric 30, label B and If-Match "p4" will succeed.',
      "The 204 response means B left metric 20 and label A unchanged."),
     "Der erfolgreiche PUT von B speichert die Bezeichnung B und erzeugt p5. Die Vorbedingung p4 von A "
     "scheitert mit 412. Beim erneuten Schreiben muss A sowohl die Version p5 als auch die Bezeichnung B übernehmen."),

    ("X57", "Orchestrated rollout dependencies",
     "An orchestrator runs batches [A,B], [C,D], [E,F] in order. Within a batch both devices start together. "
     "The orchestrator waits for both postchecks. If either fails, it restores both devices in that batch "
     "in parallel and halts. Earlier successful batches stay committed. The initial version is v1.\n"
     "09:00  Batch 1 starts deploying v2.\n"
     "09:03  A and B pass. Batch 2 starts deploying v2.\n"
     "09:05  C fails its postcheck.\n"
     "09:07  D passes its postcheck.\n"
     "Each restore takes exactly 2 minutes and succeeds. There are no scheduling delays.\n"
     "Which two statements describe the completed run?",
     ("The orchestrator finishes restoring C and D at 09:09.",
      "Only A and B run v2 after the workflow halts."),
     ("The orchestrator finishes restoring C and D at 09:07.",
      "A, B and D run v2 after the workflow halts.",
      "The orchestrator starts deploying v2 to E and F at 09:09."),
     "Erst um 09:07 liegen die Prüfergebnisse der gesamten zweiten Gruppe vor. Beide Geräte kehren parallel bis "
     "09:09 zu v1 zurück. Der Ablauf endet vor der dritten Gruppe, und die erste behält v2."),
]
