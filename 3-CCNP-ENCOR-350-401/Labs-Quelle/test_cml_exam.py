from contextlib import redirect_stdout
from io import StringIO, BytesIO
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch, MagicMock
import cml_exam as exam
from blind_pool import CASES, next_lab, topic_results
import json
from pathlib import Path
from tempfile import TemporaryDirectory


class TestExam(TestCase):
    def attempt(self, results, self_test=True, blind=False, services=True, expert=False):
        args = SimpleNamespace(lab="10" if expert else "05", expert=expert, url="https://example.invalid", user="test",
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
        self.assertEqual(log.call_args.args[:4], ("05", True, "Grader CML Blind", None))
        self.assertEqual(len(log.call_args.args[4]["topics"]), 2)
        brief = self.output.getvalue().split("Ergebnis nach")[0]
        self.assertIn("change window", brief)
        self.assertNotIn("Baseline verified", brief)
        self.assertNotIn("SW1", brief)
        self.assertNotIn("SW2", brief)

    def test_expert_traffic_overrides_green_config(self):
        ok = dict.fromkeys(range(1, 6), "gelöst")
        for value in (True, False):
            with patch.object(exam.challenge, "draw", return_value=(1, 2)), \
                    patch.object(exam.challenge, "verify_traffic", return_value=value) as traffic:
                code, log = self.attempt([{**ok, 1: "offen", 2: "offen"}, ok], False, True, expert=True)
                self.assertEqual(code, int(not value))
                self.assertEqual(traffic.call_args.args[0], 10)
                details = log.call_args.args[4]
                self.assertEqual(details["topics"][0]["ok"], value)
                self.assertTrue(details["expert"])
                self.assertIn("within 15 minutes", self.output.getvalue())
                if not value:
                    self.assertEqual(details["topics"][0]["cause"], "verification")

    def test_blind_copy(self):
        self.assertEqual(len(CASES), 34)
        labs = {lab["num"]: lab for lab in exam.grader.load_labs([], alt=True) if lab.get("faults")}
        self.assertEqual(set(labs), set(CASES))
        for number, lab in labs.items():
            self.assertIn(len(CASES[number][0].split()), [1, len(lab["faults"])])
            self.assertTrue(lab["checks"])
            faults = lab["faults"]
            healthy = dict.fromkeys(range(1, len(faults)+1), "gelöst")
            for n in range(1, min(3, len(faults))+1):
                for chosen in exam.combinations(healthy, n):
                    if any(set(chosen).intersection(faults[k-1].get("nicht_mit", [])) for k in chosen):
                        continue
                    before = {**healthy, **dict.fromkeys(chosen, "offen")}
                    codes = CASES[number][0].split()
                    codes = codes * len(faults) if len(codes) == 1 else codes
                    rows = topic_results(number, before, healthy, chosen)
                    self.assertTrue(all(r["ok"] for r in rows))
                    self.assertEqual({r["code"] for r in rows}, {codes[k-1] for k in chosen})
                    for left in chosen:
                        partial = topic_results(number, before, {**healthy, left: "offen"}, chosen)
                        self.assertEqual([r["code"] for r in partial if not r["ok"]], [codes[left-1]])
            self.assertTrue(all(f["inject"] and f["revert"] for f in lab["faults"]))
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
        self.assertEqual(log.call_args.args[:4], ("05", False, "Grader CML Blind", "verification"))

    def test_blind_regression_cause(self):
        ok = dict.fromkeys(range(1, 7), "gelöst")
        broken = {**ok, 6: "offen"}
        code, log = self.attempt([{**ok, 1: "offen", 2: "offen"}, broken, broken], False, True)
        self.assertEqual(code, 1)
        self.assertEqual(log.call_args.args[:4], ("05", False, "Grader CML Blind", "impact"))

    def test_mixed_outcomes(self):
        before = {1:"offen", 2:"offen", 3:"gelöst", 4:"wartet"}
        after = {1:"gelöst", 2:"offen", 3:"offen", 4:"wartet"}
        self.assertEqual(topic_results("23", before, after, [1,2,4]), [
            {"code":"3.1.a","ok":True},
            {"code":"3.3.c","ok":False,"cause":"evidence"},
            {"code":"3.2.b","ok":False,"cause":"impact"}])
        self.assertFalse(topic_results("01", before, after, [1,2])[0]["ok"])

    def test_rotation(self):
        with TemporaryDirectory() as tmp:
            journal = Path(tmp) / "results"
            for _ in CASES:
                n = next_lab(journal)
                with journal.open("a") as out:
                    print(json.dumps([1, int(n), False, "Grader CML Blind"]), file=out)
            self.assertEqual({str(json.loads(s)[1]).zfill(2) for s in journal.read_text().splitlines()}, set(CASES))

    def test_login_console(self):
        lab = {"konsole_login": True, "faults": [{"node":"R1"}]}
        dev = MagicMock()
        dev.run.side_effect = ["Username: ", "R1> ", "R1#show clock\r\n*11:04:59.1 UTC\r\nR1#"]
        with patch.object(exam.time, "sleep"):
            exam.console_ready(lab, dev)
            self.assertEqual(dev.run.call_count, 3)
            self.assertEqual(dev.socks.pop.call_count, 2)
            dev.run.side_effect = ["12:30:01\nR1>", "Password:", ""]
            with self.assertRaisesRegex(RuntimeError, "Keine Wertung"):
                exam.console_ready(lab, dev)
        dev.config.assert_not_called()

    def test_login_baseline(self):
        lab = {"num":"11", "faults":[{}]*5}
        clean = {1:"gelöst",2:"offen",3:"gelöst",4:"offen",5:"gelöst"}
        self.assertTrue(exam.baseline_valid(lab, [2,4], clean))
        self.assertFalse(exam.baseline_valid(lab, [2,4], {**clean,1:"offen",3:"offen",5:"offen"}))
        self.assertFalse(exam.baseline_valid(lab, [2,4], {**clean,1:"keine Antwort"}))
        self.assertFalse(exam.baseline_valid(lab, [2,4], {2:"offen",4:"offen"}))

    def test_suite(self):
        args = SimpleNamespace(blind=True, self_test=True, lab="all")
        with patch.object(exam, "run", return_value=0) as launch, redirect_stdout(StringIO()):
            self.assertEqual(exam.run_all(args, ""), 0)
            self.assertEqual([c.args[0].lab for c in launch.call_args_list], sorted(CASES))
        args.self_test = False
        with self.assertRaises(ValueError):
            exam.run_all(args, "")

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
