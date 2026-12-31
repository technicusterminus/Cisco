"""Local ENCOR learner assessment. Never connects to devices or stores transcripts."""
import argparse
import policy_checks as policy
import traffic_checks as traffic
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
    s = re.sub(r"^match (?:ip )?dscp ", "match dscp ", s)
    if s.startswith(("permit ", "deny ")):
        s = policy.acl_line(s)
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
        # IOSv indents a child service-policy one extra column after "shape".
        if cmd.startswith("service-policy ") and scope and scope[-1][1].startswith("shape average "):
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


# Other dependencies of a working solution, limited to hosts already queried.
# Include the full scope so a command on a different interface cannot satisfy it.
DEPENDENCIES = {
    1: ("area 1 range ", "ip ospf hello-interval ", "ip ospf dead-interval "),
    2: ("network ",),
    3: ("match as-path ", "set as-path prepend ", "network ", "neighbor "),
    4: ("ip sla schedule ", "ip route ", "match ip address ", "set ip next-hop "),
    5: ("switchport trunk allowed vlan ",),
    6: ("name ENCOR", "revision "),
    7: ("standby 10 preempt", "standby 10 priority 110", "standby 10 track ", "vrrp 20 ip "),
    8: ("logging source-interface ",),
    9: ("ip nat inside", "ip nat outside"),
    10: ("ip access-group ", "match access-group "),
    11: ("exec-timeout 5", "login block-for ", "login authentication VTY_LIST"),
    12: ("ip pim sparse-mode", "ip pim rp-address "),
    13: ("network ",),
    14: ("ip tcp adjust-mss ", "tunnel destination "),
    15: ("ipv4 itr map-resolver ", "database-mapping ", "ip route "),
    16: ("vn-segment ", "peer-ip ", "ip router ospf "),
    17: ("match dscp ", "match access-group ", "set dscp ", "priority percent ",
         "bandwidth percent ", "shape average ", "service-policy "),
    18: ("destination ", "source GigabitEthernet", "transport udp ", "record REC",
         "exporter EXP", "ip flow monitor ", "match ipv4 ", "collect counter "),
    19: ("ip sla schedule ", "action 2.0 ", "track 1 ip sla "),
    23: ("ip nat inside", "ip nat outside", "ip access-group "),
    24: ("neighbor ", "ip mtu ", "tunnel destination "),
    25: ("network ", "ip summary-address eigrp "),
    26: ("neighbor ",),
    27: ("set tag ", "set metric ", "match tag "),
    28: ("area 1 range ", "area 2 nssa"),
    29: ("match ip address ", "set ip next-hop ", "ip policy route-map "),
    30: ("ip route ", "neighbor "),
    31: ("name CAMPUS", "revision "),
    32: ("ip pim ssm default", "ip msdp originator-id "),
    33: ("ip mtu ", "ip access-group "),
    34: ("area 1 filter-list ", "area 2 filter-list ", "distribute-list prefix ", "area 1 range "),
    35: ("ip sla schedule ", "ip route "),
    36: ("action 2.0 ", "action 3.0 "),
}


