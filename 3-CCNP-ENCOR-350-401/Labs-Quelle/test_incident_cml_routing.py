"""Console transcripts for the isolated IOSv routing acceptance tests."""
import re
import unittest
from unittest.mock import Mock, patch

import incident_cml_routing as routing
from sprint_incident import draw


def echo(ip, count=5):
    return (f"Sending 5, 100-byte ICMP Echos to {ip}, timeout is 1 seconds:\n"
            f"Success rate is {20*count} percent ({count}/5)")


class Console:
    """Produce command echoes, IOS route displays and a real cut/recovery sequence."""

    def __init__(self, key, seed=123):
        self.case = draw(key, seed)
        self.campus = key == "T01"
        self.normal = self.case.views(frozenset())
        self.split = self.case.views(frozenset({3})) if self.campus else {}
        self.down = set()
        self.changes = []
        self.queries = []
        self.edit = lambda h, c, text: text
        if not self.campus:
            self.preferred = re.search(r"prefer (\w+) over", self.case.topology)[1]
            self.pref = re.search(r"set local-preference (\d+)", self.normal["OFFICE"]["show running-config"])[1]
            self.asn = dict(re.findall(r"(\w+) AS (\d+)", self.case.topology))
            self.paths = {}
            for site in ("OFFICE", "PLANT"):
                peers = re.findall(r"neighbor ([\d.]+) remote-as", self.normal[site]["show running-config"])
                self.paths[site] = dict(zip(("WEST", "EAST"), peers))

    def config(self, host, lines):
        parent, op = lines
        port = parent.split()[1]
        self.changes.append((host, port, op))
        if op == "shutdown":
            self.down.add((host, port))
        elif op == "no shutdown":
            self.down.remove((host, port))
        else:
            raise AssertionError(op)
        return host + "#"

    def run(self, host, cmd):
        self.queries.append((host, cmd, len(self.down)))
        output = self.edit(host, cmd, self._response(host, cmd))
        return f"{host}#{cmd}\n{output}\n{host}#".replace("\n", "\r\n")

    def _response(self, host, cmd):
        port = cmd.split()[-1]
        if cmd.startswith("show interfaces "):
            if (host, port) in self.down:
                return port + " is administratively down, line protocol is down"
            return port + " is up, line protocol is up (connected)"
        if cmd.startswith("show running-config interface "):
            block = self.normal[host]["show running-config"].split("interface " + port + "\n")[1]
            return f"Current configuration : 142 bytes\n!\ninterface {port}\n" + block.split("!")[0] + "end"
        if cmd.startswith("ping "):
            ip = cmd.split()[1]
            left = host in ("PC-QUAY", "PC-YARD", "PC-CTRL")
            across = left != (int(ip.split(".")[2]) <= 30)
            return echo(ip, 0 if self.campus and self.down and across else 5)
        if self.campus:
            if cmd == "show ip ospf interface GigabitEthernet0/0":
                return self.normal[host]["show ip ospf interface"].split("GigabitEthernet0/1 is")[0]
            if self.down:
                # With both ends shut the former transit /30 disappears as well.
                return "\n".join(line for line in self.split[host][cmd].splitlines()
                                 if ".254.8/30" not in line)
            return self.normal[host][cmd]
        if cmd.startswith("show ip bgp neighbors "):
            return self.normal[host][cmd]
        peers = {provider: ip for provider, ip in self.paths[host].items()
                 if (host, "GigabitEthernet0/" + ("1" if provider == "WEST" else "2")) not in self.down}
        best = self.preferred if self.preferred in peers else next(iter(peers))
        if cmd == "show ip route":
            return self.normal[host][cmd].replace(self.paths[host][self.preferred], peers[best])
        remote = "PLANT" if host == "OFFICE" else "OFFICE"
        network = re.search(r" network ([\d.]+) mask", self.normal[remote]["show running-config"])[1]
        if cmd != f"show ip bgp {network} 255.255.255.0":
            raise AssertionError(cmd)
        index = list(peers).index(best) + 1
        rows = [f"BGP routing table entry for {network}/24, version 9",
                f"Paths: ({len(peers)} available, best #{index}, table default)",
                "  Not advertised to any peer"]
        for provider, addr in peers.items():
            lp = self.pref if provider == self.preferred else 100
            marker = ", best" if provider == best else ""
            rows.extend([f"  {self.asn[provider]} {self.asn[remote]}",
                         f"    {addr} from {addr} (10.206.254.2)",
                         f"      Origin IGP, localpref {lp}, valid, external{marker}"])
        return "\n".join(rows)


