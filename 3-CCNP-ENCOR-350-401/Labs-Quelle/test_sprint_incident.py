"""Independent acceptance checks for the five interactive troubleshooting cases."""
from contextlib import redirect_stdout
import io
from itertools import combinations
import random
import time
import unittest
from unittest.mock import patch

import sprint
import sprint_incident as tickets


def submit(case, selected):
    lines = []
    for i in selected:
        f = case.faults[i]
        lines.extend(["DEVICE "+f.host, *f.context, f.target])
    return lines


def task(case, key, replies, limit=900):
    entry = dict(sprint.bank()[key], incident=case)
    with redirect_stdout(io.StringIO()) as out, patch("builtins.input", side_effect=replies):
        result = sprint.task(entry, None, False, time.monotonic()+limit, random.Random(1))
    return result, out.getvalue()


class IncidentTest(unittest.TestCase):
    def test_device_sets_vary_and_unseen_incidents_are_reproducible(self):
        for key in tickets.TOPICS:
            sets = set()
            for seed in range(60):
                with self.subTest(key=key, seed=seed):
                    first, other = (tickets.draw(key, seed) for _ in range(2))
                    self.assertEqual(first[:4], other[:4])
                    self.assertEqual(first.views(first.broken), other.views(other.broken))
                    self.assertEqual(first.probes(first.broken), other.probes(other.broken))
                    hosts = {first.faults[i].host for i in first.broken}
                    self.assertGreaterEqual(len(hosts), 2)
                    self.assertLess(len(hosts), len(first.views(first.broken)))
                    sets.add(frozenset(hosts))
                    for host, views in first.views(first.broken).items():
                        self.assertIn(host, first.topology)
                        self.assertIn("show running-config", views)
                        self.assertGreaterEqual(len(views), 3)
                        self.assertTrue(all(k.startswith("show ") and v.strip() for k, v in views.items()))
                    self.assertTrue(any(not p.ok for p in first.probes(first.broken)))
                    self.assertTrue(any(p.ok for p in first.probes(first.broken)))
                    self.assertTrue(all(p.ok for p in first.probes(frozenset())))
            self.assertGreaterEqual(len(sets), 4, key)

    def test_no_incomplete_or_wrong_device_can_pass(self):
        for key in tickets.TOPICS:
            seen = set()
            for seed in range(500):
                c = tickets.draw(key, seed)
                if c.broken in seen:
                    continue
                seen.add(c.broken)
                with self.subTest(key=key, seed=seed):
                    reference = tickets.solution(c).splitlines()
                    self.assertTrue(all(tickets.assess(c, reference).checks.values()))
                    self.assertTrue(all(tickets.assess(c, submit(c, sorted(c.broken, reverse=True))).checks.values()))
                    for count in range(len(c.broken)):
                        for done in combinations(c.broken, count):
                            score = tickets.assess(c, submit(c, done))
                            self.assertEqual(score.remaining, c.broken.difference(done))
                            self.assertFalse(all(score.checks.values()))
                            self.assertEqual(score.probes, c.probes(score.remaining))
                            self.assertTrue(any(not probe.ok for probe in score.probes))
                    for i in c.broken:
                        f = c.faults[i]
                        before = c.views(frozenset({i}))[f.host]["show running-config"]
                        after = c.views(frozenset())[f.host]["show running-config"]
                        self.assertIn(f.target, after)
                        self.assertNotEqual(before, after)
                        if f.wrong:
                            self.assertIn(f.wrong, before)
                        others = submit(c, c.broken - {i})
                        incorrect = next(h for h in c.views(c.broken) if h != f.host)
                        misplaced = [*others, "DEVICE "+incorrect, *f.context, f.target]
                        self.assertFalse(all(tickets.assess(c, misplaced).checks.values()))
                        for alias in f.aliases:
                            equivalent = [*others, "DEVICE "+f.host, *f.context, alias]
                            self.assertTrue(all(tickets.assess(c, equivalent).checks.values()))
                        if f.context:
                            wrong = [*others, "DEVICE "+f.host, "interface Loopback999", f.target]
                            self.assertFalse(all(tickets.assess(c, wrong).checks.values()))
                    for extra in (["shutdown"], ["ip route 0.0.0.0 0.0.0.0 Null0"],
                                  ["DEVICE FAKE"], reference):
                        self.assertFalse(all(tickets.assess(c, reference+extra).checks.values()))
                    for i in set(range(len(c.faults)))-c.broken:
                        extra = submit(c, [i])
                        self.assertFalse(all(tickets.assess(c, reference+extra).checks.values()))

    def test_first_device_repair_changes_views_but_not_original_case(self):
        for key in tickets.TOPICS:
            case = tickets.draw(key, 73)
            original = case.views(case.broken)
            i = min(case.broken)
            f = case.faults[i]
            partial = case.views(case.broken-{i})[f.host]["show running-config"]
            self.assertNotEqual(partial, original[f.host]["show running-config"])
            data = [*submit(case, [i]), f"run {f.host}", "TEST", "DONE"]
            result, output = task(case, key, data)
            self.assertIn(partial, output)
            self.assertEqual(result.status, "OFFEN")
            self.assertEqual(original, case.views(case.broken))
            self.assertIn(f.why, result.feedback)
            self.assertNotIn(f.why, output)

    def test_read_only_commands_editing_and_reset(self):
        for key in tickets.TOPICS:
            case = tickets.draw(key, 117)
            host, views = next(iter(case.views(case.broken).items()))
            command = next(k for k in views if k != "show running-config")
            trial = ["HELP", "MAP", "SHOW "+host+" ?", "run "+host.lower(),
                     host+" "+command, "SHOW "+host+" "+command[5:], "SHOW "+host+" invalid",
                     "DEVICE "+host, "shutdown", "TEST", "PLAN", "UNDO", "RESET "+host,
                     "DEVICE "+host, "bad input", "RESET"]
            replies = trial+tickets.solution(case).splitlines()+["TEST", "DONE"]
            result, output = task(case, key, replies)
            self.assertEqual(result.status, "OK")
            self.assertIn("keine echte IOS-Sitzung", output)
            self.assertGreaterEqual(output.count(views[command]), 2)
            self.assertNotIn("Mögliche Reparatur", output)
            self.assertIn("Mögliche Reparatur", result.feedback)
            self.assertIn("Diensttests · Simulation", output)
            self.assertNotIn("shutdown", str(result.summary()))
            self.assertNotIn("DEVICE", str(result.summary()))

    def test_scoped_plan_and_device_reset(self):
        for key in tickets.TOPICS:
            case = tickets.draw(key, 845)
            host = case.faults[min(case.broken)].host
            pressed = [*tickets.solution(case).splitlines(), "RESET "+host, "TEST", "DONE"]
            result, _ = task(case, key, pressed)
            self.assertEqual(result.status, "OFFEN")
            self.assertFalse(result.checks["Reparatur · "+host])
            self.assertTrue(result.checks["Geräte, IOS-Kontexte und Sollzeilen gültig"])
            self.assertTrue(any(not ok for k, ok in result.checks.items() if k.startswith("Diensttest")))
            for k, ok in result.checks.items():
                if k.startswith("Reparatur") and not k.endswith("· "+host):
                    self.assertTrue(ok)
            self.assertEqual(tickets.normalized("INT Gi0/2"), tickets.normalized("interface GigabitEthernet0/2"))
            self.assertNotEqual(tickets.normalized("ip access-group PROD in"),
                                tickets.normalized("ip access-group prod in"))

    def test_new_cases_are_runnable_from_both_forms_and_standalone(self):
        for i, key in enumerate(tickets.TOPICS, 1):
            bank = sprint.bank()
            for classic in (True, False):
                paper = sprint.paper(i, bank, classic=classic)
                self.assertEqual([k for k in paper if k in tickets.TOPICS], [key])
            c = tickets.draw(key, 86)
            replies = ["", "MAP", *tickets.solution(c).splitlines(), "DONE"]
            with redirect_stdout(io.StringIO()) as out, patch("builtins.input", side_effect=replies):
                self.assertEqual(sprint.play(key, bank, 86, None), 0)
            self.assertIn("Fehlersuche · 1/1", out.getvalue())
            self.assertIn("15:00", out.getvalue())

    def test_show_alias_and_post_repair_evidence(self):
        for key, host in (("T05", "LIVE"), ("T03", "WEST")):
            case = tickets.draw(key, 51)
            result, output = task(case, key, [host+" show access-lists", "SHOW "+host+" ip access-lists", "SKIP"])
            self.assertEqual(result.status, "ÜBERSPRUNGEN")
            self.assertEqual(output.count(host+"# show ip access-lists"), 2)
        case = tickets.draw("T04", 99504)
        host = case.faults[3].host
        before = case.views(frozenset({3}))[host]["show ip bgp summary"]
        after = case.views(frozenset())[host]["show ip bgp summary"]
        self.assertIn("Active", before)
        self.assertNotIn("Active", after)
        self.assertNotIn("Up/Down", after)
        self.assertNotIn("01:50", case.views(frozenset())[host]["show ip route"])
        case = tickets.draw("T02", 99708)
        trials = case.probes(frozenset({2}))
        self.assertIn(trials[1].label.split()[2], trials[-1].label)
        self.assertEqual(trials[-1].observed, "1/2")

    def test_deadlines_skips_and_aborts(self):
        case = tickets.draw("T01", 100)
        self.assertEqual(sprint.window(sprint.bank()["T01"]), 900)
        for limit in (9, 7200):
            clock = [0]
            rows = iter([*tickets.solution(case).splitlines(), "TEST", "DONE"])

            def late(_):
                row = next(rows)
                if row == "DONE":
                    clock[0] = min(900, limit)+1
                return row

            with patch.object(time, "monotonic", side_effect=lambda: clock[0]):
                result, out = task(case, "T01", late, limit)
            self.assertEqual(result.status, "ZEIT")
            self.assertNotIn(tickets.solution(case), out)
        result, _ = task(case, "T01", ["TEST", "SKIP"])
        self.assertEqual(result.status, "ÜBERSPRUNGEN")
        with self.assertRaises(KeyboardInterrupt):
            task(case, "T01", ["ABBRUCH"])


if __name__ == "__main__":
    unittest.main()
