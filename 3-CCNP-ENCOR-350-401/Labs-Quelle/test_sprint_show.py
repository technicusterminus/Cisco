"""Regression checks for the English show interpretation bank."""
from collections import Counter
from ipaddress import ip_address, ip_network
import re
import unittest

from sprint_show import questions


class SprintShowTests(unittest.TestCase):
    def setUp(self):
        self.bank = questions()
        self.by_id = {q["id"]: q for q in self.bank}

    def test_contract(self):
        self.assertEqual([q["id"] for q in self.bank], [f"S{i:02d}" for i in range(1, 101)])
        for q in self.bank:
            with self.subTest(q=q["id"]):
                self.assertEqual(set(q), {"id", "topic", "prompt", "options", "explanation"})
                self.assertIsInstance(q["options"], list)
                self.assertEqual(len(q["options"]), 4)
                self.assertEqual(len(set(q["options"])), len(q["options"]))
                self.assertTrue(all(o.strip() == o and o for o in q["options"]))
                self.assertFalse(any(re.match(r"^[A-D][.)] ", o) for o in q["options"]))
                self.assertTrue(q["topic"].strip())
                exhibit, question = q["prompt"].split("\n\n")
                self.assertTrue(exhibit.startswith("Exhibit\n"))
                self.assertGreaterEqual(len(exhibit.splitlines()), 4)
                self.assertTrue(question.endswith("?"))
                self.assertNotRegex(q["prompt"] + " ".join(q["options"]), r"[äöüÄÖÜß]")
                self.assertGreaterEqual(len(q["explanation"]), 95)
                self.assertRegex(q["explanation"].lower(), r"prüfe|vergleiche|sende|binde|stimme")

    def test_diversity_beyond_addresses(self):
        groups = Counter(q["topic"] for q in self.bank)
        self.assertGreaterEqual(len(groups), 20)
        self.assertGreaterEqual(min(groups.values()), 4)
        for part in (0, 1):
            templates = {
                re.sub(r"\d+", "#", q["prompt"].split("\n\n")[part].casefold())
                for q in self.bank
            }
            self.assertEqual(len(templates), 100)

    def test_repeated_draw_does_not_preserve_shuffled_answers(self):
        expected = questions()
        for q in self.bank:
            q["options"].reverse()
            q["explanation"] = ""
        self.assertEqual(questions(), expected)

    def test_answer_alignment(self):
        # A representative answer in each topic catches shifted records and
        # accidental reordering of the author's correct/distractor positions.
        markers = {
            "S02": "Superior BPDUs", "S07": "allowed VLAN set", "S12": "10.12.0.2",
            "S19": "displayed external metric 10", "S24": "le 128", "S26": "higher local weight",
            "S31": "remain active at priority 90", "S38": "encapsulation tag",
            "S42": "wrong RPF interface", "S47": "no additional packets",
            "S51": "stratum 4 using 10.0.12.1", "S60": "Neither probe",
            "S64": "buffer only", "S66": "Sequence 20", "S73": "biz-internet",
            "S80": "priority 10", "S82": "Layer 2 adjacency", "S90": "BFD failure indication",
            "S93": "Commit", "S97": "get('enabled', True)",
        }
        for label, marker in markers.items():
            with self.subTest(q=label):
                self.assertIn(marker, self.by_id[label]["options"][0])

    def test_boundary_and_rate_calculations(self):
        routes = re.findall(r"(?:\d+\.){3}\d+/\d+", self.by_id["S11"]["prompt"])
        route = max(
            (prefix for prefix in map(ip_network, routes) if ip_address("10.80.47.254") in prefix),
            key=lambda prefix: prefix.prefixlen,
        )
        self.assertEqual(str(route), "10.80.32.0/20")
        self.assertIn("10.0.0.3", self.by_id["S11"]["options"][0])
        row = self.by_id["S21"]
        old, new = map(ip_network, re.findall(r"[\da-f:]+/6[12]", row["prompt"], re.I))
        origins = dict((prefix, area) for area, prefix in re.findall(
            r"^Area (\d+) +(\S+/64)$", row["prompt"], re.M))
        def individual(summary):
            return {p for p, area in origins.items()
                    if area != "1" or not ip_network(p).subnet_of(summary)}
        self.assertEqual(individual(old) - individual(new), {row["options"][0]})
        # Neither the area alone nor the change in range identifies the answer.
        self.assertEqual(Counter(origins[p] for p in row["options"]), {"1": 2, "2": 2})
        self.assertEqual(sum(ip_network(p).subnet_of(new) and not ip_network(p).subnet_of(old)
                             for p in row["options"]), 2)
        voice = self.by_id["S56"]
        parent, percent, offered = [
            int(re.search(pattern, voice["prompt"])[1])
            for pattern in (r"cir (\d+)", r"Priority: (\d+)", r"offered rate (\d+)")
        ]
        excess = (offered - parent * percent // 100) // 1000
        self.assertEqual(voice["options"][0], f"{excess} kbit/s")
        policer = self.by_id["S58"]
        def difference(field):
            before, after = re.search(field + r".*? +(\d+) +(\d+) *$", policer["prompt"], re.M).groups()
            return int(after) - int(before)
        lost = difference("exceeded") - difference("packets transmitted") - difference("queue depth")
        self.assertEqual(policer["options"][0], str(lost))


if __name__ == "__main__":
    unittest.main()
