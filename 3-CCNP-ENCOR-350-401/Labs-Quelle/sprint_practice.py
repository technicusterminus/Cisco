"""Offline ENCOR practice. Treat all submissions as data, never as commands."""
import ast
import json
import re
from textwrap import dedent
from xml.etree import ElementTree as ET


def _lines(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def _cli(text):
    # IOS keywords ignore case. Preserve the case of the configured object names.
    names = {"ops", "shell", "tacgrp", "mgmt", "staff-in"}
    rows = [" ".join(token if token.lower() in names else token.lower() for token in line.split())
            for line in _lines(text) if line != "!"]
    if rows and rows[0] in {"configure terminal", "conf t"}:
        rows.pop(0)
    if rows and rows[-1] == "end":
        rows.pop()
    if rows and rows[-1] == "exit":
        rows.pop()
    return rows


def _fields(text):
    """Case-insensitive worksheet fields. A duplicate cannot overrule an answer."""
    data = {}
    for line in _lines(text):
        key, sep, value = line.partition("=")
        key = key.strip().upper()
        if not sep or not key or key in data:
            data[""] = ""
            data[key] = ""
        else:
            data[key] = " ".join(value.split())
    return data


def _sheet(text, expected):
    data = _fields(text)
    result = {}
    for key, (label, accepted) in expected.items():
        value = re.sub(r"\s*,\s*", ",", data.get(key, "")).lower()
        result[label] = value in accepted
    result["Vollständiges Protokoll ohne doppelte oder fremde Felder"] = (
        set(data) == set(expected) and all(data.values()))
    return result


def _unique(items):
    values = {}
    for key, value in items:
        if key in values:
            raise ValueError("Doppelter JSON-Schlüssel")
        values[key] = value
    return values


def _reject_constant(_):
    raise ValueError("Ungültige JSON-Zahl")


def _json(text):
    try:
        data = json.loads(text, object_pairs_hook=_unique, parse_constant=_reject_constant)
        return data if isinstance(data, dict) else {}
    except (ValueError, RecursionError):
        return {}


def _object(value):
    return value if isinstance(value, dict) else {}


def _rows(data, key):
    value = data.get(key)
    return value if isinstance(value, list) else []


def _only(data, key):
    rows = _rows(data, key)
    return _object(rows[0]) if len(rows) == 1 else {}


def _same(values, expected):
    return (len(values) == len(expected) and all(isinstance(item, str) for item in values)
            and sorted(values) == sorted(expected))


def _aaa(text):
    return _sheet(text, {
        "A": ("A · Zentral zugewiesene EXEC-Stufe", {"tacacs,15"}),
        "B": ("B · Ausdrückliche Ablehnung stoppt die Anmeldung", {"denied"}),
        "C": ("C · Ersatzzugang bei Serverausfall", {"local,5"}),
        "D": ("D · EXEC-Autorisierung ist eigenständig", {"denied"}),
        "E": ("E · Aktive Sitzung trotz abgelehntem Befehl", {"tacacs,15,deny"}),
        "CHECK": ("Servererreichbarkeit und AAA-Zähler prüfen", {"show aaa servers"}),
    })


def _vty(text):
    rows = _cli(text)
    split = rows.index("line vty 0 4") if "line vty 0 4" in rows else len(rows)
    global_cmds, line_cmds = rows[:split], rows[split+1:]
    login = "aaa authentication login OPS group TACGRP local"
    shell = "aaa authorization exec SHELL group TACGRP local"
    binding = {"login authentication OPS", "authorization exec SHELL"}
    transport = {"transport input ssh", "access-class MGMT in"}
    timeouts = {"exec-timeout 5", "exec-timeout 5 0"}
    return {
        "Anmeldung mit begrenztem Rückfall": login in global_cmds,
        "Eigene EXEC-Autorisierung": shell in global_cmds,
        "Beide Listen auf VTY 0 bis 4 gebunden": binding <= set(line_cmds),
        "Nur SSH aus dem Managementnetz": transport <= set(line_cmds),
        "Sitzungsende nach fünf Minuten": bool(timeouts.intersection(line_cmds)),
        "Änderungsumfang auf den Auftrag beschränkt": (
            sorted(global_cmds) == sorted([login, shell]) and len(line_cmds) == 5
            and set(line_cmds) <= binding | transport | timeouts),
    }


def _acl(text):
    rows = _cli(text)
    split = rows.index("exit") if "exit" in rows else len(rows)
    binding = rows[split+1:]
    rows = rows[:split]
    header = rows[:1] == ["ip access-list extended STAFF-IN"]
    rules, numbers = [], []
    for line in rows[1:] if header else rows:
        number, _, rest = line.partition(" ")
        if re.fullmatch(r"[0-9]{1,10}", number):
            numbers.append(int(number))
            line = rest
        line = re.sub(r"\b(\d+\.\d+\.\d+\.\d+) 0\.0\.0\.0\b", r"host \1", line.lower())
        rules.append(line.replace(" eq https", " eq 443").replace(" eq ntp", " eq 123"))
    valid = not numbers or (
        len(set(numbers)) == len(rules) and min(numbers) > 0 and max(numbers) <= 2147483647)
    if numbers and valid:
        rules = [rule for _, rule in sorted(zip(numbers, rules))]
    src = "10.20.30.0 0.0.0.255"
    web = f"permit tcp {src} host 10.20.99.10 eq 443"
    ntp = f"permit udp {src} host 10.20.99.20 eq 123"
    deny = f"deny ip {src} 10.20.99.0 0.0.0.255 log"
    other = f"permit ip {src} any"
    return {
        "Benannte erweiterte Liste und gültige Reihenfolge der Sequenznummern": header and valid,
        "HTTPS nur zum Portal": web in rules,
        "NTP nur zum Zeitserver": ntp in rules,
        "Weitere Ziele und Dienste im geschützten Netz mit Protokollierung gesperrt": deny in rules,
        "Ausnahmen vor Sperre, übriger Verkehr danach": (
            valid and set(rules[:2]) == {web, ntp} and rules[2:] == [deny, other]),
        "Quell-VLAN und Eingangsrichtung der aktivierten Liste": (
            binding[:1] in (["interface vlan30"], ["interface vlan 30"])
            and binding[1:] == ["ip access-group STAFF-IN in"]),
    }


def _copp(text):
    return _sheet(text, {
        "FIX": ("Gezielt Echo zum Router klassifizieren", {
            "10 permit icmp any host 192.0.2.1 echo",
            "10 permit icmp any 192.0.2.1 0.0.0.0 echo"}),
        "CHECK": ("Am aktiven Kontrollpfad messen", {
            "show policy-map control-plane", "show policy-map control-plane input",
            "show policy-map control-plane all", "show policy-map control-plane all input"}),
        "DELTA": ("Treffer, Weiterleitungen und Drops korrekt subtrahiert", {"30,24,6"}),
        "REPLY": ("Verluste passen zum Policer", {"24", "24/30"}),
        "CONTROL": ("Transitverkehr von Eigenverkehr unterschieden", {"0"}),
    })


def _trust(text):
    return _sheet(text, {
        "LINK": ("Gesicherter MACsec-Link", {"secured"}),
        "RX": ("Erfolgreich validierte Frames im Messfenster", {"85"}),
        "RULE": ("Gerichtete Gruppenrichtlinie auf dem Durchsetzungspunkt", {"sw-b,18,42,print-only"}),
        "KEEP": ("Unabhängige Gruppenbeziehung beibehalten", {"12,42,ops"}),
        "TEST": ("Druckdienst, gesperrter Dienst und Administrationspfad", {"permit,deny,permit"}),
    })


def _https(text):
    data = _json(text)
    return {
        "Gezielte Rollenbindung": data.get("role") == "noc",
        "Nur PATCH am freigegebenen Pfad": (data.get("method") == "PATCH"
                                              and data.get("path") == "/v1/sites/7/banner"),
        "Quellnetz bleibt begrenzt": data.get("source") == "10.8.4.0/24",
        "Erfolg und zwei negative Kontrollen": (
            data.get("status") == [204, 403, 401] and all(type(v) is int for v in data["status"])),
        "Exakt die vereinbarten Felder ohne weitere Rechte": set(data) == {"role", "method", "path", "source", "status"},
    }


def _access(text):
    return _sheet(text, {
        "A": ("Zertifikatsbasierte Anmeldung des verwalteten Geräts", {"eap-tls,staff"}),
        "B": ("Bekannter Drucker ohne Supplicant", {"mab,print"}),
        "C": ("Zertifikatsfehler ohne Rückfall auf die MAC-Adresse", {"deny"}),
        "D": ("Unbekanntes Endgerät isoliert", {"mab,quarantine"}),
        "E": ("Definierter Notbetrieb ohne pauschale Freigabe", {"critical,remediation"}),
        "CHECK": ("Wirksame Zugriffsrolle am betroffenen Port prüfen", {
            "show authentication sessions interface gi1/0/7 details",
            "show access-session interface gi1/0/7 details",
            "show authentication sessions interface gigabitethernet1/0/7 details",
            "show access-session interface gigabitethernet1/0/7 details"}),
    })


def _boundary(text):
    data = _json(text)
    rows = _rows(data, "allow")
    return {
        "Öffentlicher Dienst endet am Proxy": "outside>proxy tcp/443" in rows,
        "Nur Proxy und Anwendung öffnen die nächsten Sitzungen": (
            "proxy>app tcp/8443" in rows and "app>db tcp/5432" in rows),
        "Keine Rückregeln, direkten Zugänge oder Dubletten": _same(
            rows, ["outside>proxy tcp/443", "proxy>app tcp/8443", "app>db tcp/5432"]),
        "Geschützte Zonen mit wirksamer Standardregel": (
            data.get("boundary") == "stateful" and data.get("default") == "deny"),
        "Passive Überwachung und unabhängiger Verwaltungszugang": (
            data.get("sensor") == "mirror" and data.get("admin") == "oob"),
        "Eindeutiger Änderungsplan": set(data) == {"allow", "boundary", "default", "sensor", "admin"},
    }


def _filter_tests(expression):
    """Recognize a small comprehension grammar. Never evaluate learner code."""
    if len(expression) > 1024:
        return set()
    try:
        call = ast.parse(expression, mode="eval").body
    except (SyntaxError, ValueError, RecursionError):
        return set()

    def named(node, name):
        return isinstance(node, ast.Name) and node.id == name

    def literal(node, value):
        return isinstance(node, ast.Constant) and type(node.value) is type(value) and node.value == value

    if not (isinstance(call, ast.Call) and named(call.func, "sorted")
            and not call.keywords and len(call.args) == 1):
        return set()
    items = call.args[0]
    if not isinstance(items, (ast.GeneratorExp, ast.ListComp)) or len(items.generators) != 1:
        return set()
    loop = items.generators[0]
    if (loop.is_async or not named(loop.iter, "interfaces") or not isinstance(loop.target, ast.Name)
            or loop.target.id in ("sorted", "interfaces", "__debug__")):
        return set()

    def field(node, key):
        if isinstance(node, ast.Subscript):
            return key != "enabled" and named(node.value, loop.target.id) and literal(node.slice, key)
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and named(node.func.value, loop.target.id) and node.func.attr == "get"
                and not node.keywords and len(node.args) in (1, 2) and literal(node.args[0], key)
                and (len(node.args) == 1 or literal(node.args[1], None) or literal(node.args[1], False)))

    if not field(items.elt, "name"):
        return set()
    tests = loop.ifs
    if len(tests) == 1 and isinstance(tests[0], ast.BoolOp) and isinstance(tests[0].op, ast.And):
        tests = tests[0].values
    if len(tests) != 2:
        return set()
    found = {"structure"}
    for test in tests:
        if not isinstance(test, ast.Compare) or len(test.ops) != 1:
            continue
        a, b = test.left, test.comparators[0]
        for access, value in ((a, b), (b, a)):
            if isinstance(test.ops[0], ast.Is) and field(access, "enabled") and literal(value, True):
                found.add("enabled")
            if isinstance(test.ops[0], ast.Eq) and field(access, "oper") and literal(value, "down"):
                found.add("oper")
    return found


