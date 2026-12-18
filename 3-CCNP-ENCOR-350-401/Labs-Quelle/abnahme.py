"""Local ENCOR learner assessment. Never connects to devices or stores transcripts."""
import argparse
import os
from functools import lru_cache
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "CML-Labs"
IOS = (*range(1, 20), *range(23, 37))


def folder(n):
    if n == 37:
        return ROOT / "37-Verteiler"
    return next(p for p in ROOT.glob(f"{n:02}-*") if not p.name.endswith("-Loesungen.md"))


@lru_cache(None)
def configs(n, repair=False):
    import yaml
    d = folder(n)
    doc = yaml.safe_load((d / ("topology-repair.yaml" if repair else "topology.yaml")).read_text(encoding="utf8"))
    result = {}
    for node in doc["nodes"]:
        host = node["label"]
        cfg = node.get("configuration") or ""
        if isinstance(cfg, list):
            cfg = "\n".join(x["content"] for x in cfg)
        sol = d / "solutions" / (host + ".cfg")
        if not repair and sol.exists():
            cfg += "\n" + sol.read_text(encoding="utf8")
        result[host] = cfg
    return result


def norm(s):
    s = " ".join(s.split())
    s = re.sub(r"^(\d+) (permit |deny )", r"\2", s)
    s = re.sub(r"^(authentication mode hmac-sha-256|key-string|ip ospf message-digest-key \d+ md5) 0 ", r"\1 ", s)
    s = re.sub(r"^exec-timeout (\d+) 0$", r"exec-timeout \1", s)
    s = re.sub(r"^address-family ipv4 (?:unicast )?autonomous-system", "address-family ipv4 autonomous-system", s)
    s = re.sub(r"^ip multicast-routing distributed$", "ip multicast-routing", s)
    s = re.sub(r"^logging buffered 16384$", "logging buffered 16384 debugging", s)
    s = re.sub(r"^shape average (\d+) 0 0$", r"shape average \1", s)
    s = re.sub(r"^set dscp default$", "set dscp 0", s)
    s = re.sub(r"^monitor session (.*) both$", r"monitor session \1", s)
    return s


def facts(text):
    text = re.sub(r"(?m)^([ \t]*police [^\n]+)\n[ \t]+conform-action transmit\s*\n[ \t]+exceed-action drop",
                  r"\1 conform-action transmit exceed-action drop", text)
    scope = []
    result = set()
    for line in text.splitlines():
        cmd = norm(line)
        if not cmd or cmd.startswith(("!", "#")) or cmd in ("end", "exit"):
            continue
        depth = len(line) - len(line.lstrip())
        while scope and scope[-1][0] >= depth:
            scope.pop()
        context = tuple(x[1] for x in scope)
        # IOS suppresses natural masks. EIGRP uses wildcard notation, BGP uses a netmask.
        if context and context[0].startswith(("router bgp ", "router eigrp ")) and re.fullmatch(r"network (?:\d+\.){3}\d+", cmd):
            first = int(cmd.split()[1].split(".")[0])
            mask = "255.0.0.0" if first < 128 else "255.255.0.0" if first < 192 else "255.255.255.0"
            if context[0].startswith("router bgp "):
                cmd += " mask " + mask
            else:
                cmd += " " + ".".join(str(255-int(octet)) for octet in mask.split("."))
        numbered = re.fullmatch(r"ip access-list (standard|extended) (\d+)", context[0]) if context else None
        if numbered and cmd.startswith(("permit ", "deny ")):
            result.add((f"access-list {numbered[2]} {cmd}",))
        elif not cmd.startswith(("exit-", "interface range ")):
            group = re.fullmatch(r"interface range (.*?)(\d+) *- *(\d+)", context[0]) if context else None
            if group:
                for i in range(int(group[2]), int(group[3])+1):
                    result.add((f"interface {group[1]}{i}", *context[1:], cmd))
            else:
                result.add(context + (cmd,))
        scope.append((depth, cmd))
    return result


