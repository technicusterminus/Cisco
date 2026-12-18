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
        text = " ".join(zeilen)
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


class Lab01Simulation:
    """Ein Lab-01-Repair, das nur so viel kann: Rücknahmen merken und danach gesunde Ausgaben liefern."""

    ZEILEN = {1: ("R1", ["key-string LabKey123"]), 2: ("R3", ["no passive-interface GigabitEthernet0/0"]),
              3: ("R2", ["area 1 range 10.1.16.0 255.255.252.0"]), 4: ("R4", ["no ip ospf hello-interval"])}

    def __init__(self, kaputt_lassen=()):
        self.repariert, self.befehle, self.kaputt = set(), [], set(kaputt_lassen)

    def config(self, node, zeilen):
        self.befehle.append((node, list(zeilen)))
        for k, (n, merk) in self.ZEILEN.items():
            if n == node and any(m in zeilen for m in merk) and k not in self.kaputt:
                self.repariert.add(k)
        for k, (n, merk) in self.ZEILEN.items():  # Einbauen nimmt die Reparatur zurück
            if n == node and zeilen and zeilen[-1] in ("key-string LabKey999", "passive-interface GigabitEthernet0/0",
                                                       "area 1 range 10.1.20.0 255.255.252.0",
                                                       "ip ospf hello-interval 5"):
                self.repariert.discard(k)
        return ""

    def run(self, node, cmd):
        r = self.repariert
        zeilen = {
            ("R1", "show ip ospf neighbor"): "2.2.2.2  1  FULL/BDR  00:00:10  10.0.12.2  Gi0/0" if 1 in r else "",
            ("R1", "show ip ospf interface GigabitEthernet0/0"): "Cryptographic authentication enabled",
            ("R2", "show ip ospf neighbor"): ("3.3.3.3  200  FULL/DR   00:00:30  10.1.234.3  Gi0/1\n" if 2 in r else "") +
                                             ("4.4.4.4  100  FULL/BDR  00:00:31  10.1.234.4  Gi0/1\n" if 4 in r else ""),
            ("R1", "show ip route ospf"): ("O IA     10.1.16.0/22 [110/21] via 10.0.12.2\n" if 3 in r and 1 in r else "") +
                                          ("O E1     198.51.100.0/24 [110/40] via 10.0.12.2\n" if 1 in r else ""),
        }
        return zeilen.get((node, cmd), "") + f"\n{node}#"

    def close(self):
        pass


class AutorTest(unittest.TestCase):
    def setUp(self):
        self.lab = pruefe_lab.lab_holen("01")

    def lauf(self, **kw):
        sim = Lab01Simulation(**kw)
        with mock.patch("pruefe_lab.time.sleep"):
            return sim, pruefe_lab.autortest(self.lab, sim, log=lambda *_: None)

    def test_gesunde_definition_hat_keine_auffaelligkeiten(self):
        sim, probleme = self.lauf()
        self.assertEqual(probleme, [])
        self.assertEqual(sim.repariert, set(), "am Ende sind die Fehler wieder eingebaut")

    def test_behalten_laesst_das_lab_repariert(self):
        sim = Lab01Simulation()
        with mock.patch("pruefe_lab.time.sleep"):
            self.assertEqual(pruefe_lab.autortest(self.lab, sim, behalten=True, log=lambda *_: None), [])
        self.assertEqual(sim.repariert, {1, 2, 3, 4})

    def test_wirkungslose_ruecknahme_wird_gemeldet(self):
        _, probleme = self.lauf(kaputt_lassen={2})
        texte = " ".join(t for t, _ in probleme)
        self.assertIn("Ticket 2: nach der Reparatur `offen`", texte)
        self.assertIn("Teil A", texte)  # R2 sieht R3 nicht als DR

    def test_pruefung_die_schon_im_fehlerlab_anschlaegt(self):
        sim = Lab01Simulation()
        sim.repariert = {1}
        with mock.patch("pruefe_lab.time.sleep"):
            probleme = pruefe_lab.autortest(self.lab, sim, log=lambda *_: None)
        self.assertIn("Ticket 1: vor der Reparatur `gelöst`", " ".join(t for t, _ in probleme))


