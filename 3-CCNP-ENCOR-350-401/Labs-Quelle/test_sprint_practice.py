"""Offline acceptance tests for the security and automation sprint cases."""
import unittest
from unittest.mock import patch

from sprint_practice import labs


GOOD = {
    "SEC01": """A=TACACS,15
B=DENIED
C=local,5
D=denied
E=TACACS,15,DENY
CHECK=show aaa servers""",
    "SEC02": """aaa authentication login OPS group TACGRP local
aaa authorization exec SHELL group TACGRP local
line vty 0 4
 login authentication OPS
 authorization exec SHELL
 access-class MGMT in
 transport input ssh
 exec-timeout 5 0""",
    "SEC03": """ip access-list extended STAFF-IN
 10 permit tcp 10.20.30.0 0.0.0.255 host 10.20.99.10 eq 443
 20 permit udp 10.20.30.0 0.0.0.255 host 10.20.99.20 eq 123
 30 deny ip 10.20.30.0 0.0.0.255 10.20.99.0 0.0.0.255 log
 40 permit ip 10.20.30.0 0.0.0.255 any""",
    "SEC04": """FIX=10 permit icmp any host 192.0.2.1 echo
CHECK=show policy-map control-plane
DELTA=30,24,6
REPLY=24
CONTROL=0""",
    "SEC05": """LINK=Secured
RX=85
RULE=SW-B,18,42,PRINT-ONLY
KEEP=12,42,OPS
TEST=permit,deny,permit""",
    "SEC06": """{"status":[204,403,401], "method":"PATCH","role":"noc",
 "path":"/v1/sites/7/banner","source":"10.8.4.0/24"}""",
    "SEC07": """A=EAP-TLS,STAFF
B=MAB,PRINT
C=DENY
D=MAB,QUARANTINE
E=CRITICAL,REMEDIATION
CHECK=show authentication sessions interface Gi1/0/7 details""",
    "SEC08": """{"boundary":"stateful","default":"deny","sensor":"mirror","admin":"oob",
 "allow":["app>db tcp/5432","outside>proxy tcp/443","proxy>app tcp/8443"]}""",
    "AUT01": """BEFORE={"down":["Gi2", "Gi3"]}
GUARD=i.get("enabled") is True
AFTER={"down":["Gi3"]}
MISSING=skip""",
    "AUT02": r'''{"ietf-interfaces:interfaces":{"interface":[{"name":"GigabitEthernet1",
 "enabled":false,"description":"Spare \"East\""}]}}''',
    "AUT03": """PATCH /restconf/data/ietf-system:system HTTP/1.1
Host: edge.example
If-Match: "r18"
Content-Type: application/yang-data+json

{"ietf-system:system":{"hostname":"edge-07"}}""",
    "AUT04": """<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="701">
<edit-config><target><candidate/></target><default-operation>merge</default-operation>
<config><system xmlns="urn:ietf:params:xml:ns:yang:ietf-system"><hostname>edge-07</hostname>
</system></config></edit-config></rpc>""",
    "AUT05": '{"edge:port":[{"id":"Gi7","mtu":9000,"allowed":[70,30,10],"native":30}]}',
    "AUT06": """POLL=GET /api/v1/tasks/972
TIME=09:15:12
STATE=FAILED
READ=GET /api/v1/devices/42/config
POSTS=0""",
    "AUT07": """event manager applet UPLINK
event syslog pattern "Interface GigabitEthernet0/1, changed state to down"
action 1.0 cli command "enable"
action 2.0 cli command "show interfaces GigabitEthernet0/1 | append flash:/uplink.txt"
action 3.0 syslog msg "UPLINK_CAPTURED" """,
    "AUT08": """{"changes":[{"device":"R2","leaf":"ntp","value":"192.0.2.10"}],
 "defer":["R3"], "second":[]}""",
}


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
            ("SEC04", "REPLY=24", "REPLY=24/30"),
            ("SEC07", "authentication sessions", "access-session"),
            ("AUT01", 'i.get("enabled")', "i.get('enabled', False)"),
            ("AUT03", "If-Match:", "if-match:"),
            ("AUT04", '<system xmlns=', '<system xmlns='),
            ("AUT05", "70,30,10", "10,30,70"),
            ("AUT07", "action 1.0", "action 01"),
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

    def test_submitted_commands_never_execute(self):
        with patch("os.system", side_effect=AssertionError("execution")):
            answer = GOOD["AUT01"].replace('i.get("enabled")', "__import__('os').system('x')")
            self.assertFalse(all(self.items["AUT01"]["grade"](answer).values()))
        self.assertFalse(all(self.items["AUT04"]["grade"]("<!DOCTYPE rpc>" + GOOD["AUT04"]).values()))


if __name__ == "__main__":
    unittest.main()
