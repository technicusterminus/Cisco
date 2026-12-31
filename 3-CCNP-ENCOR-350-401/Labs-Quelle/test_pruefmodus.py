"""Exercise every draw with deliberately healthy operational measurements."""
import io
import unittest
from contextlib import redirect_stdout
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import yaml

import abnahme as a
import pruefmodus as p
from test_abnahme import evidence


def accepts(n, cfg):
    captures = evidence(n)
    for h in a.rules(n):
        captures[h, "show running-config"] = cfg[h] + "\nend\n"
    return all(a.evaluate(n, captures).values())


class Exam(unittest.TestCase):
    def test_partition(self):
        groups = [set(p.CASES), set(p.mixed_cases.SLUG), set(p.transfer_cases.CASES)]
        self.assertEqual(groups[0], set(a.IOS))
        self.assertEqual(set.union(*groups), set(range(1, 49)))
        self.assertEqual(sum(map(len, groups)), 48)

    def test_each_remaining_fault_blocks_acceptance(self):
        for n, case in p.CASES.items():
            baseline = a.configs(n)
            with self.subTest(lab=n, state="restored"):
                self.assertTrue(accepts(n, baseline))
            for i, edit in enumerate(case.edits):
                with self.subTest(lab=n, fault=i):
                    changed = p.change(baseline[edit.host], edit)
                    self.assertFalse(accepts(n, {**baseline, edit.host: changed}))

    def test_all_draws_are_distinct_blind_and_gradeable(self):
        for n, case in p.CASES.items():
            original = yaml.safe_load((a.folder(n) / "topology.yaml").read_text(encoding="utf-8"))
            choices = p.exam_choices(n)
            self.assertEqual(len(choices), 10)
            seen = set()
            expected = [s for size in (2, 3) for s in combinations(case.edits, size)]
            for i, (doc, selected) in enumerate(zip(choices, expected, strict=True)):
                with self.subTest(lab=n, draw=i):
                    self.assertEqual(doc["lab"], choices[0]["lab"])
                    self.assertEqual(doc["annotations"], choices[0]["annotations"])
                    self.assertEqual(doc["links"], original["links"])
                    notes = doc["lab"]["notes"]
                    self.assertIn(case.target, notes)
                    self.assertIn(case.control, notes)
                    self.assertIn(f"{p.minutes(n)} Minuten", notes)
                    self.assertNotRegex(notes.lower(), r"show |solutions/|musterlösung|teil [ab] ")
                    self.assertEqual("Lokaler Labzugang" in notes, n in (11, 16, 19))
                    self.assertEqual(" ".join(doc["annotations"][-1]["text_content"].split()), case.target)
                    active = {}
                    for node, source in zip(doc["nodes"], original["nodes"], strict=True):
                        self.assertEqual({**node, "configuration": ""}, {**source, "configuration": ""})
                        host = node["label"]
                        cfg = node["configuration"]
                        if host == "API-CLIENT":
                            self.assertEqual(cfg, source["configuration"])
                        active[host] = "\n".join(x["content"] for x in cfg) if isinstance(cfg, list) else cfg or ""
                    intended = a.configs(n).copy()
                    if n == 18:
                        for node in original["nodes"]:
                            if node["label"] in ("SW1", "SW2"):
                                intended[node["label"]] = node["configuration"]
                    for edit in selected:
                        intended[edit.host] = p.change(intended[edit.host], edit)
                    self.assertTrue(active == intended, "Unbeabsichtigte Änderung an der Startkonfiguration")
                    seen.add(tuple(active.values()))
                    self.assertFalse(accepts(n, active))
            self.assertEqual(len(seen), 10)

    def test_cli_export_and_roundtrip(self):
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            folder = Path(temp) / "cml"
            for n in (3, 19, 37, 48):
                with patch("sys.argv", ["pruefmodus.py", str(n), "--nur-datei", "--ordner", str(folder)]):
                    self.assertEqual(p.main(), 0)
                path, = folder.glob(f"exam-{n:02d}-????????.yaml")
                self.assertTrue(yaml.safe_load(path.read_text(encoding="utf-8")) in p.exam_choices(n))

    def test_transfer_and_partial_netflow(self):
        with patch("sys.argv", ["pruefmodus.py", "38"]), patch.object(p.transfer_cases, "run", return_value=1) as run:
            self.assertEqual(p.main(), 1)
            run.assert_called_once_with(38)
        with patch.object(p.subprocess, "call", return_value=0) as call:
            p.assessment(18)
            self.assertEqual(call.call_args.args[0][-2:], ["18", "--netflow"])
            self.assertEqual(call.call_args.kwargs["env"]["ENCOR_PROFILE"], "0")
        with patch("sys.argv", ["abnahme.py", "18", "--netflow"]), patch.object(a, "read_block", return_value=""), \
                patch.object(a, "decide", side_effect=AssertionError), redirect_stdout(io.StringIO()):
            self.assertEqual(a.main(), 1)

    def test_budget_and_technical_result_both_count(self):
        for elapsed, grade, expected in ((1500, 0, 0), (1500.1, 0, 1), (200, 1, 1), (200, 2, 2)):
            with patch("builtins.input", side_effect=["", "", "a", "b", "c", "d"]), \
                    patch.object(p.time, "monotonic", side_effect=[0, 100, elapsed]), \
                    patch.object(p, "assessment", return_value=grade), redirect_stdout(io.StringIO()):
                self.assertEqual(p.session(3, Path("exam.yaml")), expected)

    def test_rounds_cover_the_curriculum_without_repeats(self):
        seen = set()
        for blocks in p.ROUNDS.values():
            self.assertEqual(len(blocks), 5)
            used = set()
            for i, block in enumerate(blocks):
                self.assertTrue(block)
                self.assertTrue(used.isdisjoint(block))
                used.update(block)
                allowed = set(p.transfer_cases.CASES) if i % 2 else set(p.CASES) | set(p.mixed_cases.SLUG)
                self.assertTrue(set(block) <= allowed)
            seen.update(used)
        self.assertEqual(seen, set(range(1, 49)))

    def test_menu_round_does_not_hide_a_failed_section(self):
        with patch("sys.argv", ["pruefmodus.py", "--menue"]), \
                patch("builtins.input", side_effect=["49", "R"] + [""] * 5), \
                patch.object(p, "practice", side_effect=[0, 1, 0, 0, 0]) as practice, \
                redirect_stdout(io.StringIO()) as log:
            self.assertEqual(p.main(), 1)
            self.assertEqual(practice.call_count, 5)
            self.assertIn("4 von 5", log.getvalue())
        with patch("sys.argv", ["pruefmodus.py", "--runde"]), \
                patch("builtins.input", return_value=""), patch.object(p, "practice", return_value=2), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(p.main(), 2)

    def test_unmatched_edit_cannot_silently_disappear(self):
        with self.assertRaises(ValueError):
            p.change("hostname R1\n", p.CASES[1].edits[0])


if __name__ == "__main__":
    unittest.main()
