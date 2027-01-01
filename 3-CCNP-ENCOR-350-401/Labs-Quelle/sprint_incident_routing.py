"""Converged IPv4 snapshots for two isolated multi-router practice networks."""
from ipaddress import IPv4Interface
from typing import NamedTuple

from sprint_incident_model import Fault, Incident, Probe


class _Port(NamedTuple):
    number: int
    address: IPv4Interface

    @property
    def name(self):
        return f"GigabitEthernet0/{self.number}"

    @property
    def short(self):
        return f"Gi0/{self.number}"

    def config(self, peer, *lines):
        return [f"interface {self.name}", f" description {peer or 'Site LAN'}",
                f" ip address {self.address.ip} {self.address.netmask}",
                *(f" {line}" for line in lines if line), "!"]


def _layout(base, lans, links):
    """Keep the plan, connected routes, interface output and next hops in sync."""
    ports = {h: {None: _Port(0, IPv4Interface(f"{base}.{10*i}.1/24"))}
             for i, h in enumerate(lans, 1)}
    plan = []
    for i, (a, b) in enumerate(links):
        for offset, (local, peer) in enumerate(((a, b), (b, a)), 1):
            node = ports.setdefault(local, {})
            node[peer] = _Port(len(node) + int(None not in node),
                               IPv4Interface(f"{base}.254.{4*i + offset}/30"))
        left, right = ports[a][b], ports[b][a]
        plan.append(f"{a} {left.short} {left.address} -- {b} {right.short} {right.address}")
    plan.extend(f"{h} Gi0/0 {ports[h][None].address}  host {ports[h][None].address.network[11]}"
                for h in lans)
    return ports, "\n".join(plan)


def _basic(ports):
    brief = ["Interface              IP-Address      OK? Method Status                Protocol"]
    routes = ["Gateway of last resort is not set", ""]
    for port in ports.values():
        addr = port.address
        brief.append(f"{port.name:<23}{str(addr.ip):<16}YES manual up                    up")
        for code, prefix in (("C", addr.network), ("L", f"{addr.ip}/32")):
            routes.append(f"{code}    {prefix} is directly connected, {port.name}")
    return "\n".join(brief), routes


def _line(faults, bad, i):
    return faults[i].wrong if i in bad else faults[i].target


def _prefix_lists(rules):
    lists = {}
    for rule in rules:
        _, _, name, entry = rule.split(maxsplit=3)
        lists.setdefault(name, []).append("   " + entry)
    return "\n".join(f"ip prefix-list {name}: {len(entries)} entries\n" + "\n".join(entries)
                     for name, entries in lists.items())


def _ping(label, ok):
    return Probe(f"{label} (5/5)", "5/5" if ok else "0/5", ok)


