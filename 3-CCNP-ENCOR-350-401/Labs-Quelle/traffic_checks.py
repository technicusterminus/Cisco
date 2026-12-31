"""Guided probes for isolated ENCOR lab consoles. Only submitted data is read."""
import random
import re
from typing import NamedTuple

import policy_checks as policy


INCOMPLETE = re.compile(r"--More--|^ *% *(?:Invalid|Incomplete|Ambiguous|Authorization)", re.M | re.I)


def flow_counts(output):
    """Match both directions in one IOSv cache snapshot, keeping each record intact."""
    counts = re.findall(r"(?mi)^[ \t]*Current entries:[ \t]*(\d+)[ \t]*$", output)
    records = re.split(r"(?mi)^[ \t]*(?=IPV4 SOURCE ADDRESS:)", output)[1:]
    # IOSv switches from detailed records to a table on wider terminals.
    table = re.findall(
        r"(?mi)^[ \t]*IPV4 SRC ADDR[ \t]+IPV4 DST ADDR[ \t]+TRNS SRC PORT[ \t]+"
        r"TRNS DST PORT[ \t]+IP PROT[ \t]+bytes[ \t]+pkts[ \t]*$", output)
    pairs = {}
    def add(src, dst, count):
        pairs[src, dst] = pairs.get((src, dst), 0) + int(count)

    if table:
        if len(table) != 1 or records:
            raise ValueError('NetFlow-Cache unvollständig')
        rows = re.findall(
            r"(?m)^[ \t]*([\d.]+)[ \t]+([\d.]+)[ \t]+\d+[ \t]+\d+[ \t]+"
            r"(\d+)[ \t]+\d+[ \t]+(\d+)[ \t]*$", output.split(table[0], 1)[1])
        if counts != [str(len(rows))]:
            raise ValueError('NetFlow-Cache unvollständig')
        for src, dst, proto, pkts in rows:
            if proto == "1":
                add(src, dst, pkts)
    elif counts != [str(len(records))]:
        raise ValueError('NetFlow-Cache unvollständig')
    for record in records:
        fields = {}
        for line in record.splitlines():
            key, _, value = line.partition(":")
            key = key.strip().lower()
            if key in ("ipv4 source address", "ipv4 destination address", "ip protocol", "counter packets"):
                if key in fields or not value.strip():
                    raise ValueError("NetFlow-Eintrag mehrdeutig oder unvollständig")
                fields[key] = value.strip()
        if (len(fields) != 4 or not fields["ip protocol"].isdigit()
                or not fields["counter packets"].isdigit()):
            raise ValueError("NetFlow-Eintrag unvollständig")
        if fields["ip protocol"] == "1":
            add(fields["ipv4 source address"], fields["ipv4 destination address"], fields["counter packets"])
    client, server = "10.10.10.11", "10.20.20.10"
    return pairs.get((client, server), 0), pairs.get((server, client), 0)


def one(pattern, text):
    hits = re.findall(pattern, text, re.M | re.I)
    if len(hits) != 1:
        raise ValueError("Messwert fehlt oder ist mehrdeutig")
    return hits[0]


def acl(text, name, rule):
    header = one(r"^[ \t]*((?:Extended|Standard) IP access list [^\n]+)$", text)
    if header.rstrip() != "Extended IP access list " + name:
        raise ValueError("Falsche ACL")
    values = []
    logging = r"(?: log(?:-input)?)?" if name == "101" else ""
    for line in text.partition(header)[2].splitlines():
        cmd = policy.acl_line(" ".join(line.split()))
        m = re.fullmatch(re.escape(rule) + logging + r"(?: \((\d+) match(?:es)?\))?", cmd)
        if m:
            values.append(int(m[1] or 0))  # IOS omits zero hit counts.
    if len(values) != 1:
        raise ValueError("ACL-Regel fehlt oder ist mehrdeutig")
    return values[0]


def counters(kind, raw):
    text = raw.replace("\r", "")
    if INCOMPLETE.search(text):
        raise ValueError("Konsolenausgabe unvollständig")
    if kind == "NetFlow":
        return flow_counts(text)
    if kind == "DMZ":
        return tuple(acl(text, "DMZ-IN", rule + " 172.16.0.0 0.0.0.255 192.168.10.0 0.0.0.255" + tail)
                     for rule, tail in (("permit icmp", " echo-reply"), ("deny ip", "")))
    if kind == "ACL 101":
        return (acl(text, "101", "deny icmp host 10.1.1.1 host 10.3.3.33 echo"),)
    if kind == "IPsec":
        if (one(r"^[ \t]*interface:[ \t]+(\S+)", text).lower() != "tunnel0"
                or one(r"^[ \t]*current_peer[ \t]+(\S+)", text) != "203.0.113.1"):
            raise ValueError("Falscher Tunnel oder Peer")
        return tuple(int(one(r"#pkts "+field+r":\s*(\d+)", text)) for field in ("encaps", "decaps"))
    if kind == "PBR":
        block = one(r"^route-map PBR, permit, sequence 10 *\n((?:[ \t]+[^\n]*\n)+)", text+"\n")
        if one(r"^[ \t]*ip address \(access-lists\):[ \t]*([^\n]+)$", block).strip() != "H2-ONLY":
            raise ValueError("PBR-Zuordnung prüfen")
        return (int(one(r"Policy routing matches: (\d+) packets?", block)),)
    if kind in ("VOICE", "GUEST-CM"):
        direction = "output: WAN" if kind == "VOICE" else "input: MARK"
        if one(r"^[ \t]*Service-policy ((?:input|output):[^\n]+)$", text).strip() != direction:
            raise ValueError("Falsche QoS-Policy oder Richtung")
        block = one(r"Class-map:[ \t]*"+kind+r"(?=\s)([^\n]*\n(?:(?!Class-map:)[\s\S])*)", text)
        if kind == "VOICE":
            return (int(one(r"\n\s*(\d+) packets?,", block.split("Match:",1)[0])),)
        if one(r"^[ \t]*dscp[ \t]+(\S+)[ \t]*$", block).lower() not in ("default", "0"):
            raise ValueError("Gastverkehr ohne Standardmarkierung")
        return (int(one(r"Packets marked\s*:?\s*(\d+)", block)),)
    raise ValueError(kind)


