"""CML import, evidence boundaries and console tests. No controller required."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import re

import yaml

import incident_cml as live
import incident_cml_build as builder
from incident_cml_config import matches
from incident_cml_console import Console


def fixtures():
    for key, seed in builder.SEEDS.items():
        yield builder.build(key, seed)


class Exports(unittest.TestCase):
    def test_published_imports_match_generator_and_boot_files(self):
        for lab in fixtures():
            with self.subTest(key=lab.key):
                path = builder.ROOT / lab.key / "topology.yaml"
                doc = yaml.safe_load(path.read_text(encoding="utf-8"))
                self.assertEqual(doc, lab.document())
                ports = {}
                for n in doc["nodes"]:
                    self.assertEqual(n["node_definition"], lab.definition(n["label"]))
                    if n["label"] in lab.guests:
                        data, network = n["configuration"]
                        self.assertEqual((data["name"], network["name"]), ("user-data", "network-config"))
                        nic = yaml.safe_load(network["content"])["ethernets"]["ens2"]
                        cidr, gw, script = lab.guests[n["label"]]
                        self.assertEqual(nic["addresses"], [cidr])
                        self.assertEqual(nic["routes"][0]["via"], gw)
                        cloud = yaml.safe_load(data["content"])
                        self.assertEqual(cloud["write_files"][0]["content"], script)
                        compile(script, "/opt/probe.py", "exec")
                    else:
                        self.assertEqual(n["configuration"], lab.start[n["label"]])
                    for p in n["interfaces"]:
                        if p["type"] == "physical":
                            ports[n["id"], p["id"]] = n["label"], p["label"].replace("GigabitEthernet", "Gi")
                wires = [(*ports.pop((w["n1"], w["i1"])), *ports.pop((w["n2"], w["i2"])))
                         for w in doc["links"]]
                self.assertEqual(wires, lab.links)
                self.assertNotIn("Gi0/8", doc["lab"]["notes"])
                self.assertNotIn("GigabitEthernet0/8", str(doc["nodes"]))
                self.assertEqual(len(lab.case.broken), 3)
                for fault in lab.case.faults:
                    self.assertNotIn(fault.why, str(doc))

    def test_reproducible_export_no_overwrite(self):
        with tempfile.TemporaryDirectory() as out:
            lab = builder.build("T03", 0)
            path = lab.export(Path(out))
            self.assertEqual(lab.export(out), path)
            path.write_text("custom", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                lab.export(out)

    def test_every_seeded_defect_fails_on_correct_device(self):
        seen = set()
        for key in builder.SEEDS:
            for seed in range(50):
                lab = builder.build(key, seed)
                affected = {lab.case.faults[i].host for i in lab.case.broken}
                seen.update((key, i) for i in lab.case.broken)
                found = {host for host, cfg in lab.start.items() if not matches(host, lab.target[host], cfg)}
                self.assertEqual(found, affected, (key, seed))
                for host in affected:
                    self.assertTrue(matches(host, lab.target[host], lab.target[host]))
            self.assertEqual({i for k, i in seen if k == key}, set(range(len(lab.case.faults))))


class Evidence(unittest.TestCase):
    def test_ios_defaults_abbreviations_and_reject_bypasses(self):
        for lab in fixtures():
            for host, target in lab.target.items():
                sample = re.sub(r"^ (\d+) (permit|deny)", r" \2", target, flags=re.M)
                sample = sample.replace("eq 53", "eq domain").replace("eq 443", "eq https")
                sample = sample.replace("range 49152 65535", "gt 49151")
                sample = sample.replace(" no shutdown\n", "").replace(" export-protocol netflow-v9\n", "")
                sample = "Building configuration...\r\n!\r\n"+sample.replace("\n", "\r\n")+host+"#"
                self.assertTrue(matches(host, target, sample))
                for invalid in ("", sample.replace("end\r", "--More--\r"),
                                sample.replace("hostname ", "hostname BAD-"),
                                sample.replace("end\r", "ip route 0.0.0.0 0.0.0.0 Null0\r\nend\r"),
                                sample.replace("end\r", "ip access-list extended BYPASS\r\n permit ip any any\r\nend\r")):
                    self.assertFalse(matches(host, target, invalid))
        lab = builder.build("T03", 99503)
        target = lab.target["EAST"]
        bad = re.sub(r"( 10 permit .*\n)( 20 permit .*\n)( \d+ deny .*\n)", r"\3\1\2", target)
        self.assertNotEqual(bad, target)
        self.assertFalse(matches("EAST", target, bad))
        self.assertFalse(matches("EAST", target, target.replace(" 30 deny", " 25 permit ip any any\n 30 deny")))

    def test_no_grade_from_configuration_or_connectivity_alone(self):
        for lab in fixtures():
            device = Mock()

            def read(host, cmd):
                if cmd == "show vlan brief":
                    return "999  PARKING     active       \r\nLINE#"
                if cmd.startswith("show ip access-lists "):
                    body = re.search(r"^ip access-list extended (\S+)\n((?: [^\n]+\n)+)", lab.target[host], re.M)
                    return "Extended IP access list "+body[1]+"\n"+body[2]
                self.assertEqual(cmd, "show running-config")
                return configs[host]

            device.run.side_effect = read
            with patch.object(builder.MODULES[lab.key], "verify") as verify:
                configs = lab.start
                verify.side_effect = lambda *_: {"measured": True}
                self.assertFalse(all(live.grade(lab, device).values()))
                configs = lab.target
                self.assertTrue(all(live.grade(lab, device).values()))
                verify.side_effect = lambda *_: {"measured": False}
                self.assertFalse(all(live.grade(lab, device).values()))
                verify.side_effect = lambda *_: {}
                with self.assertRaises(ValueError):
                    live.grade(lab, device)

    def test_parking_vlan_missing_or_connected(self):
        lab = builder.build("T02", 99708)
        device = Mock()
        for bad in ("", "999 PARKING active Gi1/0", "999 PARKING suspend"):
            device.run.side_effect = lambda h, cmd: lab.target[h] if cmd == "show running-config" else bad
            with patch.object(builder.MODULES[lab.key], "verify", return_value={"traffic": True}):
                self.assertFalse(all(live.grade(lab, device).values()))

    def test_ace_sequence_nondefault_due_to_renumbering(self):
        device = Mock()
        target = builder.build("T05", 99732).target["ARCH"]
        device.run.return_value = "Extended IP access list FEEDS\n 10 permit udp ...\n 15 permit udp ...\n 30 deny ip any any"
        self.assertFalse(live._sequences(device, "ARCH", target))
        device.run.return_value = device.run.return_value.replace("15 permit", "20 permit").replace("30 deny", "40 deny")
        self.assertTrue(live._sequences(device, "ARCH", target))
        target = builder.build("T03", 99503).target["WEST"]
        device.run.return_value = device.run.return_value.replace("FEEDS", "WEST-LAN")
        self.assertFalse(live._sequences(device, "WEST", target))


class Connection(unittest.TestCase):
    def test_controller_must_match_exact_isolated_lab(self):
        for lab in fixtures():
            nodes = [{"id": str(i), "label": h, "node_definition": lab.definition(h), "state": "BOOTED"}
                     for i, h in enumerate(lab.positions)]
            catalog = {"lab_title": lab.title, "state": "STARTED"}
            ids = ["id1", "id2"]
            def get(path):
                return ids if "show_all" in path else nodes if "nodes?" in path else catalog

            with self.assertRaises(ValueError):
                live.identify(get, lab)
            self.assertEqual(live.identify(get, lab, "id2")[0], "id2")
            ids.pop()
            self.assertEqual(live.identify(get, lab)[1].keys(), lab.positions.keys())
            for key, value in (("id", "invalid/0"), ("label", nodes[1]["label"]),
                               ("state", "STARTED"), ("node_definition", "external_connector")):
                with patch.dict(nodes[0], {key: value}), self.assertRaises(ValueError):
                    live.identify(get, lab)
            with patch.dict(catalog, lab_title=lab.title+"0"), self.assertRaises(ValueError):
                live.identify(get, lab)
            nodes.append(dict(id="new", label="outside", node_definition="external_connector", state="BOOTED"))
            with self.assertRaises(ValueError):
                live.identify(get, lab)

    def test_close_on_error_and_no_ssh_transcript_in_error_message(self):
        lab = builder.build("T01", 99501)
        options = live.Connection("https://cml.test", "tester", "not-for-logs")
        self.assertNotIn("not-for-logs", repr(options))
        with patch("pruefe_lab.cml_api"), patch.object(live, "identify", return_value=("id", {})), \
                patch("incident_cml_console.Console") as console, \
                patch.object(live, "grade", side_effect=SystemExit("raw transcript")):
            with self.assertRaises(RuntimeError) as error:
                live.check(lab, options)
            self.assertNotIn("raw transcript", str(error.exception))
            console.return_value.close.assert_called_once()

    def test_ubuntu_serial_and_fail_closed(self):
        dev = Console("cml.test", "", "", "id", guests={"APP"})
        cmd = "python3 /opt/probe.py check 0123456789abcdef"
        dev._connect = lambda n: dev.socks.update({n: Mock()})
        prompt = "cisco@app:~$ "
        dev._read = Mock(side_effect=["app login: ", "Password: ", prompt, "active\n"+prompt,
                                     "echo BEGIN; "+cmd+"; echo END-$?\nBEGIN\nresult\nEND-0\n"+prompt,
                                     "BEGIN\nstale\nEND-1\n"+prompt])
        self.assertEqual(dev.shell("APP", cmd), "result")
        for host, action in (("APP", cmd), ("APP", cmd+"; ls"), ("RIDGE", cmd)):
            with self.assertRaises(ValueError):
                dev.shell(host, action)
        dev.close()


if __name__ == "__main__":
    unittest.main()
