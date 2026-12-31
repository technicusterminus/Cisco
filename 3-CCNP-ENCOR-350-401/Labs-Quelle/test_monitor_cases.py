"""Offline checks for the two CML station clients. No controller connection."""
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET

import yaml

import ops38 as snmp
import ops39 as net

ROOT = Path(__file__).resolve().parent


class FakeAgent:
    def query(self, oid, profile, walk=False):
        if profile == "B":
            return snmp.DIGEST, "wrongDigest REPORT"
        if walk:
            rows = [b"GigabitEthernet1", b"Loopback38", b"Loopback39"]
            index = 0 if oid == snmp.IFDESCR else oid[-1]
            if oid[:len(snmp.IFDESCR)] == snmp.IFDESCR and index < len(rows):
                return snmp.IFDESCR + (index+1,), rows[index]
            return (1, 3, 7), None
        return oid, b"CSR1" if oid == snmp.NAME else None


class Tests(unittest.TestCase):
    def test_cloud(self):
        for number in [38, 39]:
            lab = next((ROOT.parent/'CML-Labs').glob(f'{number}-*/topology.yaml'))
            obj = yaml.safe_load(lab.read_text(encoding='utf8'))
            self.assertEqual(obj['lab']['notes'], lab.with_name('README.md').read_text(encoding='utf8'))
            for elem in obj['annotations']:
                self.assertEqual(elem['type']=='text', 'text_content' in elem)
            cloud = yaml.safe_load(obj['nodes'][0]['configuration'][0]['content'])
            self.assertEqual(cloud['write_files'][0]['content'],
                             (ROOT/f'ops{number}.py').read_text(encoding='utf8'))

    def test_ber(self):
        for num in [0, 1, 127, 128, 255, 32000]:
            raw = snmp.seq(snmp.integer(num), snmp.string(bytes(num)))
            self.assertEqual(snmp.fields(raw), [[num, bytes(num)]])

    def test_csr_sysname(self):
        for name in (b"CSR1", b"CSR1.lab.local"):
            self.assertTrue(snmp.key_name_ok(snmp.NAME, name))
        self.assertFalse(snmp.key_name_ok(snmp.NAME, b"CSR10.lab.local"))
        self.assertFalse(snmp.key_name_ok(snmp.NAME[:-1], b"CSR1"))

    def test_snmp(self):
        for fault in ["profile", "instance", "subtree", "clean"]:
            with patch.object(snmp, 'Agent', FakeAgent), patch.object(snmp.random, 'choice', return_value=fault), \
                    patch('builtins.input', side_effect=[fault, 'A 0 ifDescr']), redirect_stdout(io.StringIO()) as buf:
                snmp.exercise()
                self.assertIn("PASS", buf.getvalue())
        self.assertEqual(snmp.measure(FakeAgent(), 'B', '0', 'ifDescr'), (False, False))
        self.assertEqual(snmp.measure(FakeAgent(), 'A', 'none', 'ifDescr'), (False, True))
        self.assertEqual(snmp.measure(FakeAgent(), 'A', '0', 'system'), (True, False))

    def test_snmp_combinations(self):
        for diagnosis, choice in [("clean", "A none system"), ("instance", "B 0 system")]:
            with patch.object(snmp, "Agent", FakeAgent), patch.object(snmp.random, "choice", return_value="profile"), \
                    patch("builtins.input", side_effect=[diagnosis, choice]), redirect_stdout(io.StringIO()) as out:
                snmp.exercise()
            self.assertIn("FAIL", out.getvalue())

    def test_timeout_cannot_prove_rejection(self):
        class MissingReport(FakeAgent):
            def query(self, oid, profile, walk=False):
                if profile == "B":
                    raise snmp.socket.timeout()
                return super().query(oid, profile, walk)
        with patch.object(snmp, "Agent", MissingReport), patch.object(snmp.random, "choice", return_value="clean"), \
                patch("builtins.input", side_effect=["clean", "A 0 ifDescr"]), redirect_stdout(io.StringIO()) as out:
            snmp.exercise()
        self.assertNotIn("PASS", out.getvalue())
        self.assertIn("INCOMPLETE", out.getvalue())

    def test_edit(self):
        rows = {'38':'BLUE', '39':'GREEN'}
        def response(_, msg):
            doc = ET.fromstring(msg)
            if doc.tag.endswith("hello"):
                return ET.fromstring(f'<hello xmlns="{net.NC}"><capability>'
                                      'urn:ietf:params:netconf:capability:writable-running:1.0</capability></hello>')
            if 'edit-config' in msg:
                rows[doc.findtext(f'.//{{{net.XE}}}name')] = doc.findtext(f'.//{{{net.XE}}}description')
            data = ''.join(f'<Loopback><name>{i}</name><description>{v}</description>'
                           f'<ip><address><primary><address>10.{i}.0.1</address></primary></address></ip></Loopback>'
                           for i,v in rows.items())
            return ET.fromstring(f'<rpc-reply xmlns="{net.NC}"><ok/><native xmlns="{net.XE}">{data}</native></rpc-reply>')
        for case in ['key', 'leaf', 'clean']:
            for wrong, diagnosis, key, leaf in [
                (False, case, "38", "SITE-123"), (True, case, "39", "SITE-123"),
                (True, "wrong", "38", "SITE-123"), (True, "wrong", "39", "SITE-123"),
                (True, case, "39", "SITE-000"),
            ]:
                rows['38'] = 'BLUE'
                with patch.object(net, 'rpc', response), patch.object(net.random,'choice',return_value=case), \
                        patch.object(net.random, 'sample',return_value=['38','39']), \
                        patch.object(net.random, 'randrange',return_value=123), \
                        patch('builtins.input', side_effect=[diagnosis, key, leaf]), \
                        redirect_stdout(io.StringIO()) as buf:
                    net.exercise(None)
                    self.assertIn("FAIL" if wrong else "PASS", buf.getvalue())
                    self.assertEqual(rows, {'38': 'BLUE' if wrong else 'SITE-123','39':'GREEN'})


if __name__ == "__main__":
    unittest.main()
