"""IOSv wiring and live forwarding checks for the isolated T01 and T04 labs."""
from contextlib import ExitStack
from ipaddress import IPv4Interface
import re
import time


_CAMPUS = ("QUAY", "YARD", "CTRL", "HALL", "STORE")
_SITES = ("OFFICE", "PLANT")
_CARRIERS = ("WEST", "EAST")
_INVALID = re.compile(r"--More--|^[ \t]*% *(?:Invalid|Incomplete|Ambiguous|Unknown|Authorization failed|Error)",
                      re.I | re.M)


def _ports(case):
    """Read the actual cabling and addresses from the seeded work order."""
    ports = {}
    for line in case.topology.splitlines():
        if " -- " in line:
            a, pa, left, _, b, pb, right = line.split()
        elif " host " in line:
            a, pa, left, _, ip = line.split()
            b, pb, right = "PC-" + a, "Gi0/0", ip + "/" + left.split("/")[1]
        else:
            continue
        ports[a, b] = pa, IPv4Interface(left)
        ports[b, a] = pb, IPv4Interface(right)
    return ports


def layout(case):
    ports = _ports(case)
    if ("QUAY", "YARD") in ports:
        positions = {site: (220 * i, 0) for i, site in enumerate(_CAMPUS)}
        positions.update({"PC-" + site: (x, 200) for site, (x, _) in list(positions.items())})
    else:
        positions = {"PC-OFFICE": (0, 180), "OFFICE": (220, 180), "WEST": (440, 0),
                     "EAST": (440, 360), "PLANT": (660, 180), "PC-PLANT": (880, 180)}
    links = [(a, pa, b, ports[b, a][0]) for (a, b), (pa, _) in ports.items() if a < b]
    return positions, links, {}


def endpoints(case):
    ports = _ports(case)
    return {pc: (f"hostname {pc}\n!\ninterface GigabitEthernet0/0\n"
                 f" ip address {address.ip} {address.netmask}\n!\n"
                 f"ip route 0.0.0.0 0.0.0.0 {ports[site, pc][1].ip}\n!\nend")
            for (pc, site), (_, address) in ports.items() if pc.startswith("PC-")}


def _read(dev, host, cmd):
    text = dev.run(host, cmd).replace("\r", "")
    return "" if _INVALID.search(text) else text


def ping(dev, host, target, *, reachable=True):
    """Require one fresh five-packet measurement for this exact destination."""
    for attempt in range(2):
        text = _read(dev, host, f"ping {target} repeat 5 timeout 1")
        if (re.findall(r"^Sending 5, \d+-byte ICMP Echos to ([\d.]+),", text, re.M) != [str(target)]
                or text.count("Success rate is") != 1):
            return False
        result = re.findall(r"^Success rate is (\d+) percent \((\d+)/5\)(?:,| *$)", text, re.M)
        if not reachable:
            return result == [("0", "0")]
        if result != [("80", "4")] or attempt:  # ARP resolution may cost the first packet.
            return result == [("100", "5")]


def wait_for(check, seconds=100):
    """Poll observed state. A timer alone is never evidence of convergence."""
    deadline = time.monotonic() + seconds
    while not check():
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return False
        time.sleep(min(4, remaining))
    return True


def _long(port):
    return port.replace("Gi0/", "GigabitEthernet0/")


def _state(dev, host, port, down=False):
    text = _read(dev, host, f"show interfaces {port}")
    expected = "administratively down, line protocol is down" if down else "up, line protocol is up"
    return re.findall(rf"^{re.escape(port)} is ([^(\n]+?)(?: *\(.*\))? *$", text, re.M) == [expected]


def _can_cut(dev, host, port, addr):
    """Never re-enable a port the learner shut, even if stale routing data looks good."""
    text = _read(dev, host, f"show running-config interface {port}")
    return (re.findall(r"^interface +(\S+) *$", text, re.M) == [port]
            and re.findall(r"^ +ip address +(\S+) +(\S+) *$", text, re.M)
            == [(str(addr.ip), str(addr.netmask))]
            and re.search(r"^end *$", text, re.M) is not None
            and not re.search(r"^\s*shut(?:down)?\b", text, re.I | re.M)
            and _state(dev, host, port))


def _change(dev, host, port, action):
    reply = dev.config(host, ["interface " + port, action])
    if _INVALID.search(reply or ""):
        raise RuntimeError(f"{host} {port} hat {action} abgewiesen.")