class Zufallsdurchgang(unittest.TestCase):
    def setUp(self):
        self.lab = pruefe_lab.lab_holen("01")
        self.tmp = tempfile.mkdtemp()
        self.env = mock.patch.dict(os.environ, {"ENCOR_FORTSCHRITT": os.path.join(self.tmp, "f.json")})
        self.env.start()

    def tearDown(self):
        self.env.stop()

    def ziehen(self, anzahl, seed=7):
        sim, stand = Lab01Simulation(), {}
        with mock.patch("pruefe_lab.time.sleep"):
            wahl = pruefe_lab.zufall_ziehen(self.lab, sim, anzahl, seed, stand, log=lambda *_: None)
        return sim, stand, wahl

    def test_nur_die_gezogenen_bleiben_kaputt(self):
        sim, stand, wahl = self.ziehen(2)
        self.assertEqual(len(wahl), 2)
        self.assertEqual(sim.repariert, {1, 2, 3, 4} - set(wahl))
        self.assertEqual(stand["01"]["zufall"]["tickets"], wahl)

    def test_gleiche_zahl_gleiche_auswahl(self):
        self.assertEqual(self.ziehen(2, seed=42)[2], self.ziehen(2, seed=42)[2])
        auswahlen = {tuple(self.ziehen(2, seed=s)[2]) for s in range(30)}
        self.assertGreater(len(auswahlen), 1, "verschiedene Zahlen müssen verschiedene Auswahlen liefern")

    def test_standardanzahl(self):
        self.assertEqual([pruefe_lab.standard_anzahl(n) for n in (1, 2, 3, 4, 6, 10)], [1, 1, 2, 2, 3, 5])

    def test_zu_viele_tickets_wird_abgelehnt(self):
        with self.assertRaises(SystemExit):
            self.ziehen(9)

    def test_bewertet_nur_die_gezogenen_tickets(self):
        sim, stand, wahl = self.ziehen(2)
        ks = pruefe_lab.aktive_tickets(self.lab, stand["01"])
        erg = pruefe_lab.pruefe_teil_b(self.lab, sim, nur=ks)
        self.assertEqual([k for k, _, _ in erg], wahl)
        self.assertTrue(all(s in ("offen", "wartet") for _, s, _ in erg))
        for k in wahl:  # Ticket reparieren: Rücknahme einspielen
            sim.config(self.lab["faults"][k - 1]["node"], self.lab["faults"][k - 1]["revert"])
        erg = pruefe_lab.pruefe_teil_b(self.lab, sim, nur=ks)
        self.assertTrue(all(s == "gelöst" for _, s, _ in erg))
        pruefe_lab.bericht_b(self.lab, erg, stand, log=lambda *_: None)
        self.assertEqual(pruefe_lab.punkte(stand["01"], ks), 10 * len(wahl))

    def test_voraussetzung_ausserhalb_der_auswahl_gilt_als_geloest(self):
        sim, stand, _ = self.ziehen(1, seed=0)
        sim.repariert = {1, 2, 3, 4}
        erg = pruefe_lab.pruefe_teil_b(self.lab, sim, nur=[3])
        self.assertEqual(erg[0][1], "gelöst")  # Ticket 3 (needs 1, 2) wird nicht als wartet gemeldet

    def test_tipp_zu_fremdem_ticket_wird_abgelehnt(self):
        _, stand, wahl = self.ziehen(1)
        fremd = next(k for k in (1, 2, 3, 4) if k not in wahl)
        with self.assertRaises(SystemExit):
            pruefe_lab.tipp(self.lab, fremd, stand, log=lambda *_: None)

    def test_unvertraegliche_tickets_werden_nie_zusammen_gezogen(self):
        lab = dict(self.lab, faults=[dict(f) for f in self.lab["faults"]])
        lab["faults"][1]["nicht_mit"] = [3]
        for seed in range(60):
            with mock.patch("pruefe_lab.time.sleep"):
                wahl = pruefe_lab.zufall_ziehen(lab, Lab01Simulation(), 2, seed, {}, log=lambda *_: None)
            self.assertFalse({2, 3} <= set(wahl), (seed, wahl))

    def test_einbauen_laeuft_absteigend(self):
        sim, _, wahl = self.ziehen(3)
        eingebaut = [n for n, z in sim.befehle[4:]]  # die ersten vier Aufrufe sind die Rücknahmen
        reihenfolge = [k for n in eingebaut for k in wahl if self.lab["faults"][k - 1]["node"] == n]
        self.assertEqual(reihenfolge, sorted(reihenfolge, reverse=True))

    def test_alle_definitionen_sind_zufallsfaehig(self):
        for lab in pruefe_lab.load_labs([], alt=True):
            for k, f in enumerate(lab["faults"], 1):
                self.assertTrue(f.get("inject") and f.get("revert"), (lab["num"], k))