# CML can leave a routed parent administratively down even when the child
# configuration is present. IOS normally omits "no shutdown" from show run.
TRUNKS = {
    5: ("GigabitEthernet0/0", ("R1",)),
    7: ("GigabitEthernet0/0", ("R1", "R2")),
    13: ("GigabitEthernet0/2", ("R1", "R2")),
    23: ("GigabitEthernet0/0", ("R1", "R2")),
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
            continue  # Dedicated RSPAN and ERSPAN assessments follow below.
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
            if n in TRUNKS and h in TRUNKS[n][1]:
                parent = "interface " + TRUNKS[n][0]
                required.add((parent,))
                forbidden.add((parent, "shutdown"))
                for item in target:
                    if item[0].startswith(parent + ".") and item[-1].startswith("encapsulation dot1Q "):
                        required.add(item)
                        forbidden.add((item[0], "shutdown"))
            required.update(x for x in target if x[-1].startswith(DEPENDENCIES[n]))
            if n in (24, 27, 34):
                # Compare effective filters instead of literal sequence numbers.
                required = {x for x in required if not x[0].startswith("ip prefix-list ")}
                forbidden = {x for x in forbidden if not x[0].startswith("ip prefix-list ")}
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
      ("R1","show policy-map interface Gi0/1",
       r"Class-map:\s*VOICE\b[^\n]*\n\s*[1-9]\d* packets,"
       r"(?:(?!Class-map:)[\s\S])*?Priority:\s*20\s*%")],
 18: [("R1","show flow monitor MON cache",r"Current entries:\s*[1-9]\d*")],
 19: [("CSR1","show ip http server status",r"HTTP secure server status:\s*Enabled"), ("API-CLIENT","RESTCONF",r"^HTTP(?:/(?:1\.[01]|2))? 200\b")],
 23: [("SW1","show etherchannel summary",PO), ("R2","show ntp status",NTP_EDGE)],
 24: [("R1","show ip bgp summary",BGP), ("R1","show interfaces Tunnel0",UP)],
 25: [("R1","show ip eigrp neighbors",EIGRP,2)],
 26: [("R1","show ip bgp summary",BGP,2)],
 27: [("R4","show ip route 10.1.0.0",r"\btag 1\b")],
 28: [("R2","show ip ospf neighbor",FULL,3)],
 29: [("R1","show route-map PBR",
       r"^route-map PBR, permit, sequence 10 *\r?\n"
       r"(?:[ \t]+[^\n]*\n)*?[ \t]+ip address \(access-lists\): H2-ONLY *\r?\n"
       r"(?:[ \t]+[^\n]*\n)*?[ \t]+ip next-hop 10\.0\.13\.2 *\r?\n"
       r"[ \t]+Policy routing matches: [1-9]\d* packets")],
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
    try:
        return all(traffic.flow_counts(output))
    except ValueError:
        return False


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


# Additional observations belong to the same learning goal as the original
# observation. They do not award points just for submitting more text.
CONTROLS = {
    (5, "show etherchannel summary"): [
        ("H1", "ping 10.10.10.1", "echo 10.10.10.1"),
        ("H2", "ping 10.10.20.1", "echo 10.10.20.1"),
        ("H3", "ping 10.10.10.1", "echo 10.10.10.1")],
    **{(13, f"ping vrf {vrf} 10.1.1.2"): [
        ("R1", f"ping vrf {vrf} 192.168.2.1 source 10.1.1.1", f"echo 192.168.2.1 {vrf}")]
       for vrf in ("RED", "BLUE")},
    (23, "show etherchannel summary"): [
        ("R1", "show running-config", "active-gateway"),
        ("R1", "show standby brief", "hsrp R1"),
        ("R2", "show standby brief", "hsrp R2"),
        ("H10", "ping 10.10.10.1", "echo 10.10.10.1"),
        ("H20", "ping 10.10.20.1", "echo 10.10.20.1")],
    (3, "show ip bgp 198.51.100.0"): [
        ("R1", f"show ip bgp neighbors 10.1{i}.0.2 advertised-routes", "export") for i in (2, 3)],
    (17, "show policy-map interface Gi0/1"): [
        ("R1", "show policy-map interface Gi0/0", "guest")],
    (29, "show route-map PBR"): [
        ("R1", "show access-lists H2-ONLY", "h2")],
    (34, "show ip ospf neighbor"): [
        ("R4", "show ip route 10.1.18.0", "absent"),
        ("R4", "show ip route 10.1.16.0", "summary")],
}