def _isolate(dev, cuts, isolated, recovered, seconds):
    """Precheck *all* ports before writing. Undo even an unacknowledged write."""
    if not all(_can_cut(dev, *cut) for cut in cuts):
        return False, False
    try:
        with ExitStack() as cleanup:
            for host, port, _ in cuts:
                cleanup.callback(_change, dev, host, port, "no shutdown")
                _change(dev, host, port, "shutdown")
            observed = wait_for(lambda: all(_state(dev, h, p, down=True) for h, p, _ in cuts)
                                and isolated(), seconds)
    finally:
        restored = wait_for(lambda: all(_state(dev, h, p) for h, p, _ in cuts)
                            and recovered(), seconds)
    return observed, restored


def _lan(ports, site):
    return ports[site, "PC-" + site][1]


def _traffic(dev, ports, groups):
    """Source each probe at the LAN endpoint, including during an outage."""
    checks = {}
    for group in groups:
        for src in group:
            for other in groups:
                for dst in other:
                    if src == dst:
                        continue
                    reachable = group == other
                    if not reachable and (src != group[0] or dst != other[0]):
                        continue  # One timed-out probe per direction across the cut suffices.
                    verb = "erreicht" if reachable else "erreicht nicht"
                    checks[f"PC-{src} {verb} PC-{dst}"] = ping(
                        dev, "PC-" + src, ports["PC-" + dst, dst][1].ip, reachable=reachable)
    return checks


def _rib(text, protocol, expected):
    # These routers have only connected/local routes and the indicated IGP or eBGP.
    # Require exact prefix lengths, distances, metrics and next hops on the same row.
    rows = re.findall(r"^(\S+) +([\d.]+/\d+) +\[(\d+/\d+)\] via ([\d.]+)(?=,| *$)", text, re.M)
    return (re.findall(r"^Gateway of last resort is (.*)$", text, re.M) == ["not set"]
            and len(rows) == len(expected) and not re.search(r"^ +\[\d+/\d+\] via ", text, re.M)
            and {(code, net, cost, nh) for code, net, cost, nh in rows}
            == {(protocol, str(net), cost, str(nh)) for net, cost, nh in expected})


def _ospf_neighbors(text, host, group, ports):
    peers = [other for other in group if (host, other) in ports]
    wanted = {(str(_lan(ports, peer).ip), str(ports[peer, host][1].ip), _long(ports[host, peer][0]))
              for peer in peers}
    rows = re.findall(r"^ *([\d.]+) +\d+ +FULL/ *- +\S+ +([\d.]+) +(\S+) *$", text, re.M)
    return (len(re.findall(r"^ *\d+\.\d+\.\d+\.\d+ +\d+ +", text, re.M)) == len(wanted)
            and {(rid, ip, _long(port)) for rid, ip, port in rows} == wanted)


def _ospf_rib(text, host, group, ports):
    expected = []
    current = group.index(host)
    for i, site in enumerate(group):
        if host == site:
            continue
        step = 1 if i > current else -1
        nh = ports[group[current + step], host][1].ip
        distance = abs(i - current) * 10
        expected.append((_lan(ports, site).network, f"110/{distance + 1}", nh))
        if 0 <= i + step < len(group):
            net = ports[site, group[i + step]][1].network
            expected.append((net, f"110/{distance + 10}", nh))
    return _rib(text, "O", expected)


def _ospf(dev, ports, groups):
    results = {}
    for group in groups:
        for host in group:
            neighbors = _read(dev, host, "show ip ospf neighbor")
            routes = _read(dev, host, "show ip route")
            lan = _read(dev, host, "show ip ospf interface GigabitEthernet0/0")
            results[f"{host} · OSPF-Nachbarn FULL auf den Transitports"] = _ospf_neighbors(
                neighbors, host, group, ports)
            results[f"{host} · OSPF-Routen, Kosten und nächste Hops"] = _ospf_rib(routes, host, group, ports)
            results[f"{host} · passives LAN in Area 0"] = (
                re.findall(r"^ *Internet Address (\S+), Area (0|0\.0\.0\.0)\b", lan, re.M)
                in ([(str(_lan(ports, host)), "0")], [(str(_lan(ports, host)), "0.0.0.0")])
                and "No Hellos (Passive interface)" in lan)
    return results


def _campus(dev, ports):
    results = _ospf(dev, ports, (_CAMPUS,))
    results.update(_traffic(dev, ports, (_CAMPUS,)))
    if not all(results.values()):
        return results

    def converged(groups):
        return (all(_ospf(dev, ports, groups).values())
                and all(_traffic(dev, ports, groups).values()))

    # Both ends are disabled so that CML's virtual links need no carrier-loss propagation.
    cuts = [(a, _long(ports[a, b][0]), ports[a, b][1]) for a, b in (("CTRL", "HALL"), ("HALL", "CTRL"))]
    split = (_CAMPUS[:3], _CAMPUS[3:])
    observed, restored = _isolate(dev, cuts, lambda: converged(split), lambda: converged((_CAMPUS,)), 100)
    results["CTRL–HALL getrennt · Routen zurückgezogen, nur lokale Teilnetze erreichbar"] = observed
    results["CTRL–HALL wieder aktiv · alle Nachbarn, Routen und LAN-Pings wiederhergestellt"] = restored
    return results