class Fragen(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"ENCOR_FORTSCHRITT": os.path.join(self.tmp.name, "f.json")})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def sage(self, *argv):
        with redirect_stdout(io.StringIO()) as aus:
            pruefe_lab.main(list(argv))
        return aus.getvalue()

    def test_alle_readmes_liefern_fragen_mit_brauchbaren_begriffen(self):
        import fragen
        # Die Prüfstrecke 37–48 hat ein eigenes Aufgabenformat und eigene Tests.
        nummern = sorted(lab["num"] for lab in load_labs([], alt=True))
        self.assertEqual(nummern, [f"{n:02}" for n in range(1, 38) if n not in (20, 21, 22)])
        for num in nummern:
            qs = fragen.lade(num)
            with self.subTest(lab=num):
                self.assertGreaterEqual(len([q for q in qs if q["id"][0] == "C"]), 3)
                nicht = [q["id"] for q in qs if not fragen.bewertbar(q["frage"], q["antwort"])]
                self.assertLessEqual(len(nicht), 1, f"zu viele Fragen ohne Schlüsselbegriffe: {nicht}")
                for q in qs:
                    if q["id"] not in nicht:  # die Musterantwort selbst muss voll bewertet werden
                        self.assertEqual(fragen.bewerte(q["frage"], q["antwort"], q["antwort"])[0], 1.0, (num, q["id"]))

    def test_musterantwort_wird_nicht_ueber_die_frage_erreicht(self):
        import fragen
        for q in fragen.lade("35"):
            abdeckung, _ = fragen.bewerte(q["frage"], q["antwort"], q["frage"])
            self.assertLess(abdeckung, fragen.SCHWELLE_TEIL, (q["id"], q["frage"]))

    def test_bewerten_und_punkte(self):
        aus = self.sage("antwort", "35", "C1", "Ich prüfe die Quelle der Messung, source-interface, und ob die "
                                              "Gegenseite eine Rückroute hat.")
        self.assertIn("Frage C1: voll", aus)
        self.assertIn("5 von 5 Punkten", aus)
        aus = self.sage("antwort", "35", "C2", "Das weiß ich wirklich nicht so genau")
        self.assertIn("Frage C2: noch nicht", aus)
        self.assertIn("Es fehlen noch Begriffe", aus)
        self.assertIn("Fragen: 5 von 60 Punkten", self.sage("frage", "35"))

    def test_zu_kurze_antwort_wird_abgelehnt(self):
        with self.assertRaises(SystemExit) as e:
            self.sage("antwort", "35", "C1", "Quelle")
        self.assertIn("mindestens", str(e.exception))

    def test_loesung_vor_der_antwort_kostet_punkte(self):
        self.sage("loesung", "35", "C2")
        aus = self.sage("antwort", "35", "C2", "Weil ihre Parameter mit dem Start festgeschrieben werden, erst "
                                              "no ip sla schedule, dann ändern, dann neu starten.")
        self.assertIn("Frage C2: voll", aus)
        self.assertIn("1 von 5 Punkten", aus)

    def test_loesung_nach_voller_antwort_kostet_nichts(self):
        self.sage("antwort", "35", "C2", "Weil ihre Parameter mit dem Start festgeschrieben werden, erst "
                                         "no ip sla schedule, dann ändern, dann neu starten.")
        self.sage("loesung", "35", "C2")
        self.assertIn("(5/5)", self.sage("frage", "35"))

    def test_unbekannte_frage(self):
        with self.assertRaises(SystemExit) as e:
            self.sage("frage", "35", "C9")
        self.assertIn("Vorhanden:", str(e.exception))

    def test_stand_zeigt_fragen(self):
        self.sage("antwort", "35", "C1", "Ich prüfe die Quelle der Messung, source-interface, und ob die "
                                         "Gegenseite eine Rückroute hat.")
        self.assertIn("Fragen: 1/12 voll beantwortet · 5/60 Punkte", self.sage("stand", "35"))


