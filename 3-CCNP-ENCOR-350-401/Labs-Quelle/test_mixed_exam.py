"""Offline acceptance checks for the six timed, bilingual CML tickets."""
import io
import os
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import yaml

import mixed_cases as m
from test_mixed_cases import sample


def configs(doc):
    return tuple(node["configuration"] for node in doc["nodes"])


def score_with_old_measurements(n, doc):
    data = sample(n)
    for node in doc["nodes"]:
        data[node["label"]][m.RUN] = node["configuration"] + "end\n"
    return m.grade(n, data)


class Exam(unittest.TestCase):
    def test_blind_cases_keep_topology_and_hide_variant(self):
        for n in m.SLUG:
            legacy = {configs(m.topology(n, i)) for i in range(len(m.changes(n))+1)}
            normal = m.topology(n, 0)
            reference = m.exam_topology(n, (0,0,0))
            seen = set()
            for selectors in product((0,1), repeat=3):
                with self.subTest(lab=n, selectors=selectors):
                    doc = m.exam_topology(n, selectors)
                    self.assertNotIn(configs(doc), legacy | seen)
                    seen.add(configs(doc))
                    self.assertEqual(doc["lab"], reference["lab"])
                    self.assertEqual(doc["links"], normal["links"])
                    self.assertEqual(doc["annotations"], normal["annotations"])
                    for node, original in zip(doc["nodes"], normal["nodes"], strict=True):
                        self.assertEqual({**node, "configuration":""}, {**original, "configuration":""})
                    notes = doc["lab"]["notes"]
                    for phrase in ("Betriebsfreigabe", "Service acceptance",
                                   "30 min" if n == 48 else "25 min", f"mixed_cases.py {n} grade"):
                        self.assertIn(phrase, notes)
                    self.assertNotRegex(notes.lower(), r"show |no shutdown|configure terminal|lösung|solution|sequence ")
                    self.assertFalse(all(score_with_old_measurements(n, doc).values()))
            self.assertEqual(len(seen), 8)
            self.assertTrue(all(score_with_old_measurements(n, normal).values()))

    def test_omitting_any_single_repair_still_fails(self):
        # Even if the other two issues have been repaired, a stale green
        # measurement from a reference setup must not mask this one.
        for n in m.SLUG:
            seen = set()
            for selectors in product((0,1), repeat=3):
                edits = list(m.exam_edits(n, *selectors))
                # One VLAN or DTP change on a bundle affects all three ports.
                layers = [[edits[0]], edits[1::2], edits[2::2]] if n == 37 else [[e] for e in edits]
                self.assertEqual(len(layers), 3)
                for layer in layers:
                    if tuple(layer) in seen:
                        continue
                    seen.add(tuple(layer))
                    with self.subTest(lab=n, remaining=layer):
                        doc = m.assemble(n, layer, "", "", "")
                        self.assertFalse(all(score_with_old_measurements(n, doc).values()))
            self.assertEqual(len(seen), 6)

    def test_export_other_lab_ignores_corrupt_history_and_never_overwrites(self):
        choices = [{"nodes":[{"label":"R1", "configuration":str(i)}], "lab":{"title":"New"}}
                   for i in range(10)]
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for i, choice in enumerate(choices[:-1]):
                path = folder / f"exam-01-{i:08x}.yaml"
                m.save({**choice, "lab":{"title":"Old"}}, path)
                os.utime(path, (100+i,100+i))
            for i, content in enumerate((b"nodes: [", b"\xff", b"[]", b"{}", b"nodes: 3"), 10):
                (folder / f"exam-01-{i:08x}.yaml").write_bytes(content)
            m.save(choices[-1], folder / "exam-02-000000ff.yaml")
            before = {f:f.read_bytes() for f in folder.iterdir()}
            with patch("random.getrandbits", side_effect=[0,10,255]):
                new = m.export_exam(1, choices, folder)
            self.assertEqual(new, folder / "exam-01-000000ff.yaml")
            self.assertEqual(yaml.safe_load(new.read_text(encoding="utf-8")), choices[-1])
            self.assertEqual(before, {f:f.read_bytes() for f in before})
            with patch("random.getrandbits", return_value=0), self.assertRaises(FileExistsError):
                m.export_exam(1, choices, folder)
            self.assertEqual(before, {f:f.read_bytes() for f in before})

    def test_exam_choices(self):
        for n in m.SLUG:
            self.assertEqual(m.exam_choices(n),
                             [m.exam_topology(n,s) for s in product((0,1), repeat=3)])

    def test_exam_cli_generates_private_cycle(self):
        cwd = Path.cwd()
        with TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                seen = set()
                for i in range(8):
                    output = io.StringIO()
                    with patch("sys.argv", ["mixed_cases.py","44","exam"]), redirect_stdout(output):
                        m.main()
                    path = Path(output.getvalue().strip())
                    self.assertRegex(path.name, r"^exam-44-[0-9a-f]{8}\.yaml$")
                    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
                    self.assertNotIn(configs(doc), seen)
                    seen.add(configs(doc))
                self.assertEqual(len(list(Path().iterdir())), 8)
            finally:
                os.chdir(cwd)
