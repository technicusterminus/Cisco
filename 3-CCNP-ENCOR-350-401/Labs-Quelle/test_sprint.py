"""Offline checks for timed sprints, YAML wiring and all five examination forms."""
import io
import json
from pathlib import Path

from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout

import yaml

import sprint as run
from sprint_cml import Sprint, expanded, source
from sprint_catalog import BRIEFS
from sprint_grade import answer, capture, worksheet
from test_sprint_practice import GOOD


def accepted(scores):
    return bool(scores) and all(scores.values())


def submitted(s):
    return s.translate(expanded(s.base[s.host]), s.host) + "\nend\n"


class SprintCases(unittest.TestCase):
    def test_scoped_changes_and_every_failure_location(self):
        for number, brief in enumerate(BRIEFS, 1):
            for choice in range(len(brief.changes.split("/"))):
                with self.subTest(case=number, choice=choice):
                    s = Sprint(number, 47+choice, choice=choice, intact=False)
                    self.assertTrue(accepted(worksheet(s, answer(s))))
                    self.assertFalse(accepted(worksheet(s, "KEEP")))
                    self.assertFalse(accepted(worksheet(s, "")))
                    self.assertFalse(accepted(worksheet(s, answer(s)+"\nshutdown")))
                    self.assertFalse(accepted(worksheet(s, "\n".join(answer(s).splitlines()[:-1]))))
                    self.assertTrue(accepted(capture(s, submitted(s))))
                    self.assertFalse(accepted(capture(s, submitted(s).replace("hostname "+s.device, "hostname OTHER"))))
                    self.assertFalse(accepted(capture(s, s.config[s.device] + "\nend\n")))
                    self.assertFalse(accepted(capture(s, submitted(s).replace("\nend\n", "\n"))))
                    self.assertFalse(accepted(capture(s, submitted(s) + "\nip route 0.0.0.0 0.0.0.0 Null0\n")))
                    self.assertEqual(len({e.host for e in s.edits}), 1)

    def test_healthy_handoff_and_reversibility(self):
        for number in range(1,51):
            with self.subTest(case=number):
                s = Sprint(number, 73, intact=True)
                self.assertTrue(accepted(worksheet(s, "keep")))
                self.assertFalse(accepted(worksheet(s, "conf t\nend")))
                self.assertTrue(accepted(capture(s, submitted(s))))
                for h, name in s.names.items():
                    if name in s.config:
                        self.assertTrue(s.translate(s.config[name], h, back=True) == expanded(s.base[h]))
                self.assertNotIn("KEEP", s.doc["lab"]["notes"])

    def test_physical_ports_and_distinct_handoffs(self):
        layouts = set()
        alternate = set()
        for number, brief in enumerate(BRIEFS,1):
            counts = set()
            for seed in (1, 47, 100, 2026):
                s = Sprint(number, seed)
                layouts.add(brief.lab)
                nodes = {n["id"]:n for n in s.doc["nodes"]}
                counts.add(len(nodes))
                self.assertEqual(len(nodes),len(s.doc["nodes"]))
                self.assertEqual(len({x["label"] for x in nodes.values()}), len(nodes))
                self.assertEqual(len({x["id"] for x in s.doc["links"]}), len(s.links))
                plugs = set()
                for link in s.doc["links"]:
                    for side in ("1","2"):
                        ident, port = link["n"+side], link["i"+side]
                        self.assertNotIn((ident,port),plugs)
                        plugs.add((ident,port))
                        node = nodes[ident]
                        iface, = [p for p in node["interfaces"] if p["id"]==port]
                        self.assertEqual(iface["type"], "physical")
                        self.assertIn(node["label"]+" "+iface["label"].replace("GigabitEthernet","Gi"),link["label"])
                        if node["node_definition"] != "unmanaged_switch":
                            self.assertIn("hostname "+node["label"]+"\n", node["configuration"])
                self.assertTrue(all(x["x"] is not None and x["y"] is not None for x in nodes.values()))
            if len(counts)>1:
                alternate.add(brief.lab)
        self.assertEqual(len(layouts), 24)
        self.assertGreaterEqual(len(alternate), 15)

    def test_no_spoilers_or_overwrites(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for number in range(1,51):
                s = Sprint(number, 2026, intact=False)
                doc = yaml.safe_load(s.export(directory).read_text(encoding="utf-8"))
                self.assertTrue(doc==s.doc)
                self.assertEqual(doc["lab"], Sprint(number,2026,intact=True).doc["lab"])
                self.assertEqual(s.order in doc["lab"]["notes"], True)
                self.assertFalse(any("solution" in line.lower() for line in doc["lab"]["notes"].splitlines()))
            path = s.export(directory)
            path.write_text("test", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                s.export(directory)
            self.assertEqual(path.read_text(encoding="utf-8"), "test")

    def test_astra_compact_queue_and_log_alias(self):
        s = Sprint(33,47)
        compact = ("policy-map QUEUE\n class VOICE\n  priority percent 20\n"
                   " class VIDEO\n  bandwidth percent 30\n class CRIT\n  bandwidth percent 25")
        self.assertTrue(accepted(worksheet(s,compact)))
        self.assertFalse(accepted(worksheet(s,compact.replace("class VIDEO", "class VOICE"))))
        s = Sprint(50,47)
        port = s.ports[s.host]["GigabitEthernet0/1"].replace("GigabitEthernet","Gi")
        self.assertIn(port+" flattert",s.config[s.device])
        s = Sprint(14,47,choice=0,intact=False)
        self.assertTrue(accepted(capture(s,submitted(s).replace("spanning-tree portfast\n","spanning-tree portfast edge\n"))))

    def test_full_port_renumbering(self):
        for n in {b.lab for b in BRIEFS}:
            original = source(n)
            number = next(i for i,b in enumerate(BRIEFS,1) if b.lab == n)
            s = Sprint(number, 112)
            self.assertNotEqual(s.doc["lab"]["title"], original["lab"]["title"])
            for ports in s.ports.values():
                self.assertEqual(set(ports),set(ports.values()))
                self.assertTrue(all(k!=v for k,v in ports.items()))
            self.assertEqual(s.doc, Sprint(number,112).doc)
            self.assertNotEqual(s.doc, Sprint(number,113).doc)


class TimedExam(unittest.TestCase):
    def test_classic_forms_still_include_all_original_questions(self):
        entries = run.bank()
        self.assertEqual(len(entries),298)
        used = []
        for n in range(1,6):
            form = run.paper(n,entries,classic=True)
            self.assertIn(len(form),(48,49))
            for group,count in (("T",1),("K",10),("B",8),("S",20),("D",6)):
                self.assertEqual(sum(k.rstrip("0123456789")==group for k in form),count)
            self.assertTrue(any(k.startswith("SEC") for k in form))
            self.assertTrue(any(k.startswith("AUT") for k in form))
            used.extend(form)
        self.assertCountEqual(used,[k for k in entries if not k.startswith("X")])

    def test_individual_deadline_and_blank_lines(self):
        with patch("builtins.input",return_value="1"),patch.object(run.time,"monotonic",side_effect=[1,62]):
            with self.assertRaises(TimeoutError):
                run.read_until("",61)
        with patch("builtins.input",side_effect=["header","","body","DONE"]):
            self.assertEqual(run.block(run.time.monotonic()+60), "header\n\nbody")
        with patch("builtins.input",side_effect=["SKIP"]):
            with self.assertRaises(StopIteration):
                run.block(run.time.monotonic()+60)

    def test_all_five_papers_with_two_cml_captures_each(self):
        entries = run.bank()
        with TemporaryDirectory() as tmp, patch.object(Path, "home", return_value=Path(tmp)):
            for n in range(1,6):
                folder = Path(tmp)/str(n)
                seed = 175+n
                form = run.paper(n,entries)
                rng = run.choice_rng(form, entries, seed)
                cases = {k:run.draw(int(k[1:]),seed) for k in form if k.startswith("K")}
                live = list(cases)[:2]
                responses = [""]
                for k in form:
                    entry = entries[k]
                    if "options" in entry:
                        options = entry["options"][:]
                        rng.shuffle(options)
                        correct = entry["options"][:entry.get("count",1)]
                        responses.append(" ".join(str(1+options.index(v)) for v in reversed(correct)))
                    elif k.startswith("T"):
                        responses.append("DONE")
                    else:
                        text = (submitted(cases[k]) if k in live else
                                answer(cases[k]) if k in cases else GOOD[k])
                        responses.extend(text.splitlines()+["DONE"])
                        if k in cases:
                            responses.append(run.sprint_proof.proof(cases[k]).expected)
                with patch("builtins.input", side_effect=responses), redirect_stdout(io.StringIO()), \
                        patch("incident_cml.settings") as settings, \
                        patch("incident_cml.check", return_value={"Diensttest": True}) as check:
                    self.assertEqual(run.play("P"+str(n),entries, seed, folder, cml=True),0)
                settings.assert_called_once()
                check.assert_called_once()
                lab, options = check.call_args.args
                self.assertEqual((lab.key, lab.seed), (f"T{n:02d}", seed))
                self.assertIs(options, settings.return_value)
                self.assertCountEqual([p.name for p in folder.glob("*.yaml")],
                                      [f"sprint-{k}-{cases[k].seed}.yaml" for k in live]
                                      + [f"sprint-{lab.key}-{seed}.yaml"])
            records = list((Path(tmp)/".encor-sprints").glob("*.json"))
            self.assertEqual(len(records), 5)
            for file in records:
                data = json.loads(file.read_text(encoding="utf-8"))
                self.assertEqual(len(data["domains"]), 6)
                self.assertTrue(all(d["correct"] == d["total"] for d in data["domains"]))
                self.assertTrue(all(r["status"]=="OK" for r in data["results"]))
                self.assertEqual(sum(r["mode"] == "CML" for r in data["results"]), 2)
                self.assertEqual(sum(r["mode"] == "CML-Fehlersuche" for r in data["results"]), 1)
                self.assertTrue(all(set(r)=={"id","topic","mode","status","seconds","open"} for r in data["results"]))

    def test_export_package_uses_same_graded_draws(self):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder = Path(tmp)
            self.assertEqual(run.bundle(folder, 2026),0)
            with self.assertRaises(FileExistsError):
                run.bundle(folder,2026)
            with run.ZipFile(next(folder.glob("*.zip"))) as archive:
                self.assertEqual(len(archive.namelist()), 51)
                self.assertIsNone(archive.testzip())
                tasks = [run.draw(i,2026) for i in range(1,51)]
                self.assertEqual(len({s.seed for s in tasks}),50)
                self.assertTrue(0 < sum(s.intact for s in tasks) < 15)
                for s in tasks:
                    data = archive.read(f"sprint-{s.id}-{s.seed}.yaml")
                    self.assertTrue(yaml.safe_load(data) == s.doc)

    def test_global_timeout_and_no_early_feedback(self):
        results = []
        now = [0]
        def expire(*args):
            now[0] = 7201
            return run.Result("first", "test", "Analyse", "ZEIT", 7201, {}, "DELAYED")
        with patch("builtins.input", return_value=""), patch.object(run.time,"monotonic",side_effect=lambda: now[0]), \
                patch.object(run, "task",side_effect=expire), patch.object(run, "report",side_effect=lambda rows,*_:results.extend(rows)), \
                redirect_stdout(io.StringIO()) as log:
            self.assertEqual(run.play("P1",run.bank(),1,Path(".")),1)
        self.assertEqual(len(results),49)
        self.assertTrue(all(r.status=="ZEIT" for r in results))
        self.assertNotIn("DELAYED", log.getvalue())


if __name__ == "__main__":
    unittest.main()