# The fault diff alone cannot protect working parts of the lab. Each tuple
# names a host followed by the complete command context in the repair target.
PRESERVE = {
    2: ("R1", "router eigrp LAB", "address-family ipv4 autonomous-system 100", "network 1.1.1.1 0.0.0.0"),
    3: ("R1", "route-map FROM-ISPA permit 10", "set local-preference 200"),
    4: ("R1", "route-map PBR permit 10", "set ip next-hop verify-availability 10.0.13.2 10 track 1"),
    5: ("SW2", "interface Port-channel1", "switchport trunk native vlan 99"),
    6: ("SW4", "spanning-tree mst configuration", "revision 1"),
    7: ("R2", "interface GigabitEthernet0/0.20", "vrrp 20 priority 110"),
    8: ("R2", "logging source-interface Loopback0"),
    9: ("R1", "ip nat inside source list 1 interface GigabitEthernet0/1 overload"),
    10: ("R1", "control-plane", "service-policy input COPP"),
    11: ("R1", "line vty 0 4", "authorization exec VTY_LIST"),
    12: ("R3", "ip pim rp-address 10.255.0.2"),
    13: ("R2", "router ospf 1 vrf RED", "network 10.2.2.0 0.0.0.3 area 0"),
    14: ("CE1", "interface Tunnel0", "ip mtu 1400"),
    15: ("xTR1", "router lisp", "eid-table default instance-id 0", "database-mapping 192.168.1.0/24 locator-set RLOC"),
    16: ("LEAF1", "interface Ethernet1/1", "mtu 9216"),
    17: ("R1", "interface GigabitEthernet0/0", "service-policy input MARK"),
    19: ("CSR1", "event manager applet TRACK-DOWN", "event track 1 state down"),
    23: ("EDGE", "ip nat inside source list 1 interface GigabitEthernet0/2 overload"),
    24: ("ISP", "ip prefix-list FROM-R2 seq 5 permit 203.0.113.0/30"),
    25: ("R1", "interface GigabitEthernet0/0", "ip summary-address eigrp 100 172.16.0.0 255.255.252.0"),
    26: ("R1", "router bgp 65001", "neighbor 10.255.0.3 route-reflector-client"),
    27: ("R2", "route-map E2O permit 20", "set tag 2"),
    28: ("R4", "ip route 172.31.0.0 255.255.255.0 Null0"),
    30: ("ISP", "ip route 172.20.0.0 255.255.0.0 198.51.100.1"),
    31: ("AS2", "spanning-tree mst configuration", "name CAMPUS"),
    32: ("R2", "ip msdp originator-id Loopback0"),
    33: ("R3", "interface GigabitEthernet0/0", "ip access-group TRANSIT in"),
    34: ("R1", "ip prefix-list A2-IN seq 5 deny 10.1.18.0/24"),
    35: ("R1", "ip route 0.0.0.0 0.0.0.0 10.0.12.2 track 1"),
    36: ("R1", "event manager applet REPORT", 'action 2.0 cli command "show ip ospf neighbor"'),
}


@lru_cache(None)
def rules(n):
    good, bad = configs(n), configs(n, True)
    result = {}
    for h, cfg in good.items():
        target, broken = facts(cfg), facts(bad[h])
        required, forbidden = target - broken, broken - target
        if n == 16 and h in ("LEAF1", "LEAF2"):
            # CML provisions the NX-OS admin account independently of VXLAN.
            required = {x for x in required if not x[0].startswith("username admin ")}
        if n == 18 and h.startswith("SW"):
            continue  # RSPAN is a paper exercise on IOSvL2.
        # Removing an entire interface or routing process is not a repair.
        for item in forbidden:
            if len(item) > 1 and item[:1] in target:
                required.add(item[:1])
        if n == 32 and h == "R2":
            required |= {x for x in target if x[0].startswith("ip msdp peer ")}
        if n == 23:
            forbidden.discard(("vtp mode transparent",))
        if n == 31:
            required.discard(("vlan 40", "name TEST"))
        if n == 25:
            required.discard(("router eigrp 100", "no auto-summary"))
        if n == 35:
            required.discard(("ip sla 2", "threshold 500"))  # IOS can suppress defaults.
        if n == 10 and h == "R1":
            required |= {x for x in target if x[0].endswith(" OUTSIDE-IN")}
        if n == 14 and h in ("CE1", "CE2"):
            required.add(("interface Tunnel0", "tunnel protection ipsec profile PROF"))
        guard = PRESERVE.get(n)
        if guard and (guard[0] == h or ((required or forbidden) and guard[1:] in target)):
            # Also protect identical settings on peers that are already assessed.
            required.add(guard[1:])
        if required or forbidden:
            result[h] = (required, forbidden)
    return result


