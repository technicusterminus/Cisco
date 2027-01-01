"""T03. Replay a fixed set of application packets through four LAN policies."""
from collections import Counter
from dataclasses import dataclass, replace
from ipaddress import IPv4Network

from sprint_incident_model import Fault, Incident, Probe


_CLIENT = "range 49152 65535"
_LAN = "GigabitEthernet0/0"
_UPLINK = "GigabitEthernet0/1"


@dataclass(frozen=True)
class _Permit:
    seq: int
    proto: str
    src: IPv4Network
    sport: int | str
    dst: IPv4Network
    dport: int | str
    established: bool = False

    def matches(self, proto, src, sport, dst, dport, ack_or_rst):
        def port(spec, value):
            return 49152 <= value <= 65535 if spec == _CLIENT else spec == value

        return (proto == self.proto and src in self.src and dst in self.dst
                and port(self.sport, sport) and port(self.dport, dport)
                and (not self.established or ack_or_rst))

    def line(self):
        def endpoint(net, port):
            address = (f"host {net.network_address}" if net.prefixlen == 32
                       else f"{net.network_address} {net.hostmask}")
            return address + " " + (_CLIENT if port == _CLIENT else f"eq {port}")

        return (f"{self.seq} permit {self.proto} {endpoint(self.src, self.sport)} "
                + endpoint(self.dst, self.dport) + (" established" if self.established else ""))

    def aliases(self):
        host = (self.src if self.src.prefixlen == 32 else self.dst).network_address
        equivalents = [(f"host {host}", f"{host} 0.0.0.0"), (_CLIENT, "gt 49151"),
                       ("eq 443", "eq https"), ("eq 53", "eq domain")]
        variants = {self.line()}
        for old, new in equivalents:
            variants |= {line.replace(old, new) for line in variants}
        return tuple(sorted(variants - {self.line()}))


def _outputs(host, interfaces, routes, acl=None, permits=(), bound=False, hits=None):
    """Render the same bindings and rules used to count the isolated batch."""
    run = ["hostname " + host]
    brief = ["Interface              IP-Address      OK? Method Status                Protocol"]
    detail, rib = [], []
    for name, address, net in interfaces:
        binding = acl if bound and name == _LAN else None
        run.extend(["!", "interface " + name, f" ip address {address} {net.netmask}"])
        if binding:
            run.append(f" ip access-group {binding} in")
        brief.append(f"{name:<23}{str(address):<16}YES manual up                    up")
        detail.extend([f"{name} is up, line protocol is up",
                       f"  Internet address is {address}/{net.prefixlen}",
                       "  Outgoing access list is not set",
                       "  Inbound  access list is " + (binding or "not set")])
        rib.extend([f"C     {net} is directly connected, {name}",
                    f"L     {address}/32 is directly connected, {name}"])
    result = {"show ip interface brief": "\n".join(brief), "show ip interface": "\n".join(detail)}
    if acl:
        run.extend(["!", "ip access-list extended " + acl])
        counters = ["Extended IP access list " + acl]
        for line in [p.line() for p in permits] + ["90 deny ip any any"]:
            run.append(" " + line)
            n = hits[int(line.split()[0])]
            counters.append(f"    {line} ({n} {'match' if n == 1 else 'matches'})")
        result["show ip access-lists"] = "\n".join(counters)
    run.append("!")
    for net, via in routes:
        run.append(f"ip route {net.network_address} {net.netmask} {via}")
        code = "S*" if net.prefixlen == 0 else "S "
        rib.append(f"{code}    {net} [1/0] via {via}")
    result["show ip route"] = "\n".join(rib)
    result["show running-config"] = "\n".join(run + ["end"])
    return result


