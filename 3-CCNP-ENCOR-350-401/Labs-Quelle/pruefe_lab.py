#!/usr/bin/env python3
"""Prüfe dein Lab: bewertet ein laufendes ENCOR-Lab (ab Nummer 32) in CML oder EVE-NG.

Teil A (Bauen):      die Endkontrollen des Labs, jede mit Befehl und erwartetem Ergebnis.
Teil B (Reparieren): je Ticket, ob das Symptom verschwunden ist. Offene Tickets bekommen gestufte Tipps.
Das Skript liest nur (`show`, `ping`, `traceroute`). Ausnahme: Ein Ticket braucht einen Auslöser
(Lab 36, Ticket 1 speichert die Konfiguration). Der Auslöser wird vor dem Ausführen angezeigt; mit
--nur-lesen bleibt er aus, das Ticket gilt dann als nicht geprüft.

CML (das Lab läuft schon; Teil A oder B erkennt das Skript am Lab-Titel):
  python pruefe_lab.py cml 35 https://cml.example.net --user admin [--insecure]
  Kennwort aus CML_PASSWORD oder per Abfrage. Zugang über den Konsolenserver von CML (SSH, Port 22),
  dafür: pip install paramiko. Mehrere passende Labs: --lab-id angeben.

EVE-NG (Telnet-Ports der Nodes aus EVE-NG ablesen):
  python pruefe_lab.py eve 35 192.168.1.50 --teil b --ports R1=32769 R2=32770 R3=32771 R4=32772 H1=32773

Tipps und Stand (ohne Geräte):
  python pruefe_lab.py tipp 35 2     nächste Tippstufe zu Ticket 2: Weg, dann Ursache, dann Fix
  python pruefe_lab.py stand [35]    Punkte, Tipps und Zeit je Lab
  python pruefe_lab.py neu 35        Stand des Labs löschen, zum Beispiel für einen zweiten Durchgang

Punkte: Jedes Ticket zählt 10, jede genutzte Tippstufe kostet 3 (mindestens 1 Punkt für ein gelöstes Ticket).
Die Zeit läuft ab der ersten Prüfung von Teil B. Der Stand liegt in ~/.encor-labs/fortschritt.json
(anderer Ort: Umgebungsvariable ENCOR_FORTSCHRITT).
"""
import fragen
import argparse, datetime, getpass, json, os, random, re, ssl, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from grader_dateien import variante

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from live_test import Telnet, healthy, load_labs, as_dict

TIPPSTUFEN = (("Weg", "find"), ("Ursache", "cause"), ("Fix", "fix"))
PUNKTE, ABZUG = 10, 3


def fortschritt_datei():
    return Path(os.environ.get("ENCOR_FORTSCHRITT") or Path.home() / ".encor-labs" / "fortschritt.json")


def lade_stand():
    p = fortschritt_datei()
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return {}


def speichere_stand(stand):
    p = fortschritt_datei()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(stand, indent=1, ensure_ascii=False), encoding="utf-8")


def jetzt():
    return datetime.datetime.now().isoformat(timespec="seconds")


def repair_datei(lab):
    return variante(Path(HERE).parent / "CML-Labs" / lab["slug"] / "topology-repair.yaml").name


def lab_holen(num):
    labs = load_labs([num.zfill(2)], alt=True)
    if not labs:
        verfuegbar = ", ".join(l["num"] for l in load_labs([], alt=True))
        sys.exit(f"Lab {num} hat keine Prüfdefinition. Prüfbar sind: {verfuegbar}")
    return labs[0]


# ---------------------------------------------------------------- Texte

def erwartung(probe):
    """Das Muster einer Prüfung so lesbar wie möglich, z. B. `Reachability is Up`."""
    muster = probe[2]
    soll = probe[3] if len(probe) > 3 else True
    t = re.sub(r"^\(\?[imsx]+\)", "", muster)
    for alt, neu in ((r"\s+", " "), (r"\s*", " "), (r"\s", " "), (r"\d+", "<Zahl>"), (r"[^\n]*", " … "),
                     (".*", " … "), (r"\n", " ")):
        t = t.replace(alt, neu)
    t = re.sub(r"\\([.()\[\]|*+?$^/])", r"\1", t).strip()
    t = re.sub(r"\(([^()|]+(?:\|[^()|]+)+)\)", lambda m: " oder ".join(m.group(1).split("|")), t)
    t = re.sub(r"  +", " ", t)
    return ("enthält " if soll else "enthält nicht ") + f"`{t}`"


def kurz(text):
    """Erster Satz eines Tickets."""
    erster = text.strip().split("\n", 1)[0]
    m = re.match(r"(.+?[.!?])(\s|$)", erster)
    return m.group(1) if m else erster


# ---------------------------------------------------------------- Zugänge

ANSI_BYTES = re.compile(rb"\x1b\[[0-9;?]*[A-Za-z]")
KONSOLENECHO = re.compile(r"\*{4}\r?\nCML2 Console Server[\s\S]*?consoles> $|(?:\rconsoles> [^\r]*)+(?=\r\n)")
KONSOLENSERVER = re.compile(r"consoles>\s*$", re.M)


def antwort_gueltig(text):
    """Kam die Ausgabe wirklich vom Gerät? Leer, Fehlermeldung oder fremder Prompt zählen nicht."""
    return bool(text.strip()) and not re.search(r"consoles>|unknown command|% Invalid input|% Unknown command", text)


