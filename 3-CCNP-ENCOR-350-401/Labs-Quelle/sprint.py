"""ENCOR · Kurztraining und fünf zweistündige Abschlussprüfungen."""
import argparse
from dataclasses import dataclass
from datetime import datetime
import json
import math
from pathlib import Path
import random
import secrets
import time
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

import sprint_bgp
import sprint_design
import sprint_grade
import sprint_practice
import sprint_show
from sprint_catalog import BRIEFS
from sprint_cml import Sprint, clean


def bank():
    rows = sprint_bgp.questions() + sprint_design.questions() + sprint_show.questions() + sprint_practice.labs()
    rows += [dict(id=f"K{i:02d}", topic=b.topic) for i, b in enumerate(BRIEFS, 1)]
    return {entry["id"]: entry for entry in rows}


def paper(index, entries):
    """Five disjoint forms. Interleave CLI, analysis and written work."""
    if index not in range(1, 6):
        raise ValueError("Prüfung P1 bis P5 wählen.")
    def pick(group):
        return [k for k in entries if k.rstrip("0123456789") == group][index-1::5]
    practical = [k for k in entries if "grade" in entries[k]][index-1::5]
    sections = [pick("K"), pick("B"), pick("D"), pick("S"), practical]
    rng = random.Random(1903+index)
    for section in sections:
        rng.shuffle(section)
    configuration, *rest = sections
    other = [key for group in rest for key in group]
    rng.shuffle(other)
    result = []
    for i, key in enumerate(configuration):
        start, stop = (i*len(other))//len(configuration), ((i+1)*len(other))//len(configuration)
        result.extend([key, *other[start:stop]])
    return result


def clocks(seconds):
    m, s = divmod(max(0, math.ceil(seconds)), 60)
    return f"{m:02d}:{s:02d}"


def window(entry):
    key = entry["id"]
    if key.startswith("K"):
        return (5+(int(key[1:])-1)%3)*60
    if "grade" in entry:
        return 7*60
    return {"B": 75, "D": 90, "S": 60}[key[0]]


@dataclass
class Result:
    key: str
    topic: str
    mode: str
    status: str
    seconds: int
    checks: dict
    feedback: str

    def summary(self):
        return dict(id=self.key, topic=self.topic, mode=self.mode, status=self.status,
                    seconds=self.seconds, open=[label for label, ok in self.checks.items() if not ok])


def read_until(prompt, deadline):
    if time.monotonic() >= deadline:
        raise TimeoutError
    value = input(prompt)
    if time.monotonic() > deadline:
        raise TimeoutError
    if value.strip().upper() == "ABBRUCH":
        raise KeyboardInterrupt
    if value.strip().upper() == "SKIP":
        raise StopIteration
    return value


def block(deadline, sprint=None):
    rows = []
    while True:
        prompt = clocks(deadline-time.monotonic())+" > " if not rows else ""
        line = read_until(prompt, deadline)
        cmd = line.strip()
        if cmd.upper() == "DONE":
            return "\n".join(rows)
        if sprint and cmd.lower().startswith("run "):
            name = cmd[4:].strip().upper()
            print(clean(sprint.config.get(name, "Unbekanntes Gerät oder passiver Switch.")))
            continue
        if sum(map(len, rows)) + len(line) > 160000 or len(rows) >= 5000:
            print("Abgabe zu lang. Bitte nur den geforderten Ausschnitt einfügen.")
            rows.clear()
        else:
            rows.append(line)


def selection(entry, deadline, rng):
    options = list(entry["options"])
    correct = options[0]
    rng.shuffle(options)
    print(entry["prompt"])
    for i, option in enumerate(options, 1):
        print(f"  {i}) {option}")
    while True:
        value = read_until(clocks(deadline-time.monotonic())+" · Nummer > ", deadline).strip()
        if value in {str(i+1) for i in range(len(options))}:
            return {"Entscheidung": options[int(value)-1] == correct}
        print("Wähle die Nummer der passenden Antwort.")


