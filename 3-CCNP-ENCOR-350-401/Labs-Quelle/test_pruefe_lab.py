#!/usr/bin/env python3
"""Prüft pruefe_lab.py ohne Geräte: Bewertung, Tipps, Punkte und die Prüfdefinitionen aller Labs."""
import io, json, os, re, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import pruefe_lab
from live_test import load_labs


class Geraet:
    """Antwortet je (Node, Befehl) mit einer festen Ausgabe und merkt sich, was ausgeführt wurde."""

    def __init__(self, antworten=None):
        self.antworten, self.befehle = antworten or {}, []

    def run(self, node, cmd):
        self.befehle.append((node, cmd))
        return self.antworten.get((node, cmd), "")

    def close(self):
        pass


GESUND_35 = {("R1", "show track 1"): "Track 1\n  IP SLA 1 reachability\n  Reachability is Up",
             ("R1", "show ip route 0.0.0.0"): "Routing entry for 0.0.0.0/0\n  * 10.0.12.2",
             ("R1", "show ip sla statistics 2"): "Latest operation return code: OK",
             ("R1", "show track 2"): "Track 2\n  Interface GigabitEthernet0/1 ip routing\n  State is Up"}


class Bewertung(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"ENCOR_FORTSCHRITT": os.path.join(self.tmp.name, "f.json")})
        self.env.start()
        self.lab = pruefe_lab.lab_holen("35")

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def bewerte(self, antworten, stand):
        erg = pruefe_lab.pruefe_teil_b(self.lab, Geraet(antworten), log=lambda *_: None)
        pruefe_lab.bericht_b(self.lab, erg, stand, log=lambda *_: None)
        return [s for _, s, _ in erg]

    def test_alle_tickets_geloest(self):
        stand = {}
        self.assertEqual(self.bewerte(GESUND_35, stand), ["gelöst"] * 4)
        self.assertEqual(pruefe_lab.punkte(stand["35"], 4), 40)
        self.assertIn("fertig", stand["35"])

    def test_negatives_muster(self):
        kaputt = {**GESUND_35, ("R1", "show ip route 0.0.0.0"): "Routing entry for 0.0.0.0/0\n  * 10.0.13.2"}
        stand = {}
        self.assertEqual(self.bewerte(kaputt, stand), ["gelöst", "offen", "gelöst", "gelöst"])
        self.assertNotIn("fertig", stand["35"])

    def test_tipps_kosten_punkte(self):
        stand = {}
        with redirect_stdout(io.StringIO()) as aus:
            pruefe_lab.tipp(self.lab, 2, stand)
            pruefe_lab.tipp(self.lab, 2, stand)
        self.assertIn("Tipp 2 · Ursache", aus.getvalue())
        self.assertNotIn("Tipp 3", aus.getvalue())
        self.bewerte(GESUND_35, stand)
        self.assertEqual(pruefe_lab.punkte(stand["35"], 4), 30 + 4)
        with redirect_stdout(io.StringIO()):
            for _ in range(5):
                pruefe_lab.tipp(self.lab, 3, stand)
        self.assertEqual(stand["35"]["tickets"]["3"]["tipps"], 0, "gelöstes Ticket: Tipps sind frei")

    def test_hoechstens_drei_stufen_mindestens_ein_punkt(self):
        stand = {}
        with redirect_stdout(io.StringIO()):
            for _ in range(5):
                pruefe_lab.tipp(self.lab, 1, stand)
        self.assertEqual(stand["35"]["tickets"]["1"]["tipps"], 3)
        self.bewerte(GESUND_35, stand)
        self.assertEqual(pruefe_lab.punkte(stand["35"], 4), 1 + 30)

    def test_rueckfall_wird_erkannt(self):
        stand = {}
        self.bewerte(GESUND_35, stand)
        kaputt = {**GESUND_35, ("R1", "show track 2"): "State is Down"}
        self.bewerte(kaputt, stand)
        self.assertNotIn("gelöst", stand["35"]["tickets"]["4"])

    def test_teil_a(self):
        erg = pruefe_lab.pruefe_teil_a(self.lab, Geraet({**GESUND_35,
                                                          ("R1", "show ip sla statistics 3"): "return code: OK",
                                                          ("H1", "ping 10.255.0.4"): "Success rate is 100 percent"}))
        stand = {}
        pruefe_lab.bericht_a(self.lab, erg, stand, log=lambda *_: None)
        self.assertTrue(all(ok for _, ok, _ in erg))
        self.assertIn("bestanden", stand["35"]["teil_a"])

    def test_ausloeser(self):
        lab = pruefe_lab.lab_holen("36")
        mit_kick = [k for k, f in enumerate(lab["faults"], 1) if f.get("kick")]
        dev = Geraet()
        erg = pruefe_lab.pruefe_teil_b(lab, dev, ausloesen=False, log=lambda *_: None)
        self.assertTrue(all(s == "ungeprüft" for k, s, _ in erg if k in mit_kick))
        self.assertFalse(any(c.startswith(("write", "delete")) for _, c in dev.befehle))
        with mock.patch("pruefe_lab.time.sleep"):
            pruefe_lab.pruefe_teil_b(lab, dev, ausloesen=True, log=lambda *_: None)
        self.assertIn(("R1", "write memory"), dev.befehle)

    def test_befehle_tipp_stand_neu(self):
        with redirect_stdout(io.StringIO()) as aus:
            pruefe_lab.main(["tipp", "35", "1"])
            pruefe_lab.main(["stand"])
            pruefe_lab.main(["neu", "35"])
            pruefe_lab.main(["stand", "35"])
        text = aus.getvalue()
        self.assertIn("Tipp 1 · Weg", text)
        self.assertIn("Teil B: 0/4 Tickets · 0/40 Punkte · 1 Tipp", text)
        self.assertIn("Für Lab 35 ist noch nichts gespeichert.", text)
        self.assertEqual(json.loads(Path(os.environ["ENCOR_FORTSCHRITT"]).read_text(encoding="utf-8")), {})


