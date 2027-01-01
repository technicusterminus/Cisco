"""End-to-end guards for the open counterfactual after a timed change."""
from contextlib import redirect_stdout
import io
import random
import time
import unittest
from unittest.mock import patch

import sprint
from sprint_catalog import BRIEFS
from sprint_cml import Sprint, expanded
from sprint_grade import answer, worksheet
from sprint_proof import proof


class Counterfactuals(unittest.TestCase):
    def play(self, s, rows, *, cml=False, seconds=100):
        with patch("builtins.input", side_effect=rows), redirect_stdout(io.StringIO()) as display:
            r = sprint.task({"id": s.id, "topic": s.brief.topic}, s, cml,
                            time.monotonic()+seconds, random.Random(3))
        return r, display.getvalue()

    def test_all_locations_and_negative_controls(self):
        for number, brief in enumerate(BRIEFS, 1):
            for i, changes in enumerate(brief.changes.split("/")):
                with self.subTest(k=number, changes=changes):
                    s = Sprint(number, 37+i, choice=i, intact=False)
                    check = proof(s)
                    self.assertEqual(check, proof(s))
                    self.assertNotIn(check.prompt, s.doc["lab"]["notes"])
                    self.assertNotIn(check.explanation, s.doc["lab"]["notes"])
                    left, right = check.expected.split()
                    self.assertNotEqual(left, right)
                    self.assertFalse(any(check.grade(f"{right} {left}").values()))
                    self.assertFalse(any(check.grade(f"{left} {right} extra").values()))
                    submission = answer(s).splitlines()+["DONE"]
                    for change, reply, status in (
                        (submission, check.expected, "OK"),
                        (submission, left+" ?", "OFFEN"),
                        (submission, "? "+right, "OFFEN"),
                        (["KEEP", "DONE"], check.expected, "OFFEN"),
                    ):
                        r, out = self.play(s, change+[reply])
                        self.assertEqual(r.status, status)
                        self.assertNotIn(check.explanation, out)
                        self.assertIn(check.explanation, r.feedback)
                        self.assertNotIn(reply, r.summary()["open"])

    def test_keep_and_capture_both_require_proof(self):
        for number in range(1, 51):
            s = Sprint(number, 71, intact=True)
            correct = proof(s).expected
            capture = s.translate(expanded(s.base[s.host]), s.host)+"\nend"
            for cml, text in ((True, capture), (False, "KEEP")):
                with self.subTest(k=number, cml=cml):
                    for reply, status in ((correct, "OK"), ("? ?", "OFFEN")):
                        r, _ = self.play(s, text.splitlines()+["DONE", reply], cml=cml)
                        self.assertEqual(r.status, status)

    def test_no_second_clock_or_early_reveal(self):
        s = Sprint(1, 19, intact=True)
        for limit in (30, 7200):
            clock = [0]
            rows = iter(["KEEP", "DONE", proof(s).expected])
            def slow_input(prompt):
                row = next(rows)
                if row == proof(s).expected:
                    clock[0] = min(300, limit)+1
                return row
            with patch.object(time, "monotonic", side_effect=lambda: clock[0]):
                result, out = self.play(s, slow_input, seconds=limit)
            self.assertEqual(result.status, "ZEIT")
            self.assertNotIn(proof(s).explanation, out)
        for before in ([], ["KEEP", "DONE"]):
            result, out = self.play(s, before+["SKIP"])
            self.assertEqual(result.status, "ÜBERSPRUNGEN")
            self.assertEqual("Im Sollzustand" in out, bool(before))
            with self.assertRaises(KeyboardInterrupt):
                self.play(s, before+["ABBRUCH"])

    def test_inspection_is_read_only_and_malformed_input_is_retried(self):
        s = Sprint(27, 38, intact=False)
        r, out = self.play(s, answer(s).splitlines()+[
            "DONE", "run "+s.names["R1"], "", "1", "1 2 3", proof(s).expected])
        self.assertIn("router-id 1.1.1.2", out)
        self.assertEqual(r.status, "OK")
        self.assertEqual(out.count("Zwei Werte mit Leerzeichen"), 3)

    def test_answers_follow_the_renumbered_exhibits(self):
        for seed in range(6):
            def values(n):
                return set(proof(Sprint(n, seed)).expected.split())
            for branch, next_hop in ((0, "10.0.12.2"), (1, "10.0.23.1")):
                s = Sprint(24, seed, choice=branch)
                self.assertEqual(proof(s).expected.split(),
                                 [s.translate(ip, s.host) for ip in (next_hop, "10.255.0.2")])
            self.assertEqual(values(15), {"8193", "4098"})
            self.assertEqual(values(21), {"5", "10"})
            self.assertEqual(values(23), {"20", "50"})
            self.assertEqual(values(27), {"1", "0"})
            self.assertEqual(values(28), {"1360", "1240"})
            self.assertEqual(values(42), {"5", "7"})
            s = Sprint(45, seed)
            for vl in ("30", "20"):
                self.assertIn("VLAN "+s.vlans[vl], proof(s).prompt)
            self.assertEqual(values(45), {s.names["DS1"], s.names["DS2"]})
            s = Sprint(48, seed)
            self.assertEqual(set(proof(s).expected.split()), {f"10.{s.blocks['0']}.{net}.2" for net in (12, 13)})

    def test_equivalent_ios_spellings_preserve_scope(self):
        for n, original, alternate in ((14, "spanning-tree portfast", "spanning-tree portfast edge"),
                                       (39, "send-community", "send-community standard"),
                                       (43, "eq 80", "eq www"), (29, "interface Tunnel0", "int Tu0"),
                                       (13, "interface Port-channel1", "int Po 1")):
            s = Sprint(n, 2, choice=0, intact=False)
            lines = answer(s)
            self.assertIn(original, lines)
            self.assertTrue(all(worksheet(s, lines.replace(original, alternate)).values()))
            self.assertFalse(all(worksheet(s, lines.replace(original, alternate+" extra")).values()))


if __name__ == "__main__":
    unittest.main()
