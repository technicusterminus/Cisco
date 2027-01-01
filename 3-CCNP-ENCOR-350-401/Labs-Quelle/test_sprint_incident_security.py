"""Verify service observations, binding evidence and per-batch ACL counts."""
from itertools import combinations
import random
import re
import unittest

from sprint_incident_security import t03


def _counts(case, host, *bad):
    output = case.views(frozenset(bad))[host]["show ip access-lists"]
    return {int(seq): int(count) for seq, count in
            re.findall(r"^ +(\d+) .*?\((\d+) match(?:es)?\)$", output, re.M)}


def _observed(case, prefix, *bad):
    probes = case.probes(frozenset(bad))
    result, = [p for p in probes if p.label.startswith(prefix)]
    return result.observed


class SecurityIncidentTests(unittest.TestCase):
    def test_draws_are_reproducible_and_always_include_both_kinds_of_symptoms(self):
        locations = set()
        for seed in range(100):
            case = t03(random.Random(seed))
            repeat = t03(random.Random(seed))
            self.assertEqual(case[:4], repeat[:4])
            self.assertEqual(case.views(case.broken), repeat.views(repeat.broken))
            probes = case.probes(case.broken)
            self.assertEqual(probes, repeat.probes(repeat.broken))
            hosts = frozenset(case.faults[i].host for i in case.broken)
            locations.add(hosts)
            self.assertIn(len(hosts), (2, 3))
            self.assertEqual(len(hosts), len(case.broken))
            for kind in ("(allow)", "(block)"):
                self.assertEqual({p.ok for p in probes if p.label.endswith(kind)}, {True, False})
        self.assertGreaterEqual(len(locations), 4)

    def test_partial_repairs_change_only_corresponding_config_sections(self):
        for seed in range(24):
            case = t03(random.Random(seed))
            clean = case.views(frozenset())
            self.assertEqual(set(clean), {"EAST", "WEST", "APP-GW", "NS-GW", "HUB"})
            for size in range(len(case.broken) + 1):
                for subset in combinations(case.broken, size):
                    bad = frozenset(subset)
                    views = case.views(bad)
                    self.assertEqual(views["HUB"], clean["HUB"])
                    self.assertEqual(all(p.ok for p in case.probes(bad)), not bad)
                    for host in clean:
                        self.assertEqual(views[host]["show ip route"], clean[host]["show ip route"])
                        expected = clean[host]["show running-config"]
                        for i, fault in enumerate(case.faults):
                            if fault.host != host:
                                continue
                            header, = fault.context
                            section = expected.split(header + "\n")[1].split("\n!")[0]
                            self.assertIn(" " + fault.target, section.splitlines())
                            if i in bad:
                                expected = expected.replace(" " + fault.target + "\n",
                                                            " " + fault.wrong + "\n" if fault.wrong else "")
                        self.assertEqual(views[host]["show running-config"], expected)

    def test_web_request_repair_exposes_second_denial_on_the_return_path(self):
        case = t03(random.Random(1))
        client = case.faults[0].host
        prefix = f"{client} -> APP-GW"
        self.assertEqual(_observed(case, prefix, 0, 2), "0/5 SYN-ACKs")
        self.assertEqual(_counts(case, client, 0, 2), {10: 2, 20: 3, 90: 6})
        self.assertEqual(_counts(case, "APP-GW", 0, 2), {10: 5, 90: 2})
        self.assertEqual(_observed(case, prefix, 2), "0/5 SYN-ACKs")
        self.assertEqual(_counts(case, "APP-GW", 2), {10: 5, 90: 7})
        self.assertEqual(_counts(case, "APP-GW"), {10: 10, 90: 2})
        self.assertEqual(_observed(case, prefix), "5/5 SYN-ACKs")

    def test_dns_replies_and_unsolicited_datagrams_use_distinct_ports(self):
        case = t03(random.Random(8))
        client = case.faults[1].host
        self.assertEqual(_counts(case, client, 1, 3), {10: 5, 20: 1, 90: 5})
        self.assertEqual(_counts(case, "NS-GW", 1, 3), {10: 1, 90: 3})
        self.assertEqual(_counts(case, "NS-GW", 3), {10: 1, 90: 6})
        self.assertEqual(_observed(case, "NS-GW:53", 3), "1/1 delivered")
        self.assertEqual(_observed(case, "NS-GW:53"), "0/1 delivered")
        self.assertEqual(_counts(case, "NS-GW"), {10: 6, 90: 1})

    def test_detached_lists_do_not_count_or_block_packets(self):
        case = t03(random.Random(3))
        for index in (4, 5):
            fault = case.faults[index]
            host = fault.host
            detached = case.views(frozenset({index}))[host]
            self.assertEqual(detached["show ip interface"].count("Inbound  access list is not set"), 2)
            self.assertFalse(any(_counts(case, host, index).values()))
            failed = [p for p in case.probes(frozenset({index})) if not p.ok]
            self.assertTrue(failed)
            self.assertTrue(all(p.label.startswith(host + ":") and "(block)" in p.label for p in failed))
            name = fault.target.split()[2]
            self.assertIn("Inbound  access list is " + name,
                          case.views(frozenset())[host]["show ip interface"])
            self.assertGreater(sum(_counts(case, host).values()), 0)


if __name__ == "__main__":
    unittest.main()