def t01(rng):
    """A linear routed campus. A local RIB filter never changes LSA flooding."""
    hosts = quay, yard, ctrl, hall, store = ("QUAY", "YARD", "CTRL", "HALL", "STORE")
    links = tuple(zip(hosts, hosts[1:]))
    base = f"10.{rng.randrange(11, 120)}"
    ports, plan = _layout(base, hosts, links)
    lans = {h: ports[h][None].address.network for h in hosts}
    rid = {h: str(ports[h][None].address.ip) for h in hosts}
    pid = rng.randrange(10, 90)
    hello = rng.choice((3, 5, 6))
    activate = f"ip ospf {pid} area 0"
    process = f"router ospf {pid}"
    allow = f"ip prefix-list SITES seq 40 permit {lans[store]}"
    faults = (
        Fault(quay, ("interface GigabitEthernet0/0",), activate, "",
              "Ohne OSPF am Hafen-LAN fehlt den anderen Standorten der Rückweg zu den Scannern."),
        Fault(yard, (process,), f"no passive-interface {ports[yard][ctrl].name}", "",
              "Die passive Voreinstellung unterbindet Hellos zum Leitstand. Der Link bleibt physisch aktiv."),
        Fault(ctrl, (), allow, allow + " ge 25",
              "Der Zusatz ge 25 schließt das /24 selbst aus. Die LSA erreicht den Leitstand, "
              "aber die lokale Eingangsfilterung verhindert die Installation der Route."),
        Fault(hall, (f"interface {ports[hall][ctrl].name}",), f"ip ospf hello-interval {hello}",
              "ip ospf hello-interval 15",
              "Unterschiedliche Hello-Intervalle verhindern die Nachbarschaft trotz identischer Dead-Zeit."),
        Fault(store, ("interface GigabitEthernet0/0",), activate, "",
              "Das Lager-LAN bleibt lokal angeschlossen, wird aber im Router-LSA nicht als Stub-Netz gemeldet."),
    )
    broken = frozenset(rng.sample(range(len(faults)), rng.choice((2, 3))))

    def active(h, peer, bad):
        return peer is not None or not ((h == quay and 0 in bad) or (h == store and 4 in bad))

    def state(bad):
        # A numbered point-to-point network is also a stub in each endpoint's
        # router LSA, including when its neighbor is unreachable.
        components = [[quay]]
        for a, b in links:
            if (a == yard and 1 in bad) or (b == hall and 3 in bad):
                components.append([])
            components[-1].append(b)
        area = {h: group for group in components for h in group}
        stubs = {h: {p.address.network: 10 if peer else 1 for peer, p in node.items()
                     if active(h, peer, bad)} for h, node in ports.items()}
        rib = {h: {} for h in hosts}
        for h in hosts:
            connected = {p.address.network for p in ports[h].values()}
            for other in area[h]:
                distance = hosts.index(other) - hosts.index(h)
                for net, cost in stubs[other].items():
                    if net in connected or (h == ctrl and net == lans[store] and 2 in bad):
                        continue
                    metric = 10 * abs(distance) + cost
                    if net not in rib[h] or metric < rib[h][net][0]:
                        hop = hosts[hosts.index(h) + (1 if distance > 0 else -1)]
                        rib[h][net] = metric, hop
        return area, stubs, rib

    def views(bad):
        def line(i):
            return _line(faults, bad, i)

        area, stubs, rib = state(bad)
        result = {}
        for h, node in ports.items():
            brief, routes = _basic(node)
            cfg = [f"hostname {h}", "!"]
            nbr = ["Neighbor ID     Pri   State           Dead Time   Address         Interface"]
            ints = ["Interface    PID   Area   IP Address/Mask      Cost  State  Nbrs F/C"]
            detail, exceptions = [], []
            for peer, port in node.items():
                enabled = active(h, peer, bad)
                passive = peer is None or ((h, peer) == (yard, ctrl) and 1 in bad)
                timer = line(3) if (h, peer) == (hall, ctrl) else f"ip ospf hello-interval {hello}"
                settings = ("ip ospf network point-to-point", timer, "ip ospf dead-interval 30",
                            "ip ospf cost 10") if peer else ()
                cfg += port.config(peer, *settings, activate if enabled else "")
                if not enabled:
                    continue
                if not passive:
                    exceptions.append(f" no passive-interface {port.name}")
                full = peer in area[h]
                if full:
                    addr = ports[peer][h].address.ip
                    nbr.append(f"{rid[peer]:<16}  0   FULL/  -        00:00:28    {str(addr):<16}{port.name}")
                cost = stubs[h][port.address.network]
                kind = "POINT_TO_POINT" if peer else "BROADCAST"
                status = "P2P" if peer else "DR"
                count = int(full)
                ints.append(f"{port.short:<13}{pid:<6}0      {str(port.address):<21}{cost:<6}"
                            f"{status:<7}{count}/{count}")
                detail.extend((f"{port.name} is up, line protocol is up",
                               f"  Internet Address {port.address}, Area 0",
                               f"  Process ID {pid}, Router ID {rid[h]}, Network Type {kind}, Cost: {cost}",
                               f"  Timer intervals configured, Hello {timer.split()[-1] if peer else 10}, "
                               f"Dead {30 if peer else 40}, Wait {30 if peer else 40}, Retransmit 5",
                               "    No Hellos (Passive interface)" if passive else "    Hello due in 00:00:02",
                               f"  Neighbor Count is {count}, Adjacent neighbor count is {count}"))
            cfg += [process, f" router-id {rid[h]}", " passive-interface default", *exceptions]
            view = {}
            if h == ctrl:
                rules = [f"ip prefix-list SITES seq {seq} permit {lans[site]}"
                         for seq, site in ((10, quay), (20, yard), (30, hall))]
                rules += [line(2), f"ip prefix-list SITES seq 50 permit {base}.254.0/24 ge 30 le 30"]
                cfg += [" distribute-list prefix SITES in", "!", *rules]
                view["show ip prefix-list"] = _prefix_lists(rules)
            for net, (metric, hop) in sorted(rib[h].items()):
                routes.append(f"O    {net} [110/{metric}] via {ports[hop][h].address.ip}, "
                              f"00:02:54, {node[hop].name}")
            db = [f"            OSPF Router with ID ({rid[h]}) (Process ID {pid})",
                  "", "                Router Link States (Area 0)", ""]
            for origin in area[h]:
                adj = [p for p in ports[origin] if p in area[h]]
                db += [f"  Link State ID: {rid[origin]}",
                       f"  Advertising Router: {rid[origin]}",
                       f"  Number of Links: {len(adj) + len(stubs[origin])}"]
                for peer in adj:
                    db += ["    Link connected to: another Router (point-to-point)",
                           f"     (Link ID) Neighboring Router ID: {rid[peer]}",
                           f"     (Link Data) Router Interface address: {ports[origin][peer].address.ip}",
                           "       TOS 0 Metrics: 10"]
                for net, cost in stubs[origin].items():
                    db += ["    Link connected to: a Stub Network",
                           f"     (Link ID) Network/subnet number: {net.network_address}",
                           f"     (Link Data) Network Mask: {net.netmask}", f"       TOS 0 Metrics: {cost}"]
            view.update({"show running-config": "\n".join([*cfg, "!", "end"]),
                         "show ip interface brief": brief,
                         "show ip ospf interface brief": "\n".join(ints),
                         "show ip ospf interface": "\n".join(detail),
                         "show ip ospf neighbor": "\n".join(nbr),
                         "show ip ospf database router": "\n".join(db),
                         "show ip route": "\n".join(routes)})
            result[h] = view
        return result

    def probes(bad):
        _, _, rib = state(bad)

        def between(left, right):
            path = hosts[hosts.index(left):hosts.index(right)+1]
            # Even with matching RIBs on the two ends, a transit lookup can fail.
            ok = (all(lans[right] in rib[h] for h in path[:-1]) and
                  all(lans[left] in rib[h] for h in path[1:]))
            return _ping(f"ICMP {lans[left][11]} -> {lans[right][11]}", ok)

        return (between(quay, store), between(quay, yard), between(yard, ctrl),
                between(ctrl, hall), between(hall, store), between(ctrl, store),
                _ping(f"ICMP {ports[quay][yard].address.ip} -> {lans[yard][11]}", lans[yard] in rib[quay]))

    return Incident(
        "Parcel scanners and the dispatch desk report failed cross-site checks after maintenance. "
        "Restore two-way IPv4 service between all five LANs through the existing single-area OSPF design. "
        "Keep LANs silent, preserve the addressing and filtering policy, and use no static routes.",
        plan + f"\nOSPF area 0 on all listed networks. Transit links are point-to-point with "
        f"{hello} s hellos and a 30 s dead time. Use the existing interface-based configuration and "
        "passive default. Any import policy must allow each remote LAN at its exact "
        "length and the transit /30s. Keep rule order and sequence numbers.",
        faults, broken, views, probes)