# Each tuple requests a separate operational observation. Patterns match output only.
PING = r"Success rate is 100 percent \(5/5\)"
FULL = r"^\s*\d+(?:\.\d+){3}\s+\d+\s+FULL/"
EIGRP = r"^\s*\d+\s+\d+\.\d+\.\d+\.\d+\s+\S+"
BGP = r"^\s*\d+(?:\.\d+){3}\s+4\s+\d+\s+(?:\d+\s+){5}\S+\s+\d+\s*$"
PO = r"Po1\(SU\)\s+LACP\s+.*\(P\).*\(P\)"
UP = r"Tunnel0 is up, line protocol is up"
NTP_EDGE = r"Clock is synchronized, stratum 4, reference is 10\.255\.0\.3\b"
OPS = {
  1: [("R1","show ip ospf neighbor",FULL), ("R1","show ip route 10.1.16.0",r"Routing entry for 10\.1\.16\.0/22")],
  2: [("R2","show ip eigrp neighbors",EIGRP,2), ("R2","show ospfv3 neighbor",FULL,2)],
  3: [("R1","show ip bgp summary",BGP,2), ("R1","show ip bgp 198.51.100.0",r"Paths: \(2 available, best #\d")],
  4: [("R1","show ip policy",r"^Gi(?:gabitEthernet)?0/0\s+PBR\b"), ("R1","show track 1",r"Reachability is Up")],
  5: [("SW1","show etherchannel summary",PO)],
  6: [("SW4","show spanning-tree mst configuration",r"Name\s+\[(?-i:ENCOR)\]")],
  7: [("R1","show standby brief",r"\b10\s+110\s+P\s+Active\s+local\s+10\.10\.10\.3\s+10\.10\.10\.1\b")],
  8: [(h,"show ntp status",rf"Clock is synchronized, stratum {level}, reference is {re.escape(peer)}\b")
      for level,(h,peer) in enumerate((("R1","127.127.1.1"),("R2","10.0.12.1"),("R3","10.0.23.1")),3)],
  9: [("R1","show ip nat translations",r"203\.0\.113\.10\s+172\.16\.0\.10\b")],
 10: [("PC1","ping 172.16.0.10",PING), ("SRV","ping 192.168.10.11",r"Success rate is 0 percent \(0/5\)")],
 11: [("R1","show privilege",r"Current privilege level is 15\b")],
 12: [("R2","show ip pim neighbor",r"^\s*10\.0\.(?:12\.1|23\.2|24\.2)(?=\s+\S+)",3)],
 13: [("R1",f"ping vrf {v} 10.1.1.2",PING) for v in ("RED","BLUE")],
 14: [("CE1","show interfaces Tunnel0",UP), ("CE1","show crypto ipsec sa",r"#pkts encaps: [1-9]\d*"), ("CE1","show crypto ipsec sa",r"#pkts decaps: [1-9]\d*")],
 15: [("H1","ping 192.168.2.10",PING)],
 16: [("LEAF1","show nve peers",r"\b10\.255\.0\.2\s+Up\b"), ("H1","ping 10.10.10.12",PING)],
 17: [("R1","show policy-map interface Gi0/1",r"Service-policy output: WAN\b"),
      ("R1","show policy-map interface Gi0/1",r"Class-map:\s*VOICE\b[^\n]*\n\s*[1-9]\d* packets,")],
 18: [("R1","show flow monitor MON cache",r"Current entries:\s*[1-9]\d*")],
 19: [("CSR1","show ip http server status",r"HTTP secure server status:\s*Enabled"), ("API-CLIENT","RESTCONF",r"^HTTP(?:/(?:1\.[01]|2))? 200\b")],
 23: [("SW1","show etherchannel summary",PO), ("R2","show ntp status",NTP_EDGE)],
 24: [("R1","show ip bgp summary",BGP), ("R1","show interfaces Tunnel0",UP)],
 25: [("R1","show ip eigrp neighbors",EIGRP,2)],
 26: [("R1","show ip bgp summary",BGP,2)],
 27: [("R4","show ip route 10.1.0.0",r"\btag 1\b")],
 28: [("R2","show ip ospf neighbor",FULL,3)],
 29: [("R1","show route-map PBR",r"Policy routing matches: [1-9]\d* packets")],
 30: [("R1","show ip bgp summary",BGP), ("R1","show ip route",r"^B\*\s+0\.0\.0\.0/0\s")],
 31: [("AS2","show spanning-tree mst configuration",r"Revision\s+1\b")],
 32: [("R4","show ip mroute",r"\(192\.168\.1\.10, 232\.1\.1\.1\)")],
 33: [("H1","ping 192.168.3.10",PING), ("H1","ping 192.168.3.99",r"Success rate is 0 percent \(0/5\)")],
 34: [("R1","show ip ospf neighbor",FULL)],
 35: [("R1","show track 1",r"Reachability is Up"), ("R1","show ip sla statistics 2",r"Latest operation return code:\s*OK\b"),
      ("R1","show ip sla configuration 2",r"Threshold[^\n:]*:\s*500\b")],
 36: [("R1","show event manager policy registered",rf"\b{name}\b") for name in ("REPORT","FLAPGUARD","OSPF-DOWN","NO-DEBUG-ALL")],
}


