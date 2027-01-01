"""Independent checks for the data, branches and choices in the ENCOR finals."""
import ast
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import io
import random
from datetime import datetime, timedelta
import json
import re
import time
import unittest
from unittest.mock import patch

import sprint


class Theory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = sprint.bank()

    def test_analysis_coverage(self):
        used = []
        for n in range(1, 6):
            keys = [k for k in sprint.paper(n, self.bank) if "options" in self.bank[k]]
            self.assertEqual(len(keys), 34)
            used.extend(keys)
            for k in keys:
                case = self.bank[k]
                self.assertTrue(case["prompt"].endswith("?"), k)
                self.assertEqual(len(set(case["options"])), len(case["options"]), k)
                self.assertTrue(all(o.strip() == o and o for o in case["options"]), k)
                self.assertGreaterEqual(len(case["explanation"]), 95, k)
        self.assertEqual(len(set(used)), 170)
        for group, total in (("S", 80), ("D", 28), ("B", 5), ("X", 57)):
            self.assertEqual(len([k for k in used if k.startswith(group)]), total)

    def test_each_single_choice_in_all_five_papers(self):
        tested = 0
        for n in range(1,6):
            keys = sprint.paper(n, self.bank)
            for key in keys:
                case = self.bank[key]
                if "options" not in case or "count" in case:
                    continue
                choices = case["options"][:]
                self.assertEqual(len(choices), 4, key)
                random.Random(key).shuffle(choices)
                for i, choice in enumerate(choices, 1):
                    with patch("builtins.input", return_value=str(i)), redirect_stdout(io.StringIO()):
                        verdict = sprint.selection(case, time.monotonic()+60, random.Random(key))
                    self.assertEqual(all(verdict.values()), choice == case["options"][0], key)
                    tested += 1
        self.assertEqual(tested, 452)

    def test_mixing_is_reproducible_without_repeated_answer_hints(self):
        for n in range(1, 6):
            keys = sprint.paper(n, self.bank)
            for seed in [98100+n, 98200+n, *range(100)]:
                first = sprint.choice_rng(keys, self.bank, seed)
                second = sprint.choice_rng(keys, self.bank, seed)
                groups = defaultdict(list)
                for key in keys:
                    case = self.bank[key]
                    if "options" not in case:
                        continue
                    a, b = case["options"][:], case["options"][:]
                    first.shuffle(a)
                    second.shuffle(b)
                    self.assertEqual(a, b)
                    indices = tuple(sorted(a.index(c) for c in case["options"][:case.get("count",1)]))
                    kind = "X" if len(indices) == 2 else ("S" if key.startswith("S") else "BD")
                    groups[kind].append(indices)
                for kind, choices in groups.items():
                    for start in range(len(choices)-3):
                        self.assertGreater(len(set(choices[start:start+4])), 1, (n,seed,kind))
                self.assertLessEqual(max(Counter(groups["X"]).values()), 3)
                positions = Counter(i for pick in groups["X"] for i in pick)
                self.assertEqual(len(positions), 5)
                self.assertLessEqual(max(positions.values()), 0.65 * len(groups["X"]))

    def test_individual_retries_use_the_question_id(self):
        for seed in (98201, 98205):
            pairs = set()
            for n in range(1, 58):
                key = f"X{n:02d}"
                original = self.bank[key]["options"]
                options = original[:]
                sprint.choice_rng([key], self.bank, seed).shuffle(options)
                pairs.add(tuple(sorted(options.index(v) for v in original[:2])))
            self.assertGreaterEqual(len(pairs), 8)
        for line in self.bank["X36"]["prompt"].splitlines():
            if line.startswith("s4"):
                self.assertLessEqual(len(line), 76)

    def test_isp1_scope_and_independent_isp2_route(self):
        # Isolate the ISP1 policy independently of the simultaneous RR failures.
        task = sprint.Sprint(40, 98105, choice=0, intact=False)
        self.assertIn("All routes learned from", task.order)
        self.assertIn("ISP1-IN sequence 10", task.order)
        self.assertIn("network 198.51.100.0 mask 255.255.255.0", task.config[task.names["ISP1"]])
        isp2 = task.config[task.names["ISP2"]]
        self.assertIn("network 198.18.0.0 mask 255.255.255.0", isp2)
        self.assertNotIn("network 198.18.0.0", task.config[task.names["ISP1"]])
        partial = ("ip prefix-list TARGET seq 5 permit 203.0.113.0/24\n"
                   "route-map ISP1-IN permit 5\n match ip address prefix-list TARGET\n"
                   " set local-preference 200\n set community 64605:100 additive")
        self.assertFalse(all(sprint.sprint_grade.worksheet(task, partial).values()))
        correct = "route-map ISP1-IN permit 10\n set local-preference 200"
        self.assertTrue(all(sprint.sprint_grade.worksheet(task, correct).values()))
        self.assertEqual(isp2, task.translate(task.base["ISP2"], "ISP2"))

    def test_bidirectional_path_recovery(self):
        row = self.bank["X04"]
        samples = re.findall(r"^([123]) +([.\d/]+) +([.\d/]+) +([.\d/]+) +([.\d/]+)", row["prompt"], re.M)
        self.assertEqual(len(samples), 3)
        streak = [2, 2]
        eligible = []
        for _, ma, mb, ia, ib in samples:
            for i, directions in enumerate(((ma, mb), (ia, ib))):
                within = all(float(value) <= limit for sample in directions
                             for value, limit in zip(sample.split("/"), (1, 90, 15), strict=True))
                streak[i] = streak[i]+1 if within else 0
            eligible.append([s >= 2 for s in streak])
        self.assertEqual(eligible, [[False, True], [False, True], [True, False]])
        self.assertIn("INET remains the only", row["options"][0])
        self.assertIn("MPLS returns", row["options"][1])

    def test_source_wildcards_and_port(self):
        row = self.bank["X16"]
        def classify(octet, protocol, wc):
            if (octet & ~wc) == 32 and protocol == "tcp":
                return 10
            return 20 if octet < 64 else 30
        for wc in (15, 31):
            self.assertEqual([classify(o, proto, wc) for o, proto in
                              [(47,"tcp"), (31,"tcp"), (42,"udp"), (64,"tcp")]], [10, 20, 20, 30])
        self.assertEqual([classify(59,"tcp",w) for w in (15,31)], [20,10])
        self.assertIn("two hits", row["options"][0])
        self.assertIn(".59", row["options"][1])
        for key, wanted in (("X30", {0, 1}), ("X32", {8, 10})):
            row = self.bank[key]
            line = (next(s for s in row["prompt"].splitlines() if s.startswith("access-list 12 "))
                    if key == "X30" else row["options"][0])
            first, mask = map(int, re.search(r"10\.\d+\.(\d+)\.0 0\.0\.(\d+)\.255", line).groups())
            self.assertEqual({i for i in range(256) if i & ~mask == first}, wanted)

    def test_endpoint_clocks(self):
        row = self.bank["X29"]
        def stamp(value):
            return datetime.strptime(value, "%H:%M")
        late = set()
        for host, detected, offset, confirmed in re.findall(
                r"^([A-E]) +(\d\d:\d\d) +([+-]\d) +\d\d:\d\d +(\S+)", row["prompt"], re.M):
            start = stamp(detected) - timedelta(minutes=int(offset))
            end = stamp(confirmed if confirmed != "pending" else "10:15")
            if end - start > timedelta(minutes=5):
                late.add("Host "+host)
        self.assertEqual(late, set(row["options"][:2]))

    def test_bucket_delta(self):
        row = self.bank["X33"]
        times = re.findall(r"Time (\d+)\.(\d\d) s +(\d+) simultaneous", row["prompt"])
        sent = clock = 0
        remaining = 12000
        drops = []
        for whole, fraction, size in times:
            now = int(whole)*100+int(fraction)
            remaining = min(12000, remaining+(now-clock)*64000//800)
            admitted = min(remaining//400, int(size))
            drops.append(int(size)-admitted)
            remaining -= admitted*400
            sent += admitted*400
            clock = now
        self.assertEqual(drops, [0,2,3])
        self.assertIn("three dropped", row["options"][0])
        self.assertIn(str(sent), row["options"][1])

    def test_json_and_yang_candidates(self):
        entries = self.bank["X38"]["options"]
        records = [json.loads(e) for e in entries]
        candidate = {("DAL","Gi2"), ("SEA","Gi1")}
        valid = [item for item in records if (item["site"],item["port"]) not in candidate
                 and type(item["active"]) is bool and type(item["cost"]) is int and 1 <= item["cost"] <= 200]
        self.assertEqual(valid, records[:2])
        entries = self.bank["X52"]["options"]
        samples = [json.loads(e) for e in entries]
        accepted = [item for item in samples if item["id"] == "R1" and item["up"] is True
                    and type(item["load"]) in (int,float) and item["load"]-45 >= 5]
        self.assertEqual(accepted, samples[:2])

    def test_visible_python_fragments(self):
        # Parse only the authored snippets, never execute a submitted answer.
        for key, start in (("X41","rows = "), ("X46","rows = "), ("X55","expected = ")):
            row = self.bank[key]
            text = row["prompt"]
            program = text[text.index(start):text.rindex("\n")]
            tree = ast.parse(program)
            for statement in row["options"]:
                ast.parse(statement, mode="eval")
            if key == "X41":
                loop = next(t for t in tree.body if isinstance(t, ast.For))
                self.assertEqual(len(loop.body), 4)
                pairs = ast.literal_eval(tree.body[0].value)
                totals = {}
                for site, count in pairs:
                    totals.setdefault(site, []).append(count)
                diffs = {k:sum(b-a if b>=a else b for a,b in zip(v,v[1:])) for k,v in totals.items()}
                self.assertEqual(diffs, ast.literal_eval(row["options"][0].split("== ")[1]))
                self.assertEqual(sorted(k for k,n in diffs.items() if n>4), ["S1"])
            if key == "X46":
                latest = dict(ast.literal_eval(tree.body[0].value))
                ranked = sorted(latest, key=lambda port: (-latest[port], port))
                self.assertEqual(ranked[:2], ast.literal_eval(row["options"][0].split("== ")[1]))
                self.assertEqual(ranked[-1], "Gi2")

    def test_clock_and_session_controls(self):
        rows = self.bank["X49"]["options"]
        def earliest(response, delay):
            when = datetime.strptime(response, "%H:%M:%S") + timedelta(seconds=delay)
            return (when + timedelta(seconds=(-when.second)%10)).strftime("%H:%M:%S")
        self.assertIn(earliest("10:14:52",35), rows[1])
        self.assertIn(earliest("10:15:01",12), rows[1])
        self.assertEqual([i for i in range(90, 346, 90)], [90, 180, 270])
        self.assertIn("09:04:30", self.bank["X50"]["options"][0])
        self.assertIn("09:05:30", self.bank["X50"]["options"][1])


if __name__ == "__main__":
    unittest.main()
