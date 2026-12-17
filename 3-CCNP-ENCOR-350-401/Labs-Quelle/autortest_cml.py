"""Autorentest vollautomatisch: je Lab das Repair-Lab in CML importieren, starten, prüfen, stoppen und löschen.

    set CML_PASSWORD=…            (oder verdeckt abfragen lassen)
    python autortest_cml.py https://192.168.8.200 --user tobi --insecure --labs 10 11 15 16 17 18

Es läuft immer nur ein Lab zugleich, damit der Arbeitsspeicher reicht. Das Skript löscht nur Labs, die es selbst
angelegt hat (Titel `Lab NN – Autortest (Repair)`). SCHREIBT auf die Geräte der importierten Labs, sonst nirgends.
Bericht: autortest-bericht.txt neben diesem Skript.
"""
from grader_dateien import variante
import argparse, contextlib, datetime, getpass, io, json, os, ssl, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import pruefe_lab  # noqa: E402

ROOT = HIER.parent
NX_LABS = {"16"}  # NX-OS braucht deutlich länger, bis die Konsole antwortet


class Cml:
    def __init__(self, url, user, password, insecure):
        self.base = url.rstrip("/")
        self.ctx = ssl._create_unverified_context() if insecure else None
        self.token = self.rufen("POST", "/api/v0/authenticate", {"username": user, "password": password})

    def rufen(self, methode, pfad, daten=None, roh=None, typ="application/json", timeout=60):
        body = roh if roh is not None else (None if daten is None else json.dumps(daten).encode())
        kopf = {"Content-Type": typ}
        if getattr(self, "token", None):
            kopf["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.base + pfad, data=body, method=methode, headers=kopf)
        with urllib.request.urlopen(req, context=self.ctx, timeout=timeout) as r:
            text = r.read().decode()
        return json.loads(text) if text.strip() else None

    def importieren(self, yaml_text, titel):
        pfad = "/api/v0/import?title=" + urllib.parse.quote(titel)
        letzter = None
        for typ in ("application/json", "text/yaml"):
            try:
                antwort = self.rufen("POST", pfad, roh=yaml_text.encode("utf-8"), typ=typ, timeout=120)
                return antwort["id"]
            except urllib.error.HTTPError as e:
                letzter = e
        raise letzter

    def knoten(self, lab_id):
        return self.rufen("GET", f"/api/v0/labs/{lab_id}/nodes?data=true")

    def zustand(self, lab_id):
        return self.rufen("GET", f"/api/v0/labs/{lab_id}")["state"]


class Mitschnitt(io.StringIO):
    """Sammelt die Ausgabe für den Bericht und zeigt sie zugleich live (ohne die langen Debugzeilen)."""

    def __init__(self, zeige):
        super().__init__()
        self.zeige, self.rest = zeige, ""

    def write(self, text):
        n = super().write(text)
        self.rest += text
        *zeilen, self.rest = self.rest.split(chr(10))
        for z in zeilen:
            if not z.startswith("[debug"):
                self.zeige("     " + z)
        return n


def warten(bedingung, grenze_s, was, log, takt=10, status=None):
    """Wartet auf die Bedingung. Antwortet CML nur kurz nicht (Last beim Booten), wird weiter versucht."""
    ende = time.time() + grenze_s
    letzte = 0
    while time.time() < ende:
        if status and time.time() - letzte > 30:
            letzte = time.time()
            try:
                log(f"     {status()}")
            except (urllib.error.URLError, OSError, TimeoutError):
                pass
        try:
            if bedingung():
                return True
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code == 404:
                return True  # das Lab gibt es nicht mehr, also ist aufgeräumt
            zusatz = f" {e.code}" if isinstance(e, urllib.error.HTTPError) else ""
            log(f"     CML antwortet gerade nicht ({type(e).__name__}{zusatz}), ich versuche es weiter …")
            takt = 30
        time.sleep(takt)
    log(f"     Zeitüberschreitung: {was}")
    return False


def ein_lab(cml, num, url, user, insecure, log, behalten_lab=False, debug=False):
    """Importiert, startet, testet und räumt ab. Gibt (exitcode, ausgabe) zurück."""
    lab = pruefe_lab.lab_holen(num)
    yaml_pfad = variante(ROOT / "CML-Labs" / lab["slug"] / "topology-repair.yaml")
    if not yaml_pfad.exists():
        return 2, f"{yaml_pfad} fehlt."
    titel = f"Lab {num} – Autortest (Repair)"
    lab_id = None
    try:
        beginn = time.monotonic()
        log(f"  Importiere {yaml_pfad.name} als „{titel}“ …")
        lab_id = cml.importieren(yaml_pfad.read_text(encoding="utf-8"), titel)
        cml.rufen("PUT", f"/api/v0/labs/{lab_id}/start", timeout=300)
        log("  Starte die Nodes, warte auf BOOTED …")
        gestartet = lambda: all(n.get("state") == "BOOTED" for n in cml.knoten(lab_id) if isinstance(n, dict))
        def stand():
            return "Stand: " + ", ".join(f"{n.get('label', '?')} {n.get('state')}"
                                         for n in cml.knoten(lab_id) if isinstance(n, dict))
        if not warten(gestartet, (35 if num in NX_LABS else 20) * 60, "Nodes werden nicht BOOTED", log, status=stand):
            return 2, f"Die Nodes sind nach {35 if num in NX_LABS else 20} Minuten nicht bereit. Laufen in CML noch andere Labs, die RAM belegen?"
        nachlauf = 240 if num in NX_LABS else 90
        log(f"  Nodes bereit, weitere {nachlauf} s, bis die Konsolen antworten …")
        for _ in range(nachlauf // 30):
            time.sleep(30)
            log("     … noch warten")
        time.sleep(nachlauf % 30)
        log("  Autorentest läuft …")
        puffer = Mitschnitt(log)
        code = 2
        argv = ["cml", num, url, "--user", user, "--autortest", "--ausgabe", "--lab-id", lab_id]
        if insecure:
            argv.append("--insecure")
        if debug:
            argv.append("--debug")
        with contextlib.redirect_stdout(puffer), contextlib.redirect_stderr(puffer):
            try:
                code = pruefe_lab.main(argv)
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 2
                if isinstance(e.code, str):
                    print(e.code)
        text = puffer.getvalue()
        if debug and len(text) > 200000:  # die Rohdaten sind lang: Anfang und Ende genügen
            text = text[:100000] + "\n[… gekürzt …]\n" + text[-100000:]
        return code, text
    except urllib.error.HTTPError as e:
        return 2, f"CML meldet {e.code} bei {e.url}: {e.read().decode(errors='replace')[:300]}"
    except (urllib.error.URLError, OSError) as e:
        return 2, f"CML nicht erreichbar: {e}"
    finally:
        if lab_id and not behalten_lab:
            log("  Stoppe und lösche das Lab …")
            def aufraeumen():
                # Bei langen NTP-Tests kann die Sitzung vor dem Aufräumen ablaufen.
                if time.monotonic() - beginn > 2700 and os.environ.get("CML_PASSWORD"):
                    cml.token = cml.rufen("POST", "/api/v0/authenticate",
                                          {"username": user, "password": os.environ["CML_PASSWORD"]})
                cml.rufen("PUT", f"/api/v0/labs/{lab_id}/stop", timeout=300)
                return True
            ok = warten(aufraeumen, 10 * 60, "CML nimmt den Stopp nicht an", log)
            ok = ok and warten(lambda: cml.zustand(lab_id) == "STOPPED", 10 * 60, "Lab stoppt nicht", log)
            ok = ok and warten(lambda: cml.rufen("PUT", f"/api/v0/labs/{lab_id}/wipe", timeout=300) or True,
                               5 * 60, "Wipe schlägt fehl", log)
            ok = ok and warten(lambda: cml.rufen("DELETE", f"/api/v0/labs/{lab_id}", timeout=300) or True,
                               5 * 60, "Löschen schlägt fehl", log)
            if not ok:
                log(f"     Aufräumen unvollständig. Lösche „{titel}“ von Hand in CML.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--user", default="admin")
    ap.add_argument("--insecure", action="store_true")
    ap.add_argument("--labs", nargs="+", required=True, help="Nummern, z. B. 10 11 18")
    ap.add_argument("--behalten-lab", action="store_true", help="Labs nach dem Test nicht löschen")
    ap.add_argument("--debug", action="store_true", help="Rohdaten der Konsolen in den Bericht (bei `keine Antwort`)")
    ap.add_argument("--bericht", default=str(HIER / "autortest-bericht.txt"))
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    pw = os.environ.get("CML_PASSWORD") or getpass.getpass(f"CML-Kennwort für {a.user}: ")
    try:
        cml = Cml(a.url, a.user, pw, a.insecure)
    except (urllib.error.URLError, urllib.error.HTTPError) as e:
        sys.exit(f"Anmeldung bei CML fehlgeschlagen: {e}")
    zeilen = [f"Autorentest {datetime.datetime.now():%Y-%m-%d %H:%M} gegen {a.url}", ""]
    ergebnis = {}

    def log(t):
        print(t, file=sys.__stdout__, flush=True)

    for nr in a.labs:
        num = str(nr).zfill(2)
        log(f"\n=== Lab {num} ===")
        code, text = ein_lab(cml, num, a.url, a.user, a.insecure, log, a.behalten_lab, a.debug)
        ergebnis[num] = code
        log(text)
        zeilen += [f"=== Lab {num} (Exit {code}) ===", text, ""]
    zeilen.append("Zusammenfassung:")
    for k, c in sorted(ergebnis.items()):
        zeilen.append(f"  Lab {k}: " + {0: "alle Prüfungen wie vorgesehen", 1: "Auffälligkeiten, siehe oben"}.get(c, "nicht durchgelaufen"))
    Path(a.bericht).write_text("\n".join(zeilen), encoding="utf-8")
    log(f"\nBericht: {a.bericht}")
    return 0 if all(c == 0 for c in ergebnis.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