class CmlKonsole(Telnet):
    """Konsolen der Nodes über den Konsolenserver von CML: `ssh <user>@<cml>`, dann `open /<lab>/<node>/0`."""

    def __init__(self, host, user, password, lab_id, port=22, timeout=40, node_ids=None, debug=False):
        super().__init__(host, {}, timeout)
        self.user, self.password, self.lab_id, self.port, self.clients = user, password, lab_id, port, []
        self.node_ids, self.debug = node_ids or {}, debug

    def _clean(self, buf):
        # Der Konsolenserver zeichnet seine Eingabezeile mit Steuerzeichen neu und hängt sie auch hinter
        # den Prompt; sie würden den Prompt-Vergleich stören.
        return ANSI_BYTES.sub(b"", buf)

    def _read(self, node, timeout=None):
        text = super()._read(node, timeout)
        if self.debug:
            kurz = KONSOLENECHO.sub("[Konsolenserver: Anmeldung und open]", text)
            print(f"[debug {node}] {kurz!r}", file=sys.stderr)
        return text

    def _connect(self, node):
        try:
            import paramiko
        except ImportError:
            sys.exit("Für CML wird paramiko gebraucht: pip install paramiko")
        c = paramiko.SSHClient()
        c.load_system_host_keys()
        c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            c.connect(self.host, self.port, self.user, self.password, look_for_keys=False, allow_agent=False,
                      timeout=15)
        except paramiko.AuthenticationException:
            sys.exit(f"Der Konsolenserver von CML lehnt die Anmeldung von {self.user} ab.")
        except paramiko.SSHException as e:
            sys.exit(f"SSH zum Konsolenserver {self.host}:{self.port} fehlgeschlagen: {e}")
        self.clients.append(c)
        ch = c.invoke_shell(width=200)
        self.socks[node] = ch
        self._read(node, 15)  # Begrüßung bis zum Prompt `consoles>`
        ziel = f"/{self.lab_id}/{self.node_ids.get(node, node)}/0"
        self._send(node, f"open {ziel}")
        time.sleep(2)
        self._send(node, "")
        antwort = self._read(node, 15)
        if KONSOLENSERVER.search(antwort):
            zeilen = [z.strip() for z in antwort.replace("\r", "\n").split("\n")
                      if z.strip() and not KONSOLENSERVER.match(z.strip())]
            sys.exit(f"Die Konsole von {node} lässt sich nicht öffnen (`open {ziel}`). Antwort des "
                     "Konsolenservers:\n  " + ("\n  ".join(zeilen[-5:]) or "(keine)") +
                     f"\nLäuft {node} schon, und darf {self.user} dieses Lab öffnen?")
        return ch

    def close(self):
        super().close()
        for c in self.clients:
            c.close()


def cml_api(url, user, password, insecure):
    """Kleiner REST-Zugang zu CML (nur Standardbibliothek). Gibt eine Funktion get(pfad) zurück."""
    ctx = ssl._create_unverified_context() if insecure else None
    base = url.rstrip("/")

    def call(pfad, daten=None, token=None):
        req = urllib.request.Request(base + pfad, data=None if daten is None else json.dumps(daten).encode(),
                                     headers={"Content-Type": "application/json",
                                              **({"Authorization": f"Bearer {token}"} if token else {})})
        with urllib.request.urlopen(req, context=ctx, timeout=30) as r:
            return json.loads(r.read().decode())

    token = call("/api/v0/authenticate", {"username": user, "password": password})
    return lambda pfad: call(pfad, token=token)


def cml_lab_finden(get, lab, lab_id=None):
    """(id, titel) des laufenden Labs. Erkennt es am Titel `Lab NN – …`."""
    kandidaten, gestoppt, alle = [], [], []
    for i in get("/api/v0/labs?show_all=true"):
        info = get(f"/api/v0/labs/{i}")
        titel = info.get("lab_title", "")
        alle.append(f"  {titel or '(ohne Titel)'}  (Zustand: {info.get('state', 'unbekannt')})")
        if lab_id and i == lab_id:
            return i, titel
        if titel.startswith(f"Lab {lab['num']} "):
            if info.get("state") == "STARTED":
                kandidaten.append((i, titel))
            else:
                gestoppt.append(f"  {titel}  (Zustand: {info.get('state', 'unbekannt')})")
    if lab_id:
        sys.exit(f"Kein Lab mit der Id {lab_id} gefunden")
    if not kandidaten and gestoppt:
        sys.exit(f"Lab {lab['num']} ist in CML vorhanden, läuft aber nicht. Starte es und warte, bis alle "
                 f"Nodes hochgefahren sind:\n" + "\n".join(gestoppt))
    if not kandidaten:
        sichtbar = ("Diese Labs sieht dein Benutzer in CML:\n" + "\n".join(alle)) if alle else \
            "Dein Benutzer sieht in CML überhaupt keine Labs."
        sys.exit(f"In CML gibt es kein Lab, dessen Titel mit «Lab {lab['num']} » beginnt. Importiere "
                 f"topology.yaml (Teil A) oder {repair_datei(lab)} (Teil B) aus CML-Labs/{lab['slug']}/ "
                 f"und starte es. Hast du das Lab umbenannt, gib es mit --lab-id an.\n{sichtbar}")
    if len(kandidaten) > 1:
        zeilen = "\n".join(f"  --lab-id {i}   {t}" for i, t in kandidaten)
        sys.exit(f"Mehrere laufende Labs {lab['num']}. Wähle eines:\n{zeilen}")
    return kandidaten[0]


# ---------------------------------------------------------------- Prüfen