INVALID = re.compile(r"--More--|^\s*% ?(?:Invalid|Incomplete|Ambiguous|Unknown command|Authorization failed)", re.I | re.M)


def h1_server_flows(output):
    """Match both directions in one IOSv cache snapshot, keeping each record intact."""
    counts = re.findall(r"(?mi)^[ \t]*Current entries:[ \t]*(\d+)[ \t]*$", output)
    records = re.split(r"(?mi)^[ \t]*(?=IPV4 SOURCE ADDRESS:)", output)[1:]
    if counts != [str(len(records))]:
        return False
    pairs = set()
    for record in records:
        fields = {}
        for line in record.splitlines():
            key, _, value = line.partition(":")
            fields[key.strip().lower()] = value.strip()
        if (fields.get("ip protocol") == "1"
                and re.fullmatch(r"[1-9]\d*", fields.get("counter packets", ""))):
            pairs.add((fields.get("ipv4 source address"), fields.get("ipv4 destination address")))
    return {("10.10.10.11", "10.20.20.10"), ("10.20.20.10", "10.10.10.11")} <= pairs


def ospf_priority(data, interface):
    for fact in data:
        if len(fact) == 2 and fact[0] == "interface " + interface:
            match = re.fullmatch(r"ip ospf priority (\d+)", fact[1])
            if match:
                return int(match[1])
    return 1  # IOS default


def isp_a_preferred(output):
    # Match the attributes of the same next hop. A "best" on ISP-B cannot
    # validate ISP-A, even when both paths exist or their order changes.
    paths = re.findall(
        r"^[ \t]+(10\.1[23]\.0\.2) from \1 [^\n]*\n"
        r"[ \t]+Origin [^\n]*?\blocalpref (\d+),([^\n]*)", output, re.M)
    if len(paths) != 2 or {p[0] for p in paths} != {"10.12.0.2", "10.13.0.2"}:
        return False
    best = re.search(r"Paths: \(2 available, best #([12])\b", output)
    if not best or not re.search(r"^BGP routing table entry for 198\.51\.100\.0/24\b", output, re.M):
        return False
    (_, high, first), (_, low, second) = sorted(paths)
    return (paths[int(best[1])-1][0] == "10.12.0.2" and int(high) == 200 > int(low)
            and all(re.search(r"\bvalid\b", s) for s in (first, second))
            and re.search(r"\bbest\b", first) is not None and "best" not in second)


