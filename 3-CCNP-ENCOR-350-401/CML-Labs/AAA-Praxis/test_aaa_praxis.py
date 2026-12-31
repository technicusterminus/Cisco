"""Run with python -m unittest discover -s . from this directory."""
import unittest

from aaa_praxis import Model, STEPS


class TestModel(unittest.TestCase):
    def setUp(self):
        self.model = Model()
        self.run_cmd = self.model.handle

    def bind(self):
        for command in ["configure terminal", "line vty 0 4", "authorization exec OPS", "end"]:
            self.run_cmd(command)

    def test_isolated_console_and_fresh_session(self):
        self.run_cmd("client login technik")
        self.bind()
        self.assertIn("is 1", self.run_cmd("client show privilege"))
        self.run_cmd("client exit")
        self.run_cmd("client login technik")
        self.assertIn("is 15", self.run_cmd("client show privilege"))
        self.run_cmd("server down")
        self.assertTrue(self.model.online)
        self.run_cmd("client exit")
        self.assertEqual(self.model.prompt, "R1#")
        self.run_cmd("conf t")
        self.run_cmd("line console 0")
        self.run_cmd("no authorization exec OPS")
        self.assertTrue(self.model.bound)

    def test_reject_is_not_timeout(self):
        self.bind()
        self.run_cmd("client login reserve")
        self.assertIsNone(self.model.session)
        self.assertEqual(self.model.local_hits, 0)
        self.assertEqual(self.model.totals["LOGIN", "REJECT"], 1)
        self.assertEqual(sum(self.model.totals.values()), 1)
        self.run_cmd("server down")
        self.run_cmd("client login reserve")
        self.assertEqual(self.model.local_hits, 1)
        self.assertEqual(self.model.session.level, 15)
        self.assertEqual(self.model.totals["LOGIN", "TIMEOUT"], 1)
        self.assertEqual(self.model.totals["EXEC", "TIMEOUT"], 1)
        self.assertEqual(self.model.trial.before["LOGIN", "REJECT"], 1)
        self.run_cmd("client exit")
        self.run_cmd("client login technik")
        self.assertIsNone(self.model.session)
        self.assertEqual(self.model.totals["EXEC", "TIMEOUT"], 1)
        self.run_cmd("server up")
        self.run_cmd("client login reserve")
        self.assertIsNone(self.model.session)
        self.assertEqual(self.model.totals["LOGIN", "REJECT"], 2)

    def test_authorization_and_command_are_distinct(self):
        self.bind()
        self.run_cmd("client login revision")
        self.assertEqual(self.model.totals["LOGIN", "ACCEPT"], 1)
        self.assertEqual(self.model.totals["EXEC", "REJECT"], 1)
        self.assertIsNone(self.model.session)
        self.assertEqual(self.model.local_hits, 0)
        self.run_cmd("client login technik")
        self.run_cmd("client show privilege")
        self.run_cmd("show aaa servers")
        self.run_cmd("client show running-config")
        self.assertFalse(self.model.trial.evidence)
        self.assertEqual(self.model.totals["CMD", "REJECT"], 1)
        self.assertEqual(self.model.session.level, 15)

    def test_no_credit_for_guess_or_stale_session(self):
        self.run_cmd("diagnose DEFAULT")
        self.run_cmd("client login technik")
        self.run_cmd("diagnose DEFAULT")
        self.run_cmd("client show privilege")
        self.run_cmd("diagnose DEFAULT")
        self.run_cmd("show aaa servers")
        self.run_cmd("diagnose CENTRAL1")
        self.assertFalse(self.model.done)
        self.run_cmd("diagnose DEFAULT")
        self.bind()
        self.run_cmd("diagnose CENTRAL15")
        self.assertEqual(len(self.model.done), 1)

    def test_complete_practice(self):
        answers = ("DEFAULT", "CENTRAL15", "CENTRAL1", "REJECT", "LOCAL15",
                   "NOLOCAL", "REJECT", "EXECFAIL", "CMDFAIL")
        for index, (step, answer) in enumerate(zip(STEPS, answers, strict=True)):
            if index == 1:
                self.bind()
            if step.online != self.model.online:
                self.run_cmd("server up" if step.online else "server down")
            self.run_cmd("client login " + step.account)
            if step.command:
                self.run_cmd("client show running-config")
            self.run_cmd("show aaa servers")
            if self.model.session:
                self.run_cmd("client show privilege")
            message = self.run_cmd("diagnose " + answer)
            self.assertEqual(len(self.model.done), index+1, message)
            self.run_cmd("client exit")
        self.assertTrue(self.model.online and self.model.bound)
        self.assertIn("9/9", self.run_cmd("score"))


if __name__ == "__main__":
    unittest.main()
