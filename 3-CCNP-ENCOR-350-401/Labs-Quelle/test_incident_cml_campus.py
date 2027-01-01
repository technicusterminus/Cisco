"""Replay IOSvL2 output for T02, including independent member failures."""
import re
import unittest
from unittest.mock import patch

import incident_cml_campus as campus
from sprint_incident import draw


class CampusConsole:
    def __init__(self, seed=99708, broken=()):
        self.case = draw("T02", seed)
        self.views = self.case.views(frozenset(broken))
        self.down = None
        self.writes = []
        self.pings = []
        self.edit = lambda h, c, t: t

    def config(self, host, lines):
        interface, action = lines
        port = interface.split()[1]
        self.writes.append((host, port, action))
        if host != "FAB" or port not in ("GigabitEthernet0/1", "GigabitEthernet0/2"):
            raise AssertionError((host, port))
        if action == "shutdown" and self.down is None:
            self.down = port
        elif action == "no shutdown" and self.down == port:
            self.down = None
        else:
            raise AssertionError((action, self.down))
        return "FAB#"

    def run(self, host, cmd):
        port = cmd.split()[-1]
        if cmd.startswith("show interfaces Gi"):
            status = ("administratively down, line protocol is down (disabled)" if self.down == port
                      else "up, line protocol is up (connected)")
            reply = f"{port} is {status}"
        elif cmd.startswith("show running-config interface "):
            block = self.views[host]["show running-config"].split("interface " + port + "\n")[1]
            reply = "!\ninterface " + port + "\n" + block.split("!")[0] + "end"
        elif cmd.startswith("ping "):
            target = cmd.split()[1]
            self.pings.append((self.down, host, target))
            reply = (f"Sending 5, 100-byte ICMP Echos to {target}, timeout is 1 seconds:\n"
                     "!!!!!\nSuccess rate is 100 percent (5/5), round-trip min/avg/max = 1/2/6 ms")
        else:
            reply = self.views[host][cmd]
            if cmd == "show etherchannel summary" and self.down:
                short = self.down.replace("GigabitEthernet", "Gi")
                reply = reply.replace(short + "(P)", short + ("(D)" if host == "FAB" else "(s)"))
            if cmd == "show interfaces trunk":
                reply = reply.replace("Port       Vlans in spanning", "\nPort       Vlans allowed and active "
                                      "in management domain\nPo12         1\n\nPort       Vlans in spanning")
        output = self.edit(host, cmd, reply)
        return f"{host}#{cmd}\n{output}\n{host}#".replace("\n", "\r\n")