def evaluate(n, evidence):
    scores = {}
    if n == 1:
        p2, p4, p3 = (ospf_priority(facts(evidence.get((h, "show running-config"), "")), port)
                      for h, port in (("R2", "GigabitEthernet0/1"), ("R4", "GigabitEthernet0/0"),
                                      ("R3", "GigabitEthernet0/0")))
    for host, (required, forbidden) in rules(n).items():
        cfg = evidence.get((host, "show running-config"), "").replace("\r", "")
        data = facts(cfg)
        complete = (("hostname " + host,) in data and not INVALID.search(cfg)
                    and (n == 16 or re.search(r"^end\s*$", cfg, re.M) is not None)
                    and any(x[0].startswith("interface ") for x in data))
        scores[f"{host} · vollständiger Mitschnitt"] = bool(complete)
        missing, extra = required - data, forbidden & data
        if n == 23 and host == "SW2":
            missing = {x for x in missing if not (x[-1] == "channel-group 1 mode passive"
                       and (*x[:-1], "channel-group 1 mode active") in data)}
        if n == 1 and host == "R4" and not (p2 == 0 < p4 < p3 <= 255):
            missing.add(("OSPF-Prioritäten R2/R4/R3",))
        if n == 29 and host == "R1":
            extra |= {x for x in data if x[0] == "ip access-list extended H2-ONLY"
                      and x[-1].startswith("permit ") and not x[-1].startswith("permit ip host 10.1.0.12 ")}
        scores[f"{host} · Sollzustand"] = complete and not missing and not extra
        if complete and (missing or extra):
            # Never display values from credentials or answer files.
            topics = sorted({x[0].split()[0] for x in missing | extra})
            scores.pop(f"{host} · Sollzustand")
            scores[f"{host} · prüfe {' / '.join(topics)}"] = False
        if n == 10:
            block = re.search(r"^ip access-list extended OUTSIDE-IN *\n((?:[ \t]+[^\n]*\n)+)",cfg+"\n",re.M)
            acl = [norm(line) for line in block[1].splitlines()] if block else []
            allow, deny = "permit icmp any any echo-reply", "deny ip any any log"
            scores["R1 · ACL-Reihenfolge"] = (allow in acl and deny in acl and acl.index(allow) < acl.index(deny))
    for i, (host, cmd, pattern, *count) in enumerate(OPS[n], 1):
        output = evidence.get((host,cmd), "")
        matches = set(m.group().strip() for m in re.finditer(pattern,output,re.M | re.I))
        passed = not INVALID.search(output) and len(matches) >= (count or [1])[0]
        label = f"{i} · {host} · {cmd}"
        if n == 3 and cmd == "show ip bgp 198.51.100.0":
            passed = passed and isp_a_preferred(output.replace("\r", ""))
        if n == 18 and cmd == "show flow monitor MON cache":
            label += " · ICMP H1 ↔ SRV mit Paketen in beiden Richtungen"
            passed = passed and h1_server_flows(output.replace("\r", ""))
        scores[label] = passed
    return scores


def read_block():
    return "\n".join(iter(input, "DONE"))


def assess_ios(n):
    print("Nur lokale Lab-Ausgaben. Keine produktiven Konfigurationen einfügen.")
    print("Pro Block nur die Ausgabe des angegebenen Befehls einfügen, dann DONE auf eigener Zeile.")
    print("Vorher terminal length 0, Konvergenz abwarten und Testverkehr aus der Aufgabe erzeugen.")
    print("Vor Ping-Tests ARP aufwärmen. Für jeden Test eine frische Ausgabe verwenden.")
    evidence = {}
    for h, c in [(h, "show running-config") for h in rules(n)] + [op[:2] for op in OPS[n]]:
        if (h,c) in evidence:
            continue
        if c == "RESTCONF":
            print("API-CLIENT · python3 /opt/encor/restconf.py · nur HTTP-Statuszeile")
        else:
            print(f"\n{h}# {c}")
        evidence[h,c] = read_block()
    scores = evaluate(n, evidence)
    if n == 18:
        import erspan
        import rspan
        scores.update(decide(n))
        scores.update(rspan.assess(read_block))
        scores.update(erspan.assess(read_block))
    return scores


