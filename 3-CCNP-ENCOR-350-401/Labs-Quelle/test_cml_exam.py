from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch, MagicMock
import cml_exam as exam


class TestExam(TestCase):
    def attempt(self, results, self_test=True):
        args = SimpleNamespace(lab="05", url="https://example.invalid", user="test",
                               count=2, insecure=False, self_test=self_test)
        client = MagicMock()
        client.importieren.return_value = "new"
        client.knoten.return_value = [{"id":"a","state":"BOOTED","label":"R1"}]
        client.zustand.return_value = "STOPPED"
        with (patch.object(exam.api, "Cml", return_value=client),
              patch.object(exam.grader, "CmlKonsole"),
              patch.object(exam.grader, "cml_elternports_pruefen"),
              patch.object(exam.grader, "zufall_ziehen", return_value=[1,2]),
              patch.object(exam.time, "sleep"),
              patch.object(exam, "restore"),
              patch.object(exam, "grade", side_effect=results),
              patch.object(exam.encor_hub, "record") as record,
              patch("builtins.input", return_value=""),
              redirect_stdout(StringIO())):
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