def _python(text):
    fields = _fields(text)
    tests = _filter_tests(fields.get("FIX", ""))
    return {
        "Tatsächliche Ausgabe in Eingabereihenfolge": (
            _json(fields.get("BEFORE", "")) == {"down": ["Gi3", "Gi2", "Gi1", "Gi5", "Gi0"]}),
        "Sortierte Portnamen aus genau zwei verknüpften Bedingungen": "structure" in tests,
        "Fehlender Schlüssel und strikte Prüfung auf True": "enabled" in tests,
        "Betriebszustand separat geprüft": "oper" in tests,
        "Bereinigte Ausgabe in Namensreihenfolge": _json(fields.get("AFTER", "")) == {"down": ["Gi0", "Gi3"]},
        "Genau die geforderten Felder": set(fields) == {"BEFORE", "FIX", "AFTER"} and all(fields.values()),
    }


def _payload(text):
    data = _json(text)
    root = _object(data.get("ietf-interfaces:interfaces"))
    row = _only(root, "interface")
    return {
        "Qualifizierter Container mit genau einem Listeneintrag": (
            set(data) == {"ietf-interfaces:interfaces"} and set(root) == {"interface"} and bool(row)),
        "Unveränderter Schnittstellenschlüssel": row.get("name") == "GigabitEthernet1",
        "JSON-Boolescher Wert statt Zeichenkette oder Zahl": row.get("enabled") is False,
        "Exakte Beschreibung mit Anführungszeichen": row.get("description") == 'Spare "East"',
        "Keine Zustandsdaten oder zusätzlichen Änderungen": set(row) == {"name", "enabled", "description"},
    }