def task(entry, sprint, cml, finish, rng):
    key = entry["id"]
    mode = ("CML" if cml else "Sollzeilen") if sprint else ("Praxis" if "grade" in entry else "Analyse")
    start = time.monotonic()
    stop = min(start + window(entry), finish)
    print(f"\n{key} · {mode} · Zeit {clocks(stop-start)}")
    checks = {}
    if sprint:
        feedback = sprint.brief.check + "\nSollzeilen für den Ausgangszustand\n" + sprint_grade.answer(sprint)
    else:
        feedback = entry["explanation"]
        if "options" in entry:
            feedback = "Richtige Antwort · "+entry["options"][0]+"\n"+feedback
    try:
        if sprint:
            print("Change only", sprint.device, "· preserve all unrelated services.")
            print(sprint.order)
            if cml:
                print("In CML prüfen, ggf. ändern. Dann hier den vollständigen Mitschnitt von")
                print(sprint.device+"# show running-config", "und DONE abgeben. Keine Produktionsdaten.")
                checks = sprint_grade.capture(sprint, block(stop))
            else:
                print(*sprint.links, sep="\n")
                print("\n"+sprint.device+" · Ausgangskonfiguration\n"+clean(sprint.config[sprint.device]))
                print("run NAME zeigt weitere Geräte. Nur fehlende oder korrigierte Sollzeilen mit")
                print("IOS-Kontext eintragen, bei intaktem Zustand KEEP. Abschluss mit DONE.")
                checks = sprint_grade.worksheet(sprint, block(stop, sprint))
        elif "grade" in entry:
            print(entry["prompt"])
            print("Arbeitsprodukt eingeben, dann DONE auf eigener Zeile.")
            checks = entry["grade"](block(stop))
        else:
            checks = selection(entry, stop, rng)
        status = "OK" if checks and all(checks.values()) else "OFFEN"
    except TimeoutError:
        status = "ZEIT"
    except StopIteration:
        status = "ÜBERSPRUNGEN"
    elapsed = time.monotonic()-start
    return Result(key, entry["topic"], mode, status, round(elapsed), checks, feedback)