class CampusAcceptance(unittest.TestCase):
    def setUp(self):
        poll = patch.object(campus, "wait_for", lambda check, seconds: check() or check())
        poll.start()
        self.addCleanup(poll.stop)

    def verify(self, dev):
        checks = campus.verify(dev.case, dev)
        self.assertIsNone(dev.down)
        self.assertEqual(len(checks), 8)
        self.assertTrue(all(isinstance(status, bool) for status in checks.values()))
        return checks

    def test_complete_run_uses_both_paths_and_preserves_service(self):
        for seed in (99708, 12, 55, 1024):
            dev = CampusConsole(seed)
            self.assertTrue(all(self.verify(dev).values()))
            target = re.search(r"Lo0 ([\d.]+)/32", dev.case.topology)[1]
            expected = []
            for i in (1, 2):
                port = "GigabitEthernet0/" + str(i)
                expected += [("FAB", port, "shutdown"), ("FAB", port, "no shutdown")]
                self.assertEqual([(h, t) for p, h, t in dev.pings if p == port],
                                 [("MILL", target), ("LINE", target)])
            self.assertEqual(dev.writes, expected)

    def test_physical_mapping_preserves_member_identity(self):
        nodes, links, guests = campus.layout(draw("T02", 9))
        self.assertEqual(set(nodes), {"LINE", "FAB", "HUB", "MILL", "STORE"})
        self.assertEqual(guests, {})
        self.assertIn(("MILL", "Gi0/0", "LINE", "Gi1/0"), links)
        for port in ("Gi0/1", "Gi0/2"):
            self.assertIn(("LINE", port, "FAB", port), links)

    def test_no_changes_with_incomplete_lacp_or_missing_vlan(self):
        for fault in (2, 3):
            dev = CampusConsole(broken=[fault])
            self.assertFalse(all(self.verify(dev).values()))
            self.assertFalse(dev.writes)

    def test_wrong_protocol_member_or_forwarding_list(self):
        for previous, replacement in (("LACP", "PAgP"), ("Po12(SU)", "Po12(SD)"),
                                      ("Gi0/2(P)", "Gi0/1(P)"), ("Gi0/2(P)", "Gi0/2(s)"),
                                      ("Gi0/2(P)", "Gi0/2(P) Gi0/3(P)")):
            dev = CampusConsole()
            dev.edit = lambda h, c, text: text.replace(previous, replacement) if h == "LINE" else text
            self.assertFalse(all(self.verify(dev).values()))
            self.assertFalse(dev.writes)
        for suffix in (",999", "\nPo12       999", "\n--More--"):
            dev = CampusConsole()
            dev.edit = lambda h, c, text: text + suffix if h == "FAB" and c == "show interfaces trunk" else text
            self.assertFalse(all(self.verify(dev).values()))
            self.assertFalse(dev.writes)

    def test_preexisting_shutdown_on_second_port_never_touched(self):
        dev = CampusConsole()
        dev.edit = lambda h, c, t: (t.replace("end", " shutdown\nend")
                                    if c == "show running-config interface GigabitEthernet0/2" else t)
        self.assertFalse(all(self.verify(dev).values()))
        self.assertFalse(dev.writes)

    def test_far_end_must_release_failed_member(self):
        dev = CampusConsole()

        def delayed(host, cmd, text):
            if host == "LINE" and dev.down and cmd == "show etherchannel summary":
                return text.replace("(s)", "(P)")
            return text

        dev.edit = delayed
        results = self.verify(dev)
        self.assertFalse(results["Produktion und Management ohne Gi0/1"])
        self.assertFalse(results["Produktion und Management ohne Gi0/2"])
        self.assertTrue(results["Wiederanlauf Gi0/2"])

    def test_management_failure_during_one_cut(self):
        dev = CampusConsole()
        dev.edit = lambda h, c, t: (t.replace("100 percent (5/5)", "0 percent (0/5)")
                                    if h == "LINE" and c.startswith("ping ")
                                    and dev.down == "GigabitEthernet0/1" else t)
        results = self.verify(dev)
        self.assertFalse(results["Produktion und Management ohne Gi0/1"])
        self.assertTrue(results["Produktion und Management ohne Gi0/2"])

    def test_no_second_outage_when_recovery_evidence_missing(self):
        dev = CampusConsole()
        dev.edit = lambda h, c, t: "" if len(dev.writes) == 2 and c == "show etherchannel summary" else t
        results = self.verify(dev)
        self.assertFalse(results["Wiederanlauf Gi0/1"])
        self.assertFalse(results["Produktion und Management ohne Gi0/2"])
        self.assertEqual(len(dev.writes), 2)

    def test_interrupted_measurement_still_restores_and_verifies(self):
        dev = CampusConsole()

        def interrupt(host, cmd, text):
            if dev.down and cmd.startswith("ping "):
                raise TimeoutError("console")
            return text

        dev.edit = interrupt
        with self.assertRaises(TimeoutError):
            campus.verify(dev.case, dev)
        self.assertIsNone(dev.down)
        self.assertEqual(len(dev.writes), 2)
        self.assertEqual([(p, h) for p, h, _ in dev.pings[-2:]], [(None, "MILL"), (None, "LINE")])


if __name__ == "__main__":
    unittest.main()