def pruefe_teil_a(lab, dev):
    """[(probe, ok, ausgabe)] für die Endkontrollen."""
    out = []
    for probe in lab.get("checks", []):
        text = dev.run(probe[0], probe[1])
        out.append((probe, healthy(probe, text) if antwort_gueltig(text) else None, text))
    return out


def pruefe_teil_b(lab, dev, ausloesen=True, log=print, nur=None):
    """[(ticket, status, ausgabe)] mit status 'gelöst', 'offen' oder 'ungeprüft'.
    `nur`: Ticketnummern eines Zufallsdurchgangs, die übrigen sind zurückgenommen und zählen als gelöst."""
    out = []
    nur = set(nur) if nur else set(range(1, len(lab["faults"]) + 1))
    for k, f in enumerate(lab["faults"], 1):
        if k not in nur:
            continue
        if f.get("kick"):
            if not ausloesen:
                out.append((k, "ungeprüft", ""))
                continue
            for node, cmd in f["kick"]:
                log(f"   Auslöser für Ticket {k} auf {node}: {cmd}")
                dev.run(node, cmd)
            time.sleep(f.get("settle", 15))
        log(f"   Ticket {k}: {f['probe'][0]} `{f['probe'][1]}` …")
        text = dev.run(f["probe"][0], f["probe"][1])
        if not antwort_gueltig(text):
            out.append((k, "keine Antwort", text))
            continue
        out.append((k, "gelöst" if healthy(f["probe"], text) else "offen", text))
    # Ein Ticket mit Voraussetzungen (`needs`) ist erst beurteilbar, wenn diese gelöst sind. Vorher kann sein
    # Symptom verdeckt sein, und eine gesunde Ausgabe wäre kein Beweis.
    roh = {k: s for k, s, _ in out}
    roh.update({k: "gelöst" for k in range(1, len(lab["faults"]) + 1) if k not in nur})
    for i, (k, status, text) in enumerate(out):
        if status in ("gelöst", "offen") and any(roh.get(n) != "gelöst" for n in lab["faults"][k - 1].get("needs", [])):
            out[i] = (k, "wartet", text)
    return out


def aktive_tickets(lab, lab_stand):
    """Alle Tickets, oder die des laufenden Zufallsdurchgangs."""
    z = lab_stand.get("zufall")
    n = len(lab["faults"])
    return [k for k in z["tickets"] if 1 <= k <= n] if z else list(range(1, n + 1))


def standard_anzahl(n):
    """Wie viele Tickets ein Zufallsdurchgang standardmäßig enthält: etwa die Hälfte, mindestens eines weniger als alle."""
    return 1 if n <= 1 else min(n - 1, max(2, round(n / 2)))


def punkte(lab_stand, n_tickets):
    tickets = lab_stand.get("tickets", {})
    summe = 0
    for k in (range(1, n_tickets + 1) if isinstance(n_tickets, int) else n_tickets):
        t = tickets.get(str(k), {})
        if t.get("gelöst"):
            summe += max(1, PUNKTE - ABZUG * t.get("tipps", 0))
    return summe


def dauer(lab_stand):
    if not lab_stand.get("start"):
        return ""
    start = datetime.datetime.fromisoformat(lab_stand["start"])
    ende = datetime.datetime.fromisoformat(lab_stand["fertig"]) if lab_stand.get("fertig") else datetime.datetime.now()
    return f"{int((ende - start).total_seconds() // 60)} min"


def bericht_a(lab, ergebnisse, stand, log=print):
    ok = sum(1 for _, g, _ in ergebnisse if g)
    log(f"\nLab {lab['num']} – {lab['title']} · Teil A (Bauen)\n")
    for probe, gut, _ in ergebnisse:
        zeichen = "?" if gut is None else "✓" if gut else "✗"
        nachsatz = "  (keine brauchbare Antwort, mit --ausgabe ansehen)" if gut is None else ""
        log(f"  [{zeichen}] {probe[0]}: `{probe[1]}` {erwartung(probe)}{nachsatz}")
    log(f"\nTeil A: {ok} von {len(ergebnisse)} Endkontrollen erfüllt.")
    ls = stand.setdefault(lab["num"], {})
    ls["teil_a"] = {"erfüllt": ok, "von": len(ergebnisse), "zuletzt": jetzt(),
                    **({"bestanden": ls.get("teil_a", {}).get("bestanden") or jetzt()} if ok == len(ergebnisse) else {})}
    if ok == len(ergebnisse):
        log(f"Teil A ist bestanden. Weiter mit Teil B: {repair_datei(lab)} importieren.")
    else:
        log("Vergleiche die offenen Punkte mit den Prüfschritten im README. Die Ausgabe zeigt --ausgabe.")


