"""Use the embedded endpoint code and binary v9 datagrams, without contacting any lab."""
import socket
import struct
import unittest
from unittest.mock import patch

import incident_cml_flow as flow
import incident_flow_endpoint as guest
from sprint_incident import draw


def packet(count, *sets, domain=1):
    head = struct.pack("!HHIIII", 9, count, 10, 20, 30, domain)
    return head + b"".join(struct.pack("!HH", kind, len(data)+4) + data for kind, data in sets)


def template():
    fields = ((8, 4), (12, 4), (7, 2), (11, 2), (4, 1), (2, 8), (1, 8))
    return 0, struct.pack("!HH", 301, len(fields)) + b"".join(struct.pack("!HH", *f) for f in fields)


def record(src, dst, port, packets, octets, protocol=17, target=6000):
    return struct.pack("!4s4sHHBQQ", socket.inet_aton(src), socket.inet_aton(dst),
                       port, target, protocol, packets, octets)


def data(*rows):
    body = b"".join(rows)
    return 301, body + bytes(-len(body) % 4)


class Bench:
    """Deliver CLIENT writes to their actual destinations. Emulate only the IOS hops."""
    def __init__(self, case):
        self.case = case
        self.endpoints = {}
        self.inputs = []
        self.drops = {"LIVE": 0, "ARCH": 0}
        self.leak = self.freeze = False
        for name, (_, _, script) in flow.layout(case)[2].items():
            env = {"__name__": "probe"}
            exec(compile(script, "probe.py", "exec"), env)
            self.endpoints[name] = env["Endpoint"](env["ROLE"], env["NET"], env["PORT"])
        self.configure(case.broken)

    def configure(self, broken):
        self.ios = {name: v["show running-config"] for name, v in self.case.views(broken).items()}

    def run(self, host, command):
        assert command == "show ip access-lists FEEDS"
        count = self.drops[host] if not self.freeze else 23
        return (f"{host}#{command}\r\nExtended IP access list FEEDS\r\n"
                f"    30 deny ip any any ({count} matches)\r\n{host}#")

    def send(self, source, payload, target):
        client = self.endpoints["CLIENT"]
        name, = [name for name, addr in client.targets.items() if addr == target]
        if name == "APP":
            self.endpoints[name].receive(payload, source)
            if payload != b"warm":
                self.inputs.append((source, payload))
        elif "ip route " + target[0].rsplit(".", 1)[0] + ".0 " in self.ios["RIDGE"]:
            self.drops[flow.EDGES[name]] += 1
            if self.leak:
                self.endpoints[name].receive(payload, source)

    def export(self):
        client = self.endpoints["CLIENT"]
        src, sport = self.inputs[0][0]
        total = sum(len(p) + 28 for _, p in self.inputs)
        row = record(src, client.targets["APP"][0], sport, len(self.inputs), total)
        for name, edge in flow.EDGES.items():
            ip, port = client.targets[name]
            if "ip route " + ip.rsplit(".", 1)[0] + ".0 " not in self.ios["RIDGE"]:
                continue
            for host, lo in zip(("INLET", "DOCK"), client.exporters):
                cfg = self.ios[host]
                if "ip flow monitor ORDERS input" not in cfg:
                    continue
                block = cfg.split("flow exporter " + name + "\n")[1].split("\n!")[0]
                source = lo if "source Loopback0" in block else src.split(".10.")[0] + ".0.6"
                if f"permit udp host {source} host {ip} eq {port}" in self.ios[edge]:
                    self.endpoints[name].receive(packet(2, template(), data(row)), (source, 55555))
                else:
                    self.drops[edge] += 1

    def shell(self, host, command):
        python, path, action, token, *args = command.split()
        assert (python, path) == ("python3", "/opt/probe.py")
        endpoint = self.endpoints[host]
        if action == "warm":
            self.inputs.clear()
        with patch("socket.socket") as make:
            sock = make.return_value.__enter__.return_value
            sock.sendto.side_effect = lambda p, t: self.send(sock.bind.call_args.args[0], p, t)
            result = endpoint.command(" ".join([action, token, *args]))
        if action == "send":
            self.export()
        return f"{endpoint.label} {action} {token} {result}\n"