def _rest(text):
    head, _, body = re.sub(r"\n[ \t]+\n", "\n\n", text.strip().replace("\r", "")).partition("\n\n")
    lines = _lines(head)
    headers = {}
    for line in lines[1:]:
        key, _, value = line.partition(":")
        headers.setdefault(key.lower(), []).append(value.strip())
    request = lines[0] if lines else ""
    return {
        "Gezielte Änderung des Systemcontainers": request == "PATCH /restconf/data/ietf-system:system HTTP/1.1",
        "Richtiges Ziel und YANG-JSON-Medientyp": (
            [v.lower() for v in headers.get("host", [])] in (["edge.example"], ["edge.example:443"]) and
            [v.lower() for v in headers.get("content-type", [])] == ["application/yang-data+json"]),
        "Nur gegen die zuletzt geprüfte Revision schreiben": headers.get("if-match") == ['"r18"'],
        "Nur den Hostnamen ändern": _json(body) == {"ietf-system:system": {"hostname": "edge-07"}},
        "Keine zusätzlichen oder doppelten Header": set(headers) == {"host", "content-type", "if-match"}
                                                   and all(len(v) == 1 for v in headers.values()),
    }


def _netconf(text):
    nc = "{urn:ietf:params:xml:ns:netconf:base:1.0}"
    model = "{urn:ietf:params:xml:ns:yang:ietf-system}"
    try:
        if "<!" in text or len(text) > 12000:
            raise ValueError
        rpc = ET.fromstring(text)
    except (ValueError, ET.ParseError, LookupError):
        rpc = ET.Element("invalid")
    edit = rpc.find(nc + "edit-config")
    target = rpc.find(f"{nc}edit-config/{nc}target")
    config = rpc.find(f"{nc}edit-config/{nc}config")
    system = rpc.find(f"{nc}edit-config/{nc}config/{model}system")
    name = rpc.find(f"{nc}edit-config/{nc}config/{model}system/{model}hostname")
    return {
        "NETCONF-Namensraum und eindeutige Nachrichten-ID": rpc.tag == nc + "rpc" and rpc.attrib == {"message-id": "701"},
        "Genau ein Edit für den Candidate": (len(rpc) == 1 and target is not None
                                               and [child.tag for child in target] == [nc + "candidate"] and not len(target[0])),
        "Explizites Merge ohne weitere RPC-Operation": edit is not None and (
            [child.tag for child in edit] == [nc + x for x in ("target", "default-operation", "config")]
            and edit[1].text == "merge" and not len(edit[1])),
        "Hostname im Modell des Geräts": name is not None and name.text == "edge-07",
        "Keine versteckten Änderungen, Attribute oder weiteren Blätter": (
            not (rpc.text or "").strip() and config is not None and len(config) == 1 and system is not None and len(system) == 1
            and name is not None and len(name) == 0
            and all(not elem.attrib and not (elem.tail or "").strip() and
                    (elem.tag in {nc+"default-operation", model+"hostname"} or not (elem.text or "").strip())
                    for elem in list(rpc.iter())[1:])),
    }