def bericht_b(lab, ergebnisse, stand, log=print):
    ls = stand.setdefault(lab["num"], {})
    if any(st != "keine Antwort" for _, st, _ in ergebnisse):  # die Zeit läuft erst ab einer echten Prüfung
        ls.setdefault("start", jetzt())
    tickets = ls.setdefault("tickets", {})
    ks = aktive_tickets(lab, ls)
    zufall = ls.get("zufall")
    log(f"\nLab {lab['num']} – {lab['title']} · Teil B (Reparieren)"
        + (f" · Zufallsdurchgang mit {len(ks)} von {len(lab['faults'])} Tickets" if zufall else "") + "\n")
    status_von = {k: s for k, s, _ in ergebnisse}
    for k, status, text in ergebnisse:
        f = lab["faults"][k - 1]
        t = tickets.setdefault(str(k), {"tipps": 0})
        if status == "gelöst":
            t.setdefault("gelöst", jetzt())
            log(f"  [✓] Ticket {k} ({f['node']}) gelöst")
        elif status == "wartet":
            t.pop("gelöst", None)
            fehlt = [n for n in f["needs"] if status_von.get(n) != "gelöst"]
            nenner = " und ".join(f"Ticket {n}" for n in fehlt)
            log(f"  […] Ticket {k} ({f['node']}) wartet: Das Symptom zeigt sich erst, wenn {nenner} gelöst "
                f"{'ist' if len(fehlt) == 1 else 'sind'}. Bis dahin lässt sich dieses Ticket nicht beurteilen.")
        elif status == "ungeprüft":
            log(f"  [?] Ticket {k} ({f['node']}) nicht geprüft (braucht einen Auslöser, ohne --nur-lesen prüfen)")
        elif status == "keine Antwort":
            log(f"  [?] Ticket {k} ({f['node']}) nicht geprüft: {f['probe'][0]} hat auf `{f['probe'][1]}` "
                f"nicht brauchbar geantwortet (mit --ausgabe ansehen)")
        else:
            t.pop("gelöst", None)
            log(f"  [✗] Ticket {k} ({f['node']}) offen: {kurz(lab['tickets'][k - 1])}")
            log(f"      Kontrolle: {f['probe'][0]}: `{f['probe'][1]}` {erwartung(f['probe'])}")
            if re.search(r"delayed (Up|Down)", text):
                log("      Hinweis: Das Track-Objekt wartet noch auf seine Verzögerung (delay). "
                    "Eine halbe Minute warten und noch einmal prüfen.")
    n = len(ks)
    geloest = sum(1 for k in ks if tickets.get(str(k), {}).get("gelöst"))
    if geloest == n:
        ls.setdefault("fertig", jetzt())
    tipps = sum(t.get("tipps", 0) for t in tickets.values())
    log(f"\nTeil B: {geloest} von {n} Tickets gelöst · {punkte(ls, ks)} von {n * PUNKTE} Punkten · "
        f"{tipps} {'Tipp' if tipps == 1 else 'Tipps'} · {dauer(ls)}")
    offen = [k for k, s, _ in ergebnisse if s == "offen"]
    if offen:
        log(f"Hängst du fest? python pruefe_lab.py tipp {lab['num']} {offen[0]}")
    if offen or any(s == "wartet" for _, s, _ in ergebnisse):
        log("Manche Symptome zeigen sich erst, wenn ein anderer Fehler behoben ist.")


def cml_elternports_pruefen(lab, dev, log=print):
    """IOSv kann einen unnummerierten Elternport beim Import deaktivieren."""
    for node in lab.get("cml_elternports", []):
        port = lab.get("cml_parent_port", "0/0")
        def status():
            text = dev.run(node, "show ip interface brief")
            return next((line.strip() for line in text.splitlines()
                         if re.match(rf"^\s*(?:GigabitEthernet|Gi){re.escape(port)}\s+", line)), "")

        zeile = status()
        log(f"Transport vor Ticketprüfung auf {node}: {zeile}")
        if "administratively down" in zeile:
            dev.config(node, [f"interface GigabitEthernet{port}", "no shutdown"])
        for _ in range(10):
            if re.search(r"\bup\s+up$", zeile):
                break
            time.sleep(2)
            zeile = status()
        else:
            raise SystemExit(f"{node} Gi{port} ist vor der Ticketprüfung nicht up/up: {zeile or 'keine Statuszeile'}")
        log(f"Transport bereit auf {node}: {zeile}")


def ticket_konfigurieren(dev, f, richtung):
    # Mehrere Geräte pro Ticket, z.B. Querier und Empfänger in Lab 32.
    for node, zeilen in as_dict(f[richtung], f["node"]).items():
        dev.config(node, zeilen)


