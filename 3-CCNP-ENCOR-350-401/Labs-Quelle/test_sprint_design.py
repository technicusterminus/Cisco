"""Recompute design decisions from the exhibits without using the explanations."""
from math import ceil
import re
import unittest

from sprint_design import questions


class SprintDesign(unittest.TestCase):
    def setUp(self):
        self.rows = {q["id"]: q for q in questions()}

    def test_controller_failure_domains(self):
        row = self.rows["D07"]
        east, west = re.findall(r"(C\d) and (C\d) in DC-\w+", row["prompt"])
        lines = re.search(r"(\w+) and (\w+) share last mile A\. (\w+) uses last mile B",
                          row["prompt"])
        a, b = lines.groups()[:2], lines.group(3)
        valid = []
        for choice in row["options"]:
            links = re.findall(r"(\w+) to (C\d)", choice)
            self.assertEqual(len(links), 2)
            circuits, peers = map(set, zip(*links))
            if (circuits.intersection(a) and b in circuits
                    and peers.intersection(east) and peers.intersection(west)):
                valid.append(choice)
        self.assertEqual(valid, row["options"][:1])

    def test_sla_recovery_at_inclusive_limits(self):
        row = self.rows["D08"]
        previous = re.search(r"(\w+) in recovery at ([\d.]+)%, (\d+) ms, (\d+) ms", row["prompt"])
        name, *metrics = previous.groups()
        limits = tuple(map(float, re.findall(r"<= (\d+)", row["prompt"])))
        self.assertTrue(all(float(v) <= limit for v, limit in zip(metrics, limits, strict=True)))
        current = re.search(rf"^{name}\s+([\d.]+)%\s+(\d+) ms\s+(\d+) ms", row["prompt"], re.M)
        values = tuple(map(float, current.groups()))
        self.assertLess(values[0], limits[0])
        self.assertEqual(values[1:], limits[1:])
        self.assertEqual(row["options"][0], name)

    def test_mss_after_path_change(self):
        row = self.rows["D10"]
        paths = re.findall(r"(\d+)\s+(\d+) bytes$", row["prompt"], re.M)
        self.assertEqual(len(paths), 3)
        limits = [int(mtu) - int(overhead) - 20 - 20 for mtu, overhead in paths]
        self.assertEqual(row["options"][0], f"{min(limits)} bytes")
        self.assertLess(min(limits), min(limits[:2]))

    def test_hsrp_single_and_dual_uplink_loss(self):
        row = self.rows["D13"]
        vlans = re.findall(r"^(\d+)\s+(D\d)\s+(\d+)\s+(\d+)$", row["prompt"], re.M)
        self.assertEqual(len(vlans), 2)
        valid = []
        for option in row["options"]:
            steps = dict(re.findall(r"VLAN (\d+) subtracts (\d+)", option))
            self.assertEqual(len(steps), 2)
            tests = []
            for vlan, root, d1, d2 in vlans:
                active, backup = (int(d1), int(d2)) if root == "D1" else (int(d2), int(d1))
                step = int(steps[vlan])
                tests.append(active-step > backup > active-2*step)
            if all(tests):
                valid.append(option)
        self.assertEqual(valid, row["options"][:1])

    def test_ecmp_needs_equal_total_cost_and_two_paths(self):
        row = self.rows["D14"]
        paths = re.findall(r"Access-to-(D\d) cost (\d+),\s+\1-to-prefix cost (\d+)", row["prompt"])
        self.assertEqual(len(paths), 2)
        valid = []
        for choice in row["options"]:
            peer, cost, maximum = re.search(r"(D\d) to cost (\d+).*maximum-paths (\d+)", choice).groups()
            totals = {int(cost if hop == peer else uplink) + int(rest) for hop, uplink, rest in paths}
            if len(totals) == 1 and int(maximum) >= 2:
                valid.append(choice)
        self.assertEqual(valid, row["options"][:1])

    def test_peak_is_directional(self):
        row = self.rows["D17"]
        loads = re.findall(r"(\d+) Gbit/s\s+(\d+) Gbit/s", row["prompt"])
        self.assertEqual(len(loads), 2)
        peak = max(sum(map(int, direction)) for direction in zip(*loads))
        rate = int(re.search(r"(\d+) Gbit/s full duplex", row["prompt"]).group(1))
        limit = int(re.search(r"At most (\d+)%", row["prompt"]).group(1))
        links = 1 + ceil(peak / (rate * limit / 100))
        self.assertEqual(row["options"][0], "Zero One Two Three Four Five Six".split()[links] + " links")

    def test_queue_deltas_within_probe_interval(self):
        row = self.rows["D29"]
        samples = re.findall(r"^(\d\d:\d\d:\d\d)\s+\d+ / *(\d+)\s+\d+ / *(\d+)\s+(\d+)$",
                             row["prompt"], re.M)
        drops = {t: (int(q1), int(q2), epoch) for t, q1, q2, epoch in samples}
        start, end = re.search(r"between ([\d:]+) and ([\d:]+)", row["prompt"]).groups()
        self.assertEqual(drops[start][2], drops[end][2])
        self.assertNotEqual(drops[end][2], samples[-1][3])
        delta = [drops[end][i] - drops[start][i] for i in (0, 1)]
        self.assertEqual(delta, [0, 9])
        self.assertIn("Queue 2 gained nine drops", row["options"][0])


if __name__ == "__main__":
    unittest.main()