def _yang(text):
    data = _json(text)
    port = _only(data, "edge:port")
    vlans = _rows(port, "allowed")
    return {
        "Listenschlüssel und unveränderte Zielressource": set(data) == {"edge:port"} and port.get("id") == "Gi7",
        "MTU als gültige JSON-Ganzzahl": type(port.get("mtu")) is int and port["mtu"] == 9000,
        "Nur autorisierte VLANs ohne Dubletten": (
            all(type(v) is int for v in vlans) and sorted(vlans) == [10, 30, 70]),
        "Native VLAN in der Mitgliedsliste": type(port.get("native")) is int and port["native"] == 30 and 30 in vlans,
        "Nur schreibbare Blätter": set(port) == {"id", "mtu", "native", "allowed"},
    }


def _controller(text):
    data = _fields(text)
    return {
        "Den bestehenden Auftrag abfragen": data.get("POLL") == "GET /api/v1/tasks/972",
        "Sperrfrist respektiert": data.get("TIME") == "09:15:12",
        "Abschlusszustand aus dem Auftragsobjekt": data.get("STATE", "").upper() == "FAILED",
        "Aktuellen Zustand gezielt nachlesen": data.get("READ") == "GET /api/v1/devices/42/config",
        "Keine blinde Wiederholung des Schreibzugriffs": data.get("POSTS") == "0",
        "Vollständiges Protokoll": set(data) == {"POLL", "TIME", "STATE", "READ", "POSTS"} and all(data.values()),
    }


def _eem(text):
    rows = _lines(text)
    actions = {}
    for line in rows[2:]:
        match = re.fullmatch(r"action\s+([0-9]+(?:\.[0-9]+)?)\s+(.+)", line)
        if match:
            command = re.sub(r'(?i)^(cli command "show interfaces? )gi(?:gabitethernet)?0/1 ',
                             'cli command "show interfaces GigabitEthernet0/1 ', match[2])
            actions[match[1]] = command
    ordered = [actions[key] for key in sorted(actions)]
    enable = 'cli command "enable"'
    collect = 'cli command "show interfaces GigabitEthernet0/1 | append flash:/uplink.txt"'
    log = 'syslog msg "UPLINK_CAPTURED"'
    return {
        "Eigenes Applet": rows[:1] == ["event manager applet UPLINK"],
        "Nur der konkrete Linkverlust löst aus": rows[1:2] == [
            'event syslog pattern "Interface GigabitEthernet0/1, changed state to down"'],
        "Diagnoseausgabe angehängt": collect in ordered,
        "Aktionen in lexikographisch wirksamer Reihenfolge": ordered == [enable, collect, log],
        "Genau drei eindeutige Aktionen ohne weitere Kommandos": len(rows) == 5 and len(actions) == 3,
    }


def _drift(text):
    data = _json(text)
    operations = _rows(data, "changes")
    return {
        "Nur freigegebene Geräte und Pfade": bool(operations) and all(
            isinstance(o, dict) and o.get("device") in ("R1", "R2") and o.get("leaf") == "ntp" for o in operations),
        "Abweichung genau einmal korrigiert": operations == [{"device": "R2", "leaf": "ntp", "value": "192.0.2.10"}],
        "Unerreichbares Gerät zur Nachprüfung vorgemerkt": data.get("defer") == ["R3"],
        "Zweiter Durchgang ohne erneute Änderungen": data.get("second") == [],
        "Keine zusätzlichen Anweisungen": set(data) == {"changes", "defer", "second"},
    }


# Read-only examples for the report. None of the graders compares the learner's
# text against them. Alternative forms are checked by the individual rubrics.
EXAMPLES = {
    "SEC01": """A=TACACS,15
B=DENIED
C=local,5
D=denied
E=TACACS,15,DENY
CHECK=show aaa servers""",
    "SEC02": """aaa authentication login OPS group TACGRP local
aaa authorization exec SHELL group TACGRP local
line vty 0 4
 login authentication OPS
 authorization exec SHELL
 access-class MGMT in
 transport input ssh
 exec-timeout 5 0""",
    "SEC03": """ip access-list extended STAFF-IN
 10 permit tcp 10.20.30.0 0.0.0.255 host 10.20.99.10 eq 443
 20 permit udp 10.20.30.0 0.0.0.255 host 10.20.99.20 eq 123
 30 deny ip 10.20.30.0 0.0.0.255 10.20.99.0 0.0.0.255 log
 40 permit ip 10.20.30.0 0.0.0.255 any
exit
interface Vlan30
 ip access-group STAFF-IN in""",
    "SEC04": """FIX=10 permit icmp any host 192.0.2.1 echo
CHECK=show policy-map control-plane
DELTA=30,24,6
REPLY=24
CONTROL=0""",
    "SEC05": """LINK=Secured
RX=85
RULE=SW-B,18,42,PRINT-ONLY
KEEP=12,42,OPS
TEST=permit,deny,permit""",
    "SEC06": """{"status":[204,403,401], "method":"PATCH","role":"noc",
 "path":"/v1/sites/7/banner","source":"10.8.4.0/24"}""",
    "SEC07": """A=EAP-TLS,STAFF
B=MAB,PRINT
C=DENY
D=MAB,QUARANTINE
E=CRITICAL,REMEDIATION
CHECK=show authentication sessions interface Gi1/0/7 details""",
    "SEC08": """{"boundary":"stateful","default":"deny","sensor":"mirror","admin":"oob",
 "allow":["app>db tcp/5432","outside>proxy tcp/443","proxy>app tcp/8443"]}""",
    "AUT01": """BEFORE={"down":["Gi3","Gi2","Gi1","Gi5","Gi0"]}
FIX=sorted(i["name"] for i in interfaces if i.get("enabled") is True and i["oper"] == "down")
AFTER={"down":["Gi0","Gi3"]}""",
    "AUT02": r'''{"ietf-interfaces:interfaces":{"interface":[{"name":"GigabitEthernet1",
 "enabled":false,"description":"Spare \"East\""}]}}''',
    "AUT03": """PATCH /restconf/data/ietf-system:system HTTP/1.1
Host: edge.example
If-Match: "r18"
Content-Type: application/yang-data+json

{"ietf-system:system":{"hostname":"edge-07"}}""",
    "AUT04": """<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="701">
<edit-config><target><candidate/></target><default-operation>merge</default-operation>
<config><system xmlns="urn:ietf:params:xml:ns:yang:ietf-system"><hostname>edge-07</hostname>
</system></config></edit-config></rpc>""",
    "AUT05": '{"edge:port":[{"id":"Gi7","mtu":9000,"allowed":[70,30,10],"native":30}]}',
    "AUT06": """POLL=GET /api/v1/tasks/972
TIME=09:15:12
STATE=FAILED
READ=GET /api/v1/devices/42/config
POSTS=0""",
    "AUT07": """event manager applet UPLINK
event syslog pattern "Interface GigabitEthernet0/1, changed state to down"
action 1.0 cli command "enable"
action 2.0 cli command "show interfaces GigabitEthernet0/1 | append flash:/uplink.txt"
action 3.0 syslog msg "UPLINK_CAPTURED" """,
    "AUT08": """{"changes":[{"device":"R2","leaf":"ntp","value":"192.0.2.10"}],
 "defer":["R3"], "second":[]}""",
}