def control_ok(kind, output):
    text = output.replace("\r", "")
    if INVALID.search(text):
        return False
    if kind.startswith("echo "):
        _, target, *vrf = kind.split()
        if vrf:
            # The two destinations overlap. Require the command echo to identify the table.
            commands = re.findall(r"(?im)^(?:R1# *)?(ping vrf .+)$", text)
            if [x.strip().lower() for x in commands] != [
                    f"ping vrf {vrf[0]} {target} source 10.1.1.1".lower()]:
                return False
        return (re.findall(r"(?im)^Sending 5, \d+-byte ICMP Echos to ([\d.]+),", text) == [target]
                and len(re.findall(r"(?i)Success rate is", text)) == 1
                and re.search(r"(?im)^Success rate is 100 percent \(5/5\)(?:,| *$)", text) is not None)
    if kind == "active-gateway":
        # R1 has no original repair ticket. Its active role makes its policy
        # just as important as R2's, even while all failover evidence is green.
        data = facts(text)
        parent = "interface GigabitEthernet0/0"
        return (re.findall(r"^hostname +(\S+) *$", text, re.M) == ["R1"]
                and re.search(r"^end\s*$", text, re.M) is not None
                and (parent,) in data and (parent, "shutdown") not in data
                and all((parent + "." + v, "encapsulation dot1Q " + v) in data
                        and (parent + "." + v, "shutdown") not in data for v in ("10", "20"))
                and (parent + ".20", "ip access-group V20-IN in") in data
                and not policy.policy_errors(23, "R1", configs(23)["R1"], text))
    if kind.startswith("hsrp "):
        active = kind == "hsrp R1"
        for vlan in (10, 20):
            rows = [s.split() for s in text.splitlines()
                    if re.match(rf"^\s*(?:Gi|GigabitEthernet)0/0\.{vlan}\s+{vlan}\s+", s)]
            roles = (["Active", "local", f"10.10.{vlan}.3"] if active
                     else ["Standby", f"10.10.{vlan}.2", "local"])
            if len(rows) != 1 or rows[0][2:] != [
                    "110" if active else "100", "P", *roles, f"10.10.{vlan}.1"]:
                return False
        return True
    if kind == "export":
        rows = re.findall(r"^[ \t]*\*[^\n]*", text, re.M)
        return (len(rows) == 1 and
                re.match(r"^\s*\*>\s+203\.0\.113\.0(?:/24)?\s+0\.0\.0\.0\s", rows[0]) is not None and
                re.findall(r"Total number of prefixes\s+(\d+)", text, re.I) == ["1"])
    if kind == "guest":
        block = re.search(r"Class-map:\s*GUEST-CM\b(.*?)(?=Class-map:|\Z)", text, re.S | re.I)
        return bool(block and re.search(r"Service-policy input:\s*MARK\b", text) and
                    re.match(r"[^\n]*\n\s*[1-9]\d* packets,", block[1], re.I) and
                    re.search(r"^\s*dscp (?:default|0)\s*$", block[1], re.I | re.M) and
                    re.search(r"Packets marked\s*:?\s*[1-9]\d*", block[1], re.I))
    if kind == "h2":
        # A previous permit counter survives a new deny inserted above it.
        if not re.search(r"^Extended IP access list H2-ONLY *$", text, re.M | re.I):
            return False
        entries = [policy.acl_line(" ".join(line.split())) for line in text.splitlines()]
        rules = [line for line in entries if line.startswith(("deny ", "permit "))]
        return (len(rules) == 1 and re.fullmatch(
            r"permit ip host 10\.1\.0\.12 any \([1-9]\d* match(?:es)?\)", rules[0]) is not None)
    if kind == "absent":
        return bool(re.search(r"^ *% *(?:Network|Subnet) not in table\s*$", text, re.M | re.I)
                    and "Routing entry for" not in text)
    if kind == "summary":
        return (re.findall(r"Routing entry for (\S+)", text) == ["10.1.16.0/23"]
                and re.search(r'Known via "ospf \d+"[^\n]*\btype inter area\b', text) is not None
                and "not in table" not in text.lower())
    raise ValueError(kind)


