"""Check layer-by-layer evidence across partial campus and NetFlow repairs."""
from itertools import combinations
import random
import re
import unittest

from sprint_incident_campus import t02, t05


def _hits(views, host):
    acls = views[host]["show ip access-lists"]
    return {int(seq): int(n) for seq, n in re.findall(r"^ +(\d+) .*\((\d+) matches\)$", acls, re.M)}


class CampusIncidentTests(unittest.TestCase):
    def test_scoped_config_and_repair_subsets(self):
        for case in (t02(random.Random(14)), t05(random.Random(15))):
            for size in range(4):
                for indices in combinations(range(len(case.faults)), size):
                    bad = frozenset(indices)
                    views = case.views(bad)
                    self.assertEqual(all(p.ok for p in case.probes(bad)), not bad)
                    for index, fault in enumerate(case.faults):
                        config = views[fault.host]["show running-config"]
                        if fault.context:
                            section = config.split(fault.context[0] + "\n")[1].split("\n!")[0]
                            lines = [row.strip() for row in section.splitlines()]
                        else:
                            lines = config.splitlines()
                        self.assertEqual(fault.target in lines, index not in bad)
                        if fault.wrong:
                            self.assertEqual(fault.wrong in lines, index in bad)

    def test_suspended_member_keeps_normal_traffic_working(self):
        case = t02(random.Random(100))
        bad = frozenset({2})
        probes = case.probes(bad)
        self.assertTrue(all(p.ok for p in probes[:-1]))
        self.assertEqual(probes[-1].observed, "1/2")
        for host in ("LINE", "FAB"):
            views = case.views(bad)[host]
            self.assertIn("Po12(SU)", views["show etherchannel summary"])
            self.assertIn("Gi0/2(s)", views["show etherchannel summary"])
            self.assertNotIn("Gi0/2", views["show lacp neighbor"])
            self.assertIn("Gi0/2", case.views(frozenset())[host]["show lacp neighbor"])

    def test_vlan_learning_and_return_route_are_independent(self):
        case = t02(random.Random(18))
        station = "000c.2900.0044"
        parked = case.views(frozenset({1, 3}))
        self.assertIn(station, parked["LINE"]["show mac address-table"])
        self.assertNotIn(station, parked["FAB"]["show mac address-table"])
        pruned = case.views(frozenset({3}))
        self.assertIn(station, pruned["FAB"]["show mac address-table"])
        self.assertIn("Incomplete", pruned["MILL"]["show ip arp"])
        self.assertIn("down", pruned["HUB"]["show ip interface brief"])
        self.assertNotIn("down", case.views(frozenset({1}))["HUB"]["show ip interface brief"])
        for bad, source_ok in ((frozenset({0}), True), (frozenset({4}), False)):
            self.assertIn(station, case.views(bad)["HUB"]["show ip arp"])
            local, service, source, control, _ = case.probes(bad)
            self.assertEqual((local.ok, service.ok, source.ok, control.ok), (True, False, source_ok, True))

    def test_missing_route_masks_a_filter_drop_until_traffic_reaches_the_edge(self):
        case = t05(random.Random(19))
        n = int(case.probes(frozenset())[1].observed.split()[0])
        blocked = case.views(frozenset({2, 4}))
        routed = case.views(frozenset({4}))
        self.assertIn(f"{2*n} no route", blocked["RIDGE"]["show ip traffic"])
        self.assertEqual(_hits(blocked, "ARCH"), {10: 0, 30: 0})
        self.assertEqual(_hits(routed, "ARCH"), {10: n, 30: n})
        self.assertEqual(_hits(case.views(frozenset()), "ARCH"), {10: n, 20: n, 30: 0})
        self.assertEqual(routed["DOCK"], blocked["DOCK"])
        self.assertEqual(routed["LIVE"], blocked["LIVE"])

    def test_cache_capture_and_source_admission_are_distinct(self):
        case = t05(random.Random(27))
        n = int(case.probes(frozenset())[1].observed.split()[0])
        views = case.views(frozenset({0, 1, 3}))
        self.assertIn("Cache is empty", views["INLET"]["show flow monitor ORDERS cache"])
        self.assertIn(f"Records sent: {n}", views["DOCK"]["show flow exporter NOW statistics"])
        self.assertEqual(_hits(views, "LIVE"), {20: 0, 30: n})
        self.assertEqual(_hits(views, "ARCH"), {10: 0, 20: n, 30: 0})
        captured = case.views(frozenset({1, 3}))
        self.assertEqual(_hits(captured, "LIVE"), {20: 0, 30: 2*n})
        self.assertEqual(_hits(captured, "ARCH"), {10: n, 20: n, 30: 0})


if __name__ == "__main__":
    unittest.main()
