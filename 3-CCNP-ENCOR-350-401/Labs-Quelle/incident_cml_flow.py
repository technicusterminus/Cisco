"""CML wiring and live, end-to-end checks for the T05 order path."""
from pathlib import Path
import re
import secrets
import time

from incident_flow_endpoint import ORDERS, DENIED
from traffic_checks import INCOMPLETE, acl


EDGES = {"NOW": "LIVE", "HISTORY": "ARCH"}


def _settings(case):
    net = re.search(r"Client (10\.\d+)\.10\.11/24", case.topology)[1]
    port = int(re.search(r"HISTORY [\d.]+/24 UDP (\d+)", case.topology)[1])
    return net, port


def layout(case):
    positions = {
        "CLIENT": (-480, 0), "INLET": (-240, 0), "RIDGE": (0, 0),
        "DOCK": (240, 0), "APP": (480, 0),
        "LIVE": (-160, 180), "NOW": (-400, 180),
        "ARCH": (160, 180), "HISTORY": (400, 180),
    }
    links = [
        ("INLET", "Gi0/0", "CLIENT", "ens2"),
        ("INLET", "Gi0/1", "RIDGE", "Gi0/0"),
        ("RIDGE", "Gi0/1", "DOCK", "Gi0/0"),
        ("DOCK", "Gi0/1", "APP", "ens2"),
        ("RIDGE", "Gi0/2", "LIVE", "Gi0/0"),
        ("LIVE", "Gi0/1", "NOW", "ens2"),
        ("RIDGE", "Gi0/3", "ARCH", "Gi0/0"),
        ("ARCH", "Gi0/1", "HISTORY", "ens2"),
    ]
    net, port = _settings(case)
    script = Path(__file__).with_name("incident_flow_endpoint.py").read_text(encoding="utf-8")
    guests = {}
    for role, address in (("CLIENT", "10.11"), ("APP", "20.22"),
                          ("NOW", "30.40"), ("HISTORY", "40.50")):
        ip = f"{net}.{address}"
        gateway = ip.rsplit(".", 1)[0] + ".1"
        guests[role] = (ip + "/24", gateway,
                        script.replace("# LAB_SETTINGS", f"ROLE, NET, PORT = {role!r}, {net!r}, {port}"))
    return positions, links, guests


def _drops(dev, edge):
    raw = dev.run(edge, "show ip access-lists FEEDS").replace("\r", "")
    if INCOMPLETE.search(raw):
        raise ValueError(f"{edge} · ACL-Ausgabe unvollständig")
    try:
        return acl(raw, "FEEDS", "deny ip any any")
    except ValueError as exc:
        raise ValueError(f"{edge} · FEEDS-Deny nicht eindeutig messbar") from exc


def verify(case, dev):
    """Compare the fresh order tuple at APP and on all four export paths."""
    net, archive_port = _settings(case)
    token = secrets.token_hex(8)

    def request(host, action, n=1, extra=""):
        command = f"python3 /opt/probe.py {action} {token}{extra}"
        reply = dev.shell(host, command).strip()
        header = f"{host} {net} {archive_port} {action} {token}"
        match = re.fullmatch(re.escape(header) + r" (-?\d{1,8})" * n, reply)
        if not match:
            raise ValueError(f"{host} · Keine gültige Antwort für die aktuelle Messung")
        return tuple(map(int, match.groups()))

    try:
        port, = request("CLIENT", "warm")
        if not 20000 <= port < 30000:
            raise ValueError("CLIENT · Ungültiger UDP-Quellport")
        for host in ("APP", *EDGES):
            if request(host, "arm", extra=f" {port}") != (port,):
                raise ValueError(f"{host} · Falscher UDP-Quellport")

        # The warm-up primes ARP and triggers v9 template transmission. Its
        # source port differs from the measured tuple, even on a second run.
        time.sleep(9)
        before = {edge: _drops(dev, edge) for edge in EDGES.values()}
        if request("CLIENT", "send") != (port,):
            raise ValueError("CLIENT · UDP-Versand nicht bestätigt")

        # IOSv ages inactive flows after 5 s and may batch exports. Never
        # clear a cache or accept exporter counters as proof of delivery.
        for delay in (7, 4, 4, 4):
            time.sleep(delay)
            samples = {host: request(host, "check", 3) for host in EDGES}
            if all(0 not in sample[:2] for sample in samples.values()):
                break
        delivered = request("APP", "check", 2) == (ORDERS, 0)
        scores = {f"APP · Alle {ORDERS} neuen UDP-Aufträge genau einmal empfangen": delivered}
        for host, edge in EDGES.items():
            inlet, dock, leaks = samples[host]
            for name, result in (("INLET", inlet), ("DOCK", dock)):
                scores[f"{host} · NetFlow v9 von {name} Lo0 mit richtigem Tupel und Zählern"] = result == 1
            delta = _drops(dev, edge) - before[edge]
            # Silence alone proves nothing. Demand both live reception and
            # a matching increase of the explicit deny counter on this edge.
            scores[f"{edge} · FEEDS sperrt {DENIED} direkte CLIENT-Pakete an {host}"] = (
                1 in (inlet, dock) and leaks == 0 and delta == DENIED)
        return scores
    except (ValueError, OSError) as exc:
        return {f"Messung unvollständig · {exc}": False}
