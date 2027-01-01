"""Verify the decisions in the timed exhibits from the observations and policies."""
from fractions import Fraction
from ipaddress import ip_address, ip_network
import re
import unittest

import sprint_design
import sprint_show


class SprintExhibits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = sprint_show.questions() + sprint_design.questions()
        cls.bank = {r["id"]: (r["prompt"], r["options"]) for r in rows}

    def test_sla_per_class_from_counter_deltas(self):
        prompt, options = self.bank["S73"]
        rows = re.findall(r"^([a-z-]+) +(\d+) -> (\d+) +(\d+) -> (\d+) +(\d+) ms +(\d+) ms",
                          prompt, re.M)
        measurements = {}
        for color, *data in rows:
            s0, s1, l0, l1, latency, jitter = map(int, data)
            measurements[color] = (Fraction(100 * (l1 - l0), s1 - s0), latency, jitter)
        order = re.search(r"prefer (.*)\.", prompt)[1].split(", then ")
        self.assertCountEqual(measurements, order)
        choices = {}
        for name, *limits in re.findall(r"(Voice|Video) (\d+)%, (\d+) ms, (\d+) ms", prompt):
            choices[name] = [c for c in order
                             if all(v <= int(limit) for v, limit in zip(measurements[c], limits))]
        self.assertEqual(len(choices["Video"]), 2)
        voice, video = choices["Voice"][0], choices["Video"][0]
        self.assertEqual(options[0], f"Voice via {voice}, video via {video}.")
        for part in (f"Voice via {voice},", f"video via {video}."):
            self.assertEqual(sum(part in o for o in options), 2)

    def test_traceroute_uses_first_match_and_both_icmp_codes(self):
        prompt, options = self.bank["S81"]
        dest = re.search(r"traceroute (\S+)", prompt)[1]
        first, hop, last = re.search(
            r"(\d+) deny icmp host (\S+).*\n.*\n(\d+) deny icmp any any", prompt).groups()
        valid = []
        for choice in options:
            rules = re.findall(r"[Ss]eq (\d+) permits (\d+/\d+) from ([\d.]+\d)", choice)
            self.assertEqual(len(rules), 2)
            permits = {(ip, code): int(seq) for seq, code, ip in rules}
            if (permits.get((hop, "11/0"), 100) < int(first)
                    and permits.get((dest, "3/3"), 100) < int(last)):
                valid.append(choice)
        self.assertEqual(valid, options[:1])

    def test_campus_summaries_normal_and_both_failures(self):
        prompt, options = self.bank["D16"]
        campus = ip_network(re.search(r"in (\S+/21)", prompt)[1])
        moved = {ip_network(ip + "/24", strict=False) for ip in
                 re.findall(r"10\.64\.\d+\.\d+", prompt.splitlines()[2])}
        self.assertEqual(len(moved), 2)
        passing = {failed: [] for failed in (None, "A", "B")}
        for choice in options:
            ads = [(block, ip_network(p)) for block, p in
                   re.findall(r"([AB]) announces (\S+/\d+)", choice)]
            self.assertEqual(len(ads), 3)
            for failed, passed in passing.items():
                for subnet in campus.subnets(new_prefix=24):
                    owner = "B" if subnet in moved else "A"
                    candidates = [(p.prefixlen, b) for b, p in ads
                                  if b != failed and subnet.subnet_of(p)]
                    selected = max(candidates, default=(-1, None))[1]
                    if selected != (None if owner == failed else owner):
                        break
                else:
                    passed.append(choice)
        self.assertGreaterEqual(len(passing[None]), 3)
        self.assertEqual(set.intersection(*map(set, passing.values())), {options[0]})

    def test_encrypted_failover_by_prefix_then_distance(self):
        prompt, options = self.bank["D19"]
        target = ip_address(re.search(r"For (\S+) the required", prompt)[1])
        routes = [(ip_network(p), int(ad), name) for p, name, ad in
                  re.findall(r"^(\S+/\d+) +(.*?) +(\d+)$", prompt, re.M)]
        valid = []
        for option in options:
            p, ad = re.search(r"Add (\S+) .* distance (\d+)", option).groups()
            candidates = routes + [(ip_network(p), int(ad), "IPsec over private B")]
            selections = []
            for failed in ("", "A", "B", "AB"):
                paths = [(-net.prefixlen, dist, name) for net, dist, name in candidates
                         if target in net and not any(name == f"IPsec over private {f}" for f in failed)]
                selections.append(min(paths)[2])
            if selections == ["IPsec over private A", "IPsec over private B",
                              "IPsec over private A", "IPsec over public Internet"]:
                valid.append(option)
        self.assertEqual(valid, options[:1])

    def test_ntp_shift_and_queue_conservation(self):
        prompt, options = self.bank["S53"]
        reach = int(re.search(r"^\*~.* (\d+)$", prompt, re.M)[1], 8)
        for response in (1, 0, 1):
            reach = (reach * 2 + response) & 255
        self.assertEqual(options[0], format(reach, "o"))
        prompt, options = self.bank["S59"]
        start, end = re.findall(r"(\d+)/(\d+)/0$", prompt, re.M)[-2:]
        offered = int(re.search(r"end of burst: (\d+)", prompt)[1])
        sent = offered + sum(map(int, start)) - sum(map(int, end))
        self.assertEqual(options[0], f"{sent} packets")

    def test_ipfix_transport_and_domain_scope(self):
        prompt, options = self.bank["S61"]
        templates = set(re.findall(r"(\d+) +(\d+) +2 +Template (\d+)", prompt))
        batches = re.findall(r"(\d+) +(\d+) +(\d+) +Batch ([A-D])", prompt)
        self.assertEqual(len(batches), 4)
        decodable = [b for port, dom, sid, b in batches if (port, dom, sid) in templates]
        self.assertEqual(options[0], " and ".join(decodable) + " only.")

    def test_eem_label_order(self):
        prompt, options = self.bank["S99"]
        before, after = re.findall(r'action (\S+) cli command "show', prompt)
        valid = [o for o in options if before < re.search(r"to (\d+\.\d+)", o)[1] < after]
        self.assertEqual(valid, options[:1])


if __name__ == "__main__":
    unittest.main()
