"""Offline checks for the English decision banks. No controller or course files."""
from collections import Counter, defaultdict
from dataclasses import replace
from ipaddress import ip_network
from math import ceil
import re
import unittest

import sprint_bgp as bgp
import sprint_design as design


def _best(case, after=True):
    """Recompute the selection from path attributes, without the answer key."""
    edits = case.changes if after else {}
    paths = {}
    for letter, original in zip("ABCD", case.paths):
        patch = edits.get(letter, {})
        if patch is not None:
            current = replace(original, **patch)
            if current.cost is not None:
                paths[letter] = current

    def keep(key):
        lowest = min(key(p) for p in paths.values())
        return {k: p for k, p in paths.items() if key(p) == lowest}

    paths = keep(lambda p: (-p.weight, -p.lp, p.kind != "local",
                            0 if case.mode == "ignore_as" else len(p.path.split()),
                            ("IGP", "EGP", "incomplete").index(p.origin)))
    groups = defaultdict(list)
    for k, p in paths.items():
        first_as = (p.path.split() or ["local"])[0]
        groups["all" if case.mode == "always_med" else first_as].append(k)
    if len(groups) > 1 and case.mode != "deterministic":
        # Mixed default MED comparisons can depend on arrival order.
        if any(len(group) > 1 for group in groups.values()):
            raise ValueError("unresolved MED ordering")

    def med(k):
        value = paths[k].med
        return value if value is not None else (2**32-1 if case.mode == "missing_worst" else 0)

    survivors = [k for group in groups.values() for k in group if med(k) == min(map(med, group))]
    paths = {k: paths[k] for k in survivors}
    paths = keep(lambda p: (p.kind == "internal", p.cost))
    if len(paths) > 1 and case.mode != "compare_id" and all(p.kind == "external" for p in paths.values()):
        if any(p.age is None for p in paths.values()):
            raise ValueError("external tie without path ages")
        paths = keep(lambda p: -p.age)

    def tie(k):
        p = paths[k]
        peer = 11 * ("ABCD".index(k) + 1)
        # Compare the advertised originator ID instead of the RR's BGP ID.
        router = (253, p.originator) if p.originator else (255, p.rid or peer)
        return router, len(p.clusters), peer
    return min(paths, key=tie)