def autortest(lab, dev, behalten=False, log=print):
    """Für Autoren: Prüft die Prüfdefinition selbst am laufenden Repair-Lab. SCHREIBT auf die Geräte.

    1. Vor der Reparatur muss jedes Ticket `offen` sein.
    2. Dann werden die Rücknahmen (`revert`) aller Tickets eingespielt.
    3. Danach muss jedes Ticket `gelöst` sein und jede Endkontrolle von Teil A erfüllt.
    4. Zum Schluss kommen die Fehler wieder hinein (`inject`), außer mit --behalten.
    Gibt [(Text, Ausgabe)] der Auffälligkeiten zurück."""
    probleme = []
    still = lambda *_: None
    log("1/4  Zustand vor der Reparatur (alle Tickets sollen offen sein) …")
    for k, status, text in pruefe_teil_b(lab, dev, log=still):
        erwartet = "wartet" if lab["faults"][k - 1].get("needs") else "offen"
        if status != erwartet:
            probleme.append((f"Ticket {k}: vor der Reparatur `{status}`, erwartet `{erwartet}`", text))
    log("2/4  Rücknahmen einspielen …")
    wartezeit = 0
    for k, f in enumerate(lab["faults"], 1):
        if not f.get("revert"):
            probleme.append((f"Ticket {k}: keine Rücknahme (`revert`) definiert", ""))
            continue
        for node, lines in as_dict(f["revert"], f["node"]).items():
            log(f"     Ticket {k} auf {node}: {' / '.join(lines)}")
        if f.get("vorlauf"):
            time.sleep(f["vorlauf"])
        ticket_konfigurieren(dev, f, "revert")
        for node, zeilen, _ in f.get("auch", []):  # weitere Router, auf denen derselbe Fehler steckt
            dev.config(node, zeilen)
        wartezeit = max(wartezeit, f.get("settle", 15))
    log(f"3/4  {wartezeit} s warten, dann prüfen …")
    time.sleep(wartezeit)
    if lab.get("ntp_kette"):
        # IOSv durchläuft die Driftmessung je Stufe der Zeitkette.
        # Bis zu 70 Minuten, frühzeitig beenden, sobald alle drei synchron sind.
        for versuch in range(71):
            stand = []
            for router in lab["ntp_kette"]:
                status = dev.run(router, "show ntp status")
                match = re.search(r"Clock is (\w+), stratum (\d+)", status)
                stand.append(f"{router} " + (" ".join(match.groups()) if match else "unbekannt"))
            log("     NTP: " + ", ".join(stand))
            if all(" synchronized " in eintrag for eintrag in stand) or versuch == 70:
                break
            time.sleep(60)
    for k, status, text in pruefe_teil_b(lab, dev, log=still):
        if status != "gelöst":
            probleme.append((f"Ticket {k}: nach der Reparatur `{status}`, erwartet `gelöst` "
                             f"(Prüfung: {lab['faults'][k - 1]['probe'][1]})", text))
    for probe, ok, text in pruefe_teil_a(lab, dev):
        if ok is not True and tuple(probe[:2]) not in map(tuple, lab.get("nur_bau", [])):
            probleme.append((f"Teil A: {probe[0]} `{probe[1]}` {erwartung(probe)} im reparierten Lab nicht erfüllt", text))
    if probleme:
        for node, cmd in lab.get("diagnose", []):
            try:
                log(f"Diagnose {node} · {cmd}\n{dev.run(node, cmd)}")
            except Exception as exc:
                log(f"Diagnose {node} · {cmd} fehlgeschlagen: {exc}")
    if probleme and lab["num"] in ("05", "23"):
        # Vor dem Wiedereinbau erfassen, solange der reparierte Zustand besteht.
        checks = [("SW1", "show interfaces trunk"), ("SW1", "show vlan brief"),
                  ("SW1", "show spanning-tree vlan 10"), ("SW1", "show spanning-tree vlan 20"),
                  ("R1", "show ip interface brief"), ("R1", "show ip arp")]
        if lab["num"] == "05":
            checks.extend((sw, "show interfaces trunk") for sw in ("SW2", "SW3"))
            checks.extend((host, "show ip arp") for host in ("H1", "H2", "H3"))
        else:
            checks.extend([("R2", "show ip interface brief"), ("R2", "show standby brief"),
                           ("SW2", "show interfaces trunk")])
        for node, cmd in checks:
            try:
                log(f"Diagnose {node} · {cmd}\n{dev.run(node, cmd)}")
            except Exception as exc:
                log(f"Diagnose {node} · {cmd} fehlgeschlagen: {exc}")
    if behalten:
        log("4/4  Fehler bleiben behoben (--behalten).")
    else:
        log("4/4  Fehler wieder einbauen …")
        for f in reversed(lab["faults"]):
            if f.get("inject"):
                ticket_konfigurieren(dev, f, "inject")
            for node, _, zeilen in f.get("auch", []):
                dev.config(node, zeilen)
    return probleme


def zufall_ziehen(lab, dev, anzahl, seed, stand, log=print, *, selection=None):
    """Zufallsdurchgang auf einem Repair-Lab: erst ALLE Fehler zurücknehmen (sauberer Ausgangszustand), dann nur
    die gezogenen Tickets wieder einbauen. SCHREIBT auf die Geräte. Gibt die gezogenen Ticketnummern zurück."""
    n = len(lab["faults"])
    anzahl = anzahl or standard_anzahl(n)
    if not 1 <= anzahl <= n:
        sys.exit(f"Lab {lab['num']} hat {n} Tickets, ein Durchgang kann 1 bis {n} davon enthalten.")
    rng = random.Random(seed)
    if selection is not None and (len(selection) != anzahl or len(set(selection)) != anzahl
                                  or not set(selection).issubset(range(1, n+1))):
        raise ValueError("Ungültige Ticketauswahl")
    for _ in range(500 if selection is None else 1):
        wahl = sorted(selection if selection is not None else rng.sample(range(1, n + 1), anzahl))
        if not any(m in wahl for k in wahl for m in lab["faults"][k - 1].get("nicht_mit", [])):
            break
    else:
        sys.exit(f"Lab {lab['num']}: Aus {n} Tickets lassen sich keine {anzahl} verträglichen ziehen. Weniger wählen.")
    fehlend = [k for k in range(1, n + 1) if not lab["faults"][k - 1].get("revert") or not lab["faults"][k - 1].get("inject")]
    if fehlend:
        sys.exit(f"Lab {lab['num']}: Tickets {fehlend} haben keine Rücknahme oder keinen Einbau, "
                 "dafür ist der Zufallsmodus nicht möglich.")
    log("Räume das Lab auf (alle Fehler zurücknehmen) …")
    for f in lab["faults"]:
        if f.get("vorlauf"):
            time.sleep(f["vorlauf"])
        ticket_konfigurieren(dev, f, "revert")
        for node, zeilen, _ in f.get("auch", []):
            dev.config(node, zeilen)
    log(f"Baue {anzahl} Fehler ein …")
    for k in reversed(wahl):  # wie im Autorentest: absteigend, so gewinnt Ticket 1 (Monitor lösen) in Lab 18
        f = lab["faults"][k - 1]
        ticket_konfigurieren(dev, f, "inject")
        for node, _, zeilen in f.get("auch", []):
            dev.config(node, zeilen)
    time.sleep(min(60, max(lab["faults"][k - 1].get("settle", 15) for k in wahl)))
    ls = stand.setdefault(lab["num"], {})
    for feld in ("tickets", "start", "fertig"):
        ls.pop(feld, None)
    ls["zufall"] = {"tickets": wahl, "seed": seed, "gezogen": jetzt()}
    log(f"\nZufallsdurchgang für Lab {lab['num']} – {lab['title']}: {anzahl} von {n} Tickets.\n")
    for k in wahl:
        log(f"  Ticket {k} ({lab['faults'][k - 1]['node']}): {lab['tickets'][k - 1]}")
    log(f"\nPrüfen wie gewohnt mit `pruefe_lab.py cml {lab['num']} <CML-URL>`. Dieselbe Auswahl bekommt, wer "
        f"--seed {seed} nutzt. Zurück zu allen Tickets: `pruefe_lab.py neu {lab['num']}`.")
    return wahl