class LiveFlowTests(unittest.TestCase):
    def setUp(self):
        delay = patch("time.sleep")
        delay.start()
        self.addCleanup(delay.stop)

    def test_seeded_failures_partial_repairs_and_fresh_second_pass(self):
        for seed in (99732, 0, 1):
            case = draw("T05", seed)
            dev = Bench(case)
            seen = set()
            for bad in (case.broken, *(frozenset([i]) for i in range(5)), frozenset(), frozenset()):
                with self.subTest(seed=seed, broken=bad):
                    dev.configure(bad)
                    scores = flow.verify(case, dev)
                    self.assertEqual(len(scores), 7, scores)
                    probes = [v for k, v in scores.items() if "FEEDS" not in k]
                    self.assertEqual(probes, [p.ok for p in case.probes(bad)])
                    self.assertEqual(all(scores.values()), not bad)
                    self.assertEqual(len(dev.inputs), 10)
                    ports = {peer[1] for peer, _ in dev.inputs}
                    self.assertEqual(len(ports), 1)
                    self.assertFalse(ports & seen)
                    seen.update(ports)

    def test_negative_controls_require_both_drop_evidence_and_no_delivery(self):
        for fail in ("freeze", "leak"):
            case = draw("T05", 3)
            dev = Bench(case)
            dev.configure(frozenset())
            setattr(dev, fail, True)
            scores = flow.verify(case, dev)
            self.assertEqual([v for k, v in scores.items() if "FEEDS" in k], [False, False])
            self.assertTrue(all(v for k, v in scores.items() if "FEEDS" not in k))

    def test_no_pass_on_stale_shell_output_missing_acl_or_dead_listener(self):
        case = draw("T05", 2)
        dev = Bench(case)
        dev.configure(frozenset())
        for method, result in (("run", "% Invalid input"), ("shell", "APP check old 10 0"), ("shell", "")):
            with patch.object(dev, method, return_value=result):
                self.assertIn(False, flow.verify(case, dev).values())
        with patch.object(dev, "shell", side_effect=TimeoutError()):
            self.assertIn(False, flow.verify(case, dev).values())

    def test_app_demands_each_nonce_and_packet_index_exactly_once(self):
        app = guest.Endpoint("APP", "10.100", 2056)
        token = "a" * 16
        for indices in (range(10), [0] * 10, range(9), range(11)):
            app.command(f"arm {token} 20123")
            for i in indices:
                app.receive(guest.order(token, i), (app.client, 20123))
            self.assertEqual(app.command("check " + token) == "10 0", indices == range(10))
        app.command(f"arm {token} 20123")
        for i in range(10):
            app.receive(guest.order("b" * 16, i), (app.client, 20123))
        self.assertEqual(app.command("check " + token), "10 10")

    def test_template_scope_aging_tuple_counts_duplicates_and_padding(self):
        c = guest.Endpoint("NOW", "10.100", 2056)
        token = "0" * 16
        c.command(f"arm {token} 20123")
        a, b = [(ip, 1111) for ip in c.exporters]

        def row(*args):
            return record(c.client, "10.100.20.22", *args)

        ok = row(20123, 10, 920)
        old = row(20122, 10, 920)
        c.receive(packet(1, template()), a)
        for payload, peer in (
                (packet(1, data(ok)), b), (packet(1, data(ok), domain=2), a),
                (packet(1, data(old)), a), (packet(1, data(row(20123, 10, 920, 6))), a),
                (packet(1, data(row(20123, 10, 920, 17, 6001))), a),
                (packet(2, template(), data(ok)), ("10.100.0.6", 1111)),
                (packet(1, data(ok))[:-1], a), (packet(2, data(ok)), a),
                (packet(1, data(ok))[:-1] + b"X", a), (b"\x00\x05" + packet(1, data(ok))[2:], a)):
            c.receive(payload, peer)
        self.assertEqual(c.feeds, [0, 0])
        c.receive(packet(2, data(old, ok)), a)
        self.assertEqual(c.feeds, [1, 0])
        c.receive(packet(1, data(ok)), a)
        self.assertEqual(c.feeds, [-1, 0])
        c.command(f"arm {token} 20123")
        c.receive(packet(1, data(ok)), a)
        self.assertEqual(c.feeds, [0, 0])
        c.receive(packet(2, template(), data(row(20123, 11, 920))), a)
        c.receive(packet(2, template(), data(row(20123, 10, 921))), b)
        self.assertEqual(c.feeds, [-1, -1])


if __name__ == "__main__":
    unittest.main()