class WiringAndTraffic(unittest.TestCase):
    def test_seeded_ports_and_static_gateways(self):
        for seed in range(25):
            for key, sites, routers in (("T01", 5, 5), ("T04", 2, 4)):
                case = draw(key, seed)
                config = routing.endpoints(case)
                positions, links, guests = routing.layout(case)
                self.assertEqual(len(config), sites)
                self.assertEqual(len(positions), sites + routers)
                self.assertEqual(len(links), sites + 4)
                self.assertEqual(set(positions), set(config) | set(case.views(case.broken)))
                self.assertEqual(guests, {})
                self.assertEqual(len({edge[i:i+2] for edge in links for i in (0, 2)}), 2 * len(links))
                for site, gateway, end in re.findall(r"(\w+) Gi0/0 ([\d.]+)/24 +host ([\d.]+)", case.topology):
                    pc = "PC-" + site
                    self.assertIn(f"hostname {pc}\n", config[pc])
                    self.assertIn(f"ip address {end} 255.255.255.0", config[pc])
                    self.assertIn(f"ip route 0.0.0.0 0.0.0.0 {gateway}\n", config[pc])
                    self.assertIn({site, pc}, [{a, b} for a, ia, b, ib in links if ia == ib == "Gi0/0"])

    def test_ping_rejects_stale_or_ambiguous_evidence(self):
        ip = "10.8.9.11"
        dev = Mock()
        dev.run.side_effect = [echo(ip, 4), echo(ip)]
        self.assertTrue(routing.ping(dev, "PC-A", ip))
        dev.run.side_effect = None
        for reply in ("", echo(ip, 3), echo(ip) + "\n" + echo(ip), echo("10.8.9.110"),
                      echo(ip) + "\n% Invalid input", "Success rate is 100 percent (5/5)"):
            dev.run.return_value = reply
            self.assertFalse(routing.ping(dev, "PC-A", ip))
            self.assertFalse(routing.ping(dev, "PC-A", ip, reachable=False))
        dev.run.return_value = echo(ip, 0)
        self.assertTrue(routing.ping(dev, "PC-A", ip, reachable=False))

    def test_poll_requires_state_and_has_deadline(self):
        with patch.object(routing.time, "sleep") as pause:
            self.assertTrue(routing.wait_for(Mock(side_effect=[False, True])))
            pause.assert_called_once()
            self.assertFalse(routing.wait_for(lambda: False, 0))