def _paths(text, net, expected, preferred):
    """Keep the AS path, neighbor, local preference and best flag bound together."""
    header = re.findall(r"^BGP routing table entry for (\S+?),", text, re.M)
    count = re.findall(r"^Paths: \((\d+) available, best #(\d+)\b", text, re.M)
    rows = re.findall(
        r"^ +(\d+) +(\d+) *\n +([\d.]+) from \3 +[^\n]*\n"
        r" +Origin IGP,[^\n]*?\blocalpref (\d+),([^\n]*)", text, re.M)
    actual = {}
    best = []
    for i, (carrier, origin, addr, pref, flags) in enumerate(rows, 1):
        state = {item.strip() for item in flags.split(",")}
        if not {"valid", "external"} <= state:
            return False
        actual[addr] = carrier, origin, int(pref)
        if "best" in state:
            best.append((i, addr))
    return (header == [str(net)] and len(rows) == len(expected) and actual == expected
            and len(best) == 1 and best[0][1] == str(preferred)
            and count == [(str(len(expected)), str(best[0][0]))])


def _export(dev, host, neighbor, net, nexthop):
    text = _read(dev, host, f"show ip bgp neighbors {neighbor} advertised-routes")
    rows = re.findall(r"^ *\*[^\n]*", text, re.M)
    return (len(rows) == 1 and rows[0].split()[:3] == ["*>", str(net), str(nexthop)]
            and re.findall(r"^ *Total number of prefixes +(\d+) *$", text, re.M) == ["1"])


def _bgp(dev, ports, asn, primary, pref, carriers):
    results = {}
    best = primary if primary in carriers else carriers[0]
    for site, remote in (_SITES, _SITES[::-1]):
        local = _lan(ports, site).network
        net = _lan(ports, remote).network
        expected = {}
        for wan in carriers:
            peer = ports[wan, site][1].ip
            expected[str(peer)] = asn[wan], asn[remote], pref if wan == primary else 100
            results[f"{site} → {wan} · nur eigenes /24, kein Transit"] = _export(
                dev, site, peer, local, "0.0.0.0")
            results[f"{wan} → {site} · nur das entfernte /24"] = _export(
                dev, wan, ports[site, wan][1].ip, net, ports[remote, wan][1].ip)
        via = ports[best, site][1].ip
        detail = _read(dev, site, f"show ip bgp {net.network_address} {net.netmask}")
        results[f"{site} → {remote} · AS-Pfade, Local Preference und Best Path über {best}"] = _paths(
            detail, net, expected, via)
        results[f"{site} · eBGP-Route über {best} installiert"] = _rib(
            _read(dev, site, "show ip route"), "B", [(net, "20/0", via)])
    return results


def _wan(case, dev, ports):
    asn = dict(re.findall(r"(\w+) AS (\d+)", case.topology))
    primary, standby = re.search(r"prefer (\w+) over (\w+)", case.topology).groups()
    pref = 100 + int(re.search(r"(\d+) more local preference", case.topology)[1])

    def control(carriers):
        return _bgp(dev, ports, asn, primary, pref, carriers)

    def converged(carriers):
        return (all(control(carriers).values())
                and all(_traffic(dev, ports, (_SITES,)).values()))

    results = control(_CARRIERS)
    results.update(_traffic(dev, ports, (_SITES,)))
    if not all(results.values()):
        return results
    for down, up in ((primary, standby), (standby, primary)):
        # Drop both site-facing uplinks. IOSv then invalidates both eBGP next hops locally.
        cuts = [(s, _long(ports[s, down][0]), ports[s, down][1]) for s in _SITES]
        observed, restored = _isolate(dev, cuts, lambda: converged((up,)),
                                     lambda: converged(_CARRIERS), 210)
        results[f"{down} isoliert · nur {up} für Hin- und Rückweg, Exporte und LAN-Pings"] = observed
        results[f"{down} wieder aktiv · beide Pfade und Vorrang von {primary} wiederhergestellt"] = restored
        if not restored:
            break
    return results


def verify(case, dev):
    """Run on an isolated CML import only. Never infer success from the seed."""
    ports = _ports(case)
    if ("QUAY", "YARD") in ports:
        return _campus(dev, ports)
    return _wan(case, dev, ports)
