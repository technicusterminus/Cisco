"""Verify packet outcomes independently of the simulated protocol tables."""
from itertools import combinations
import random
import unittest

from sprint_incident_routing import t01, t04


def states(case):
    for count in range(len(case.faults) + 1):
        for selected in combinations(range(len(case.faults)), count):
            yield frozenset(selected)


class RoutingIncidents(unittest.TestCase):
    def test_scoped_config_changes(self):
        for factory in (t01, t04):
            case = factory(random.Random(73))
            for bad in states(case):
                views = case.views(bad)
                for i, f in enumerate(case.faults):
                    rows = views[f.host]["show running-config"].splitlines()
                    if f.context:
                        start = rows.index(f.context[0]) + 1
                        rows = [r.strip() for r in rows[start:rows.index("!", start)]]
                    self.assertEqual(f.target in rows, i not in bad)
                    if f.wrong:
                        self.assertEqual(f.wrong in rows, i in bad)

    def test_ospf_filter_is_local_and_transit_forwarding_needs_it(self):
        case = t01(random.Random(4))
        store = case.faults[2].target.split()[-1]
        filtered = case.views({2})
        healthy = case.views(set())
        for h, views in filtered.items():
            db = "show ip ospf database router"
            self.assertEqual(views[db], healthy[h][db])
            self.assertEqual(store in views["show ip route"], h != "CTRL")
        self.assertIn(f"{store} [110/41]", filtered["QUAY"]["show ip route"])
        self.assertNotIn(store, case.views({4})["QUAY"]["show ip route"])
        for bad in states(case):
            results = tuple(p.ok for p in case.probes(bad))
            self.assertEqual(results, (not bad, 0 not in bad, 1 not in bad, 3 not in bad,
                                       4 not in bad, bad.isdisjoint({2, 3, 4}), True))

    def test_bgp_isolation_and_independent_egress(self):
        for seed in range(3):
            case = t04(random.Random(seed))
            primary, standby = case.faults[2].host, case.faults[3].host
            for bad in states(case):
                main_out = bad.isdisjoint({2, 5})
                other_out = bad.isdisjoint({3, 5})
                main_back = 4 not in bad
                other_back = bad.isdisjoint({3, 4, 6})
                forward = main_out and (0 not in bad or not other_out)
                reverse = main_back and (1 not in bad or not other_back)
                normal = (main_out or other_out) and (main_back or other_back)
                results = case.probes(bad)
                self.assertEqual(tuple(p.ok for p in results), (normal, forward, reverse,
                                 main_out and main_back, other_out and other_back, True))
                self.assertEqual(results[1].observed, primary if forward else standby if other_out else "no route")
                self.assertEqual(results[2].observed, primary if reverse else standby if other_back else "no route")

    def test_provider_export_is_separate_from_learning(self):
        case = t04(random.Random(5))
        primary = case.faults[2].host
        prefix = case.faults[2].target.split()[-1]
        filtered = case.views({2})
        self.assertIn(prefix, filtered[primary]["show ip route"])
        self.assertIn(prefix, filtered["OFFICE"]["show ip route"])
        self.assertEqual(filtered["OFFICE"]["show ip bgp"].count(prefix), 1)
        self.assertEqual(case.views(set())["OFFICE"]["show ip bgp"].count(prefix), 2)
        for command, output in filtered[primary].items():
            if command.endswith("advertised-routes"):
                self.assertNotIn(prefix, output)


if __name__ == "__main__":
    unittest.main()
