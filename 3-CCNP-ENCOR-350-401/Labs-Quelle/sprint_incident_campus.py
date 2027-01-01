"""Offline campus forwarding and flow-export exercises."""
from sprint_incident_model import Fault, Incident, Probe


def _config(host, *blocks):
    """Keep the original IOS hierarchy even when a command is absent."""
    return "\n!\n".join([f"hostname {host}", *(b for b in blocks if b), "end"])


def _block(header, *lines):
    return "\n ".join([header, *(line for line in lines if line)])


def _brief(*ports):
    return "\n".join(["Interface              IP-Address      OK? Method Status  Protocol",
                      *(f"{name:<23}{addr:<16}YES manual {status:<8}{status}"
                        for name, addr, status in ports)])


def _route_table(*routes):
    return "\n".join(route for route in routes if route)


def _select(faults, bad, index):
    return faults[index].wrong if index in bad else faults[index].target


def _trunks(*ports):
    return "\n".join(["Port       Mode    Encapsulation  Status     Native vlan",
                      *(f"{name:<11}on      802.1q         trunking   1" for name, _ in ports),
                      "Port       Vlans allowed on trunk",
                      *(f"{name:<11}{vlans}" for name, vlans in ports),
                      "Port       Vlans in spanning tree forwarding state and not pruned",
                      *(f"{name:<11}{vlans}" for name, vlans in ports)])