class Probe(NamedTuple):
    sender: str
    ping: str
    success: bool
    # True means at least one hit per probe, False means no change.
    expected: tuple


# counter reader, [(label, command)], traffic in chronological order
PLANS = {
    10: ("R1", [("DMZ", "show access-lists DMZ-IN")], [
        Probe("PC1", "172.16.0.10", True, (True, False)),
        Probe("SRV", "192.168.10.11", False, (False, True))]),
    14: ("CE1", [("IPsec", "show crypto ipsec sa")], [
        Probe("CE1", "192.168.2.1 source Loopback100", True, (True, True))]),
    17: ("R1", [("VOICE", "show policy-map interface Gi0/1"),
                ("GUEST-CM", "show policy-map interface Gi0/0")], [
        Probe("H1", "10.0.20.10 tos 184", True, (True, False)),
        Probe("H3", "10.0.20.10 tos 184", True, (False, True))]),
    18: ("R1", [("NetFlow", "show flow monitor MON cache")], [
        Probe("H1", "10.20.20.10", True, (True, True))]),
    29: ("R1", [("PBR", "show route-map PBR")], [
        Probe("H2", "192.0.2.44", True, (True,)),
        Probe("H1", "192.0.2.44", True, (False,))]),
}
PLANS[44] = PLANS[48] = ("R2", [("ACL 101", "show access-lists 101")], [
    Probe("R1", "10.3.3.3 source 10.1.1.1", True, (False,)),
    Probe("R1", "10.3.3.33 source 10.1.1.1", False, (True,))])


def ping_ok(text, probe, count, size):
    if INCOMPLETE.search(text):
        return False
    dest = re.escape(probe.ping.split()[0])
    header = rf"Sending {count}, {size}-byte ICMP Echos to {dest},"
    good = ("100", str(count)) if probe.success else ("0", "0")
    if " source " in probe.ping:
        source = probe.ping.split(" source ")[1]
        if source == "Loopback100":
            source = "192.168.1.1"
        if re.findall(r"Packet sent with a source address of ([\d.]+)", text) != [source]:
            return False
    return (len(re.findall(r"Sending \d+,", text)) == 1 and re.search(header, text) is not None
            and re.findall(r"Success rate is (\d+) percent \((\d+)/(\d+)\)", text) == [(*good, str(count))])


def measure(n, read):
    host, commands, probes = PLANS[n]
    print("Funktionsprobe / traffic check · Erst ARP aufwärmen, sonstigen Testverkehr stoppen.")
    print("Jeweils die ganze Ausgabe einfügen, dann DONE. Zähler nicht löschen.")
    print("Bei Pings die Zeile mit Gerätename, # und Befehl mitkopieren. Nutze terminal width 240.")
    if n == 18:
        print("Warte, bis die alten H1-Flows abgelaufen sind. Nach dem Ping sofort die Ausgabe sichern.")

    def snapshot(stage):
        values = []
        for label, command in commands:
            print(f"{stage} · {host}# {command}")
            raw = read()
            # Counter prompts are optional, but never mix consoles if present.
            if any(device.lower() != host.lower() for device in re.findall(r"^([\w.-]+)#", raw, re.M)):
                raise ValueError("Zähler vom falschen Gerät")
            values.extend(counters(label, raw))
        return values

    try:
        before = snapshot("Vorher / before")
        labels = {10: ["DMZ Echo-Reply", "DMZ Deny"], 14: ["encaps", "decaps"],
                  18: ["H1 → SRV", "SRV → H1"]}.get(n, [label for label, _ in commands])
        for probe in probes:
            count, size = random.randint(3, 7), random.randint(80, 140)
            command = f"ping {probe.ping} repeat {count} size {size} timeout 1"
            print(f"{probe.sender}# {command}")
            output = read().replace("\r", "")
            sent = one(r"^(\S+)# *([Pp]ing .+)$", output)
            if (sent[0].lower() != probe.sender.lower()
                    or " ".join(sent[1].lower().split()) != command.lower()
                    or not ping_ok(output, probe, count, size)):
                print("Ping prüfen · Gerät, Befehl oder Ergebnis weichen ab.")
                return False
            after = snapshot("Nachher / after")
            for label, old, new, grow in zip(labels, before, after, probe.expected, strict=True):
                delta = new-old
                print(f"{label} · {old} → {new} ({delta:+d})")
                if delta < 0 or (grow is True and delta < count) or (grow is False and delta != 0):
                    print("Zähler prüfen · erwartet", f"≥ +{count}" if grow else "±0" if grow is False else "≥ 0")
                    return False
            before = after
        return True
    except (EOFError, StopIteration):
        print("Messung unvollständig / retry")
        return False
    except ValueError as exc:
        print("Messung wiederholen / retry ·", exc)
        return False


def require(n, scores, key, read):
    if not measure(n, read):
        scores.pop(key)
        scores["Funktionsprobe offen / repeat traffic check · " + key] = False