class Definitionen(unittest.TestCase):
    """Jede Prüfung muss auf einen vorhandenen Node zielen, ein gültiges Muster haben und Tipps liefern."""

    def test_alle_labs(self):
        for lab in load_labs([], alt=True):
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
                    # Prüfungen lesen nur, und eine leere Ausgabe darf nie als gesund gelten.
                    self.assertRegex(f["probe"][1], r"^(show|ping|traceroute|dir|more)\b", f["probe"])
                    if len(f["probe"]) < 4 or f["probe"][3]:
                        self.assertIsNone(re.search(f["probe"][2], "R1#"), f["probe"])
                if lab.get("alt"):  # die älteren Labs brauchen für den Autor-Test Auslöser und Rücknahme
                    for k, f in enumerate(lab["faults"], 1):
                        for feld in ("inject", "revert"):
                            self.assertTrue(f.get(feld) and all(isinstance(z, str) for z in f[feld]), (lab["num"], k, feld))
                        self.assertIn(f["node"], nodes)
                        for node, rev, inj in f.get("auch", []):
                            self.assertIn(node, nodes)
                            self.assertTrue(rev and inj, (lab["num"], k, "auch"))
                        for n in f.get("needs", []):
                            self.assertTrue(1 <= n <= len(lab["faults"]) and n != k, (lab["num"], k, "needs"))


class CmlRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.labs = {lab["num"]: lab for lab in load_labs([], alt=True)}

    def test_mehrere_geraete(self):
        dev = mock.Mock()
        f = self.labs["32"]["faults"][0]
        for richtung in ("inject", "revert"):
            pruefe_lab.ticket_konfigurieren(dev, f, richtung)
            self.assertEqual(dev.config.call_args_list, [
                mock.call(node, f[richtung][node]) for node in ("R4", "REC")])
            dev.reset_mock()

    def test_grader_variante_32(self):
        f = self.labs["32"]["faults"][3]
        self.assertEqual(f["probe"][1], "show ip pim interface")
        self.assertIn("interface Loopback1", f["revert"])
        import lab_32
        self.assertIn("no ip msdp sa-filter out 10.255.0.3", lab_32.LAB["faults"][3]["revert"])

    def test_http_geraet(self):
        f = self.labs["19"]["faults"][0]
        self.assertEqual(f["node"], "CSR1")

    def test_acl_schlussregel(self):
        p = self.labs["10"]["faults"][0]["probe"][2]
        first = "10 permit icmp any any echo-reply"
        self.assertNotRegex(first, p)
        self.assertRegex(first + "\n  50 deny ip any any log", p)

    def test_loader(self):
        from live_test import Telnet
        dev = Telnet("localhost", {}, 1)
        dev._connect = mock.Mock()
        dev._send = mock.Mock()
        dev._read = mock.Mock(return_value="\rloader >   \x08")
        with self.assertRaisesRegex(SystemExit, "Bootloader"):
            dev._sock("LEAF1")
        dev._send.assert_called_once_with("LEAF1", "")

    def test_elternport(self):
        dev = mock.Mock()
        dev.run.side_effect = ["Gi0/0 up up\nGi0/2 administratively down down",
                               "Gi0/2 up up", "GigabitEthernet0/2 up up"]
        with mock.patch("pruefe_lab.time.sleep"):
            pruefe_lab.cml_elternports_pruefen(self.labs["13"], dev, lambda _: None)
        dev.config.assert_called_once_with("R1", ["interface GigabitEthernet0/2", "no shutdown"])

    def test_praefixlisten(self):
        for lab in self.labs.values():
            for f in lab["faults"]:
                for key in ("inject", "revert"):
                    for cmd in f.get(key, []):
                        self.assertNotRegex(cmd, r"^no ip prefix-list \S+ seq \d+$", lab["num"])

    def test_ios_ausgabe(self):
        for num, ticket, gut, falsch in [
            ("28", 1, "192.168.3.1 1 FULL/DR 00:00:38 10.0.23.2 Gi0/1", "10.0.23.2 1 FULL/DR 00:00:38 10.0.23.20 Gi0/1"),
            ("29", 1, "Gi0/2   PBR", "Gi0/20 PBR"),
            ("30", 4, "172.20.0.0/24 is subnetted, 1 subnets\nO E2 172.20.4.0 [110/20]", "O E2 172.20.4.0/25"),
            ("36", 3, "OSPF-5-ADJCHG.*from FULL to", "OSPF-5-ADJCHANGE.*from FULL to"),
            ("37", 5, "seq 5 permit 0.0.0.0/0", "seq 5 permit 0.0.0.0/0 le 32"),
        ]:
            pattern = self.labs[num]["faults"][ticket - 1]["probe"][2]
            self.assertRegex(gut, pattern, num)
            self.assertNotRegex(falsch, pattern, num)


if __name__ == "__main__":
    unittest.main(verbosity=1)