def _lab(ident, topic, grade, prompt, explanation):
    return {"id": ident, "topic": topic, "prompt": dedent(prompt).strip(),
            "grade": grade, "explanation": explanation + "\nBeispielabgabe\n" + EXAMPLES[ident]}


def labs():
    """Return original, self-contained simulated exhibits for offline assessment."""
    return [
        _lab("SEC01", "AAA · TACACS+ decisions", _aaa, """
            Reconstruct five independent attempts to obtain a usable EXEC session.
            Exhibit — active VTY method lists
              aaa authentication login BRANCH group BR-TAC local
              aaa authorization exec PROMPT group BR-TAC local
              aaa authorization commands 15 CMD group BR-TAC
            BR-TAC tries T1 then T2 on timeout. Local credentials match at level 5.
              A  T1 silent throughout, T2 accepts login and EXEC at level 15
              B  T1 rejects login, T2 would accept at level 15 if contacted
              C  both servers silent throughout
              D  T1 accepts login, T1 times out on EXEC and T2 rejects EXEC
              E  T1 grants login and level 15 EXEC, then rejects a level 15 command
            Submit KEY=value lines. For A through E report login source and EXEC
            level as TACACS,level or LOCAL,level. Use DENIED if no shell opens.
            For E append the command verdict ALLOW or DENY after a comma.
            CHECK is the full IOS show command for AAA server state and counters.
        """, "In A antwortet T2 nach einem Timeout. In B und D beendet die Ablehnung den jeweiligen "
             "Schritt. Erst der Ausfall beider Server in C führt zum lokalen Konto. In E bleibt die Sitzung "
             "trotz verweigertem Befehl offen. show aaa servers zeigt die Serverzähler."),

        _lab("SEC02", "AAA · Management access", _vty, """
            Harden remote CLI access. Preserve the console and existing defaults.
            Exhibit — aaa new-model and SSHv2 active, five VTYs numbered from 0
              TACGRP   TACACS+ group for operators      RADGRP   endpoint access
              MGMT     standard ACL permits 10.8.4.0/24 only
              BACKUP   standard ACL permits 10.8.8.0/24 only
              current  all transports, unlimited idle time, no named VTY lists
            Acceptance tests for a valid operator with a local recovery account
              10.8.4.9     SSH accepted, Telnet blocked, idle close at 300 seconds
              10.8.8.9     SSH blocked even with valid credentials
              central login accepted, shell rejected    no prompt
              central service unreachable                local login and shell
            Central decisions take priority at both stages. Use the existing ACL
            for the full operator subnet. Reserve OPS for login and SHELL for EXEC.
            Submit full IOS commands for the two named global lists followed by
            one block covering all VTYs. Include only required changes.
        """, "OPS authentifiziert den Benutzer. SHELL prüft getrennt die EXEC-Freigabe. Beide Listen "
             "nutzen zuerst TACGRP und bei Ausfall local. Auf VTY 0 bis 4 wirken erst die Bindungen. "
             "access-class MGMT in begrenzt die Quelle, transport input ssh das Protokoll. "
             "300 Sekunden entsprechen fünf Minuten bei exec-timeout."),

        _lab("SEC03", "ACL · First match", _acl, """
            Enforce the staff policy at the first routing hop on this switch.
            Exhibit — connected SVIs, no ACLs applied
              Vlan30    10.20.30.1  255.255.255.0    staff
              Vlan40    10.20.40.1  255.255.255.0    contractors
              Vlan99    10.20.99.1  255.255.255.0    restricted services
            Staff acceptance tests for the entire source subnet
              10.20.99.10    TCP/443 passes, UDP/123 blocked and logged
              10.20.99.20    UDP/123 passes, TCP/443 blocked and logged
              10.20.99.50    TCP/443 blocked and logged
              10.20.40.20    TCP/443 passes
            Only those two exceptions may enter the restricted subnet from staff.
            Log all other staff attempts there. Preserve access elsewhere. Sources
            outside the staff subnet on Vlan30 must hit the implicit deny. Keep
            contractor traffic unchanged.
            Submit full IOS commands to create and activate STAFF-IN. Use four
            entries, then exit on its own line and one interface block. Use host or
            wildcard notation. Number all rules or none.
        """, "Auf Vlan30 erfasst ip access-group STAFF-IN in die Pakete vor der Weiterleitung. "
             "Beide Ausnahmen stehen vor der protokollierten Netzsperre. Die letzte Freigabe gilt "
             "nur für 10.20.30.0/24. Damit greift bei gefälschten Quellnetzen die implizite Sperre."),

        _lab("SEC04", "CoPP · Traffic evidence", _copp, """
            Repair the classifier for R1's loopback ping budget. Any source may
            probe the loopback. Replies and probes to other targets must stay out.
            Exhibit — the input CoPP class uses extended ACL CPU-ECHO
              Loopback0 192.0.2.1/32      Gi0/0 198.51.100.1/24
              deleted sequence 10 matched UDP to the loopback
              validation run with the intended rule, 30 pings, otherwise idle
                           matched    conform/transmit    exceed/drop
              before       420        389                 31
              after        450        413                 37
            Submit KEY=value lines. FIX is the full replacement ACE at sequence 10.
            Use the ICMP type name. CHECK is the full IOS show command for these
            control-plane counters.
            DELTA is matched,transmitted,dropped. REPLY counts successful probes
            assuming no other loss. CONTROL is the class hit increase for ten more
            pings from 198.51.100.9 through R1 to 203.0.113.9.
        """, "Die ACL wählt ICMP echo zur Loopback-Adresse mit permit für den Policer aus. "
             "show policy-map control-plane zeigt die Zähler. 30 Treffer ergeben 24 Antworten und "
             "sechs verworfene Anfragen. Die zehn Transitproben erhöhen den Zähler um null."),

        _lab("SEC05", "MACsec and TrustSec", _trust, """
            Staff should reach only the raw print service. Preserve operator access.
            Exhibit — SW-A assigns tags, SW-B enforces on egress to the printer
              inter-switch link    MKA peer live, transmit and receive SAs active
              protection on, validation strict, tags intact at SW-B
              InPktsOK 3200 -> 3285    rejected 2 -> 5    transmitted 80 -> 180
              staff SGT 18    operations SGT 12    printer SGT 42
              matrix entries    12 -> 42 OPS    18 -> 12 BLOCK    default PERMIT
              SGACLs    PRINT-ONLY TCP/9100    OPS TCP/22,443    BLOCK no services
            Submit KEY=value lines for one matrix change. LINK is Secured or
            Unsecured. RX counts newly validated frames received successfully.
            RULE is switch,source-tag,destination-tag,SGACL. KEEP is the existing
            printer entry as source-tag,destination-tag,SGACL. TEST gives three
            comma-separated PERMIT/DENY verdicts after the change for staff print,
            staff SSH and operations SSH, all to the printer.
        """, "MACsec schützt den Link. 85 zusätzliche Frames wurden erfolgreich validiert. "
             "Die drei ungültigen Frames zählen separat. SW-B braucht die gerichtete Regel "
             "18 zu 42 mit PRINT-ONLY. Die OPS-Regel 12 zu 42 erlaubt weiterhin SSH."),

        _lab("SEC06", "HTTPS · Least privilege", _https, """
            Grant the on-call team one missing right at site 7. The change ticket
            covers banner edits from the whole management subnet only.
            Exhibit — TLS verified, management host 10.8.4.20 mask 255.255.255.0
              role   method   resource             result
              noc    GET      /v1/sites/7/banner   200
              noc    PATCH    /v1/sites/7/banner   403    policy denied
              noc    PATCH    /v1/sites/7/routes   403    policy denied
              admin  PATCH    /v1/sites/8/banner   204
            On-call tokens carry the noc role. Successful writes have no content.
            Missing credentials trigger the standard HTTP authentication challenge.
            Submit one JSON rule with role, method, path, source (network in CIDR)
            and status. Use an array of three integer status codes for the same
            host after the change. Test the noc banner edit, the noc route edit
            and the banner edit without credentials, all at site 7.
        """, "Der Token erlaubt bereits das Lesen. Nur PATCH für das Banner von Standort 7 fehlt. "
             "Die Netzmaske ergibt 10.8.4.0/24. Der erfolgreiche Schreibzugriff liefert 204, "
             "der verbotene Routenwechsel 403 und die fehlende Anmeldung 401."),

        _lab("SEC07", "802.1X · Admission policy", _access, """
            Reconstruct five independent sessions on Gi1/0/7. The wired policy
            requires client certificates. MAC lookup is allowed only after EAPOL
            silence. A declared outage of the entire AAA group enables recovery.
            Exhibit — role assignments and session traces
              STAFF managed clients     PRINT registered printer MACs
              QUARANTINE unknown MACs   REMEDIATION outage access
              A  managed laptop, first server silent, second accepts certificate
              B  no EAPOL reply, MAC 00aa.0000.0007 registered to printer
              C  same MAC as B, client certificate expired, Access-Reject
              D  no EAPOL reply, MAC absent from inventory, servers reachable
              E  managed laptop, both servers declared dead, new session
            Submit KEY=value lines A through E. Use method,role or DENY for a
            rejection. Method names are EAP-TLS, MAB and CRITICAL.
            CHECK is the full IOS show command for session details on this port.
            Gi is accepted as an interface abbreviation.
        """, "Ein erreichbarer zweiter Server ermöglicht in A die Zertifikatsprüfung. B und D "
             "wechseln nach EAPOL-Stille zu MAB. Die ausdrückliche Ablehnung in C schließt diesen "
             "Wechsel aus. Erst in E gilt die beschränkte Rolle REMEDIATION."),

        _lab("SEC08", "Security design · Segmentation", _boundary, """
            Replace a flat segment. External clients may use the public front end.
            Only that front end calls the application. Only the application opens
            database sessions. The capture includes bypasses and replies.
            Exhibit — TCP endpoints and sampled packets before segmentation
              outside   192.0.2.9     external client
              proxy     10.0.1.8      public front end on 443
              app       10.0.2.8      application on 8443
              db        10.0.3.8      database on 5432
              SYN       192.0.2.9:51001 -> 10.0.2.8:8443
              SYN,ACK   10.0.1.8:443    -> 192.0.2.9:51002
              SYN       10.0.1.8:51003  -> 10.0.3.8:5432
            Support replies only within established flows. Unlisted initiations
            must fail. A passive sensor must observe traffic off the forwarding
            path. Admin access must survive loss of the production network.
            Submit one JSON object. Use allow for the minimal list of new sessions
            as strings like "client>server tcp/80" using the zone names above.
            Also set boundary (stateful/stateless), default (permit/deny),
            sensor (inline/mirror) and admin (inband/oob), all lowercase.
        """, "Das SYN,ACK vom Proxy beantwortet eine externe Anfrage. Die beiden SYN-Pakete "
             "umgehen jeweils eine Stufe. Die zustandsbehaftete Firewall erlaubt neue Sitzungen "
             "nur entlang outside → proxy → app → db. Spiegelung und separate Verwaltung "
             "erhalten den Betrieb bei Ausfällen."),

        _lab("AUT01", "Python · Read and correct a filter", _python, """
            Repair a report of operational failures. The export contract requires
            ascending port names. Only ports with a Boolean administrative enable
            flag set to true and operational state down belong in the report.
            Exhibit — Python 3, json already imported, trace without execution
              interfaces = [
                  {"name":"Gi3", "enabled":True, "oper":"down"},
                  {"name":"Gi2", "enabled":"false", "oper":"down"},
                  {"name":"Gi1", "enabled":True, "oper":"up"},
                  {"name":"Gi4", "oper":"down"},
                  {"name":"Gi5", "enabled":1, "oper":"down"},
                  {"name":"Gi0", "enabled":True, "oper":"down"}]
              down = [i["name"] for i in interfaces if i.get("enabled")]
              print(json.dumps({"down": down}))
            Submit three KEY=value lines. BEFORE and AFTER are the printed JSON
            objects. FIX is the complete new right-hand side of the down assignment.
            Use one sorted comprehension over interfaces (list or generator).
            Compare both fields directly. The optional key must be read safely
            with get. Only a genuine Boolean true qualifies, even when the JSON
            contains numbers. Do not hard-code port names or change the data.
        """, "Der alte Filter nimmt auch die Zeichenkette false, die Zahl 1 und den aktiven Port Gi1 auf. "
             "i.get('enabled') is True schließt fremde Typen und fehlende Werte aus. "
             "i['oper'] == 'down' prüft den Betriebszustand. sorted liefert Gi0 vor Gi3."),

        _lab("AUT02", "JSON · RESTCONF payload", _payload, """
            A spare circuit still has administrative permission to come up.
            Disable that circuit and label it Spare "East" including the quotes
            around East. Leave the live uplink and the retired circuit untouched.
            Exhibit — inventory read and abbreviated YANG tree
              name                 description    enabled    oper-status
              GigabitEthernet2     Uplink         true       up
              GigabitEthernet1     Spare          true       down
              GigabitEthernet3     Retired        false      down
              module ietf-interfaces
                +--rw interfaces
                   +--rw interface* [name]
                      +--rw name           string
                      +--rw description    string
                      +--rw enabled        boolean
                      +--ro oper-status    enumeration
            Submit the minimal RFC 7951 JSON body for a partial update to the
            interfaces container. Include the qualified root and the list key.
        """, "GigabitEthernet1 ist betrieblich down und administrativ noch aktiviert. "
             "Der Eintrag unter ietf-interfaces:interfaces enthält den Schlüssel name, "
             "enabled als boolesches false und die Beschreibung mit maskierten Anführungszeichen. "
             "oper-status ist schreibgeschützt."),

        _lab("AUT03", "RESTCONF · Conditional update", _rest, """
            Rename the router to edge-07. The owner reviewed and accepted a
            concurrent contact change. Any further edit to this container must
            cause the rename to fail. Do not send unchanged leaves.
            Exhibit — authenticated HTTPS session to edge.example, port 443
              09:10  write based on "r17" failed with 412 Precondition Failed
              09:11  GET /restconf/data/ietf-system:system
                     200 OK   ETag "r18"   reviewed
                     hostname old, contact operations
              09:12  GET /restconf/data/ietf-interfaces:interfaces
                     200 OK   ETag "r19"
            Submit a single HTTP/1.1 request targeting the reviewed container.
            Include only the three headers for host, request media type (YANG
            data in JSON) and the revision precondition. Leave a blank line
            before the JSON body. The lab supplies authentication and framing.
        """, "412 zeigt die gescheiterte Vorbedingung. Für If-Match gilt der starke ETag "
             "\"r18\" des geprüften Systemcontainers. \"r19\" gehört zur Schnittstellenliste. "
             "PATCH mit application/yang-data+json überträgt nur den Hostnamen."),

        _lab("AUT04", "NETCONF · Staged change", _netconf, """
            Stage the hostname edge-07 for later approval. The running service
            must see no change yet. Preserve every sibling already staged by
            this session, including a contact absent from running.
            Exhibit — NETCONF session on the target device
              capabilities    :candidate and :writable-running
              last rpc-reply  message-id 700, candidate lock granted
              protocol XML    urn:ietf:params:xml:ns:netconf:base:1.0
              model XML       urn:ietf:params:xml:ns:yang:ietf-system
              writable path   system/hostname
            Submit a single XML rpc using the next sequential decimal message-id.
            Specify the default edit behavior explicitly so the supplied leaf is
            applied without per-node attributes. Include only required elements
            and that explicit default. Omit comments and transport framing.
        """, "edit-config zielt auf den gesperrten Candidate. default-operation merge erhält "
             "den bereits vorgemerkten Kontakt. Die Steuerfelder gehören zum NETCONF-Namensraum, "
             "system und hostname zum Modell. Die Freigabe per commit folgt später."),

        _lab("AUT05", "YANG · Validate a port change", _yang, """
            Replace the east trunk configuration. Keep existing memberships, add
            the voice VLAN and move untagged traffic to the staff VLAN. Both ends
            must use the largest common MTU.
            Exhibit — link inventory and YANG module edge
              east  Gi7    current members 10,30    native 10    carrier true
              west  Gi8    current members 10,70    native 10    carrier true
              VLANs        10 management    30 staff    70 voice
              east peer    maximum MTU 9216
              list port {
                key "id";
                leaf id { type string; }
                leaf mtu { type uint16 { range "1500..9000"; } }
                leaf-list allowed { type uint16 { range "1..4094"; } }
                leaf native { type uint16; must ". = ../allowed"; }
                leaf carrier { type boolean; config false; }
              }
            Submit one RFC 7951 JSON object for the local port list. Include the
            qualified list name and all writable leaves of the affected port only.
        """, "Das lokale Modell begrenzt die MTU auf 9000. Gi7 behält VLAN 10 und 30 und erhält "
             "zusätzlich 70. native muss in allowed vorkommen. Die uint16-Werte sind JSON-Zahlen. "
             "carrier ist mit config false vom Schreibzugriff ausgeschlossen."),

        _lab("AUT06", "Controller API · Async jobs", _controller, """
            Recover the deployment for device 42. A shared client polls multiple
            jobs. A 429 limits all its task reads for the stated number of seconds.
            Exhibit — response times in UTC
              09:14:52 POST /api/v1/deployments -> 202 {"taskId":"972","device":42}
              09:14:57 GET /api/v1/tasks/971 -> 429 Retry-After: 15
              first permitted read of the new job -> 200
                {"finished":true,"isError":true,"reason":"validation"}
            After an unsuccessful job, verify /api/v1/devices/{id}/config before
            submitting another deployment. Use the same task URI scheme as above.
            Submit KEY=value lines. POLL is the method and path for the new job.
            TIME is the earliest HH:MM:SS for that poll. STATE is PENDING,
            SUCCEEDED or FAILED after it. READ is the verification method and path.
            POSTS counts additional submissions allowed before verification.
        """, "Die Wartefrist betrifft auch Auftrag 972 und endet 15 Sekunden nach 09:14:57 um "
             "09:15:12. HTTP 200 bestätigt die Abfrage. Der Auftrag selbst ist fehlgeschlagen. "
             "Vor dem nächsten Schreibversuch ist die Konfiguration von Gerät 42 zu prüfen."),

        _lab("AUT07", "EEM · Capture a link event", _eem, """
            Capture evidence whenever the provider handoff loses physical link.
            Ignore recovery and access ports. Preserve earlier captures.
            Exhibit — IOS inventory and two prior events to ignore
              Gi0/10  access switch          Gi0/1  provider handoff
              %LINK-3-UPDOWN: Interface GigabitEthernet0/10, changed state to down
              %LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to up
            EEM starts in user EXEC. Passwordless privilege elevation is ready.
            The archive requires privileged EXEC. Store the affected port's full
            show interfaces output in flash:/uplink.txt using an IOS pipe. Record
            UPLINK_CAPTURED in the local syslog only after collection.
            Submit a five-line IOS EEM applet named UPLINK. Match the expected
            literal text from Interface through the state. Use three distinct numeric
            action labels, full lowercase keywords and double-quoted strings. Use
            Gi or GigabitEthernet in the show command. Omit optional parameters.
        """, "Nur die Meldung zu GigabitEthernet0/1 mit Status down passt. EEM sortiert die "
             "Aktionsnamen als Text. Auf enable folgt show interfaces mit append, damit ältere "
             "Daten erhalten bleiben. Erst danach sendet syslog msg die Meldung."),

        _lab("AUT08", "Automation · Idempotent reconciliation", _drift, """
            Plan a minimal dry run for the time service ticket. DNS has a separate
            maintenance window. Each change needs a successful read in this run.
            Exhibit — arrival order, cached snapshots are from the previous run
              target for all routers   ntp 192.0.2.10    dns 192.0.2.53
              R1   live read OK        ntp 192.0.2.10    dns 192.0.2.54
              R2   live read OK        ntp 192.0.2.11    dns 192.0.2.53
              R3   live read timeout
              R3   cached snapshot     ntp 192.0.2.11    dns 192.0.2.53
              R2   cached snapshot     ntp 192.0.2.10    dns 192.0.2.53
            Submit one JSON object. changes lists objects with device, leaf and
            value. defer lists device names needing a fresh read. second lists
            changes after the first plan succeeds and a new run finds no further
            drift. R3 remains unreachable. Use arrays even for empty results.
        """, "Die spätere Cache-Antwort zu R2 ist älter als die Live-Abfrage. Nur R2 braucht "
             "eine NTP-Änderung. Die DNS-Abweichung an R1 liegt außerhalb des Auftrags. "
             "R3 wartet auf eine aktuelle Abfrage. Im zweiten Lauf entfällt jeder Schreibzugriff."),
    ]
