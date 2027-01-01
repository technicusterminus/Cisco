"""Offline ENCOR practice. Treat all submissions as data, never as commands."""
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
        "Restliches Managementnetz mit Protokollierung gesperrt": deny in rules,
        "Ausnahmen vor Sperre, übriger Verkehr danach": (
            valid and set(rules[:2]) == {web, ntp} and rules[2:] == [deny, other]),
    }


def _copp(text):
    return _sheet(text, {
        "FIX": ("Gezielt Echo zum Router klassifizieren", {
            "10 permit icmp any host 192.0.2.1 echo",
            "10 permit icmp any 192.0.2.1 0.0.0.0 echo"}),
        "CHECK": ("Am aktiven Kontrollpfad messen", {"show policy-map control-plane"}),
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
        "Passive Sichtbarkeit und lokaler Verwaltungszugang": (
            data.get("sensor") == "mirror" and data.get("admin") == "oob"),
        "Eindeutiger Änderungsplan": set(data) == {"allow", "boundary", "default", "sensor", "admin"},
    }


def _python(text):
    fields = _fields(text)
    # A deliberately small syntax subset. No evaluation, compilation or imports.
    guard = fields.get("GUARD", "")
    lookup = r"""i\.get\(\s*(['"])enabled\1\s*(?:,\s*(?:False|None)\s*)?\)"""
    if guard.startswith("(") and guard.endswith(")"):
        guard = guard[1:-1].strip()
    return {
        "Tatsächliche Ausgabe in der richtigen Reihenfolge": _json(fields.get("BEFORE", "")) == {"down": ["Gi2", "Gi3"]},
        "Gesicherter Zugriff und strikte Prüfung auf True": (
            re.fullmatch(lookup + r"\s+is\s+True", guard) is not None or
            re.fullmatch(r"True\s+is\s+" + lookup, guard) is not None),
        "Bereinigte Ausgabe": _json(fields.get("AFTER", "")) == {"down": ["Gi3"]},
        "Fehlender Schlüssel behandelt, keine zusätzlichen Anweisungen": (
            set(fields) == {"BEFORE", "GUARD", "AFTER", "MISSING"} and fields.get("MISSING", "").lower() == "skip"
            and set(_json(fields["BEFORE"])) == {"down"}),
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


def _lab(ident, topic, grade, prompt, explanation):
    return {"id": ident, "topic": topic, "prompt": dedent(prompt).strip(),
            "grade": grade, "explanation": explanation}


def labs():
    """Return original, self-contained simulated exhibits for offline assessment."""
    return [
        _lab("SEC01", "AAA · TACACS+ decisions", _aaa, """
            A branch operator reports inconsistent remote access. Reconstruct the five sessions independently.
            Exhibit — effective method lists
              aaa authentication login OPS group TACGRP local
              aaa authorization exec SHELL group TACGRP local
              aaa authorization commands 15 CMD group TACGRP
            Local account has privilege 5. All VTY lists are bound. The server group has one node.
              A  login ACCEPT, EXEC ACCEPT priv-lvl=15
              B  login REJECT, matching local credentials exist
              C  login and EXEC server requests time out, local account valid
              D  login ACCEPT, EXEC REJECT, matching local credentials exist
              E  same as A, then authorization of one level-15 command returns REJECT
            Submit one KEY=value per line. A to D take TACACS,level or LOCAL,level or DENIED.
            For E add ALLOW or DENY as a third field to the existing session.
            CHECK is the IOS show command for AAA server state and request counters.
        """, "Ein Fehler der Servergruppe, etwa ein Timeout, erlaubt den nächsten Methodenversuch. Eine Ablehnung ist verbindlich. "
             "Anmeldung, EXEC-Freigabe und Befehlsrechte sind getrennte Entscheidungen."),

        _lab("SEC02", "AAA · Management access", _vty, """
            Stage an IOS change for a five-line branch router. Console recovery is open.
            Exhibit — aaa new-model is active, TACGRP and local recovery users exist.
              line vty 0 4
               transport input all
               exec-timeout 0 0
            SSH and the standard ACL MGMT are tested. The console uses separate lists.
            Submit only two global method lists followed by the line vty block.
            Name login OPS and EXEC authorization SHELL. Both use TACGRP with local fallback
            on unavailability. Bind both lists. Limit inbound access to MGMT over SSH.
            End inactive sessions at five minutes. Leave all other settings unchanged.
        """, "Eine benannte Methodenliste wirkt erst an der Leitung. Prüfe getrennt Anmeldung, EXEC-Rechte, "
             "Managementquelle, SSH und Leerlaufzeit. Der Konsolenzugang bleibt unverändert."),

        _lab("SEC03", "ACL · First match", _acl, """
            The staff VLAN needs two services in a restricted subnet. Build a new named IPv4 ACL.
            Exhibit — the previous broad deny dropped both legitimate services.
              source 10.20.30.0/24    restricted 10.20.99.0/24
              portal 10.20.99.10 TCP/443    clock 10.20.99.20 UDP/123
            Submit the IOS extended ACL block named STAFF-IN, exactly four entries.
            Permit those exceptions, log and deny all remaining traffic to the restricted subnet,
            then permit other destinations. Scope every rule to staff. Other sources fall through.
            Use host or wildcard notation and either number every rule or number none.
        """, "IOS prüft die erste passende Regel. Beide Ausnahmen stehen vor der protokollierten Netzsperre. "
             "Eine letzte Regel für das Quellnetz hält übrige Ziele erreichbar."),

        _lab("SEC04", "CoPP · Traffic evidence", _copp, """
            Router R1 must police only IPv4 echo requests addressed to its own 192.0.2.1.
            Exhibit — the active CoPP class uses ACL CPU-ECHO. Its sole entry was removed after review.
              old sequence 10 matched UDP to 192.0.2.1
              controlled retest after installing the intended replacement, 30 probes, otherwise idle
                           matched    conform/transmit    exceed/drop
              before       420        389                 31
              after        450        413                 37
            Submit KEY=value lines. FIX is the replacement sequence 10 ACE, from any source.
            CHECK is the IOS show command for the active control-plane policy.
            DELTA is matched,transmitted,dropped. REPLY is the expected successful echo count
            assuming no other loss. CONTROL is the class hit increase for ten transit-only pings.
        """, "Die ACL klassifiziert Verkehr für den Policer. Die Differenzen ergeben 30 Treffer, 24 weitergeleitete "
             "und sechs verworfene Pakete. Transitverkehr ist keine Probe für die Routeradresse."),

        _lab("SEC05", "MACsec and TrustSec", _trust, """
            Staff can print, but they can also open an administrative session to the printer.
            Exhibit — SW-A to SW-B, one live MKA peer, active transmit and receive secure associations.
              MACsec protection enabled, strict validation, InPktsOK 3200 then 3285.
              SW-B performs egress enforcement. Tags arrive intact.
              staff SGT 18   operations SGT 12   printer SGT 42
              matrix 12 -> 42 OPS    default PERMIT
              available SGACLs PRINT-ONLY (TCP/9100 only), OPS (management including SSH)
            Submit KEY=value lines for a one-cell change. LINK is Secured or Unsecured.
            RX is the increase in validated frames. RULE is switch,source-tag,destination-tag,SGACL.
            KEEP is the unchanged source-tag,destination-tag,SGACL entry.
            TEST is the expected comma-separated PERMIT/DENY verdicts for staff printing,
            staff SSH to printer and operations SSH to printer.
        """, "MACsec schützt die Verbindung. Die intakten Gruppenkennzeichen erlauben SW-B die gezielte "
             "Zugriffsentscheidung. Nur die Beziehung 18 zu 42 benötigt eine neue Regel."),

        _lab("SEC06", "HTTPS · Least privilege", _https, """
            A gateway fronts the management API. The NOC needs banner maintenance at site 7 only.
            Exhibit — certificate verified, TLS active, role noc, source 10.8.4.20
              GET /v1/sites/7/banner     200
              PATCH /v1/sites/7/banner   403    authenticated, policy denied
              PATCH /v1/sites/7/routes   403
            Submit one JSON change object. Use role, method, path, source and status.
            Limit the rule to the entire management subnet 10.8.4.0/24.
            The status array must predict a valid banner update, a route update by the same
            user and a request without credentials. The gateway returns 204 on successful writes
            and uses the standard HTTP authentication challenge for missing credentials.
        """, "Das erfolgreiche Lesen und der protokollierte Rollenentscheid grenzen die Ursache ein. "
             "Die zusätzliche Freigabe gilt nur für PATCH am Banner dieses Standorts."),

        _lab("SEC07", "802.1X · Admission policy", _access, """
            Validate the wired access runbook against five independent events on Gi1/0/7.
            Exhibit — corporate clients require certificate-based EAP. Only endpoints that
            never answer EAPOL may use MAC authentication bypass. Unknown MACs receive
            a restricted quarantine role.
            If all AAA servers fail, the critical role reaches only remediation services.
              A managed laptop, client certificate accepted
              B silent registered printer
              C expired certificate, MAC also in printer database
              D silent unregistered endpoint
              E AAA service unavailable
            Submit one KEY=value line per event A through E. Keep the event letter.
            Use method,role as the value, or use DENY as the value for a rejection.
            Methods are EAP-TLS, MAB, CRITICAL. Roles are STAFF, PRINT, QUARANTINE, REMEDIATION.
            CHECK is one detailed IOS session command for this physical interface.
        """, "Ein abgelehntes Zertifikat unterscheidet sich von einem fehlenden Supplicant. Nur Stille führt "
             "hier zu MAB. Ein Serverausfall erlaubt ausschließlich den vorgesehenen Notbetrieb."),

        _lab("SEC08", "Security design · Segmentation", _boundary, """
            Replace a flat service segment. Design a minimal policy from approved sessions.
            Exhibit — observed new sessions
              outside > proxy HTTPS 443      proxy > app TLS 8443
              app > db PostgreSQL 5432       outside > db 5432 (unapproved)
            Permit replies only as part of tracked sessions. Block every other new session. Keep management
            out of band and retain a passive sensor that cannot interrupt forwarding.
            Submit one JSON object. allow is a list of strings like "client>server tcp/80".
            Use the exact lowercase zone names above. Set boundary (stateful/stateless),
            default (permit/deny), sensor (inline/mirror) and admin (inband/oob).
        """, "Für die drei erlaubten Sitzungen genügt jeweils die initiierende Richtung. Die Firewall verfolgt "
             "Antworten. Ein passiver Sensor beobachtet Kopien, die Verwaltung bleibt separat."),

        _lab("AUT01", "Python · Read and correct a filter", _python, """
            A report includes an unexpected interface. Trace this Python fragment without running it.
            Exhibit — Python 3, json already imported
              interfaces = [
                  {"name":"Gi3", "enabled":True, "oper":"down"},
                  {"name":"Gi2", "enabled":"false", "oper":"down"},
                  {"name":"Gi1", "enabled":True, "oper":"up"},
                  {"name":"Gi4", "oper":"down"}]
              down = sorted(i["name"] for i in interfaces
                            if i.get("enabled") and i["oper"] == "down")
              print(json.dumps({"down": down}))
            Submit four KEY=value lines. Change only the enabled check.
            BEFORE is the JSON object printed by the original code.
            GUARD is the replacement expression with a single i.get comparison.
            Accept only Boolean True. Reject 1 and nonempty strings.
            If you provide a default, use False or None.
            AFTER is the JSON object printed after the change.
            MISSING is SKIP or INCLUDE for Gi4 after the change.
        """, "Die Zeichenkette false ist nicht leer und gilt in Python als wahr. Ein Identitätsvergleich mit "
             "True trennt sie von einem echten booleschen Wert. get behandelt den fehlenden Schlüssel."),

        _lab("AUT02", "JSON · RESTCONF payload", _payload, """
            Stage an interface update. The endpoint accepts a partial interface list on an existing device.
            Exhibit — GET response excerpt
              {"ietf-interfaces:interfaces":{"interface":[{"name":"GigabitEthernet1",
               "enabled":true,"description":"old","oper-status":"up"},{"name":"GigabitEthernet2"}]}}
            Submit just the JSON data body with the same root container and one list member.
            Administratively disable GigabitEthernet1. Set its description to the exact text
            Spare "East" including the two quotation marks around East. Preserve all other
            interfaces and omit read-only leaves. Use a JSON Boolean.
        """, "Der Listenschlüssel bestimmt den Port. Ein JSON-Boolean ist ein eigener Typ. Die Anführungszeichen "
             "in der Beschreibung müssen maskiert werden. Der Betriebszustand ist schreibgeschützt."),

        _lab("AUT03", "RESTCONF · Conditional update", _rest, """
            Retry a conditional hostname change after a concurrent edit. The latest diff is approved.
            Exhibit — HTTPS session is already authenticated
              PATCH with If-Match "r17" returned 412 Precondition Failed
              GET /restconf/data/ietf-system:system returned 200, ETag "r18"
              {"ietf-system:system":{"hostname":"old","contact":"operations"}}
            Submit an HTTP/1.1 partial-update request for the same container on edge.example.
            Use only Host, Content-Type (YANG data JSON) and If-Match headers. Leave a blank line
            before the JSON body. Preserve contact and change only hostname to edge-07.
            The lab handles authentication and message framing. Omit credentials and length.
        """, "412 weist auf eine veraltete Bedingung hin. Nach geprüftem Vergleich schützt If-Match mit "
             "der aktuellen Revision vor einer weiteren Überschreibung. PATCH begrenzt die Änderung."),

        _lab("AUT04", "NETCONF · Candidate staging", _netconf, """
            Prepare a hostname change on a device using NETCONF.
            Exhibit — capability :candidate advertised. A lock is held for this session.
              base XML namespace urn:ietf:params:xml:ns:netconf:base:1.0
              model namespace urn:ietf:params:xml:ns:yang:ietf-system
              writable path system/hostname
            Submit one XML rpc with message-id 701. Stage edge-07 in candidate with edit-config.
            Include an explicit default-operation of merge. Supply only the target, operation
            and config subtree in protocol order. No commit, framing or operation attributes.
        """, "Das RPC und seine Steuerfelder gehören zum NETCONF-Namensraum. Erst system und hostname "
             "wechseln ins Datenmodell. Die Änderung bleibt im Candidate bis zur späteren Freigabe."),

        _lab("AUT05", "YANG · Validate a port change", _yang, """
            The server rejected a copied operational object. Build a valid replacement using this model.
            Exhibit — module edge
              list port {
                key "id";
                leaf id { type string; }
                leaf mtu { type uint16 { range "1500..9000"; } }
                leaf-list allowed { type uint16 { range "1..4094"; } }
                leaf native { type uint16; must ". = ../allowed"; }
                leaf carrier { type boolean; config false; }
              }
            Current Gi7 carries VLANs 10 and 30. Add 70, make 30 native, set the highest
            supported MTU. Submit one RFC 7951 JSON object with top-level edge:port.
            Include all writable leaves for Gi7 only. Do not copy observed carrier state.
        """, "Die Zahlentypen sind JSON-Zahlen. Für native muss ein passendes Mitglied in allowed existieren. "
             "Die Liste enthält eindeutige VLANs. carrier beschreibt ausschließlich Zustand."),

        _lab("AUT06", "Controller API · Async jobs", _controller, """
            Reconstruct the next safe actions from this controller trace. Times are UTC.
            Exhibit
              09:15:00 POST /api/v1/deployments -> 202 {"taskId":"972","device":42}
              09:15:02 GET /api/v1/tasks/972 -> 429 Retry-After: 10
              first permitted poll -> 200 {"finished":true,"isError":true,"reason":"validation"}
            A 202 only queues a request. Failed jobs require a device read before any retry.
            Configuration resources follow /api/v1/devices/{id}/config.
            Submit KEY=value lines. POLL is the first allowed method and path after 429.
            TIME is the earliest HH:MM:SS for it. STATE is PENDING, SUCCEEDED or FAILED.
            READ is the verification method and path. POSTS counts additional submissions
            permitted before verification.
        """, "Die zehn Sekunden beginnen mit der Antwort um 09:15:02. HTTP 200 bestätigt die Abfrage. "
             "Das Auftragsobjekt meldet einen Fehler. Vor erneutem Schreiben muss der Gerätezustand geklärt sein."),

        _lab("AUT07", "EEM · Capture a link event", _eem, """
            Collect evidence once per link-down event without changing interface state.
            Exhibit — the lab supplies only these IOS link events to the detector
              %LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down
              %LINK-3-UPDOWN: Interface GigabitEthernet0/10, changed state to down
              %LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to up
            Submit a five-line IOS EEM applet named UPLINK. For the event syslog pattern,
            quote the exact first message starting at Interface. Use three distinct numeric
            action labels. Enter enable, append show interfaces GigabitEthernet0/1 to
            flash:/uplink.txt using the IOS pipe, then issue syslog msg "UPLINK_CAPTURED".
            The device orders labels lexicographically. No other CLI operations are authorized.
        """, "Das vollständige Ereignismuster grenzt Port und Richtung ein. EEM sortiert Aktionsnamen als "
             "Text. Die Diagnose muss nach dem Privilegwechsel und vor der Erfolgsmeldung laufen."),

        _lab("AUT08", "Automation · Idempotent reconciliation", _drift, """
            Produce a minimal dry-run plan for a configuration controller. No live changes.
            Exhibit — only the ntp leaf is approved, intended value 192.0.2.10 on every router
              R1 read OK        ntp 192.0.2.10
              R2 read OK        ntp 192.0.2.11
              R3 read timeout   cached value 192.0.2.11
            Never write from cached observations. Submit one JSON object. changes is a list
            of objects with device, leaf and value. defer is a list of devices requiring
            a fresh read. second is the list of changes on a second run after the approved
            change succeeds, assuming R3 is still unreachable and there is no further drift.
        """, "Ein Soll-Ist-Vergleich benötigt frische Beobachtungen. Nur R2 weicht nachweislich ab. R3 bleibt "
             "zur Nachprüfung vorgemerkt. Im zweiten Lauf ist kein Schreibzugriff erforderlich."),
    ]
