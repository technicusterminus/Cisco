"""T03: real application traffic between the four isolated CML guests."""
from ipaddress import IPv4Interface
from pathlib import Path
import re
import secrets

from traffic_checks import INCOMPLETE, acl


_GUEST = {"EAST": "EAST-PC", "WEST": "WEST-PC", "APP-GW": "APP", "NS-GW": "NS"}
_ACL = {"EAST": "EAST-LAN", "WEST": "WEST-LAN", "APP-GW": "ORDERS", "NS-GW": "RESOLVER"}


def _flows():
    """Source port 0 selects a fresh high port. Only these contacts exist in the guests."""
    for pc in ("EAST-PC", "WEST-PC"):
        yield pc, "APP", "tcp", 0, 443
        yield pc, "NS", "udp", 0, 53
        yield pc, "APP", "tcp", 0, 8443
        yield pc, "NS", "tcp", 0, 53
        yield "APP", pc, "tcp", 443, 64043
        yield "NS", pc, "udp", 53, 53


def _ports(case):
    for row in case.topology.splitlines()[1:5]:
        leaf, lan, _, port, _, address = row.split()
        gateway = IPv4Interface(lan)
        endpoint = IPv4Interface(f"{address}/{gateway.network.prefixlen}")
        if endpoint.network != gateway.network:
            raise ValueError("Gast außerhalb des LANs")
        yield leaf, port, _GUEST[leaf], str(endpoint), str(gateway.ip)


def layout(case):
    """Use the seeded endpoint addresses and HUB interface order from the brief."""
    positions = {"HUB": (0, 0)}
    links, guests = [], {}
    script = Path(__file__).with_name("incident_acl_endpoint.py").read_text(encoding="utf-8")
    ports = list(_ports(case))
    addresses = {guest: ip.split("/")[0] for _, _, guest, ip, _ in ports}
    for leaf, port, guest, ip, gateway in ports:
        x = -220 if leaf in ("EAST", "WEST") else 220
        y = -130 if leaf in ("EAST", "APP-GW") else 130
        positions[leaf], positions[guest] = (x, y), (2 * x, y)
        links.extend([("HUB", port, leaf, "Gi0/1"), (leaf, "Gi0/0", guest, "ens2")])
        flows = {i: flow for i, flow in enumerate(_flows()) if guest in flow[:2]}
        config = f"NAME = {guest!r}\nADDRESSES = {addresses!r}\nFLOWS = {flows!r}\n"
        guests[guest] = (ip, gateway, config + script)
    return positions, links, guests


def _denied(dev, leaf):
    name = _ACL[leaf]
    output = dev.run(leaf, "show ip access-lists " + name).replace("\r", "")
    if INCOMPLETE.search(output) or any(
            host != leaf for host in re.findall(r"^([\w.-]+)#", output, re.M)):
        raise ValueError("ACL-Ausgabe unvollständig oder vom falschen Gerät")
    return acl(output, name, "deny ip any any")


def _probe(dev, ports, i, src, dst, allow):
    token = secrets.token_hex(8)

    def read(guest, action, pattern):
        args = f"{action} {i} {token}"
        result = dev.shell(guest, "python3 /opt/probe.py " + args)
        prefix = f"T3 {ports[guest][1]} {args} "
        match = re.fullmatch(re.escape(prefix) + pattern, result.strip())
        if not match:
            raise ValueError("Dienstmessung fehlt oder ist nicht eindeutig")
        return match.groups()

    def receiver(stage):
        # A restart or any change in the destination's receive counters
        # invalidates a negative test, including SYNs with blocked replies.
        return read(dst, stage, r"([a-f0-9]{12}) (\d+) (-|[a-f0-9]{16})")

    if allow:
        status, sent = read(src, "send", r"(reply|sent) (\d+)")
        _, received, last = receiver("post")
        return status == "reply" and int(sent) > 0 and int(received) > 0 and last == token

    leaf = ports[src][0]
    initial = _denied(dev, leaf)
    before = receiver("pre")
    status, sent = read(src, "send", r"(reply|sent) (\d+)")
    delta = _denied(dev, leaf) - initial
    after = receiver("post")
    return (status == "sent" and int(sent) == delta == 1
            and before == after and after[2] != token)


def verify(case, dev):
    """Require fresh peer evidence on both paths. No offline probe is consulted."""
    ports = {guest: (leaf, ip.split("/")[0]) for leaf, _, guest, ip, _ in _ports(case)}
    checks = {}
    for i, (src, dst, proto, sport, dport) in enumerate(_flows()):
        allow = (dst, proto, dport) in {("APP", "tcp", 443), ("NS", "udp", 53)}
        action = "Antwort" if allow else "Gesperrt"
        sender = f"{src}:{sport}" if sport else src
        label = f"{action} · {sender} → {dst} · {proto.upper()}/{dport}"
        checks[label] = False
        # A cold IOS adjacency may drop the first legitimate request.
        for _ in range(2 if allow else 1):
            try:
                checks[label] = _probe(dev, ports, i, src, dst, allow)
            except (OSError, ValueError):
                pass
            if checks[label]:
                break
    return checks