def t03(rng):
    first, second = rng.sample(["EAST", "WEST"], 2)
    users = IPv4Network(f"10.{rng.randrange(10, 100)}.{2 * rng.randrange(10, 90)}.0/23")
    web, dns = "APP-GW", "NS-GW"
    lans = dict(zip((first, second), users.subnets()))
    lans[web] = IPv4Network("192.0.2.0/24")
    lans[dns] = IPv4Network("198.51.100.0/24")
    links = dict(zip(lans, IPv4Network(f"172.21.{rng.randrange(1, 255)}.0/28").subnets(new_prefix=30)))
    endpoint = {h: net[rng.randrange(10, 240)] for h, net in lans.items()}
    api, ns = IPv4Network(endpoint[web]), IPv4Network(endpoint[dns])
    client_port = rng.randrange(49152, 65536)
    names = {first: first + "-LAN", second: second + "-LAN", web: "ORDERS", dns: "RESOLVER"}
    mission = (
        "Some warehouse service checks failed after a policy rollout. "
        "The audit also detected traffic outside the approved profile. Restore the exact "
        "IPv4 policy for both warehouses and both services.\n"
        "Filter each LAN at its router on entry from that LAN. Keep the hub and transit "
        "links unfiltered. Preserve all addressing, routes, ACL names and sequence numbers. "
        "Replace any incorrect entry at its original sequence. Keep one permit per approved "
        "class and the final explicit block."
    )
    topology = ["Leaf     Gi0/0 LAN          Gi0/1          HUB peer            Endpoint"]
    for i, (h, net) in enumerate(lans.items()):
        topology.append(f"{h:<9}{str(net[1]) + '/24':<19}{str(links[h][2]):<15}"
                        f"Gi0/{i} {str(links[h][1]):<14}{endpoint[h]}")
    topology.extend([
        "All Gi0/1 to HUB links use /30. No NAT or alternate paths.",
        f"EAST and WEST are the client LANs ({users}). Client ports 49152-65535.",
        "Both LANs may query the NS-GW endpoint on UDP/53 and open connections",
        "to the APP-GW endpoint on TCP/443. Use the full client port range.",
        "Each service host may send from its service port to that range on the",
        "combined client prefix. TCP replies require ACK or RST. Block all else.",
        "Probe labels identify endpoints by leaf. Block tests count one-way",
        f"arrivals only. Allow tests use client port {client_port}. Each accepted",
        "SYN or UDP query in an allow test generates one SYN-ACK or UDP answer.",
        "ACL counters start at zero per batch. No retries or other traffic.",
    ])

    rules = {
        h: (_Permit(10, "tcp", lans[h], _CLIENT, api, 443),
            _Permit(20, "udp", lans[h], _CLIENT, ns, 53))
        for h in (first, second)
    }
    rules[web] = (_Permit(10, "tcp", api, 443, users, _CLIENT, established=True),)
    rules[dns] = (_Permit(10, "udp", ns, 53, users, _CLIENT),)

    # Each candidate changes one existing sequence or one LAN binding.
    changes = (
        (second, 0, replace(rules[second][0], dport=8443),
         "Die Freigabe erfasst den Alternativport 8443. Der SYN an Port 443 erreicht die Anwendung nicht."),
        (first, 1, replace(rules[first][1], proto="tcp"),
         "Die Regel lässt TCP zum Resolver durch. UDP-Anfragen fallen in die abschließende Sperre."),
        (web, 0, replace(rules[web][0], dst=lans[first]),
         f"Die Antwortregel deckt nur {first} ab. SYN-ACKs für {second} treffen die Sperre."),
        (dns, 0, replace(rules[dns][0], dport=53),
         "Beim Rückweg ist 53 der Quellport. Die Antwort muss zum hohen Port des Clients gelangen."),
    )
    candidates = []
    for host, slot, wrong, why in changes:
        target = rules[host][slot]
        candidates.append(Fault(host, ("ip access-list extended " + names[host],),
                                target.line(), wrong.line(), why, target.aliases()))
    bindings = {first: len(changes), web: len(changes) + 1}
    for host in bindings:
        candidates.append(Fault(host, ("interface " + _LAN,), f"ip access-group {names[host]} in", "",
                                "Ohne Eingangsfilter am LAN bleiben die Zähler leer und gesperrte "
                                "Pakete gelangen zum Ziel."))
    faults = tuple(candidates)

    # Every draw includes an outage and an unintended delivery, on both sides
    # of the hub collectively. Never draw two changes for one device.
    request = rng.choice((0, 1, bindings[first]))
    response = rng.choice((2, 3) if request == bindings[first] else (2, 3, bindings[web]))
    selected = {request, response}
    if rng.choice((True, False)):
        taken = {faults[i].host for i in selected}
        selected.add(rng.choice([i for i, f in enumerate(faults) if f.host not in taken]))
    broken = frozenset(selected)

    def replay(bad):
        active = {h: list(rows) for h, rows in rules.items()}
        for i, (h, slot, wrong, _) in enumerate(changes):
            if i in bad:
                active[h][slot] = wrong
        bound = {h: bindings.get(h) not in bad for h in lans}
        hits = {h: Counter() for h in lans}
        results = []

        def deliver(src, dst, proto, sport, dport, count, ack=False):
            if bound[src]:
                seq = next((p.seq for p in active[src] if p.matches(
                    proto, endpoint[src], sport, endpoint[dst], dport, ack)), 90)
                hits[src][seq] += count
                if seq == 90:
                    return 0
            return count

        def blocked(src, dst, proto, sport, dport, count):
            n = deliver(src, dst, proto, sport, dport, count)
            kind = "TCP SYN" if proto == "tcp" else "UDP"
            label = f"{src}:{sport} -> {dst}:{dport} {kind} (block)"
            results.append(Probe(label, f"{n}/{count} delivered", n == 0))

        for client in (first, second):
            for server, proto, port, count, answer in (
                    (web, "tcp", 443, 5, "SYN-ACKs"), (dns, "udp", 53, 3, "answers")):
                sent = deliver(client, server, proto, client_port, port, count)
                n = deliver(server, client, proto, port, client_port, sent, ack=proto == "tcp")
                label = f"{client} -> {server} {proto.upper()}/{port} (allow)"
                results.append(Probe(label, f"{n}/{count} {answer}", n == count))
            blocked(client, web, "tcp", client_port, 8443, 2)
            blocked(client, dns, "tcp", client_port, 53, 1)
        blocked(web, first, "tcp", 443, client_port, 2)
        blocked(dns, second, "udp", 53, 53, 1)
        return tuple(results), active, bound, hits

    def views(bad):
        _, active, bound, hits = replay(bad)
        outputs = {}
        hub_interfaces, hub_routes = [], []
        for i, (h, net) in enumerate(lans.items()):
            link = links[h]
            hub_interfaces.append((f"GigabitEthernet0/{i}", link[1], link))
            hub_routes.append((net, link[2]))
            interfaces = [(_LAN, net[1], net), (_UPLINK, link[2], link)]
            routes = [(IPv4Network("0.0.0.0/0"), link[1])]
            outputs[h] = _outputs(h, interfaces, routes, names[h], active[h], bound[h], hits[h])
        outputs["HUB"] = _outputs("HUB", hub_interfaces, hub_routes)
        return outputs

    return Incident(mission, "\n".join(topology), faults, broken, views, lambda bad: replay(bad)[0])
