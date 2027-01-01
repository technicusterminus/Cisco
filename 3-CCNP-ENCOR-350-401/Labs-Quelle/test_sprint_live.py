"""Network-free checks of the timed handoff to the CML incident grader."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

import incident_cml
from incident_cml_build import SEEDS, build, mapped
import sprint


class CmlHandoff(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.bank = sprint.bank()

    def cli(self, key, *flags):
        argv = ["sprint.py", key, "--ordner", str(self.folder), "--seed", "48", *flags]
        with patch("sys.argv", argv):
            return sprint.main()

    def test_export_never_prompts_or_connects(self):
        with patch("builtins.input") as read, patch.object(incident_cml, "settings") as settings, \
                patch.object(incident_cml, "check") as check, redirect_stdout(io.StringIO()):
            for key in SEEDS:
                self.assertEqual(self.cli(key, "--export"), 0)
                path = self.folder / f"sprint-{key}-48.yaml"
                self.assertEqual(yaml.safe_load(path.read_text(encoding="utf-8")), build(key, 48).document())
            self.assertEqual(self.cli("P2", "--klassisch", "--export"), 0)
            self.assertEqual(len(list(self.folder.glob("sprint-K*.yaml"))), 2)
            self.assertEqual(len(list(self.folder.glob("sprint-T*.yaml"))), 5)
            self.assertEqual(self.cli("B01", "--export"), 2)
            read.assert_not_called()
            settings.assert_not_called()
            check.assert_not_called()

    def test_only_done_grades_the_devices_and_solution_is_delayed(self):
        for key in SEEDS:
            log = io.StringIO()
            lab = build(key, 48)
            solution = mapped(sprint.sprint_incident.solution(lab.case))
            with self.subTest(key=key), redirect_stdout(log), \
                    patch.dict(os.environ, CML_PASSWORD="private-password"), \
                    patch("builtins.input", side_effect=["", "TEST", "run SECRET", "done"]), \
                    patch.object(sprint.sprint_incident, "work") as offline, \
                    patch.object(incident_cml, "check", return_value={"Verkehr": True}) as check, \
                    patch.object(sprint, "report") as report:
                self.assertEqual(self.cli(key, "--cml", "--controller", "https://cml.test",
                                          "--user", "learner", "--lab-id", "lab-42", "--insecure"), 0)
                check.assert_called_once()
                actual, options = check.call_args.args
                self.assertEqual(actual.title, lab.title)
                self.assertEqual(options, incident_cml.Connection(
                    "https://cml.test", "learner", "private-password", True, "lab-42"))
                offline.assert_not_called()
                output = log.getvalue()
                self.assertIn("15:00", output)
                self.assertIn("isolierten Übungslab", output)
                self.assertIn("Testverkehr" if key in ("T03", "T05") else "vorübergehend ab", output)
                self.assertIn(lab.title, output)
                self.assertNotIn("SECRET", output)
                self.assertNotIn("private-password", output)
                self.assertNotIn(solution, output)
                self.assertIn(solution, report.call_args.args[0][0].feedback)

    def test_no_probes_on_skip_abort_or_late_done(self):
        with patch.object(incident_cml, "settings"), patch.object(incident_cml, "check") as check, \
                redirect_stdout(io.StringIO()) as log:
            for line, code in (("SKIP", 1), ("ABBRUCH", 2), ("DONE", 1)):
                now = [0]

                def reply(prompt):
                    if "Enter" in prompt:
                        return ""
                    now[0] = 901
                    return "DONE"

                with patch("builtins.input", side_effect=reply if line == "DONE" else ["", line]), \
                        patch.object(sprint.time, "monotonic", side_effect=lambda: now[0]):
                    self.assertEqual(self.cli("T02", "--cml"), code)
            check.assert_not_called()
            for status in ("ÜBERSPRUNGEN", "Abgebrochen", "ZEIT"):
                self.assertIn(status, log.getvalue())

    def test_startup_error_keeps_other_tasks_playable(self):
        with patch.object(incident_cml, "settings", side_effect=ValueError("private-url")), \
                patch.object(incident_cml, "check") as check, patch.object(Path, "home", return_value=self.folder), \
                patch.object(sprint, "paper", return_value=["T01", "B01"]), \
                patch("builtins.input", side_effect=["", "SKIP"]), redirect_stdout(io.StringIO()) as log:
            self.assertEqual(self.cli("T01", "--cml"), 2)
            self.assertEqual(self.cli("P1", "--cml"), 1)
            check.assert_not_called()
            self.assertNotIn("private-url", log.getvalue())
            self.assertIn("B01 · BGP", log.getvalue())
            self.assertIn("ÜBERSPRUNGEN", log.getvalue())

    def test_live_grading_pauses_both_clocks_even_on_failure(self):
        for trial, outcome in enumerate(({"Probe": True}, {"Probe": False}, {}, {"Probe": "yes"},
                                         OSError("private"), TimeoutError("private"), ValueError("private"),
                                         SystemExit("private"), RuntimeError("private"))):
            folder = self.folder / str(trial)
            now = [0]

            def read(prompt):
                if "Enter" in prompt:
                    now[0] += 300
                    return ""
                if now[0] == 300:
                    now[0] += 899
                    return "DONE"
                now[0] += 12
                return "SKIP"

            def grade(*_):
                now[0] += 8000
                if isinstance(outcome, BaseException):
                    raise outcome
                return outcome

            with self.subTest(trial=trial), redirect_stdout(io.StringIO()) as log, \
                    patch.object(incident_cml, "settings", return_value="private"), \
                    patch.object(incident_cml, "check", side_effect=grade), \
                    patch.object(sprint, "paper", return_value=["T01", "B01"]), \
                    patch.object(sprint.time, "monotonic", side_effect=lambda: now[0]), \
                    patch.object(Path, "home", return_value=folder), patch("builtins.input", side_effect=read):
                self.assertEqual(sprint.play("P1", self.bank, 47, folder, cml=True), 1)
                saved = next((folder / ".encor-sprints").glob("*.json")).read_text(encoding="utf-8")
                self.assertNotIn("private", saved + log.getvalue())
                data = json.loads(saved)
                first, second = data["results"]
                self.assertEqual(data["elapsed"], 911)
                self.assertEqual(first["seconds"], 899)
                self.assertEqual(first["status"], "OK" if trial == 0 else "OFFEN")
                if trial >= 2:
                    self.assertIn(sprint.LIVE_ERROR, first["open"])
                self.assertEqual(second["status"], "ÜBERSPRUNGEN")
                self.assertEqual(second["seconds"], 12)


if __name__ == "__main__":
    unittest.main()