# First alternative is the rubric. Display order changes independently for every decision.
DECISIONS = {
 18: [
 ("RSPAN nutzt VLAN 999. Am zweiten Trunk ist nur 10 erlaubt. Was muss die Kontrolle auf beiden Seiten zeigen?", "10 und 999 aktiv und weitergeleitet", "Nur 999 als Native VLAN", "Nur VLAN 10 als Access-VLAN"),
 ("ANA1 hängt an Gi1/2. Was muss show monitor session 1 als Ziel melden?", "Gi1/2", "Gi1/0", "Gi1/3"),
 ],
 20: [
 ("Welches Blatt identifiziert eine Schnittstelle?", "name", "description", "enabled"),
 ("Was darf edit-config im Modell ändern?", "description", "statistics/in-octets", "statistics/out-octets"),
 ("Welcher Access-VLAN-Wert ist im Modell zulässig?", "4094", "4095", "0"),
 ("Wie lautet der Schlüssel Gi0/1 im RESTCONF-Pfad?", "Gi0%2F1", "Gi0/1", "Gi0%252F1"),
 ],
 21: [
 ("Sechs Gebäude mit eigenen Distribution-Paaren. Welche Maßnahme vermeidet eine Vollvermaschung zwischen Gebäuden?", "Redundanter Core als Transit", "Pro Gebäude ein zusätzliches Access-Paar", "VLANs über alle Distribution-Paare spannen"),
 ("WAN und Core in Reihe, unabhängig je 99,9 %. Welche Verfügbarkeit ergibt sich ungefähr?", "99,80 %", "99,9999 %", "99,90 %"),
 ("Zwei Provider, zentral gepflegte Anwendungsregeln. Welcher Nachweis belegt die Pfadauswahl?", "Tatsächlicher Anwendungspfad unter Last und bei Verlust", "Zwei aktive physische Links", "Erfolgreicher Zertifikatsaustausch"),
 ("Zwei kleine Standorte mit stabilem Routing. Was prüfst du vor einer SD-WAN-Migration?", "Messbarer Nutzen gegenüber Lizenz- und Betriebsaufwand", "Anzahl freier VLAN-IDs als einziges Kriterium", "Ob ein zweites Subnetz zwingend einen Controller verlangt"),
 ("Ein Client zieht innerhalb der Fabric um. Welche Zuordnung muss sich ändern?", "EID auf neuen RLOC", "EID auf neue SGT-Nummer", "VNI auf neue Standortnummer"),
 ("Welche Anforderung spricht besonders für eine Fabric?", "Standortunabhängige Gruppenrichtlinien für mobile Clients", "Zwei statische Druckerports", "Ein zusätzlicher Uplink mit LACP"),
 ("Welcher Hypervisor läuft direkt auf der Hardware?", "Typ 1", "Typ 2", "Ein virtueller Switch"),
 ("Zwei VMs am selben vSwitch und VLAN. Wo prüfst du lokalen Verkehr zuerst?", "Virtuelle Ports und Portgruppe", "WAN-Router", "DHCP-Relay am Core"),
 ("Catalyst Center akzeptiert einen Auftrag. Wie belegst du den Erfolg?", "Task abschließen lassen und effektiven Gerätezustand lesen", "HTTP 202 genügt", "Erreichbarkeit des Controllers prüfen"),
 ("Die Cloud-Anbindung soll den Ausfall eines Carriers überstehen. Was validierst du?", "Getrennte Ausfallpfade und tatsächliche Umschaltung", "Zwei Tunnel über denselben einzigen Anschluss", "Zwei Präfixe auf demselben Link"),
 ],
 22: [
 ("Ein API-Token lag im veröffentlichten Skript. Was hat Priorität?", "Widerrufen, erneuern und aus geschütztem Speicher laden", "Nur die aktuelle Datei ändern", "Token in Base64 umwandeln"),
 ("Ein Dienst braucht zeitlich begrenzte delegierte Rechte. Was passt?", "OAuth mit begrenzten Scopes", "Gemeinsames dauerhaftes Administratorkonto", "Basic Auth ohne TLS"),
 ("Welche Kontrolle prüft erlaubten Verkehr auf bekannte Angriffsmuster?", "IPS-Inspektion", "Statische NAT-Regel", "Port-Channel"),
 ("Ein Laptop erfüllt die geforderte Sicherheitsrichtlinie nicht. Was schützt das Netz bei weiter möglicher Behebung?", "Eingeschränkter Zugang zu benötigten Reparaturdiensten", "Vollzugriff bis zum nächsten Login", "Nur eine neue IP-Adresse vergeben"),
 ("Eine allgemeine Freigabe steht vor der spezifischen Sperre. Welche Regel greift bei First Match?", "Die allgemeine Freigabe", "Die spezifische Sperre", "Die Default Action"),
 ("Welche TrustSec-Information beschreibt die Gruppe eines Endpunkts?", "SGT", "VNI", "RLOC"),
 ("Was leistet MKA am MACsec-Link?", "Schlüssel für die gesicherte Verbindung aushandeln und verwalten", "Ende-zu-Ende-Tunnel über alle Router aufbauen", "Nutzergruppen mit SGT markieren"),
 ("Ein zugelassener Webserver fällt als Vertrauensanker aus. Was begrenzt seinen Zugriff auf die Datenbank?", "Segmentierung mit expliziten Dienstfreigaben und eigener DB-Authentisierung", "Nur eine zusätzliche Internet-Firewall", "Größeres gemeinsames Server-VLAN"),
 ],
}