def t02(rng):
    site = rng.randint(21, 79)
    work, ops = rng.choice(((110, 150), (120, 180), (135, 190), (145, 210)))
    data, mgmt = f"10.{site}.{work}", f"10.{site}.{ops}"
    link, service = f"10.{site}.252", f"172.21.{site}.9"
    payload = f"{work},{ops}"
    mission = (
        "MILL cannot fetch its tool file from STORE. Restore two-way IP service and verify "
        "that management can reach the same service with either bundle link down. "
        "Keep both links in Po12. FAB must initiate LACP on each link and LINE must listen. "
        "Carry only the two listed tagged VLANs on both trunks. Leave the parking VLAN isolated."
    )
    topology = (
        f"MILL Gi0/0 {data}.44/24 -- Gi0/8 LINE (untagged production, VLAN {work})\n"
        "LINE Gi0/1,Gi0/2 == Po12 == Gi0/1,Gi0/2 FAB (paired by port number)\n"
        "FAB Gi0/3 -- Gi0/1 HUB (802.1Q)\n"
        f"HUB Gi0/2 {link}.1/30 -- Gi0/0 STORE {link}.2/30, Lo0 {service}/32\n"
        f"Management VLAN {ops}, LINE {mgmt}.2/24. HUB owns .1/24 on both VLANs.\n"
        "Routing contract: clients use their gateway as default. Infrastructure uses exact "
        "static routes for remote VLANs and the service host. Use next-hop IPs, no aggregates. "
        "Unbundled members are suspended. One member can carry the full test load."
    )
    faults = (
        Fault("MILL", (), f"ip route 0.0.0.0 0.0.0.0 {data}.1", "",
              "Ohne Standardroute erreicht MILL das lokale Gateway, aber die Dienstadresse liegt außerhalb des /24."),
        Fault("LINE", ("interface GigabitEthernet0/8",), f"switchport access vlan {work}",
              "switchport access vlan 999",
              "Die ungetaggten Frames von MILL werden dem isolierten Park-VLAN zugeordnet. "
              "Die Quell-MAC am Anschluss zeigt die tatsächliche Zuordnung."),
        Fault("FAB", ("interface GigabitEthernet0/2",), "channel-group 12 mode active",
              "channel-group 12 mode passive",
              "Zwei passive Partner starten keinen LACP-Austausch. Po12 bleibt über Gi0/1 aktiv, "
              "fällt aber beim Verlust dieses Mitglieds aus."),
        Fault("HUB", ("interface GigabitEthernet0/1",), f"switchport trunk allowed vlan {payload}",
              f"switchport trunk allowed vlan {ops}",
              "Auf der HUB-Seite fehlt das Produktions-VLAN. Ohne weiteren aktiven Port in diesem VLAN "
              "bleibt auch das zugehörige SVI unten.",
              (f"switchport trunk allowed vlan add {work}", f"switchport trunk allowed vlan {ops},{work}")),
        Fault("STORE", (), f"ip route {data}.0 255.255.255.0 {link}.1", "",
              "STORE kennt das Managementnetz, doch für Antworten an MILL fehlt der Rückweg zum Produktionsnetz."),
    )
    broken = frozenset(rng.sample(range(len(faults)), rng.choice((2, 3))))

    def views(bad):
        def line(index):
            return _select(faults, bad, index)

        edge = 999 if 1 in bad else work
        hub_active = 3 not in bad
        reached = hub_active and edge == work
        tagged = payload if hub_active else str(ops)
        station, gateway = "000c.2900.0044", "001b.5400.0001"
        arp = "Protocol  Address          Age (min)  Hardware Addr   Type   Interface"
        vlan_db = f"vlan {work}\n name PRODUCTION\n!\nvlan {ops}\n name MANAGEMENT"
        trunk = ("switchport mode trunk", f"switchport trunk allowed vlan {payload}")
        table = " Vlan    Mac Address       Type        Ports"
        station_row = f"\n {edge:<7} {station}    DYNAMIC     "
        gateway_row = f"\n {work:<7} {gateway}    DYNAMIC     "
        # Snapshot after both ends attempted local ARP, independent of the static routes.
        result = {
            "MILL": {
                "show running-config": _config("MILL",
                    _block("interface GigabitEthernet0/0", f"ip address {data}.44 255.255.255.0"), line(0)),
                "show ip interface brief": _brief(("GigabitEthernet0/0", f"{data}.44", "up")),
                "show ip route": _route_table(
                    "Gateway of last resort is not set" if 0 in bad else
                    f"Gateway of last resort is {data}.1 to network 0.0.0.0",
                    f"C    {data}.0/24 is directly connected, GigabitEthernet0/0",
                    "" if 0 in bad else f"S*   0.0.0.0/0 [1/0] via {data}.1"),
                "show ip arp": arp + f"\nInternet  {data}.1   0   " +
                    (f"{gateway}  ARPA   Gi0/0" if reached else "Incomplete  ARPA"),
            },
            "HUB": {
                "show running-config": _config("HUB", "ip routing", vlan_db,
                    _block("interface GigabitEthernet0/1", "switchport mode trunk", line(3)),
                    _block("interface GigabitEthernet0/2", "no switchport", f"ip address {link}.1 255.255.255.252"),
                    _block(f"interface Vlan{work}", f"ip address {data}.1 255.255.255.0"),
                    _block(f"interface Vlan{ops}", f"ip address {mgmt}.1 255.255.255.0"),
                    f"ip route {service} 255.255.255.255 {link}.2"),
                "show interfaces trunk": _trunks(("Gi0/1", tagged)),
                "show ip interface brief": _brief(
                    ("GigabitEthernet0/1", "unassigned", "up"),
                    ("GigabitEthernet0/2", f"{link}.1", "up"),
                    (f"Vlan{work}", f"{data}.1", "up" if hub_active else "down"),
                    (f"Vlan{ops}", f"{mgmt}.1", "up")),
                "show ip route": _route_table(
                    f"C    {data}.0/24 is directly connected, Vlan{work}" if hub_active else "",
                    f"C    {mgmt}.0/24 is directly connected, Vlan{ops}",
                    f"C    {link}.0/30 is directly connected, GigabitEthernet0/2",
                    f"S    {service}/32 [1/0] via {link}.2"),
                "show ip arp": arp + f"\nInternet  {link}.2   1   000c.2900.0002  ARPA   Gi0/2" +
                    f"\nInternet  {mgmt}.2   1   001b.5400.0002  ARPA   Vlan{ops}" +
                    (f"\nInternet  {data}.44  0   " +
                     (f"{station}  ARPA   Vlan{work}" if reached else "Incomplete  ARPA") if hub_active else ""),
            },
            "STORE": {
                "show running-config": _config("STORE",
                    _block("interface Loopback0", f"ip address {service} 255.255.255.255"),
                    _block("interface GigabitEthernet0/0", f"ip address {link}.2 255.255.255.252"),
                    line(4), f"ip route {mgmt}.0 255.255.255.0 {link}.1"),
                "show ip interface brief": _brief(("GigabitEthernet0/0", f"{link}.2", "up"),
                                                  ("Loopback0", service, "up")),
                "show ip route": _route_table("Gateway of last resort is not set",
                    f"C    {service}/32 is directly connected, Loopback0",
                    f"C    {link}.0/30 is directly connected, GigabitEthernet0/0",
                    "" if 4 in bad else f"S    {data}.0/24 [1/0] via {link}.1",
                    f"S    {mgmt}.0/24 [1/0] via {link}.1"),
            },
        }
        for host in ("LINE", "FAB"):
            access = host == "LINE"
            mode = "channel-group 12 mode " + ("passive" if access else "active")
            partner = "001b.5400.0003" if access else "001b.5400.0002"
            flags = "SA" if access else "SP"
            config = _config(host, vlan_db, "vlan 999\n name PARKING" if access else "",
                _block("interface Port-channel12", *trunk),
                _block("interface GigabitEthernet0/1", *trunk, mode),
                _block("interface GigabitEthernet0/2", *trunk, mode if access else line(2)),
                _block("interface GigabitEthernet0/8", "switchport mode access", line(1),
                       "spanning-tree portfast") if access else _block("interface GigabitEthernet0/3", *trunk),
                _block(f"interface Vlan{ops}", f"ip address {mgmt}.2 255.255.255.0") if access else "",
                f"ip default-gateway {mgmt}.1" if access else "")
            macs = table
            if access or edge == work:
                macs += station_row + ("Gi0/8" if access else "Po12")
            if hub_active:
                macs += gateway_row + ("Po12" if access else "Gi0/3")
            if not access:
                macs += f"\n {ops:<7} 001b.5400.0002    DYNAMIC     Po12"
            result[host] = {
                "show running-config": config,
                "show interfaces trunk": (_trunks(("Po12", payload)) if access else
                                          _trunks(("Po12", payload), ("Gi0/3", payload))),
                "show etherchannel summary": (
                    "Flags: P - bundled in port-channel    s - suspended\n"
                    "Group  Port-channel  Protocol    Ports\n"
                    "12     Po12(SU)      LACP        Gi0/1(P)  Gi0/2" + ("(s)" if 2 in bad else "(P)")),
                "show lacp neighbor": (
                    "Channel group 12 neighbors\nPort    Flags   Partner ID           Age   Port Number\n"
                    f"Gi0/1   {flags}      32768,{partner}  11s   0x1" +
                    ("" if 2 in bad else f"\nGi0/2   {flags}      32768,{partner}  8s    0x2")),
                "show mac address-table": macs + f"\n {ops:<7} {gateway}    DYNAMIC     " +
                    ("Po12" if access else "Gi0/3"),
            }
        result["LINE"]["show vlan brief"] = (
            f"VLAN Name              Status    Ports\n{work:<5}PRODUCTION        active    " +
            ("Gi0/8" if edge == work else "") +
            f"\n{ops:<5}MANAGEMENT        active\n999  PARKING           active    " +
            ("Gi0/8" if edge == 999 else ""))
        return {host: result[host] for host in ("MILL", "LINE", "FAB", "HUB", "STORE")}

    def probes(bad):
        def echo(path, dependencies):
            ok = bad.isdisjoint(dependencies)
            return Probe(f"{path} (expect 5/5)", "5/5" if ok else "0/5", ok)

        return (
            echo(f"MILL to {data}.1", (1, 3)),
            echo(f"MILL to {service}", (0, 1, 3, 4)),
            echo(f"HUB from {data}.1 to {service}", (3, 4)),
            echo(f"LINE from {mgmt}.2 to {service}", ()),
            Probe(f"LINE to {service} after each single-member loss (expect 2 successful trials)",
                  "1/2" if 2 in bad else "2/2", 2 not in bad),
        )

    return Incident(mission, topology, faults, broken, views, probes)


