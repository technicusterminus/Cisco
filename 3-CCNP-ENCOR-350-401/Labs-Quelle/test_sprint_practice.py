"""Offline acceptance tests for the security and automation sprint cases."""
import unittest
from unittest.mock import patch

from sprint_practice import EXAMPLES as GOOD, labs


class Practice(unittest.TestCase):
    def setUp(self):
        self.items = {lab["id"]: lab for lab in labs()}

    def score(self, key, answer):
        score = self.items[key]["grade"](answer)
        self.assertGreaterEqual(len(score), 4)
        self.assertTrue(all(isinstance(value, bool) for value in score.values()))
        return sum(score.values()), len(score)

    def test_collection_and_complete_answers(self):
        self.assertEqual(len(labs()), 16)
        self.assertEqual(set(self.items), set(GOOD))
        for key, item in self.items.items():
            with self.subTest(key=key):
                self.assertEqual(set(item), {"id", "topic", "prompt", "grade", "explanation"})
                self.assertIn("Submit", item["prompt"])
                self.assertIn("Exhibit", item["prompt"])
                passed, total = self.score(key, GOOD[key])
                self.assertEqual(passed, total, key)
                self.assertEqual(self.score(key, "")[0], 0)

    def test_partial_credit_and_dangerous_shortcuts(self):
        changes = {
            "SEC01": ("B=DENIED", "B=local,5"),
            "SEC02": ("group TACGRP local", "group TACGRP none"),
            "SEC03": ("30 deny", "5 deny"),
            "SEC04": ("30,24,6", "450,413,37"),
            "SEC05": ("18,42", "42,18"),
            "SEC06": ("10.8.4.0/24", "0.0.0.0/0"),
            "SEC07": ("C=DENY", "C=MAB,PRINT"),
            "SEC08": ("app>db", "outside>db"),
            "AUT01": (" is True", ""),
            "AUT02": ("false", "0"),
            "AUT03": ('"r18"', '"r17"'),
            "AUT04": ("candidate", "running"),
            "AUT05": ('"mtu":9000', '"mtu":"9000"'),
            "AUT06": ("09:15:12", "09:15:10"),
            "AUT07": ("3.0 syslog", "10.0 syslog"),
            "AUT08": ('"R2"', '"R3"'),
        }
        for key, (old, new) in changes.items():
            with self.subTest(key=key):
                passed, total = self.score(key, GOOD[key].replace(old, new))
                self.assertGreater(passed, 0)
                self.assertLess(passed, total)

    def test_equivalent_answers(self):
        changes = [
            ("SEC01", "TACACS,15", "tacacs, 15"),
            ("SEC02", "exec-timeout 5 0", "exec-timeout 5"),
            ("SEC03", "host 10.20.99.20 eq 123", "10.20.99.20 0.0.0.0 eq ntp"),
            ("SEC03", "interface Vlan30", "interface vlan 30"),
            ("SEC04", "REPLY=24", "REPLY=24/30"),
            ("SEC07", "authentication sessions", "access-session"),
            ("AUT01", 'i.get("enabled")', "i.get('enabled', False)"),
            ("AUT01", 'i.get("enabled") is True and i["oper"] == "down"',
             """('down' == i["oper"]) and (True is i.get('enabled', None))"""),
            ("AUT01", 'i.get("enabled") is True and i["oper"] == "down"',
             """(i["oper"] == 'down' and i.get("enabled") is True)"""),
            ("AUT03", "If-Match:", "if-match:"),
            ("AUT03", "edge.example", "edge.example:443"),
            ("AUT04", '<system xmlns=', '<system xmlns='),
            ("AUT05", "70,30,10", "10,30,70"),
            ("AUT07", "action 1.0", "action 01"),
            ("AUT07", "show interfaces GigabitEthernet", "show interfaces Gi"),
        ]
        for key, old, new in changes:
            with self.subTest(key=key):
                answer = GOOD[key].replace(old, new)
                if key == "AUT04":
                    answer = answer.replace("<system xmlns=", "<s:system xmlns:s=")
                    answer = answer.replace("hostname>", "s:hostname>").replace("</system>", "</s:system>")
                self.assertNotEqual(answer, GOOD[key])
                passed, total = self.score(key, answer)
                self.assertEqual(passed, total)

    def test_plausible_but_wrong_context_or_scope(self):
        changes = [
            ("SEC01", "D=denied", "D=LOCAL,5"),
            ("SEC01", "C=local,5", "C=TACACS,15"),
            ("SEC02", "group TACGRP local", "local group TACGRP"),
            ("SEC02", "group TACGRP", "group RADGRP"),
            ("SEC02", "line vty 0 4", "line vty 0 5"),
            ("SEC02", "authorization exec SHELL\n", "authorization exec OPS\n"),
            ("SEC02", "access-class MGMT in", "access-class MGMT out"),
            ("SEC02", "exec-timeout 5 0", "exec-timeout 300 0"),
            ("SEC03", "interface Vlan30", "interface Vlan99"),
            ("SEC03", "STAFF-IN in", "STAFF-IN out"),
            ("SEC03", "permit ip 10.20.30.0 0.0.0.255 any", "permit ip any any"),
            ("SEC03", "host 10.20.99.10", "10.20.99.0 0.0.0.255"),
            ("SEC04", "192.0.2.1 echo", "198.51.100.1 echo"),
            ("SEC04", " echo\n", " echo-reply\n"),
            ("SEC05", "RULE=SW-B", "RULE=SW-A"),
            ("SEC05", "RX=85", "RX=88"),
            ("SEC06", "[204,403,401]", "[204,401,403]"),
            ("SEC06", "10.8.4.0/24", "10.8.4.20/32"),
            ("SEC07", "A=EAP-TLS,STAFF", "A=CRITICAL,REMEDIATION"),
            ("SEC08", '"proxy>app tcp/8443"', '"outside>app tcp/8443"'),
            ("SEC08", '"app>db tcp/5432"', '"app>db tcp/5432","db>app tcp/5432"'),
            ("AUT01", " is True", " == True"),
            ("AUT01", 'i.get("enabled")', 'i["enabled"]'),
            ("AUT01", ' and i["oper"] == "down"', ""),
            ("AUT01", " and ", " or "),
            ("AUT01", 'i["name"]', 'i["oper"]'),
            ("AUT01", '["Gi0","Gi3"]', '["Gi3","Gi0"]'),
            ("AUT02", "GigabitEthernet1", "GigabitEthernet3"),
            ("AUT02", '"enabled":false', '"enabled":false,"oper-status":"down"'),
            ("AUT03", "PATCH ", "PUT "),
            ("AUT03", '"r18"', '"r19"'),
            ("AUT03", "If-Match", "If-None-Match"),
            ("AUT03", "application/yang-data+json", "application/json"),
            ("AUT03", '"hostname":', '"contact":"operations","hostname":'),
            ("AUT04", 'message-id="701"', 'message-id="700"'),
            ("AUT04", ">merge<", ">replace<"),
            ("AUT04", "</edit-config>", "</edit-config><commit/>"),
            ("AUT04", ' xmlns="urn:ietf:params:xml:ns:yang:ietf-system"', ""),
            ("AUT05", "9000", "9216"),
            ("AUT05", "70,30,10", "70,10"),
            ("AUT06", "tasks/972", "tasks/971"),
            ("AUT06", "devices/42", "devices/972"),
            ("AUT07", "GigabitEthernet0/1,", "GigabitEthernet0/10,"),
            ("AUT07", "to down", "to up"),
            ("AUT07", "| append", "| redirect"),
            ("AUT08", '"leaf":"ntp"', '"leaf":"dns"'),
            ("AUT08", '"second":[]', '"second":[{"device":"R2","leaf":"ntp","value":"192.0.2.10"}]'),
        ]
        for key, old, new in changes:
            with self.subTest(key=key, change=new):
                self.assertIn(old, GOOD[key])
                passed, total = self.score(key, GOOD[key].replace(old, new))
                self.assertGreater(passed, 0)
                self.assertLess(passed, total)

    def test_staff_acl_must_be_active_in_the_right_context(self):
        rules, binding = GOOD["SEC03"].split("\nexit\n")
        for answer in (rules, rules + "\n" + binding, rules + "\nexit\n" + binding + "\nshutdown"):
            self.assertFalse(all(self.items["SEC03"]["grade"](answer).values()))
        # IOS applies numbered rules in sequence order, unnumbered rules in input order.
        header, web, ntp, deny, rest = rules.splitlines()
        for lines in ([deny, rest, ntp, web], [web, ntp, deny, rest]):
            numbered = "\n".join([header, *lines, "exit", binding])
            self.assertTrue(all(self.items["SEC03"]["grade"](numbered).values()))
            unnumbered = [line.strip().split(" ", 1)[1] for line in lines]
            answer = "\n".join([header, *unnumbered, "exit", binding])
            self.assertEqual(all(self.items["SEC03"]["grade"](answer).values()), lines[0] == web)

    def test_incomplete_and_malformed_are_never_passes(self):
        for key in GOOD:
            for answer in [" ", "not a submission", '{"interface":[]}', '{"edge:port":[null]}',
                           '{"allow":[[],null]}', GOOD[key] + "\nextra"]:
                with self.subTest(key=key):
                    passed, total = self.score(key, answer)
                    self.assertLess(passed, total)
        for key, old, new in [
            ("SEC01", "B=DENIED", "B=local,5\nB=DENIED"),
            ("SEC03", "30 deny", "10 deny"),
            ("SEC06", '"role":"noc"', '"role":"admin","role":"noc"'),
            ("AUT01", 'BEFORE={"down"', 'BEFORE={"extra":true,"down"'),
            ("AUT03", "If-Match:", 'If-Match: "r17"\nIf-Match:'),
            ("AUT04", "<candidate/>", "<candidate><running/></candidate>"),
            ("AUT04", "</system>", "<contact>change</contact></system>"),
            ("AUT05", '"mtu":9000', '"carrier":true,"mtu":9000'),
        ]:
            with self.subTest(key=key):
                passed, total = self.score(key, GOOD[key].replace(old, new))
                self.assertLess(passed, total)

    def test_copp_observation_direction(self):
        for suffix in ("", " input", " all", " all input", " output", " all output", " input extra"):
            text = GOOD["SEC04"].replace("control-plane", "control-plane"+suffix)
            passed, total = self.score("SEC04", text)
            self.assertEqual(passed == total, suffix in ("", " input", " all", " all input"))

    def test_comprehensions_are_parsed_without_evaluating(self):
        old = GOOD["AUT01"].splitlines()[1][4:]
        example = "sorted([p.get('name') for p in interfaces if p.get('oper')=='down' if p.get('enabled') is True])"
        correct, total = self.score("AUT01", GOOD["AUT01"].replace(old, example))
        self.assertEqual(correct, total)
        for broken in (example.replace("is True", "== 1"), example.replace("if p.get('enabled')", "if True"),
                       example.replace("for p", "for other"), example.replace("sorted", "list"),
                       example.replace("get('enabled')", "get('enabled', True)"),
                       example.replace("])", "], reverse=True)"), example[:-1],
                       example+" or 1", "("*1200):
            self.assertLess(self.score("AUT01", GOOD["AUT01"].replace(old, broken))[0], total)

    def test_submitted_commands_never_execute(self):
        with patch("os.system", side_effect=AssertionError("execution")):
            answer = GOOD["AUT01"].replace('i.get("enabled")', "__import__('os').system('x')")
            self.assertFalse(all(self.items["AUT01"]["grade"](answer).values()))
        self.assertFalse(all(self.items["AUT04"]["grade"]("<!DOCTYPE rpc>" + GOOD["AUT04"]).values()))


if __name__ == "__main__":
    unittest.main()