def zeige_ausgaben(ergebnisse, log=print):
    for eintrag in ergebnisse:
        text = eintrag[-1]
        if text:
            log("\n" + "-" * 60 + "\n" + text.replace("\r", "").strip())


# ---------------------------------------------------------------- Befehle

def tipp(lab, k, stand, log=print):
    if not 1 <= k <= len(lab["faults"]):
        sys.exit(f"Lab {lab['num']} hat die Tickets 1 bis {len(lab['faults'])}")
    if k not in aktive_tickets(lab, stand.get(lab["num"], {})):
        sys.exit(f"Ticket {k} gehört nicht zu deinem Zufallsdurchgang ({', '.join(map(str, aktive_tickets(lab, stand[lab['num']])))}).")
    f = lab["faults"][k - 1]
    t = stand.setdefault(lab["num"], {}).setdefault("tickets", {}).setdefault(str(k), {"tipps": 0})
    if t.get("gelöst"):
        stufe = len(TIPPSTUFEN)
        log(f"Ticket {k} ist schon gelöst, die Tipps kosten nichts mehr.")
    else:
        t["tipps"] = stufe = min(len(TIPPSTUFEN), t.get("tipps", 0) + 1)
    log(f"\nTicket {k} ({f['node']}): {lab['tickets'][k - 1]}\n")
    for i, (name, feld) in enumerate(TIPPSTUFEN[:stufe], 1):
        log(f"  Tipp {i} · {name}: {f[feld]}")
    if stufe < len(TIPPSTUFEN) and not t.get("gelöst"):
        log(f"\nNächste Stufe ({TIPPSTUFEN[stufe][0]}) mit demselben Befehl. Jede Stufe kostet {ABZUG} Punkte.")


def fragen_holen(num):
    qs = fragen.lade(num)
    if not qs:
        sys.exit(f"Lab {num.zfill(2)} hat keine Fragen im README (Teil A Denkfragen, Teil C).")
    return num.zfill(2), qs


def frage_finden(qs, fid):
    for q in qs:
        if q["id"].upper() == fid.upper():
            return q
    sys.exit(f"Keine Frage {fid}. Vorhanden: " + ", ".join(q["id"] for q in qs))


def fragen_punkte(fs):
    return sum(fragen.punkte_fuer(f.get("beste", 0), f.get("loesung_vor", False)) for f in fs.values())


def zeige_fragen(num, qs, stand, fid=None, log=print):
    fs = stand.get(num, {}).get("fragen", {})
    if fid:
        q = frage_finden(qs, fid)
        log(f"Frage {q['id']} (Lab {num}):\n\n{q['frage']}\n")
        log(f"Antworten mit:  python pruefe_lab.py antwort {int(num)} {q['id']} \"deine Antwort\"")
        return
    log(f"Lab {num}: {len(qs)} Fragen · A = Denkfrage aus Teil A, C = Teil C\n")
    for q in qs:
        f = fs.get(q["id"], {})
        if not fragen.bewertbar(q["frage"], q["antwort"]):
            log(f"  [s]  {q['id']:<4} {kurz(q['frage'])[:88]}  (selbst prüfen)")
            continue
        zeichen = {"voll": "✓", "teilweise": "~"}.get(fragen.urteil(f["beste"]) if f else "", "·")
        punkte_q = fragen.punkte_fuer(f.get("beste", 0), f.get("loesung_vor", False)) if f else 0
        log(f"  [{zeichen}] {q['id']:<4} {kurz(q['frage'])[:88]}  ({punkte_q}/{fragen.PUNKTE_FRAGE})")
    log(f"\nFragen: {fragen_punkte(fs)} von {fragen.gesamtpunkte(qs)} Punkten. "
        "[s] = die Musterantwort besteht aus Zahlen und Fakten; vergleiche selbst mit `loesung`.")