class Acceptance(unittest.TestCase):
    def setUp(self):
        once = patch.object(routing, "wait_for", lambda check, seconds: check())
        once.start()
        self.addCleanup(once.stop)

    def passed(self, dev):
        results = routing.verify(dev.case, dev)
        self.assertTrue(results)
        self.assertTrue(all(isinstance(ok, bool) for ok in results.values()))
        self.assertFalse(dev.down)
        return all(results.values())

    def test_full_campus_and_partition(self):
        dev = Console("T01")
        self.assertTrue(self.passed(dev))
        self.assertEqual(dev.changes, [
            ("CTRL", "GigabitEthernet0/2", "shutdown"), ("HALL", "GigabitEthernet0/1", "shutdown"),
            ("HALL", "GigabitEthernet0/1", "no shutdown"), ("CTRL", "GigabitEthernet0/2", "no shutdown")])
        sources = {host for host, cmd, n in dev.queries if cmd.startswith("ping ") and n == 0}
        self.assertEqual(sources, set(routing.endpoints(dev.case)))
        self.assertIn(("PC-QUAY", "ping 10.85.40.11 repeat 5 timeout 1", 2), dev.queries)

    def test_campus_missing_or_wrong_evidence_suppresses_changes(self):
        for before, after in (("FULL/", "INIT/"), ("110/41", "110/42"),
                              ("Passive interface", "active"), ("10.85.254.2,", "10.85.254.99,"),
                              ("100 percent (5/5)", "0 percent (0/5)")):
            with self.subTest(before=before):
                dev = Console("T01")
                dev.edit = lambda host, cmd, text: text.replace(before, after)
                self.assertFalse(self.passed(dev))
                self.assertFalse(dev.changes)

    def test_impossible_success_across_ospf_cut_fails(self):
        dev = Console("T01")
        dev.edit = lambda h, c, text: text.replace("0 percent (0/5)", "100 percent (5/5)")
        self.assertFalse(self.passed(dev))

    def test_both_provider_orders_and_two_independent_cuts(self):
        for seed in (0, 1, 2, 123):
            dev = Console("T04", seed)
            self.assertTrue(self.passed(dev))
            self.assertEqual(len(dev.changes), 8)
            self.assertEqual({(h, p) for h, p, op in dev.changes if op == "shutdown"},
                             {(h, "GigabitEthernet0/" + i) for h in ("PLANT", "OFFICE") for i in ("1", "2")})
            probes = [(h, c) for h, c, n in dev.queries if c.startswith("ping ") and n == 2]
            self.assertEqual([h for h, _ in probes], ["PC-OFFICE", "PC-PLANT"] * 2)

    def test_asymmetric_wrong_or_leaking_bgp_does_not_pass(self):
        for before, after in (("localpref 220", "localpref 180"), ("64796 64526", "64796 64527"),
                              ("external, best", "external"), ("best #1", "best #2"),
                              ("20/0", "110/0"), ("prefixes 1", "prefixes 2"),
                              ("0.0.0.0 ", "10.206.254.9 "), ("10.206.20.0/24", "10.206.10.0/24")):
            with self.subTest(before=before):
                dev = Console("T04")
                dev.edit = lambda h, c, text: text.replace(before, after) if h == "PLANT" else text
                self.assertFalse(self.passed(dev))
                self.assertFalse(dev.changes)

    def test_one_way_standby_failure_despite_good_normal_routes(self):
        dev = Console("T04")
        dev.edit = lambda h, c, text: (echo(c.split()[1], 0) if h == "PC-PLANT"
                                       and ("PLANT", "GigabitEthernet0/1") in dev.down else text)
        self.assertFalse(self.passed(dev))
        self.assertEqual(len(dev.changes), 8)

    def test_preexisting_shutdown_or_incomplete_capture_never_changed(self):
        for replacement in (" shutdown\nend", "", "% Invalid command\nend"):
            dev = Console("T04")
            dev.edit = lambda h, c, text: (text.replace("end", replacement) if h == "PLANT"
                                           and c.startswith("show running-config") else text)
            self.assertFalse(self.passed(dev))
            self.assertFalse(dev.changes)

    def test_second_write_interrupted_after_effect_restores_both(self):
        dev = Console("T04")
        original = dev.config

        def interrupted(host, lines):
            original(host, lines)
            if len(dev.changes) == 2:
                raise KeyboardInterrupt

        dev.config = interrupted
        with self.assertRaises(KeyboardInterrupt):
            routing.verify(dev.case, dev)
        self.assertEqual(len(dev.changes), 4)
        self.assertFalse(dev.down)
        self.assertEqual(len([c for _, c, _ in dev.queries if c.startswith("ping ")]), 4)

    def test_lost_recovery_prevents_second_outage(self):
        dev = Console("T04")
        dev.edit = lambda h, c, text: "" if len(dev.changes) == 4 and c == "show ip route" else text
        self.assertFalse(self.passed(dev))
        self.assertEqual(len(dev.changes), 4)


if __name__ == "__main__":
    unittest.main()