def t05(rng):
    site = rng.randint(81, 149)
    records = rng.randint(3, 8)
    archive_port = rng.choice((2056, 9555, 9996))
    net = f"10.{site}"
    wire = f"{net}.0"
    client, app = f"{net}.10.11", f"{net}.20.22"
    inlet, dock = f"{net}.255.11", f"{net}.255.22"
    live, archive = f"{net}.30.40", f"{net}.40.50"
    mission = (
        "Orders arrive at the application, but records are missing from the combined flow report. "
        "The first and last routers on the order path must observe the requests on ingress with "
        "ORDERS. Each must export NetFlow v9 from its own Loopback0 to both collectors. Preserve "
        "all object names. At each collector edge, allow UDP from each exporter /32 only to that "
        "collector's IP address and destination port. Retain the final deny."
    )
    topology = (
        f"Client {client}/24 -- Gi0/0 INLET Gi0/1 -- Gi0/0 RIDGE\n"
        f"RIDGE Gi0/1 -- Gi0/0 DOCK Gi0/1 -- App {app}/24\n"
        f"RIDGE Gi0/2 -- Gi0/0 LIVE Gi0/1 -- NOW {live}/24 UDP 2055\n"
        f"RIDGE Gi0/3 -- Gi0/0 ARCH Gi0/1 -- HISTORY {archive}/24 UDP {archive_port}\n"
        f"Links in order ({wire}.x/30) .1-.2, .5-.6, .9-.10, .13-.14. LAN gateways end in .1.\n"
        f"Loopback0 /32 and ACL sequence   INLET {inlet} (10)   DOCK {dock} (20)\n"
        "Edge routers use a default. Transit requires exact static LAN routes via next-hop IPs.\n"
        f"One-way UDP test, {records + 1} bursts of 10 packets on one tuple. {records} bursts "
        "have aged out. One remains active. Templates are warm. Each expired record gets its "
        "own datagram. Counters cover this run only."
    )
    faults = (
        Fault("INLET", ("interface GigabitEthernet0/0",), "ip flow monitor ORDERS input", "",
              "Die Definition des Monitors allein erfasst keine Pakete. Ohne Bindung am Eingang "
              "bleiben Cache und beide Exporte leer."),
        Fault("DOCK", ("flow exporter NOW",), "source Loopback0", "source GigabitEthernet0/0",
              "NOW sendet mit der Transitadresse. Selbst erfolgreiche UDP-Ausgaben am Exporter "
              "belegen keine Zustellung durch den Quellfilter."),
        Fault("RIDGE", (), f"ip route {net}.40.0 255.255.255.0 {wire}.14", "",
              "Beide Exporte zum Archiv brauchen denselben Weg über RIDGE. Ohne passende Route "
              "erreichen diese Datagramme den Filter am Archiv gar nicht."),
        Fault("LIVE", ("ip access-list extended FEEDS",),
              f"10 permit udp host {inlet} host {live} eq 2055", "",
              "Die Freigabe am Live-Eingang muss die Loopback-Adresse von INLET, das Einzelziel "
              "und den UDP-Zielport treffen. Sonst greift der abschließende Deny."),
        Fault("ARCH", ("ip access-list extended FEEDS",),
              f"20 permit udp host {dock} host {archive} eq {archive_port}", "",
              "Der Archivfilter lässt ohne die zweite Freigabe keine Berichte von DOCK durch. "
              "Die Sequenz muss vor dem abschließenden Deny liegen."),
    )
    broken = frozenset(rng.sample(range(len(faults)), rng.choice((2, 3))))

    def counts(bad):
        # Local cache → directed exports → transit lookup → collector ingress ACL.
        first = 0 if 0 in bad else records
        last = records
        to_archive = 0 if 2 in bad else first + last
        accepted = (
            0 if 3 in bad else first, 0 if 1 in bad else last,
            0 if 2 in bad else first, 0 if 2 in bad or 4 in bad else last,
        )
        return first, last, to_archive, accepted

    def views(bad):
        first, last, to_archive, accepted = counts(bad)

        def line(index):
            return _select(faults, bad, index)

        def port(number, ip, *options, lan=False):
            mask = "255.255.255.0" if lan else "255.255.255.252"
            return _block(f"interface GigabitEthernet0/{number}", f"ip address {ip} {mask}", *options)

        def exporter(name, target, udp, source):
            return _block(f"flow exporter {name}", f"destination {target}", source,
                          f"transport udp {udp}", "export-protocol netflow-v9")

        def meter(host, loopback, gi0, gi1, via, aged, attach, source):
            left = host == "INLET"
            segment = f"{net}.10" if left else f"{net}.20"
            output = {
                "show running-config": _config(host,
                    _block("flow record ORDER-V4", "match ipv4 source address", "match ipv4 destination address",
                           "match ipv4 protocol", "match transport source-port", "match transport destination-port",
                           "collect counter packets long", "collect counter bytes long"),
                    exporter("NOW", live, 2055, source),
                    exporter("HISTORY", archive, archive_port, "source Loopback0"),
                    _block("flow monitor ORDERS", "record ORDER-V4", "exporter NOW", "exporter HISTORY",
                           "cache timeout inactive 15"),
                    _block("interface Loopback0", f"ip address {loopback} 255.255.255.255"),
                    port(0, gi0, attach, lan=left), port(1, gi1, lan=not left),
                    f"ip route 0.0.0.0 0.0.0.0 {via}"),
                "show ip interface brief": _brief(("GigabitEthernet0/0", gi0, "up"),
                                                  ("GigabitEthernet0/1", gi1, "up"),
                                                  ("Loopback0", loopback, "up")),
                "show ip route": _route_table(
                    f"C    {loopback}/32 is directly connected, Loopback0",
                    f"C    {segment}.0/24 is directly connected, GigabitEthernet0/{0 if left else 1}",
                    f"C    {wire}.{0 if left else 4}/30 is directly connected, GigabitEthernet0/{1 if left else 0}",
                    f"S*   0.0.0.0/0 [1/0] via {via}"),
                "show flow interface": ("Interface GigabitEthernet0/0\n  FNF: monitor ORDERS\n"
                                        "       Direction: Input" if attach else "No interfaces configured"),
                "show flow monitor ORDERS statistics": (
                    f"Cache type: Normal\nCurrent entries: {int(bool(attach))}\n"
                    f"Flows added: {aged + int(bool(attach))}\nFlows aged: {aged}\n  Inactive timeout: {aged}"),
                "show flow monitor ORDERS cache": (
                    "IPV4 SRC ADDR    IPV4 DST ADDR    PROT  SRC PORT  DST PORT  PKTS\n"
                    f"{client:<17}{app:<17}17    51001     6000      10" if attach else "Cache is empty"),
            }
            for name, addr, udp, src in (("NOW", live, 2055, loopback if source == "source Loopback0" else gi0),
                                         ("HISTORY", archive, archive_port, loopback)):
                output[f"show flow exporter {name}"] = (
                    f"Flow Exporter {name}:\n  Export protocol: NetFlow Version 9\n"
                    f"  Destination IP address: {addr}\n  Source IP address: {src}\n"
                    f"  Transport Protocol: UDP\n  Destination Port: {udp}")
                output[f"show flow exporter {name} statistics"] = (
                    f"Flow Exporter {name}:\n  Packet send statistics\n    Successfully sent: {aged}\n"
                    f"  Client: Flow Monitor ORDERS\n    Records added: {aged}\n    Records sent: {aged}")
            return output

        def receiver(host, peer, subnet, ace1, ace2, received, hits):
            def ace(text, count):
                return f"\n    {text} ({count} matches)" if text else ""

            drop = "30 deny ip any any"
            lan = f"{net}.{subnet}.1"
            return {
                "show running-config": _config(host,
                    _block("ip access-list extended FEEDS", ace1, ace2, drop),
                    port(0, f"{wire}.{peer}", "ip access-group FEEDS in"), port(1, lan, lan=True),
                    f"ip route 0.0.0.0 0.0.0.0 {wire}.{peer-1}"),
                "show ip interface brief": _brief(("GigabitEthernet0/0", f"{wire}.{peer}", "up"),
                                                  ("GigabitEthernet0/1", lan, "up")),
                "show ip route": _route_table(
                    f"C    {wire}.{peer-2}/30 is directly connected, GigabitEthernet0/0",
                    f"C    {net}.{subnet}.0/24 is directly connected, GigabitEthernet0/1",
                    f"S*   0.0.0.0/0 [1/0] via {wire}.{peer-1}"),
                "show ip access-lists": ("Extended IP access list FEEDS" +
                                         ace(ace1, hits[0]) + ace(ace2, hits[1]) + ace(drop, received - sum(hits))),
                "show ip interface GigabitEthernet0/0": (
                    "GigabitEthernet0/0 is up, line protocol is up\n"
                    f"  Internet address is {wire}.{peer}/30\n  Outgoing access list is not set\n"
                    "  Inbound access list is FEEDS"),
            }

        routes = ((10, 1), (20, 6), (30, 10), (40, 14))
        forwarded = 10 * (records + 1) + first + last + to_archive
        return {
            "INLET": meter("INLET", inlet, f"{net}.10.1", f"{wire}.1", f"{wire}.2",
                           first, line(0), "source Loopback0"),
            "RIDGE": {
                "show running-config": _config("RIDGE",
                    *(port(i, f"{wire}.{4*i+1 if i else 2}", "no ip unreachables") for i in range(4)),
                    *(f"ip route {net}.{n}.0 255.255.255.0 {wire}.{hop}" for n, hop in routes[:-1]), line(2)),
                "show ip interface brief": _brief(
                    *((f"GigabitEthernet0/{i}", f"{wire}.{4*i+1 if i else 2}", "up") for i in range(4))),
                "show ip route": _route_table("Gateway of last resort is not set",
                    *(f"C    {wire}.{4*i}/30 is directly connected, GigabitEthernet0/{i}" for i in range(4)),
                    *(f"S    {net}.{n}.0/24 [1/0] via {wire}.{hop}" for n, hop in routes if n != 40 or 2 not in bad)),
                "show ip traffic": (
                    f"IP statistics:\n  Sent: 0 generated, {forwarded} forwarded\n"
                    f"  Drop: 0 encapsulation failed, {first + last - to_archive} no route"),
            },
            "DOCK": meter("DOCK", dock, f"{wire}.6", f"{net}.20.1", f"{wire}.5",
                          last, "ip flow monitor ORDERS input", line(1)),
            "LIVE": receiver("LIVE", 10, 30, line(3), f"20 permit udp host {dock} host {live} eq 2055",
                             first + last, accepted[:2]),
            "ARCH": receiver("ARCH", 14, 40, f"10 permit udp host {inlet} host {archive} eq {archive_port}",
                             line(4), to_archive, accepted[2:]),
        }

    def probes(bad):
        accepted = counts(bad)[-1]
        feeds = (("NOW", inlet), ("NOW", dock), ("HISTORY", inlet), ("HISTORY", dock))
        total = 10 * (records + 1)
        return (
            Probe(f"UDP orders at {app} (expect {total} packets)", f"{total} packets", True),
            *(Probe(f"{name} from {addr} (expect {records} records)", f"{n} records", n == records)
              for (name, addr), n in zip(feeds, accepted)),
        )

    return Incident(mission, topology, faults, broken, views, probes)