def evaluate(n, evidence):
    scores = {}
    if n == 1:
        p2, p4, p3 = (ospf_priority(facts(evidence.get((h, "show running-config"), "")), port)
                      for h, port in (("R2", "GigabitEthernet0/1"), ("R4", "GigabitEthernet0/0"),
                                      ("R3", "GigabitEthernet0/0")))
    for host, (required, forbidden) in rules(n).items():
        cfg = evidence.get((host, "show running-config"), "").replace("\r", "")
        data = facts(cfg)
        complete = (re.findall(r"^hostname[ \t]+(\S+)[ \t]*$", cfg, re.M) == [host]
                    and not INVALID.search(cfg)
                    and (n == 16 or re.search(r"^end\s*$", cfg, re.M) is not None)
                    and any(x[0].startswith("interface ") for x in data))
        scores[f"{host} · vollständiger Mitschnitt"] = bool(complete)
        missing, extra = required - data, forbidden & data
        if n == 23 and host == "SW2":
            missing = {x for x in missing if not (x[-1] == "channel-group 1 mode passive"
                       and (*x[:-1], "channel-group 1 mode active") in data)}
        if n == 1 and host == "R4" and not (p2 == 0 < p4 < p3 <= 255):
            missing.add(("OSPF-Prioritäten R2/R4/R3",))
        extra |= policy.policy_errors(n, host, configs(n)[host], cfg)
        if n == 5:
            extra |= {x for x in data if x == ("interface Port-channel1", "shutdown")}
        if n == 16:
            extra |= {x for x in data if x[0] == "interface Ethernet1/1"
                      and x[-1].startswith("mtu ") and x[-1] != "mtu 9216"}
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
    # Some commands provide several observations. Score their controls once.
    controls = {cmd: items for (lab, cmd), items in CONTROLS.items() if n == lab}
    for i, (host, cmd, pattern, *count) in enumerate(OPS[n], 1):
        output = evidence.get((host,cmd), "")
        matches = set(m.group().strip() for m in re.finditer(pattern,output,re.M | re.I))
        passed = not INVALID.search(output) and len(matches) >= (count or [1])[0]
        if cmd.startswith("ping "):
            passed = passed and len(re.findall(r"Success rate is", output, re.I)) == 1
        label = f"{i} · {host} · {cmd}"
        if n == 3 and cmd == "show ip bgp 198.51.100.0":
            passed = passed and isp_a_preferred(output.replace("\r", ""))
        if n == 18 and cmd == "show flow monitor MON cache":
            label += " · ICMP H1 ↔ SRV mit Paketen in beiden Richtungen"
            passed = passed and h1_server_flows(output.replace("\r", ""))
        for device, command, kind in controls.pop(cmd, []):
            if not control_ok(kind, evidence.get((device, command), "")):
                label += f" · prüfe {device} {command}"
                passed = False
        scores[label] = passed
    return scores


def read_block():
    return "\n".join(iter(input, "DONE"))


def assess_ios(n, *, netflow_only=False):
    print("Nur lokale Lab-Ausgaben. Keine produktiven Konfigurationen einfügen.")
    print("Pro Block nur die Ausgabe des angegebenen Befehls einfügen, dann DONE auf eigener Zeile.")
    print("Vorher terminal length 0, Konvergenz abwarten und Testverkehr aus der Aufgabe erzeugen.")
    print("Vor Ping-Tests ARP aufwärmen. Für jeden Test eine frische Ausgabe verwenden.")
    evidence = {}
    requests = [(h, "show running-config") for h in rules(n)] + [op[:2] for op in OPS[n]]
    requests.extend((h, c) for (lab, _), checks in CONTROLS.items() if n == lab for h, c, _ in checks)
    for h, c in requests:
        if (h,c) in evidence:
            continue
        if c == "RESTCONF":
            print("API-CLIENT · python3 /opt/encor/restconf.py · nur HTTP-Statuszeile")
        else:
            print(f"\n{h}# {c}")
            if n == 13 and c.startswith("ping vrf ") and " source " in c:
                print("Hier auch die Befehlszeile mit VRF und Quelle einfügen.")
        evidence[h,c] = read_block()
    scores = evaluate(n, evidence)
    if n in traffic.PLANS:
        if all(scores.values()):
            traffic.require(n, scores, next(k for k in scores if k.startswith("1 · ")), read_block)
        else:
            print("Funktionsprobe nachholen, sobald die Grundprüfung vollständig ist.")
    if n == 18 and not netflow_only:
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


