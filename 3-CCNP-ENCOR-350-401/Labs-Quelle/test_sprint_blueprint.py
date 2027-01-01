"""Regression checks for the five offline finals and their original blind-test findings."""
from contextlib import redirect_stdout
from itertools import combinations
import io
import random
import re
import time
import unittest
from unittest.mock import patch

import sprint
from sprint_blueprint import DOMAINS, FORMS, breakdown
from sprint_catalog import BRIEFS
from sprint_cml import Sprint, startup, omit_empty_reentries


class Blueprint(unittest.TestCase):
    def test_domain_mix_and_no_repeat_items(self):
        bank = sprint.bank()
        used = []
        for n, rows in enumerate(FORMS, 1):
            keys = sprint.paper(n, bank)
            self.assertCountEqual(keys, " ".join(rows).split())
            self.assertTrue(all(k in bank for k in keys))
            self.assertEqual(len(keys), 49 if n == 1 else 48)
            self.assertIn(f"T{n:02d}", keys)
            self.assertEqual(sum(k.startswith("K") for k in keys), 10)
            self.assertEqual(sum(k.startswith("B") for k in keys), 1)
            self.assertTrue(any(k.startswith("SEC") for k in keys))
            self.assertTrue(any(k.startswith("AUT") for k in keys))
            self.assertFalse({"K50", "AUT07"} <= set(keys))
            self.assertFalse({"D08", "S73"} <= set(keys))
            results = [sprint.Result(k, "", "", "OK", 0, {}, "") for k in keys]
            for i, status in enumerate(("ZEIT", "ÜBERSPRUNGEN", "OFFEN")):
                results[i].status = status
            profile = breakdown(results)
            self.assertEqual(len(profile), 6)
            self.assertEqual(sum(d["correct"] for d in profile), len(keys)-3)
            for d, (name, weight) in zip(profile, DOMAINS):
                self.assertEqual(d["domain"], name)
                # The domain mix of the original paper remains intact. The
                # extra practical counts in its real primary domain.
                ticket = f"T{n:02d}"
                has_ticket = ticket in rows[profile.index(d)].split()
                before = d["total"] - int(has_ticket)
                self.assertLess(abs(100*before/(len(keys)-1)-weight), 1)
                self.assertLessEqual(abs(100*d["total"]/len(keys)-weight), 2.5)
            self.assertEqual(breakdown(results[:1]), [])
            self.assertGreater(sum(sprint.window(bank[k]) for k in keys), 7200)
            used.extend(keys)
        self.assertEqual(len(used), 241)
        for i, (_, weight) in enumerate(DOMAINS):
            count = sum(len(form[i].split()) for form in FORMS)
            self.assertLess(abs(100*count/len(used)-weight), 1)
        self.assertEqual(len(set(used)), len(used))
        for group, count in (("T", 5), ("X", 57), ("K", 50), ("SEC", 8), ("AUT", 8)):
            self.assertCountEqual([k for k in used if k.startswith(group)],
                                  [f"{group}{n:02}" for n in range(1, count+1)])

    def test_same_clock_for_single_task_and_report(self):
        item = sprint.Result("X01", "Timing", "Analyse", "OK", 3.2, {}, "")
        with redirect_stdout(io.StringIO()) as out:
            sprint.report([item], "X01", 42, 4.001)
        self.assertEqual(out.getvalue().count("00:04"), 2)
        self.assertEqual(item.summary()["seconds"], 4)

    def test_seeded_difficulty(self):
        for rows in FORMS:
            nums = sorted(int(k[1:]) for k in " ".join(rows).split() if k.startswith("K"))
            for seed in range(250):
                plan = sprint.variant_plan(nums, seed)
                self.assertLessEqual(sum(healthy for healthy, _ in plan.values()), 2)
                forced = [BRIEFS[n-1].changes.split("/")[c] for n, (ok,c) in plan.items()
                          if not ok and c is not None]
                self.assertGreaterEqual(sum(len(s) >= 2 for s in forced), 8)
        for n in range(1, 6):
            tasks = [sprint.draw(int(k[1:]), 97100+n) for k in " ".join(FORMS[n-1]).split()
                     if k.startswith("K")]
            self.assertLessEqual(sum(t.intact for t in tasks), 2)
            self.assertGreaterEqual(sum(not t.intact and len(t.edits) >= 2 for t in tasks), 8)

    def test_every_answer_pair_and_malformed_input(self):
        bank = sprint.bank()
        for i in range(1, 58):
            entry = bank[f"X{i:02}"]
            self.assertEqual(entry["count"], 2)
            self.assertEqual(sprint.window(entry), 120)
            original = entry["options"]
            self.assertEqual(len(set(original)), 5)
            shuffled = original[:]
            random.Random(i).shuffle(shuffled)
            for a, b in combinations(range(5), 2):
                valid = {shuffled[a], shuffled[b]} == set(original[:2])
                inputs = ["1", "3 3", "1 2 3", "0 1", "2,,3", f"{b+1}, {a+1}"]
                with patch("builtins.input", side_effect=inputs) as read, redirect_stdout(io.StringIO()):
                    result = sprint.selection(entry, time.monotonic()+120, random.Random(i))
                self.assertEqual(read.call_count, len(inputs))
                self.assertEqual(all(result.values()), valid, (entry["id"], a, b))

    def test_peer_evidence_is_available_after_renumbering(self):
        for seed in (97611, 350401, 57):
            for number, peer, expected in (
                (1, "R2", ["ip ospf hello-interval 3", "ip ospf dead-interval 12"]),
                (13, "SW1", ["interface Port-channel1", "switchport trunk native vlan 99",
                             "switchport trunk allowed vlan 10,20"]),
                (14, "SW1", ["interface Port-channel2", "switchport trunk allowed vlan 10,20"]),
                (17, "R2", ["standby 10 priority 100"]),
                (30, "CE2", ["ip mtu 1400", "ip address 203.0.113.1", "tunnel source GigabitEthernet"]),
                (45, "DS2", ["name CAMPUS", "revision 1"]),
            ):
                s = sprint.draw(number, seed)
                name = s.names[peer]
                self.assertIn(name, s.order)
                self.assertTrue(any(name in link for link in s.links))
                with patch("builtins.input", side_effect=["run "+name, "DONE"]), redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(sprint.block(time.monotonic()+15, s), "")
                for evidence in expected:
                    self.assertIn(s.translate(evidence, peer), out.getvalue())

    def test_repeated_ports_and_modes(self):
        for n in range(1, 51):
            for choice in range(len(BRIEFS[n-1].changes.split("/"))):
                task = Sprint(n, 33, choice=choice, intact=False)
                for text in task.config.values():
                    self.assertEqual(omit_empty_reentries(text), text)
                    modes = re.findall("^spanning-tree mode .*", text, re.M)
                    self.assertLessEqual(len(modes), 1)
                    if task.lab in (6, 12, 26, 29, 31):
                        self.assertEqual(startup(text, task.lab), text)
        timers = Sprint(1, 12, choice=2, intact=False)
        self.assertIn("ip ospf dead-interval 15", timers.config[timers.device])
        self.assertIn("ip ospf dead-interval 12", sprint.sprint_grade.answer(timers))
        text = "interface Loopback0\n ip address 1.1.1.1 255.255.255.255\ninterface Loopback0\n"
        self.assertEqual(omit_empty_reentries(text), text[:text.rindex("interface")])
        self.assertEqual(omit_empty_reentries("interface Loopback0\n"), "interface Loopback0\n")


if __name__ == "__main__":
    unittest.main()
