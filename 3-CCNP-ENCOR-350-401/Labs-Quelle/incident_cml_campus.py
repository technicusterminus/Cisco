"""T02: prove both tagged paths and each individual LACP survivor in CML."""
import re

from incident_cml_routing import _change, _read, _state, ping, wait_for


def layout(case):
    positions = dict(MILL=(0, 0), LINE=(210, 0), FAB=(460, 0), HUB=(710, 0), STORE=(940, 0))
    links = [("MILL", "Gi0/0", "LINE", "Gi1/0"),
             ("LINE", "Gi0/1", "FAB", "Gi0/1"), ("LINE", "Gi0/2", "FAB", "Gi0/2"),
             ("FAB", "Gi0/3", "HUB", "Gi0/1"), ("HUB", "Gi0/2", "STORE", "Gi0/0")]
    return positions, links, {}


def bundled(dev, host, members):
    text = _read(dev, host, "show etherchannel summary")
    lines = re.findall(r"^ *12 +(.+)$", text, re.M)
    if len(lines) != 1 or lines[0].split()[:2] != ["Po12(SU)", "LACP"]:
        return False
    states = re.findall(r"(Gi\d+/\d+)\((\w+)\)", lines[0])
    return (len(states) == len({port for port, _ in states})
            and all(port in ("Gi0/1", "Gi0/2") for port, _ in states)
            and sorted(port for port, flag in states if flag == "P") == sorted(members))


def trunks(dev, vlans):
    for host, names in (("LINE", ["Po12"]), ("FAB", ["Po12", "Gi0/3"]), ("HUB", ["Gi0/1"])):
        text = _read(dev, host, "show interfaces trunk")
        for heading in ("Vlans allowed on trunk", "Vlans in spanning tree forwarding state and not pruned"):
            blocks = re.findall(r"^Port[ \t]+" + heading + r" *\n((?:[ \t]*(?:Gi|Po)\S+[ \t]+\S+ *$(?:\n|$))+)",
                                text, re.M | re.I)
            if len(blocks) != 1:
                return False
            entries = sorted(row.split() for row in blocks[0].splitlines())
            if entries != sorted([name, vlans] for name in names):
                return False
    return True


def _enabled(dev, port):
    cfg = _read(dev, "FAB", "show running-config interface " + port)
    return (re.findall(r"^interface +(\S+) *$", cfg, re.M) == [port]
            and re.search(r"^ +channel-group 12 mode active *$", cfg, re.M) is not None
            and re.search(r"^end *$", cfg, re.M) is not None
            and not re.search(r"^\s*shutdown\b", cfg, re.M)
            and _state(dev, "FAB", port))


def verify(case, dev):
    prod, mgmt = re.search(r"production, VLAN (\d+).*?Management VLAN (\d+)", case.topology, re.S).groups()
    target = re.search(r"Lo0 ([\d.]+)/32", case.topology)[1]
    gateway = re.search(r"MILL Gi0/0 ([\d.]+\.)\d+/", case.topology)[1]+"1"
    members = ("Gi0/1", "Gi0/2")

    def intact(active=members):
        return (all(bundled(dev, h, active) for h in ("FAB", "LINE")) and
                trunks(dev, f"{prod},{mgmt}"))

    def service():
        return ping(dev, "MILL", target) and ping(dev, "LINE", target)

    results = {"Po12 · LACP und beide VLANs auf beiden Trunks": intact(),
               "MILL → Gateway": ping(dev, "MILL", gateway),
               "MILL → STORE": ping(dev, "MILL", target),
               "LINE → STORE": ping(dev, "LINE", target)}
    ports = [m.replace("Gi", "GigabitEthernet") for m in members]
    ready = all(results.values()) and all(_enabled(dev, port) for port in ports)
    for i, member in enumerate(members):
        port = ports[i]
        outage = "Produktion und Management ohne " + member
        recovery = "Wiederanlauf " + member
        results[outage] = results[recovery] = False
        if not ready or (i and not _enabled(dev, port)):
            ready = False
            continue
        try:
            _change(dev, "FAB", port, "shutdown")
            # The far end can take a full LACP timeout to release the lost member in CML.
            results[outage] = wait_for(lambda: _state(dev, "FAB", port, down=True)
                                       and intact([members[1-i]]) and service(), seconds=115)
        finally:
            _change(dev, "FAB", port, "no shutdown")
            ready = results[recovery] = wait_for(lambda: _state(dev, "FAB", port)
                                                 and intact() and service(), seconds=115)
    return results