# A decision earns its point only if its independent check is also correct.
FOLLOW_UP = {
    (21, 2): ("Welche Rechnung gilt bei unabhängigen Komponenten in Reihe?",
              "Beide müssen verfügbar sein, also 0,999 × 0,999.",
              "Eine genügt, also 1 − 0,001².", "Der Mittelwert beider Werte genügt."),
    (21, 10): ("Was kann trotz zweier Carrier beide Verbindungen gleichzeitig unterbrechen?",
               "Eine gemeinsame Gebäudeeinführung", "Verschiedene BGP-AS-Nummern", "Zwei getrennte Router-IDs"),
    (22, 5): ("Wie belegst du nach der ACL-Korrektur, dass der Filter genau das Ziel trifft?",
              "Gesperrten und erlaubten Verkehr testen und beide Zähler vergleichen.",
              "Nur den unerreichbaren Zielhost prüfen.", "Nur die Anzahl der Regeln vergleichen."),
    (22, 6): ("Wie prüfst du, ob die Gruppenrichtlinie am Ziel durchgesetzt wird?",
              "Ermittelte Gruppen, passende Regel und Testergebnisse zweier Gruppen vergleichen.",
              "Nur den Namen des VLANs prüfen.", "Nur eine erfolgreiche Anmeldung nachweisen."),
}


def ask(row):
    print(row[0])
    options = list(row[1:])
    random.SystemRandom().shuffle(options)
    for j, value in enumerate(options, 1):
        print(j, value)
    choice = input("> ").strip()
    while choice not in ("1","2","3"):
        choice = input("1, 2 oder 3 > ").strip()
    return options[int(choice)-1] == row[1]


def decide(n):
    print("Lies den zugehörigen Fall im Lab. Wähle jeweils die Nummer der besten Antwort.")
    scores = {}
    for i, row in enumerate(DECISIONS[n], 1):
        label = f"Fall {i}" if n != 20 else f"YANG {i}"
        print(label)
        scores[label] = ask(row)
        if (n, i) in FOLLOW_UP:
            print("Gegenprobe")
            scores[label] &= ask(FOLLOW_UP[n, i])
    return scores


def programming():
    root = folder(20)
    result = {}
    for i in range(1, 9):
        files = list(root.glob(f"ex01*/p{i}.py"))
        if len(files) != 1:
            result[f"p{i}.py"] = False
            continue
        path = files[0]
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
            proc = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=path, timeout=60,
                                  capture_output=True, encoding="utf8", errors="replace")
            print(proc.stdout, proc.stderr, end="")
            executed = args[0] != "-m" or re.search(r"^Ran [1-9]\d* tests? in ", proc.stderr, re.M)
            result[args[-1]] = bool(proc.returncode == 0 and executed and "skipped=" not in proc.stderr)
        except (OSError, subprocess.TimeoutExpired):
            result[args[-1]] = False
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", type=int, choices=range(1,49))
    parts = parser.add_mutually_exclusive_group()
    parts.add_argument("--rspan", action="store_true", help="Nur den Praxisteil 18B prüfen")
    parts.add_argument("--erspan", action="store_true", help="Nur den Praxisteil 18C prüfen")
    parts.add_argument("--netflow", action="store_true", help="Nur den Praxisteil 18A prüfen")
    args = parser.parse_args()
    n = args.lab
    partial = args.rspan or args.erspan or args.netflow
    if partial and n != 18:
        parser.error("--netflow, --rspan und --erspan gehören zu Lab 18")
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
        elif args.netflow:
            scores = assess_ios(n, netflow_only=True)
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
