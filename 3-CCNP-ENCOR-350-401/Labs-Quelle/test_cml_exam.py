from contextlib import redirect_stdout
from io import StringIO, BytesIO
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch, MagicMock
import cml_exam as exam


class TestExam(TestCase):
    def attempt(self, results, self_test=True, blind=False, services=True):
        args = SimpleNamespace(lab="05", url="https://example.invalid", user="test",
                               count=2, blind=blind, insecure=False, self_test=self_test)
        client = MagicMock()
        client.importieren.return_value = "new"
        client.knoten.return_value = [{"id":"a","state":"BOOTED","label":"R1"}]
        client.zustand.return_value = "STOPPED"
        self.output = StringIO()
        with (patch.object(exam.api, "Cml", return_value=client),
              patch.object(exam.grader, "CmlKonsole"),
              patch.object(exam.grader, "cml_elternports_pruefen"),
              patch.object(exam.grader, "zufall_ziehen", return_value=[1,2]),
              patch.object(exam.time, "sleep"),
              patch.object(exam, "restore"),
              patch.object(exam, "verify_services", return_value=services),
              patch.object(exam, "grade", side_effect=results),
              patch.object(exam.encor_hub, "record") as record,
              patch("builtins.input", return_value=""),
              redirect_stdout(self.output)):
            try:
                return exam.run(args, "test"), record
            finally:
                self.assertEqual([(c.args[0],c.args[1]) for c in client.rufen.call_args_list],
                                 [(verb,"/api/v0/labs/new"+p) for verb,p in
                                  [("PUT","/start"),("PUT","/stop"),("PUT","/wipe"),("DELETE","")]])
                if self_test:
                    record.assert_not_called()

    def test_delayed_baseline(self):
        ok = dict.fromkeys(range(1,7),"gelöst")
        self.assertEqual(self.attempt([ok, {**ok,1:"offen",2:"offen"}, ok])[0],0)

    def test_abort(self):
        with self.assertRaises(RuntimeError):
            self.attempt([{1:"keine Antwort",2:"wartet"}]*3)

    def test_unrelated_fault(self):
        ok = dict.fromkeys(range(1,7),"gelöst")
        code, log = self.attempt([{**ok,1:"offen",2:"offen"}, {**ok,4:"offen"}, {**ok,4:"offen"}],False)
        self.assertEqual(code,1)
        log.assert_called_once_with("05",False,"Grader CML Exam")

    def test_blind_session(self):
        ok = dict.fromkeys(range(1, 7), "gelöst")
        code, log = self.attempt([{**ok, 1: "offen", 2: "offen"}, ok], False, True)
        self.assertEqual(code, 0)
        log.assert_called_once_with("05", True, "Grader CML Exam")
        brief = self.output.getvalue().split("Ergebnis nach")[0]
        self.assertIn("change window", brief)
        self.assertNotIn("Baseline verified", brief)
        self.assertNotIn("SW1", brief)
        self.assertNotIn("SW2", brief)

    def test_blind_copy(self):
        for number in exam.BRIEFS:
            lab = exam.grader.lab_holen(number)
            raw = exam.api.variante(exam.api.ROOT / "CML-Labs" / lab["slug"] / "topology-repair.yaml").read_text(encoding="utf8")
            data = exam.yaml.safe_load(exam.blind_copy(raw, "Incident", exam.incident(number)))
            original = exam.yaml.safe_load(raw)
            self.assertEqual(original["links"], data["links"])
            self.assertEqual([n["configuration"] for n in original["nodes"]], [n["configuration"] for n in data["nodes"]])
            self.assertFalse(data["annotations"])
            self.assertFalse(data["lab"]["notes"])
            self.assertNotRegex(str(data["lab"]), r"(?i)ospf|bgp|lacp|ticket|show |ping ")

    def test_service_failure(self):
        ok = dict.fromkeys(range(1, 7), "gelöst")
        code, log = self.attempt([{**ok, 1: "offen", 2: "offen"}, ok], False, True, False)
        self.assertEqual(code, 1)
        log.assert_called_once_with("05", False, "Grader CML Exam", "verification")

    def test_blind_regression_cause(self):
        ok = dict.fromkeys(range(1, 7), "gelöst")
        broken = {**ok, 6: "offen"}
        code, log = self.attempt([{**ok, 1: "offen", 2: "offen"}, broken, broken], False, True)
        self.assertEqual(code, 1)
        log.assert_called_once_with("05", False, "Grader CML Exam", "impact")

    def test_independent_checks(self):
        for status in (True, False, None):
            with patch.object(exam.grader, "pruefe_teil_a", return_value=[(("R1", "test"), status, "")]):
                with redirect_stdout(StringIO()):
                    self.assertEqual(exam.verify_services({}, None), bool(status))
        with patch.object(exam.grader, "pruefe_teil_a", return_value=[]):
            self.assertFalse(exam.verify_services({}, None))

    def test_blind_incompatible_counts(self):
        lab = {"faults": [{"nicht_mit": [2,3]}, {"nicht_mit": [3]}, {}]}
        self.assertEqual(exam.blind_count(lab), 1)
        with self.assertRaises(ValueError):
            exam.blind_count({"faults": []})

    def test_rejected_start_removes_never_started_import(self):
        client = MagicMock()
        client.importieren.return_value = "new"
        client.zustand.return_value = "DEFINED_ON_CORE"
        failure = exam.HTTPError("local", 400, "Bad Request", {}, BytesIO(b'{"description":"No free nodes"}'))
        client.rufen.side_effect = [failure, None]
        args = SimpleNamespace(lab="05", url="local", user="test", blind=True, insecure=False)
        with (patch.object(exam.api, "Cml", return_value=client),
              patch.object(exam, "wait") as waiting,
              patch.object(exam.encor_hub, "record") as record,
              redirect_stdout(StringIO()),
              self.assertRaisesRegex(SystemExit, "No free nodes")):
            exam.run(args, "test")
        record.assert_not_called()
        waiting.assert_not_called()
        self.assertEqual([c.args[:2] for c in client.rufen.call_args_list],
                         [("PUT","/api/v0/labs/new/start"),("DELETE","/api/v0/labs/new")])