def antworte(num, qs, fid, text, stand, log=print):
    q = frage_finden(qs, fid)
    if not fragen.bewertbar(q["frage"], q["antwort"]):
        sys.exit(f"Frage {q['id']} lässt sich nicht automatisch bewerten, denn die Musterantwort besteht aus "
                 f"Zahlen und Fakten. Antworte für dich und vergleiche mit: python pruefe_lab.py loesung {int(num)} {q['id']}")
    if len(fragen.woerter(text)) < fragen.MIN_WOERTER:
        sys.exit(f"Bitte mindestens {fragen.MIN_WOERTER} Wörter. Eine Antwort braucht Begründung, kein Stichwort.")
    f = stand.setdefault(num, {}).setdefault("fragen", {}).setdefault(q["id"], {"versuche": 0})
    abdeckung, fehlt = fragen.bewerte(q["frage"], q["antwort"], text)
    f["versuche"] += 1
    f["beste"] = max(f.get("beste", 0), abdeckung)
    f["zuletzt"] = jetzt()
    urteil = fragen.urteil(abdeckung)
    punkte_q = fragen.punkte_fuer(f["beste"], f.get("loesung_vor", False))
    log(f"Frage {q['id']}: {urteil} ({round(abdeckung * 100)} % der Schlüsselbegriffe) · {punkte_q} von "
        f"{fragen.PUNKTE_FRAGE} Punkten")
    if urteil == "voll":
        log("Gut. Vergleiche trotzdem mit der Musterantwort: python pruefe_lab.py loesung "
            f"{int(num)} {q['id']}")
    else:
        log("Es fehlen noch Begriffe aus der Musterantwort, zum Beispiel: " + ", ".join(fehlt[:3]) + ".")
        log("Ergänze deine Antwort und gib sie noch einmal ab. Die Musterantwort kostet Punkte, solange die "
            f"Frage nicht voll beantwortet ist.")
    log("Hinweis: Das ist ein Abgleich von Schlüsselbegriffen, kein Verständnistest.")


def zeige_loesung(num, qs, fid, stand, log=print):
    q = frage_finden(qs, fid)
    f = stand.setdefault(num, {}).setdefault("fragen", {}).setdefault(q["id"], {"versuche": 0})
    if fragen.urteil(f.get("beste", 0)) != "voll":
        f["loesung_vor"] = True
    log(f"Musterantwort zu {q['id']}:\n\n{q['antwort']}")
    if f.get("loesung_vor"):
        log(f"\nDa die Frage vorher nicht voll beantwortet war, zählt sie höchstens 1 Punkt.")