def decide(n):
    print("Lies den zugehörigen Fall im Lab. Wähle jeweils die Nummer der besten Antwort.")
    scores = {}
    for i, row in enumerate(DECISIONS[n], 1):
        label = f"Fall {i}" if n != 20 else f"YANG {i}"
        print(label, row[0])
        options = list(row[1:])
        random.SystemRandom().shuffle(options)
        for j, value in enumerate(options, 1):
            print(j, value)
        choice = input("> ").strip()
        while choice not in ("1","2","3"):
            choice = input("1, 2 oder 3 > ").strip()
        scores[label] = options[int(choice)-1] == row[1]
    return scores


def programming():
    root = folder(20)
    result = {}
    for path in sorted(root.glob("ex01*/*[1-8].py")):
        print(path.name, path.read_text(encoding="utf8"), "Ausgabe vorhersagen. Ende mit DONE.")
        answer = read_block()
        expected = subprocess.check_output([sys.executable,"-X","utf8",path.name],cwd=path.parent,encoding="utf8",timeout=10)
        result[path.name] = answer == expected.rstrip("\n")
    result.update(decide(20))
    for directory, args in [
        ("ex02_json", ["-m","unittest","test_ex02"]),
        ("ex03_rest", ["-m","unittest","test_ex03"]),
        ("ex04_bugs", ["-m","unittest","test_ex04"]),
        ("ex06_templates", ["render.py"]),
        ("ex06_templates", ["check_playbook.py"]),
        ("ex07_verifikation", ["-m","unittest","test_pruefen"]),
        ("ex07_sdwan", ["-m","unittest","test_ex07"]),
    ]:
        path = root / directory
        try:
            result[args[-1]] = subprocess.run([sys.executable,"-X","utf8",*args],cwd=path,timeout=60).returncode == 0
        except subprocess.TimeoutExpired:
            result[args[-1]] = False
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", type=int, choices=range(1,49))
    parts = parser.add_mutually_exclusive_group()
    parts.add_argument("--rspan", action="store_true", help="Nur den Praxisteil 18B prüfen")
    parts.add_argument("--erspan", action="store_true", help="Nur den Praxisteil 18C prüfen")
    args = parser.parse_args()
    n = args.lab
    partial = args.rspan or args.erspan
    if partial and n != 18:
        parser.error("--rspan und --erspan gehören zu Lab 18")
    if n >= 37:
        if n in (38,39):
            print(f"Lab {n} · auf OPS in CML ausführen: python3 /opt/lab.py")
            print(folder(n) / "README.md")
            return 2
        if 40 <= n <= 43 and os.environ.get("ENCOR_PROFILE") == "1":
            from encor_hub import case_session
            return case_session(n)
        cmd = ["fallkonsole.py",str(n)] if 40 <= n <= 43 else ["../Labs-Quelle/mixed_cases.py",str(n),"grade"]
        return subprocess.call([sys.executable,*cmd],cwd=ROOT)
    try:
        if args.erspan:
            import erspan
            scores = erspan.assess(read_block)
        elif args.rspan:
            import rspan
            scores = rspan.assess(read_block)
        else:
            scores = assess_ios(n) if n in IOS else programming() if n == 20 else decide(n)
    except (EOFError, KeyboardInterrupt):
        print("\nAbgebrochen. Keine Bewertung.")
        return 2
    except ImportError as exc:
        print(exc, "· Abhängigkeiten gemäß Anleitung installieren.")
        return 2
    for label, ok in scores.items():
        print("OK  " if ok else "OFFEN", label)
    print(sum(scores.values()), "/", len(scores))
    if not partial and os.environ.get("ENCOR_PROFILE") == "1":
        from encor_hub import record
        record(n, bool(scores) and all(scores.values()), "Abnahme")
    return 0 if scores and all(scores.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