class CmlZugang(unittest.TestCase):
    def test_lab_am_titel_finden(self):
        lab = pruefe_lab.lab_holen("35")
        labs = {"a": {"lab_title": "Lab 35 – IP SLA (Repair)", "state": "STARTED"},
                "b": {"lab_title": "Lab 35 – IP SLA", "state": "STOPPED"},
                "c": {"lab_title": "Lab 3 – PBR", "state": "STARTED"}}
        get = lambda p: list(labs) if p.startswith("/api/v0/labs?") else labs[p.rsplit("/", 1)[1]]
        self.assertEqual(pruefe_lab.cml_lab_finden(get, lab), ("a", "Lab 35 – IP SLA (Repair)"))
        labs["b"]["state"] = "STARTED"
        with self.assertRaises(SystemExit) as e:
            pruefe_lab.cml_lab_finden(get, lab)
        self.assertIn("--lab-id a", str(e.exception))
        self.assertEqual(pruefe_lab.cml_lab_finden(get, lab, "b")[0], "b")
        labs["a"]["state"] = labs["b"]["state"] = "STOPPED"
        with self.assertRaises(SystemExit) as e:
            pruefe_lab.cml_lab_finden(get, lab)
        self.assertIn("läuft aber nicht", str(e.exception))
        self.assertIn("(Zustand: STOPPED)", str(e.exception))
        del labs["a"], labs["b"]
        with self.assertRaises(SystemExit) as e:
            pruefe_lab.cml_lab_finden(get, lab)
        self.assertIn("gibt es kein Lab, dessen Titel mit «Lab 35 » beginnt", str(e.exception))
        self.assertIn("Lab 3 – PBR  (Zustand: STARTED)", str(e.exception))

    def test_konsolenserver(self):
        """`ssh` zum Konsolenserver, `open /<lab>/<node>/0`, dann wie an der Gerätekonsole."""
        import socket, sys, threading, test_live
        server, client = socket.socketpair()
        self.addCleanup(server.close)
        geoeffnet = []

        def konsolenserver():
            server.sendall(b"Welcome\r\nconsoles> ")
            buf = b""
            while b"\r" not in buf:
                buf += server.recv(1024)
            geoeffnet.append(buf.split(b"\r")[0].decode())
            test_live.console(server)

        threading.Thread(target=konsolenserver, daemon=True).start()
        verbindungen = []

        class SSHClient:
            def load_system_host_keys(self): pass
            def set_missing_host_key_policy(self, p): pass
            def connect(self, *a, **k): verbindungen.append((a, k))
            def invoke_shell(self, width): return client
            def close(self): pass

        fake = type(sys)("paramiko")
        fake.SSHClient, fake.AutoAddPolicy = SSHClient, object
        fake.AuthenticationException = fake.SSHException = type("SSHFehler", (Exception,), {})
        with mock.patch.dict(sys.modules, {"paramiko": fake}), mock.patch("pruefe_lab.time.sleep"):
            k = pruefe_lab.CmlKonsole("cml.example", "admin", "geheim", "LAB-ID", timeout=5,
                                      node_ids={"R1": "n0"})
            out = k.run("R1", "show clock")
            k.close()
        self.assertEqual(geoeffnet, ["open /LAB-ID/n0/0"])
        self.assertEqual(verbindungen[0][0][:4], ("cml.example", 22, "admin", "geheim"))
        self.assertIn("UTC", out)

    def test_konsole_laesst_sich_nicht_oeffnen(self):
        """Wie beim ersten Test in CML: `open` scheitert, jede Zeile landet beim Konsolenserver selbst."""
        import socket, sys, threading
        server, client = socket.socketpair()
        self.addCleanup(server.close)

        def konsolenserver():
            # Der echte Server zeichnet seine Zeile mit Steuerzeichen neu.
            server.sendall(b"\x1b[J\x1b[2Kconsoles> ")
            buf = b""
            while True:
                data = server.recv(1024)
                if not data:
                    return
                buf += data
                while b"\r" in buf:
                    zeile, buf = buf.split(b"\r", 1)
                    antwort = b"Error: node not found" if zeile.startswith(b"open") else b""
                    server.sendall(b"\r\n" + antwort + b"\r\n\x1b[J\x1b[2Kconsoles> ")

        threading.Thread(target=konsolenserver, daemon=True).start()

        class SSHClient:
            def load_system_host_keys(self): pass
            def set_missing_host_key_policy(self, p): pass
            def connect(self, *a, **k): pass
            def invoke_shell(self, width): return client
            def close(self): pass

        fake = type(sys)("paramiko")
        fake.SSHClient, fake.AutoAddPolicy = SSHClient, object
        fake.AuthenticationException = fake.SSHException = type("SSHFehler", (Exception,), {})
        with mock.patch.dict(sys.modules, {"paramiko": fake}), mock.patch("pruefe_lab.time.sleep"):
            k = pruefe_lab.CmlKonsole("cml.example", "tobi", "geheim", "LAB-ID", timeout=3)
            with self.assertRaises(SystemExit) as e:
                k.run("R1", "show track 1")
            k.close()
        self.assertIn("Die Konsole von R1 lässt sich nicht öffnen (`open /LAB-ID/R1/0`)", str(e.exception))
        self.assertIn("Error: node not found", str(e.exception))
        self.assertNotIn("\x1b", str(e.exception))

    def test_steuerzeichen_hinter_dem_prompt(self):
        """Hängt der Konsolenserver Steuerzeichen hinter `R1#`, muss der Prompt trotzdem erkannt werden."""
        import socket, time
        server, client = socket.socketpair()
        self.addCleanup(server.close)
        self.addCleanup(client.close)
        k = pruefe_lab.CmlKonsole("cml.example", "tobi", "x", "LAB", timeout=20)
        k.socks["R1"] = client
        server.sendall(b"Track 1\r\n  Reachability is Up\r\nR1#\x1b[K\x1b[?25h")
        start = time.time()
        text = k._read("R1")
        self.assertLess(time.time() - start, 5, "Prompt nicht erkannt: Lesen lief bis zum Timeout")
        self.assertTrue(text.rstrip().endswith("R1#"), repr(text))
        self.assertNotIn("\x1b", text)

    def test_track_verzoegerung_wird_erklaert(self):
        lab = pruefe_lab.lab_holen("35")
        kurz = {**GESUND_35, ("R1", "show track 1"): "Reachability is Down, delayed Up (17 secs remaining)"}
        erg = pruefe_lab.pruefe_teil_b(lab, Geraet(kurz), log=lambda *_: None)
        zeilen = []
        pruefe_lab.bericht_b(lab, erg, {}, log=zeilen.append)
        text = "
