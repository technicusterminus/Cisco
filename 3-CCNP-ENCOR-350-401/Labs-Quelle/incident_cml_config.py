"""Protect the forwarding and policy contract across all IOS nodes after the live probes."""
import re

from abnahme import facts, norm


_GLOBAL = ("hostname ", "ip route ", "ip prefix-list ", "ip default-gateway ", "router ",
           "route-map ", "access-list ", "ip access-list ", "ip nat ", "ip local policy ",
           "flow exporter ", "flow record ", "flow monitor ")
_PORT = ("ip address ", "ip ospf ", "ip access-group ", "ip policy ", "ip nat ", "ip flow ",
         "channel-group ", "switchport access vlan ", "switchport trunk allowed vlan ",
         "switchport trunk native vlan ", "switchport mode ", "service-policy ")
_ROUTING = ("network ", "router-id ", "bgp router-id ", "neighbor ", "passive-interface ",
            "no passive-interface ", "distribute-list ", "redistribute ", "default-information ",
            "area ", "aggregate-address ", "distance ", "bgp default local-preference ")
_FLOW = ("destination ", "source ", "transport ", "export-protocol ", "record ", "exporter ",
         "match ", "collect ", "cache timeout inactive ", "template data timeout ")


def policy(text):
    """Keep ACE order and duplicates. IOS may hide sequence numbers in show run."""
    lists = {}
    acl = None
    for line in text.splitlines():
        if line and not line[0].isspace():
            acl = line.strip() if line.startswith("ip access-list extended ") else None
        elif acl:
            cmd = norm(line).replace("gt 49151", "range 49152 65535")
            if cmd.startswith(("deny ", "permit ")):
                lists.setdefault(acl, []).append(cmd)
    return lists


def _contract(text, used):
    result = set()
    for path in facts(text):
        parent, cmd = path[0], path[-1]
        if len(path) == 1:
            include = cmd.startswith(_GLOBAL)
        elif parent.startswith("interface "):
            include = cmd.startswith(_PORT) or (parent in used and cmd == "shutdown")
        elif parent.startswith("router "):
            include = cmd.startswith(_ROUTING)
        elif parent.startswith("flow "):
            include = cmd.startswith(_FLOW) and cmd != "export-protocol netflow-v9"
        else:
            include = parent.startswith("route-map ") and cmd.startswith(("set ", "match ", "continue"))
        if include:
            # IOS sometimes lists BGP policies under the default IPv4 address family.
            result.add(tuple(c for c in path if c not in ("address-family ipv4", "address-family ipv4 unicast")))
    return result


def matches(host, target, captured):
    raw = captured.replace("\r", "")
    if (re.findall(r"^hostname (\S+) *$", raw, re.M) != [host]
            or len(re.findall(r"^end *$", raw, re.M)) != 1
            or re.search(r"--More--|^ *% *(?:Invalid|Incomplete|Ambiguous|Authorization)", raw, re.M | re.I)):
        return False
    used = set(re.findall(r"^interface \S+", target, re.M))
    return (_contract(target, used) == _contract(raw, used)
            and policy(target) == policy(raw))