class SprintBanks(unittest.TestCase):
    def test_schema_and_private_copies(self):
        for module, prefix, count in [(bgp, "B", 40), (design, "D", 30)]:
            rows = module.questions()
            self.assertEqual([q["id"] for q in rows], [f"{prefix}{i:02}" for i in range(1, count+1)])
            self.assertEqual(len({q["prompt"] for q in rows}), count)
            for q in rows:
                self.assertEqual(set(q), {"id", "topic", "prompt", "options", "explanation"})
                self.assertIn("Exhibit", q["prompt"])
                self.assertTrue(q["prompt"].endswith("?"))
                self.assertIn(len(q["options"]), (3, 4))
                self.assertEqual(len(q["options"]), len(set(q["options"])))
                self.assertTrue(all(s.strip() for s in [q["topic"], *q["options"]]))
                self.assertGreater(len(q["explanation"]), 95)
            rows[0]["options"].clear()
            self.assertGreaterEqual(len(module.questions()[0]["options"]), 3)

    def test_bgp_decisions(self):
        rows = bgp.questions()
        letters = Counter()
        for case, q in zip(bgp._CASES, rows, strict=True):
            with self.subTest(case=q["id"]):
                self.assertEqual(len(case.paths), 4)
                winner = _best(case)
                self.assertEqual(case.winner, winner)
                self.assertTrue(q["options"][0].startswith(f"Path {winner} "))
                letters[winner] += 1
                if case.changes:
                    self.assertNotEqual(winner, _best(case, after=False))
        self.assertEqual(set(letters), set("ABCD"))
        self.assertLessEqual(max(letters.values()), 13)

    def test_two_stage_bgp_decisions(self):
        # Apply the second change to T1, including the weight reset in B03.
        cases = bgp._CASES
        later = {
            1: replace(cases[0], changes={"A": {"cost": 120}}),
            3: replace(cases[2], changes={**cases[2].changes, "D": {"weight": 0, "cost": None}}),
            7: replace(cases[6], changes={"A": {"path": "65110 65200"}}),
            14: replace(cases[13], mode="always_med"),
            15: replace(cases[14], changes={"D": {"lp": 100}}),
        }
        self.assertEqual(set(later), set(bgp._RECHECK))
        for n, changed in later.items():
            first, second = _best(cases[n-1]), _best(changed)
            question = bgp.questions()[n-1]
            self.assertNotEqual(first, second)
            self.assertIn("T1", question["prompt"])
            self.assertIn("T2", question["prompt"])
            options = question["options"]
            self.assertEqual(options[0], f"Path {first} at T1, path {second} at T2.")
            # Solving either step in isolation must leave two believable choices.
            self.assertEqual(sum(f"Path {first} at T1" in o for o in options), 2)
            self.assertEqual(sum(f"path {second} at T2" in o for o in options), 2)

    def test_bgp_exhibits(self):
        for case, q in zip(bgp._CASES, bgp.questions(), strict=True):
            with self.subTest(case=q["id"]):
                exhibit = q["prompt"].split("\n\n")[0]
                self.assertNotRegex(exhibit, r"\*>|best #\d|, best\b")
                parts = re.split(r"\n\[([ABCD])\] ", exhibit)
                self.assertEqual(parts[1::2], list("ABCD"))
                for p, line in zip(case.paths, parts[2::2], strict=True):
                    self.assertEqual(line.splitlines()[0], p.path or "Local")
                    self.assertIn(f"Origin {p.origin},", line)
                    self.assertIn(f"localpref {p.lp}, weight {p.weight}", line)
                    if p.med is None:
                        self.assertNotIn(", metric ", line)
                    else:
                        self.assertIn(f", metric {p.med},", line)
                    self.assertIn("(inaccessible)" if p.cost is None else f"(metric {p.cost})", line)
                    if p.age is not None:
                        self.assertIn(f"Path age: {p.age} min", line)
                    if p.originator is not None:
                        self.assertIn(f".{p.originator}, Cluster list: ", line)
                        self.assertEqual(len(line.split("Cluster list: ")[1].split(", ")), len(p.clusters))
                    if p.community:
                        self.assertIn(f"Community: {p.community}", line)
                    self.assertNotIn("65000", p.path.split())

    def test_design_quantitative_cases(self):
        rows = {q["id"]: q for q in design.questions()}
        answer = lambda key: rows[key]["options"][0]
        self.assertEqual(answer("D05"), f"{1500+14+8+8+20} bytes")
        self.assertEqual(answer("D10"), f"{1492-72-40} bytes")
        links = re.findall(r"^(\w+)\s+([\d.]+)%\s+(\d+) ms\s+(\d+) ms\s+(\d+)$",
                           rows["D08"]["prompt"], re.M)
        self.assertEqual(len(links), 4)
        feasible = sorted((int(pref), name) for name, loss, delay, jitter, pref in links
                          if float(loss) <= 1 and int(delay) <= 100 and int(jitter) <= 25)
        self.assertEqual([name for _, name in feasible], [answer("D08"), "Metro"])
        self.assertTrue(120-20 < 105 <= 120-15)
        self.assertIn("by 20", answer("D12"))
        nets = [ip_network(s) for s in re.findall(r"10\.64\.\d+\.0/\d+", answer("D16"))]
        self.assertEqual([str(net) for n in nets for net in n.subnets(new_prefix=24)],
                         [f"10.64.{j}.0/24" for j in range(8)])
        words = ["Zero", "One", "Two", "Three", "Four", "Five"]
        self.assertEqual(answer("D17"), words[1+ceil(18/(10*.75))]+" links")
        self.assertEqual(answer("D22"), words[1+ceil(6/min(16//6, 64//16))]+" hosts")
        self.assertIn(f"{8*20//4}-MHz", answer("D25"))


if __name__ == "__main__":
    unittest.main()