".join(zeilen)
        self.assertIn("[✗] Ticket 1", text)
        self.assertEqual(text.count("wartet noch auf seine Verzögerung"), 1)

    def test_zeit_startet_erst_bei_echter_pruefung(self):
        lab = pruefe_lab.lab_holen("35")
        stand = {}
        pruefe_lab.bericht_b(lab, [(k, "keine Antwort", "") for k in range(1, 5)], stand, log=lambda *_: None)
        self.assertNotIn("start", stand["35"])
        pruefe_lab.bericht_b(lab, [(1, "offen", "")], stand, log=lambda *_: None)
        self.assertIn("start", stand["35"])

    def test_fremde_antwort_zaehlt_nicht_als_geloest(self):
        """Ticket 2 prüft auf *Fehlen* eines Musters; eine Fehlermeldung darf es nicht als gelöst werten."""
        lab = pruefe_lab.lab_holen("35")
        muell = "consoles> show ip route 0.0.0.0\nunknown command, type 'help' for help\nconsoles> "
        dev = Geraet({key: muell for key in GESUND_35})
        erg = pruefe_lab.pruefe_teil_b(lab, dev, log=lambda *_: None)
        self.assertEqual([s for _, s, _ in erg], ["keine Antwort"] * 4)
        stand = {}
        with redirect_stdout(io.StringIO()) as aus:
            pruefe_lab.bericht_b(lab, erg, stand)
        self.assertIn("Teil B: 0 von 4 Tickets gelöst", aus.getvalue())
        self.assertIn("nicht brauchbar geantwortet", aus.getvalue())
        erg_a = pruefe_lab.pruefe_teil_a(lab, dev)
        self.assertTrue(all(ok is None for _, ok, _ in erg_a))