class _Path(NamedTuple):
    peer: str | None
    ases: tuple[int, ...]
    preference: int


def t04(rng):
    """Two single-router customer ASes buy transit from two independent ASes."""
    sites = office, plant = ("OFFICE", "PLANT")
    carriers = ("WEST", "EAST")
    primary, standby = rng.sample(carriers, 2)
    links = [(site, wan) for site in sites for wan in carriers]
    base = f"10.{rng.randrange(130, 230)}"
    ports, plan = _layout(base, sites, links)
    asn = dict(zip(ports, rng.sample(range(64520, 64990), 4)))
    rid = {h: str(next(iter(node.values())).address.ip) for h, node in ports.items()}
    lans = {h: ports[h][None].address.network for h in sites}
    preference = rng.choice((160, 180, 220))
    preferred = f"set local-preference {preference}"
    policy = "route-map PREFERRED permit 10"

    def address(h, peer):
        return str(ports[peer][h].address.ip)

    def process(h):
        return f"router bgp {asn[h]}"

    def originate(h):
        return f"network {lans[h].network_address} mask {lans[h].netmask}"

    def export(site):
        return f"ip prefix-list {site}-LAN seq 10 permit {lans[site]}"

    peer = f"neighbor {address(standby, plant)} remote-as"
    faults = (
        Fault(office, (policy,), preferred, "set local-preference 80",
              "Die niedrigere Local Preference lässt den Ersatzweg für den Hinweg gewinnen."),
        Fault(plant, (policy,), preferred, "set local-preference 90",
              "Der Rückweg wird unabhängig gewählt. Am Werk gewinnt der Ersatzweg vor dem Hauptweg."),
        Fault(primary, (), export(plant), export(plant) + " ge 25",
              "Die Exportregel erfasst nur spezifischere Netze. Der Provider lernt das /24, "
              "kündigt es der Niederlassung aber nicht an."),
        Fault(standby, (process(standby),), f"{peer} {asn[plant]}", f"{peer} {asn[office]}",
              "Die erwartete AS-Nummer passt nicht zum OPEN des Werks. Über diese Sitzung fehlt "
              "der Austausch in beiden Richtungen."),
        Fault(office, (process(office),), originate(office),
              originate(office).replace("255.255.255.0", "255.255.255.128"),
              "Das /25 fehlt in der lokalen Routingtabelle. Ohne exakte Übereinstimmung entsteht "
              "keine BGP-Route für das Büro-LAN."),
        Fault(plant, (process(plant),), originate(plant), "",
              "Das angeschlossene Werksnetz fehlt im lokalen BGP und damit bei beiden Providern."),
        Fault(standby, (), export(office), export(office).replace("/24", "/25"),
              "Die Exportliste des Ersatzproviders erlaubt ein /25. Die /24-Route zum Büro "
              "fehlt beim Ausfall des Hauptwegs am Werk."),
    )
    affected = rng.sample(list(ports), rng.choice((2, 3)))
    broken = frozenset(rng.choice([i for i, f in enumerate(faults) if f.host == h]) for h in affected)

    def state(bad, down=None):
        # Exact site exports preclude transit through either customer. Two
        # rounds therefore cover every permitted AS path in this topology.
        up = {h: set() for h in ports}
        paths = {h: {src: [] for src in sites} for h in ports}
        sent = {h: {p: [] for p in node if p} for h, node in ports.items()}
        for site, wan in links:
            if wan != down and not (wan == standby and site == plant and 3 in bad):
                up[site].add(wan)
                up[wan].add(site)
        for src, dst, index in ((office, plant, 4), (plant, office, 5)):
            if index in bad:
                continue
            paths[src][src].append(_Path(None, (), 100))
            for wan in carriers:
                if wan not in up[src]:
                    continue
                sent[src][wan].append(src)
                paths[wan][src].append(_Path(src, (asn[src],), 100))
                filtered = ((wan == primary and src == plant and 2 in bad) or
                            (wan == standby and src == office and 6 in bad))
                if filtered or dst not in up[wan]:
                    continue
                sent[wan][dst].append(src)
                lp = 100
                if wan == primary:
                    lp = int(_line(faults, bad, sites.index(dst)).split()[-1])
                paths[dst][src].append(_Path(wan, (asn[wan], asn[src]), lp))
        best = {h: {s: max(candidates, key=lambda p: p.preference)
                    for s, candidates in nets.items() if candidates} for h, nets in paths.items()}
        return up, paths, sent, best

    def views(bad):
        up, paths, sent, best = state(bad)

        def line(i):
            return _line(faults, bad, i)

        def table(h, rows):
            output = [f"BGP router identifier {rid[h]}, local AS number {asn[h]}",
                      "     Network          Next Hop            Metric LocPrf Weight Path"]
            for src, path in rows:
                mark = "*>" if path == best[h][src] else "* "
                nh = address(h, path.peer) if path.peer else "0.0.0.0"
                metric = 0 if len(path.ases) < 2 else ""
                lp = path.preference if path.peer == primary else ""
                weight = 0 if path.peer else 32768
                tail = " ".join([*(str(a) for a in path.ases), "i"])
                output.append(f"{mark}   {str(lans[src]):<17}{nh:<18}{metric:>8}{lp:>7}{weight:>7} {tail}")
            return "\n".join(output)

        result = {}
        for h, node in ports.items():
            brief, routes = _basic(node)
            cfg = [f"hostname {h}", "!"]
            for peer, port in node.items():
                cfg += port.config(peer)
            cfg += [process(h), f" bgp router-id {rid[h]}"]
            if h in sites:
                origin = line(4 + sites.index(h))
                if origin:
                    cfg.append(f" {origin}")
            view = {}
            summary = [f"BGP router identifier {rid[h]}, local AS number {asn[h]}",
                       "Neighbor        V           AS State/PfxRcd  (abridged after convergence)"]
            all_paths = [(src, path) for src in sites for path in paths[h][src]]
            for peer in node:
                if not peer:
                    continue
                ip = address(h, peer)
                remote = line(3) if (h, peer) == (standby, plant) else f"neighbor {ip} remote-as {asn[peer]}"
                src = h if h in sites else (office if peer == plant else plant)
                cfg += [f" {remote}", f" neighbor {ip} prefix-list {src}-LAN out"]
                if peer == primary:
                    cfg.append(f" neighbor {ip} route-map PREFERRED in")
                received = [(s, path) for s, path in all_paths if path.peer == peer]
                advertised = [(s, best[h][s]) for s in sent[h][peer]]
                state_or_count = str(len(received)) if peer in up[h] else "Active"
                summary.append(f"{ip:<16}4 {remote.split()[-1]:>12} {state_or_count}")
                for suffix, rows in (("routes", received), ("advertised-routes", advertised)):
                    cmd = f"show ip bgp neighbors {ip} {suffix}"
                    view[cmd] = (table(h, rows) + f"\nTotal number of prefixes {len(rows)}"
                                 if peer in up[h] else "% No established BGP session with this neighbor")
            rules = [export(h)] if h in sites else [export(office), export(plant)]
            if h == primary:
                rules[1] = line(2)
            if h == standby:
                rules[0] = line(6)
            cfg += ["!", *rules, "!"]
            if h in sites:
                setting = line(sites.index(h))
                cfg += [policy, f" {setting}", "!"]
                view["show route-map"] = ("route-map PREFERRED, permit, sequence 10\n"
                                          "  Match clauses:\n  Set clauses:\n    " + setting[4:])
            for src, path in best[h].items():
                if path.peer:
                    routes.append(f"B    {lans[src]} [20/0] via {address(h, path.peer)}")
            view.update({"show running-config": "\n".join([*cfg, "end"]),
                         "show ip interface brief": brief,
                         "show ip bgp summary": "\n".join(summary),
                         "show ip bgp": table(h, all_paths),
                         "show ip prefix-list": _prefix_lists(rules),
                         "show ip route": "\n".join(routes)})
            result[h] = view
        return result

    def probes(bad):
        def check_egress(src, dst):
            selected = best[src].get(dst)
            return Probe(f"{src} -> {dst} egress (expected {primary})",
                         selected.peer if selected else "no route", bool(selected and selected.peer == primary))

        def service(routes, mode):
            return _ping(f"ICMP {lans[office][11]} -> {lans[plant][11]}, {mode}",
                         plant in routes[office] and office in routes[plant])

        _, _, sent, best = state(bad)
        leaks = sum(src != h for h in sites for exports in sent[h].values() for src in exports)
        return (service(best, "both circuits"), check_egress(office, plant), check_egress(plant, office),
                service(state(bad, standby)[-1], f"{primary} only"),
                service(state(bad, primary)[-1], f"{standby} only"),
                Probe("Third-party routes exported by customer sites (0)", str(leaks), leaks == 0))

    return Incident(
        "The factory's WAN acceptance test failed after a circuit migration. Restore bidirectional "
        "office-to-plant service with both circuits available and with either carrier isolated. "
        "Keep both independent eBGP paths, the existing addressing and all export boundaries. "
        "Do not add static or default routes.",
        plan + "\n" + "   ".join(f"{h} AS {asn[h]}" for h in ports) +
        f"\nBoth sites prefer {primary} over {standby} in normal operation. After import the "
        f"primary must have {preference-100} more local preference points than the unmodified BGP default. "
        "Each site originates only its exact LAN /24. Each carrier passes only the opposite site's "
        "exact /24 to a customer. Keep existing list sequences and policy attachments.",
        faults, broken, views, probes)