def report(results, title, seed, elapsed):
    print(f"\n{title} · {clocks(elapsed)} · {sum(r.status == 'OK' for r in results)} von {len(results)} vollständig")
    for mode in ("CML", "Sollzeilen", "Analyse", "Praxis"):
        part = [r for r in results if r.mode == mode]
        if part:
            print(f"{mode} · {sum(r.status=='OK' for r in part)}/{len(part)}")
    for result in results:
        print(f"\n{result.key} · {result.topic} · {result.status} · {clocks(result.seconds)}")
        for label in result.summary()["open"]:
            print("  Offen ·", label)
        print(result.feedback)
    weak = [f"{r.key} {r.topic}" for r in results if r.status != "OK"]
    if weak:
        print("\nWiederholen ·", " | ".join(weak))
    if len(results) > 1:
        directory = Path.home()/".encor-sprints"
        try:
            directory.mkdir(exist_ok=True)
            out = directory / (datetime.now().strftime("%Y%m%d-%H%M%S-")+secrets.token_hex(3)+".json")
            data = dict(form=title, seed=seed, elapsed=round(elapsed), results=[r.summary() for r in results])
            with out.open("x", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            print("Ergebnis ohne Eingaben und Gerätekonfigurationen ·", out)
        except OSError:
            print("Ergebnis konnte nicht gespeichert werden. Auswertung oben beachten.")


def draw(number, seed):
    # Independent streams prevent one package seed from making all tasks healthy.
    return Sprint(number, random.Random(f"ENCOR-{number}-{seed}").getrandbits(32))


def play(key, entries, seed, folder, *, cml=False, export=False):
    exam = key in ("P1","P2","P3","P4","P5")
    keys = paper(int(key[-1]), entries) if exam else [key]
    rng = random.Random(seed)
    sprints = {k: draw(int(k[1:]), seed) for k in keys if k.startswith("K")}
    live = set(list(sprints)[:2]) if cml or export else set()
    if (cml or export) and not live:
        raise ValueError("CML ist für K01–K50 und P1–P5 verfügbar.")
    print(f"ENCOR · {key} · Startwert {seed}")
    for k in list(sprints)[:len(live)]:
        obj = sprints[k]
        path = obj.export(folder)
        print(k, "·", path.resolve())
        if obj.preflight():
            print(obj.preflight())
    if export:
        return 0
    if live:
        print("Als neue CML-Labs importieren. Boot und Startkonvergenz abwarten. Die Uhr startet mit Enter.")
        print("Für die Abgabe terminal length 0 setzen. Die Konfigurationsprüfung ersetzt keinen Verkehrstest.")
    if exam:
        print(f"{len(keys)} Aufgaben · 120 Minuten insgesamt · zusätzlich Zeit pro Aufgabe.")
        print("Eine Antwort ist verbindlich. Auswertung und Erklärungen erst am Schluss.")
    print("Zeitkontrolle bei jeder Eingabe. SKIP überspringt, ABBRUCH beendet den Lauf.")
    input("Enter zum Start ")
    start = time.monotonic()
    finish = start + (7200 if exam else window(entries[key]))
    results = []
    for i, k in enumerate(keys, 1):
        entry = entries[k]
        s = sprints.get(k)
        if time.monotonic() >= finish:
            mode = ("CML" if k in live else "Sollzeilen") if s else ("Praxis" if "grade" in entry else "Analyse")
            results.append(Result(k, entry["topic"], mode, "ZEIT", 0, {}, "Nicht bearbeitet."))
            continue
        if exam:
            print(f"\n{i}/{len(keys)} · Gesamtzeit übrig {clocks(finish-time.monotonic())}")
        results.append(task(entry, s, k in live, finish, rng))
    report(results, key, seed, time.monotonic()-start)
    return 0 if all(r.status=="OK" for r in results) else 1


def menu():
    print("""
ENCOR   /   Kurztraining
  K01–K50     IOS-Auftrag        5 bis 7 min
  B01–B40     BGP Best Path           75 s
  S01–S100    Show-Ausgaben           60 s
  D01–D30     Design                  90 s
  SEC01–08    Security                 7 min
  AUT01–08    Automation               7 min
  P1–P5       Abschlussprüfung       120 min

Enter zieht eine Kurzaufgabe. Mit K, B, S, D, SEC oder AUT ziehst du aus der Gruppe.
Für den CML-Import CML anhängen, z. B. K07 CML oder P2 CML.
""")
    words = input("Auswahl > ").upper().split()
    if len(words) > 2 or (len(words) > 1 and words[1] != "CML"):
        raise ValueError("Bitte den Aufgabencode und optional CML eingeben.")
    return words[0] if words else "K", len(words) == 2


def bundle(folder, seed):
    """Build an import set with a reproducible launch command per task."""
    folder.mkdir(exist_ok=True, parents=True)
    target = folder/f"ENCOR-Kurztraining-{seed}.zip"
    with TemporaryDirectory() as tmp:
        files = []
        index = ["# ENCOR · 50 Kurzaufträge", "",
                 "Entpacke das Archiv. Importiere nur die YAML-Datei der gewünschten Aufgabe.",
                 "Starte zur Bewertung im ENCOR-Ordner des Repositorys den jeweiligen Befehl.",
                 "Ein bereits importiertes Lab musst du nicht erneut importieren.",
                 "Nutze ausschließlich isolierte Übungsgeräte. Die Zugangsdaten in den Labkonfigurationen sind Übungswerte.", "",
                 "| ID | Minuten | Import | Bewertung |", "|---|---:|---|---|"]
        for i in range(1,len(BRIEFS)+1):
            # Same random draw as an individually launched K task.
            obj = draw(i, seed)
            path = obj.export(Path(tmp))
            files.append(path)
            index.append(f"| {obj.id} | {obj.minutes} | `{path.name}` | "
                         f"`python Labs-Quelle/sprint.py {obj.id} --cml --seed {seed}` |")
        with ZipFile(target, "x", compression=ZIP_DEFLATED) as out:
            out.writestr("START.md", "\n".join(index)+"\n")
            for file in files:
                out.write(file, file.name)
    print(target.resolve())
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", nargs="?", help="K01–50, B01–40, S01–100, D01–30, SEC01–08, AUT01–08, P1–5")
    parser.add_argument("--seed", type=int, help="Startwert einer früheren Runde")
    parser.add_argument("--ordner", type=Path, default=Path.cwd()/"Sprint-CML")
    parser.add_argument("--cml", action="store_true", help="Mit CML-Konfigurationsabgabe")
    parser.add_argument("--export", action="store_true", help="Nur CML-Dateien erzeugen")
    parser.add_argument("--paket", action="store_true", help="Alle 50 Importdateien mit Startanleitung als ZIP")
    args = parser.parse_args()
    try:
        seed = args.seed if args.seed is not None else secrets.randbits(32)
        if args.paket:
            if args.key or args.export or args.cml:
                parser.error("--paket erzeugt den gesamten Satz und benötigt keine Einzelaufgabe.")
            return bundle(args.ordner, seed)
        entries = bank()
        key, cml = (args.key.upper(), False) if args.key else menu()
        if key in ("K", "B", "D", "S", "AUT", "SEC"):
            key = random.Random(seed).choice([k for k in entries if k.rstrip("0123456789") == key])
        if key not in entries and key not in ("P1","P2","P3","P4","P5"):
            raise ValueError("Unbekannte Aufgabe. Beispiele für die Eingabe sind K07, S100 und P1.")
        return play(key, entries, seed, args.ordner, cml=cml or args.cml, export=args.export)
    except (KeyboardInterrupt, EOFError):
        print("\nAbgebrochen. Keine Gesamtwertung.")
    except FileExistsError:
        print("Die Datei existiert bereits. Wähle einen anderen Ordner mit --ordner.")
    except (ValueError, OSError) as exc:
        print("Start oder Auswertung fehlgeschlagen.", exc)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