def zeige_stand(stand, nur=None, log=print):
    labs = {l["num"]: l for l in load_labs([], alt=True)}
    zeilen = 0
    for num in sorted(stand):
        if nur and num != nur or num not in labs:
            continue
        ls, lab = stand[num], labs[num]
        ks = aktive_tickets(lab, ls)
        n = len(ks)
        a = ls.get("teil_a")
        geloest = sum(1 for t in ls.get("tickets", {}).values() if t.get("gelöst"))
        tipps = sum(t.get("tipps", 0) for t in ls.get("tickets", {}).values())
        log(f"Lab {num} – {lab['title']}")
        log(f"  Teil A: " + (f"{a['erfüllt']}/{a['von']} Endkontrollen" + (" · bestanden" if a.get("bestanden") else "")
                             if a else "noch nicht geprüft"))
        log(f"  Teil B{' (Zufallsdurchgang)' if ls.get('zufall') else ''}: {geloest}/{n} Tickets · {punkte(ls, ks)}/{n * PUNKTE} Punkte · {tipps} {'Tipp' if tipps == 1 else 'Tipps'}"
            + (f" · {dauer(ls)}" if ls.get("start") else ""))
        qs = fragen.lade(num)
        if qs:
            fs = ls.get("fragen", {})
            voll = sum(1 for f in fs.values() if fragen.urteil(f.get("beste", 0)) == "voll")
            bewertbar = sum(1 for q in qs if fragen.bewertbar(q["frage"], q["antwort"]))
            log(f"  Fragen: {voll}/{bewertbar} voll beantwortet · {fragen_punkte(fs)}/{fragen.gesamtpunkte(qs)} Punkte")
        zeilen += 1
    if not zeilen:
        log("Noch kein Stand gespeichert." if not nur else f"Für Lab {nur} ist noch nichts gespeichert.")


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="aktion", required=True)
    for name in ("cml", "eve"):
        p = sub.add_parser(name, help=f"laufendes Lab in {name.upper()} prüfen")
        p.add_argument("lab", help="Lab-Nummer, z. B. 35")
        p.add_argument("ziel", help="CML-URL" if name == "cml" else "Adresse des EVE-NG-Servers")
        p.add_argument("--teil", choices=["a", "b"], required=name == "eve",
                       help="a = Bauen, b = Reparieren" + (" (CML: aus dem Lab-Titel)" if name == "cml" else ""))
        p.add_argument("--nur-lesen", action="store_true", help="keine Auslöser ausführen")
        p.add_argument("--ausgabe", action="store_true", help="Geräteausgaben mit anzeigen")
        p.add_argument("--autortest", action="store_true",
                       help="Für Autoren: Prüfdefinition am Repair-Lab testen (schreibt auf die Geräte)")
        p.add_argument("--behalten", action="store_true", help="mit --autortest: Fehler nicht wieder einbauen")
        p.add_argument("--zufall", nargs="?", type=int, const=0, metavar="N",
                       help="Zufallsdurchgang auf dem Repair-Lab: nur N zufällige Tickets bleiben kaputt (schreibt auf die Geräte)")
        p.add_argument("--seed", type=int, help="mit --zufall: gleiche Zahl, gleiche Auswahl")
        if name == "cml":
            p.add_argument("--user", default="admin")
            p.add_argument("--insecure", action="store_true", help="Zertifikat nicht prüfen")
            p.add_argument("--lab-id", help="bei mehreren laufenden Labs mit derselben Nummer")
            p.add_argument("--ssh-port", type=int, default=22, help="Port des Konsolenservers")
            p.add_argument("--debug", action="store_true", help="Rohdaten der Konsole nach stderr schreiben")
        else:
            p.add_argument("--ports", nargs="+", required=True, help="Node=Telnet-Port …")
    p = sub.add_parser("frage", help="Fragen eines Labs auflisten oder eine anzeigen")
    p.add_argument("lab")
    p.add_argument("id", nargs="?", help="z. B. C1 (Teil C) oder A4 (Denkfrage in Schritt 4)")
    p = sub.add_parser("antwort", help="eine Frage beantworten und bewerten lassen")
    p.add_argument("lab")
    p.add_argument("id")
    p.add_argument("text", nargs="+", help="deine Antwort")
    p = sub.add_parser("loesung", help="Musterantwort zeigen (kostet Punkte, solange die Frage offen ist)")
    p.add_argument("lab")
    p.add_argument("id")
    p = sub.add_parser("tipp", help="nächste Tippstufe zu einem Ticket")
    p.add_argument("lab")
    p.add_argument("ticket", type=int)
    p = sub.add_parser("stand", help="Punkte und Fortschritt anzeigen")
    p.add_argument("lab", nargs="?")
    p = sub.add_parser("neu", help="Stand eines Labs löschen")
    p.add_argument("lab")
    a = ap.parse_args(argv)

    stand = lade_stand()
    if a.aktion == "stand":
        zeige_stand(stand, a.lab and a.lab.zfill(2))
        return 0
    if a.aktion in ("frage", "antwort", "loesung"):  # Fragen brauchen keine Prüfdefinition, nur das README
        num, qs = fragen_holen(a.lab)
        if a.aktion == "frage":
            zeige_fragen(num, qs, stand, a.id)
        elif a.aktion == "antwort":
            antworte(num, qs, a.id, " ".join(a.text), stand)
        else:
            zeige_loesung(num, qs, a.id, stand)
        speichere_stand(stand)
        return 0
    lab = lab_holen(a.lab)
    if a.aktion == "tipp":
        tipp(lab, a.ticket, stand)
        speichere_stand(stand)
        return 0
    if a.aktion == "neu":
        stand.pop(lab["num"], None)
        speichere_stand(stand)
        print(f"Stand von Lab {lab['num']} gelöscht.")
        return 0

    if a.aktion == "cml":
        pw = os.environ.get("CML_PASSWORD") or getpass.getpass(f"CML-Kennwort für {a.user}: ")
        try:
            get = cml_api(a.ziel, a.user, pw, a.insecure)
            lab_id, titel = cml_lab_finden(get, lab, a.lab_id)
            nodes = get(f"/api/v0/labs/{lab_id}/nodes?data=true")
            node_ids = {n["label"]: n["id"] for n in nodes if isinstance(n, dict) and "label" in n}
        except urllib.error.HTTPError as e:
            sys.exit(f"CML lehnt die Anfrage ab ({e.code}). Stimmen Benutzer und Kennwort?")
        except urllib.error.URLError as e:
            hinweis = " Selbstsigniertes Zertifikat? Dann mit --insecure." if "CERTIFICATE" in str(e.reason) else ""
            sys.exit(f"CML unter {a.ziel} nicht erreichbar: {e.reason}.{hinweis}")
        teil = a.teil or ("b" if "(Repair)" in titel else "a")
        print(f"Prüfe „{titel}“ (Teil {teil.upper()}) …")
        dev = CmlKonsole(urllib.parse.urlparse(a.ziel).hostname, a.user, pw, lab_id, a.ssh_port,
                         node_ids=node_ids, debug=a.debug)
    else:
        teil = a.teil
        dev = Telnet(a.ziel, {k: int(v) for k, v in (x.split("=", 1) for x in a.ports)})
    dev.LOGIN = lab.get("konsole_login")
    try:
        if a.autortest:
            if teil != "b":
                sys.exit("--autortest braucht das Repair-Lab (Teil B), denn nur dort sind die Fehler eingebaut.")
            if a.aktion == "cml":
                cml_elternports_pruefen(lab, dev)
            probleme = autortest(lab, dev, a.behalten)
            print(f"\nAutor-Test Lab {lab['num']}: " +
                  ("alle Prüfungen verhalten sich wie vorgesehen." if not probleme else f"{len(probleme)} Auffälligkeit(en):"))
            for text, ausgabe in probleme:
                print(f"  - {text}")
                if a.ausgabe and ausgabe:
                    print("    " + ausgabe.replace("\r", "").strip().replace("\n", "\n    ")[:1500])
            return 1 if probleme else 0
        if a.zufall is not None:
            if teil != "b":
                sys.exit("--zufall braucht das Repair-Lab (Teil B), denn nur dort sind die Fehler eingebaut.")
            zufall_ziehen(lab, dev, a.zufall, a.seed if a.seed is not None else random.randrange(10 ** 6), stand)
            speichere_stand(stand)
            return 0
        if teil == "a":
            ergebnisse = pruefe_teil_a(lab, dev)
            bericht_a(lab, ergebnisse, stand)
            fertig = all(g for _, g, _ in ergebnisse)
        else:
            ergebnisse = pruefe_teil_b(lab, dev, ausloesen=not a.nur_lesen,
                                       nur=aktive_tickets(lab, stand.get(lab["num"], {})))
            bericht_b(lab, ergebnisse, stand)
            fertig = all(s == "gelöst" for _, s, _ in ergebnisse)
    except OSError as e:  # Telnet-Port zu, SSH-Anmeldung abgelehnt, Zeitüberschreitung
        sys.exit(f"Keine Verbindung zu den Geräten: {e}")
    finally:
        dev.close()
    speichere_stand(stand)
    if a.ausgabe:
        zeige_ausgaben(ergebnisse)
    if os.environ.get("ENCOR_PROFILE") == "1":
        from encor_hub import record
        record(lab["num"], fertig, "Grader "+teil)
    return 0 if fertig else 1


if __name__ == "__main__":
    sys.exit(main())