class Texte(unittest.TestCase):
    def test_erwartung(self):
        self.assertEqual(pruefe_lab.erwartung(("R1", "x", "Reachability is Up")), "enthält `Reachability is Up`")
        self.assertEqual(pruefe_lab.erwartung(("R1", "x", r"10\.0\.13\.2", False)), "enthält nicht `10.0.13.2`")
        self.assertEqual(pruefe_lab.erwartung(("R2", "x", r"10\.255\.0\.3\s+\d+\s+FULL")),
                         "enthält `10.255.0.3 <Zahl> FULL`")
        self.assertEqual(pruefe_lab.erwartung(("R1", "x", r"(?s)REPORT.*OSPF-DOWN")), "enthält `REPORT … OSPF-DOWN`")

    def test_alternativen(self):
        self.assertEqual(pruefe_lab.erwartung(("H1", "x", "Success rate is (80|100) percent")),
                         "enthält `Success rate is 80 oder 100 percent`")

    def test_kurz(self):
        self.assertEqual(pruefe_lab.kurz("Erster Satz. Zweiter Satz.\n\nAbsatz."), "Erster Satz.")


class Definitionen(unittest.TestCase):
    """Jede Prüfung muss auf einen vorhandenen Node zielen, ein gültiges Muster haben und Tipps liefern."""

    def test_alle_labs(self):
        for lab in load_labs([]):
            with self.subTest(lab=lab["num"]):
                nodes = {n["name"] for n in lab["nodes"]}
                self.assertTrue(lab.get("checks"), "Teil A braucht Endkontrollen")
                self.assertEqual(len(lab["tickets"]), len(lab["faults"]))
                probes = list(lab["checks"]) + [f["probe"] for f in lab["faults"]]
                probes += [(n, c, ".") for f in lab["faults"] for n, c in f.get("kick", [])]
                for p in probes:
                    self.assertIn(p[0], nodes, p)
                    re.compile(p[2])
                for f in lab["faults"]:
                    for _, feld in pruefe_lab.TIPPSTUFEN:
                        self.assertTrue(f.get(feld), (lab["num"], feld))


if __name__ == "__main__":
    unittest.main(verbosity=1)
