"""Use the generated T03 guests for the console protocol and real loopback I/O."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
import re
import secrets
import socket
import unittest
from unittest.mock import patch

from incident_cml_security import layout, verify
from sprint_incident import draw


def _guest(source):
    env = {"__name__": "probe"}
    exec(compile(source, "/opt/probe.py", "exec"), env)
    return env


class Lab:
    """Run the actual guest commands with a controlled forwarding plane."""
    def __init__(self, case, bad=()):
        _, links, guests = layout(case)
        self.leaf = {dst: src for src, _, dst, port in links if port == "ens2"}
        self.views = case.views(frozenset(bad))
        self.nodes = {name: _guest(script) for name, (_, _, script) in guests.items()}
        self.last = {name: {} for name in guests}
        self.packets, self.deny = Counter(), Counter()
        self.tokens = []
        for name, node in self.nodes.items():
            node["_count"] = lambda proto, direction, host=name: self.packets[host, proto, direction]
            node["_exchange"] = self.transfer

    def run(self, host, cmd):
        output = self.views[host]["show ip access-lists"]
        if cmd != "show ip access-lists " + output.splitlines()[0].split()[-1]:
            raise AssertionError(cmd)
        count = self.deny[host]
        hits = f" ({count} {'match' if count == 1 else 'matches'})" if count else ""
        output = re.sub(r"deny ip any any .*", "deny ip any any" + hits, output)
        return f"{host}#{cmd}\r\n{output}\r\n{host}#"

    def shell(self, host, cmd):
        self_command = "python3 /opt/probe.py "
        if not cmd.startswith(self_command):
            raise AssertionError(cmd)
        node = self.nodes[host]
        listeners = {(f[2], f[4]) for f in node["FLOWS"].values() if f[1] == host}
        return node["_command"](cmd[len(self_command):].encode(), "abc012def345", listeners, self.last[host])

    def allowed(self, src, dst, proto, dport, reply=False):
        # T03 uses exactly one permit per protocol/application and one final deny.
        config = self.views[self.leaf[src]]["show running-config"]
        if "ip access-group" not in config:
            return True
        ip = self.nodes[dst]["ADDRESSES"][dst]
        rules = [line for line in config.splitlines() if f"permit {proto} " in line]
        if src.endswith("-PC"):
            return any(line.endswith(f"host {ip} eq {dport}") for line in rules)
        if src == "APP":
            return reply and any("0.0.1.255" in line or ip.rsplit(".", 1)[0] + ".0 " in line
                                 for line in rules)
        return any(line.endswith("eq 53" if dport == 53 else "range 49152 65535") for line in rules)

    def transfer(self, flow, token, listeners):
        src, dst, proto, _, port = flow
        self.tokens.append(token)
        self.packets[src, proto, "Out"] += 1
        if not self.allowed(src, dst, proto, port):
            self.deny[self.leaf[src]] += 1
            return "sent"
        self.packets[dst, proto, "In"] += 1
        if src.endswith("-PC") and self.allowed(dst, src, proto, 55000, reply=True):
            index, = [i for i, f in self.nodes[dst]["FLOWS"].items() if f == flow]
            self.last[dst][index] = token.decode()
            return "reply"
        # A SYN may have arrived without completing a handshake.
        return "sent"


class SecurityCML(unittest.TestCase):
    def test_seeded_wiring_and_guest_content(self):
        for seed in range(12):
            case = draw("T03", seed)
            positions, links, guests = layout(case)
            self.assertEqual(set(positions), set(guests) | set(case.views(case.broken)))
            self.assertEqual(len(positions), 9)
            self.assertEqual(len(links), 8)
            for line in case.topology.splitlines()[1:5]:
                leaf, lan, _, port, _, ip = line.split()
                self.assertIn(("HUB", port, leaf, "Gi0/1"), links)
                name, = [peer for src, p, peer, q in links if (src, p, q) == (leaf, "Gi0/0", "ens2")]
                address, gateway, script = guests[name]
                self.assertEqual((address, gateway), (ip + "/24", lan.split("/")[0]))
                self.assertNotIn("access-group", script)
                self.assertNotIn("permit ", script)
                self.assertNotIn("SOCK_RAW", script)

    def test_broken_and_repaired_paths_on_both_warehouses(self):
        faults = set()
        for seed in range(24):
            case = draw("T03", seed)
            faults.update(case.broken)
            # The grader only receives the work order, never the forwarding model.
            order = case._replace(probes=None, views=None, broken=frozenset())
            for bad in (case.broken, frozenset()):
                lab = Lab(case, bad)
                results = verify(order, lab)
                self.assertEqual(len(results), 12)
                self.assertEqual(len(lab.tokens), len(set(lab.tokens)))
                expected = {}
                for probe in case.probes(bad):
                    src, _, dst, kind = probe.label.split()[:4]
                    if ":" not in src:
                        expected[f"Antwort · {src}-PC → {dst[:-3]} · {kind}"] = probe.ok
                    elif "-GW" in src:
                        for pc in ("EAST-PC", "WEST-PC"):
                            target = "TCP/64043" if kind == "TCP" else "UDP/53"
                            expected[f"Gesperrt · {src.replace('-GW', '')} → {pc} · {target}"] = probe.ok
                    else:
                        svc, port = dst.split(":")
                        expected[f"Gesperrt · {src.split(':')[0]}-PC → {svc[:-3]} · TCP/{port}"] = probe.ok
                self.assertEqual(results, expected)
        self.assertEqual(faults, set(range(6)))

    def test_one_way_arrival_even_with_a_deny_hit_and_no_reply(self):
        case = draw("T03", 17)
        lab = Lab(case)
        transfer = lab.transfer

        def hidden_arrival(flow, token, listeners):
            status = transfer(flow, token, listeners)
            if status == "sent":
                lab.packets[flow[1], flow[2], "In"] += 1
            return status

        for node in lab.nodes.values():
            node["_exchange"] = hidden_arrival
        result = verify(case, lab)
        self.assertEqual(sum(result.values()), 4)
        self.assertFalse(any(v for k, v in result.items() if k.startswith("Gesperrt")))

    def test_missing_stale_or_ambiguous_measurements_do_not_score(self):
        case = draw("T03", 4)
        for error in ("timeout", "wrong address", "old token", "two snapshots", "restart",
                      "no change", "wrong ACL", "extra hits", "no packet"):
            with self.subTest(error=error):
                lab = Lab(case)
                run, shell = lab.run, lab.shell

                def ios(host, cmd):
                    if error == "no change":
                        lab.deny[host] = 4
                    if error == "extra hits":
                        lab.deny[host] += 1
                    raw = run(host, cmd)
                    return raw.replace("access list ", "access list BAD-") if error == "wrong ACL" else raw

                def console(host, cmd):
                    if error == "timeout":
                        raise TimeoutError
                    raw = shell(host, cmd)
                    if error == "wrong address":
                        return raw.replace("T3 ", "T3 127.0.0.1 ")
                    if error == "old token":
                        return raw.replace(cmd.split()[-1], "0000000000000000")
                    if error == "two snapshots":
                        return raw + "\n" + raw
                    if error == "restart" and " post " in cmd:
                        return raw.replace("abc012def345", "123456789abc")
                    if error == "no packet" and " send " in cmd:
                        return raw[:-1] + "0"
                    return raw

                lab.run, lab.shell = ios, console
                result = verify(case, lab)
                self.assertFalse(any(v for k, v in result.items() if k.startswith("Gesperrt")))
                if error in ("timeout", "wrong address", "old token", "two snapshots", "no packet"):
                    self.assertFalse(any(result.values()))

    def test_guest_linux_counters(self):
        guest = _guest(layout(draw("T03", 1))[2]["NS"][2])
        stats = ("Tcp: MaxConn InSegs OutSegs\nTcp: -1 123 567\n"
                 "Udp: InDatagrams NoPorts OutDatagrams\nUdp: 25 0 42\n")
        for name, expected in (("tcp", [123, 567]), ("udp", [25, 42])):
            with patch("builtins.open", side_effect=lambda *a, **k: StringIO(stats)):
                self.assertEqual([guest["_count"](name, direction) for direction in ("In", "Out")], expected)

    def test_live_guest_tcp_and_udp_challenges_only_on_loopback(self):
        guests = layout(draw("T03", 17))[2]
        for proto, dst in (("tcp", "APP"), ("udp", "NS")):
            with self.subTest(proto=proto), ThreadPoolExecutor(max_workers=1) as pool:
                src = "EAST-PC"
                client, service = (_guest(guests[name][2]) for name in (src, dst))
                client["ADDRESSES"] = service["ADDRESSES"] = {src: "127.0.0.1", dst: "127.0.0.1"}
                # Reserve both ports through the OS. Windows may exclude ranges
                # inside the simulated client's high-port interval.
                with service["_bound"](proto, 0) as listener, client["_bound"](proto, 0) as source:
                    sport = source.getsockname()[1]
                    client["_bound"] = lambda kind, number: source
                    client["_port"] = service["_port"] = lambda fixed, nonce: sport
                    port = listener.getsockname()[1]
                    if proto == "tcp":
                        listener.listen()
                    listener.settimeout(3)
                    token, last = secrets.token_hex(8).encode(), {}
                    flow = (src, dst, proto, 0, port)
                    service["FLOWS"] = {5: flow}
                    job = pool.submit(service["_request"], listener, (proto, port), last)
                    self.assertEqual(client["_exchange"](flow, token, {}), "reply")
                    job.result()
                    self.assertEqual(last, {5: token.decode()})


if __name__ == "__main__":
    unittest.main()
