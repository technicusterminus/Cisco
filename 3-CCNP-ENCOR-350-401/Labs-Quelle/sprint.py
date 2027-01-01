"""ENCOR · Kurztraining und fünf zweistündige Abschlussprüfungen."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
import json
import math
from pathlib import Path
import random
import secrets
import textwrap
import time
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

import sprint_automation_cases
import sprint_bgp
from sprint_blueprint import FORMS, breakdown
import sprint_design
import sprint_grade
import sprint_incident
import sprint_practice
import sprint_proof
import sprint_scenarios
import sprint_security_cases
import sprint_show
from sprint_catalog import BRIEFS
from sprint_cml import Sprint, clean


def bank():
    rows = sprint_bgp.questions() + sprint_design.questions() + sprint_show.questions() + sprint_practice.labs()
    rows += [dict(id=f"K{i:02d}", topic=b.topic) for i, b in enumerate(BRIEFS, 1)]
    for cases in (sprint_scenarios.CASES, sprint_security_cases.CASES, sprint_automation_cases.CASES):
        for key, topic, prompt, right, wrong, explanation in cases:
            rows.append(dict(id=key, topic=topic, prompt=prompt, options=[*right, *wrong],
                             count=len(right), explanation=explanation))
    rows += [dict(id=k, topic=t) for k, t in sprint_incident.TOPICS.items()]
    return {entry["id"]: entry for entry in rows}


def paper(index, entries, *, classic=False):
    """Interleave configurations, written work and analysis on either track."""
    if index not in range(1, 6):
        raise ValueError("Prüfung P1 bis P5 wählen.")
    ticket = f"T{index:02d}"
    if classic:
        def pick(group):
            return [k for k in entries if k.rstrip("0123456789") == group][index-1::5]
        practical = [k for k in entries if "grade" in entries[k]][index-1::5]
        sections = [pick("K"), pick("B"), pick("D"), pick("S"), practical]
    else:
        keys = " ".join(FORMS[index-1]).split()
        keys.remove(ticket)
        sections = [[k for k in keys if k.startswith("K")], [k for k in keys if not k.startswith("K")]]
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
    # Keep all old question/choice streams stable. Reserve time for diagnosis
    # before the second half, between two shorter items.
    result.insert(11+index, ticket)
    return result


def clocks(seconds):
    m, s = divmod(max(0, math.ceil(seconds)), 60)
    return f"{m:02d}:{s:02d}"


def window(entry):
    key = entry["id"]
    if key in sprint_incident.TOPICS:
        return 15*60
    if key.startswith("K"):
        return (5+(int(key[1:])-1)%3)*60
    if "grade" in entry:
        return 7*60
    return {"B": 75, "D": 90, "S": 60, "X": 120}[key[0]]


@dataclass
class Result:
    key: str
    topic: str
    mode: str
    status: str
    seconds: float
    checks: dict
    feedback: str
    grading_seconds: float = 0

    def summary(self):
        return dict(id=self.key, topic=self.topic, mode=self.mode, status=self.status,
                    seconds=math.ceil(self.seconds), open=[label for label, ok in self.checks.items() if not ok])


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


def display(text, indent=""):
    """Wrap prose at word boundaries without reflowing short exhibit rows."""
    for line in text.split("\n"):
        print(textwrap.fill(line, width=76, subsequent_indent=indent, break_long_words=False,
                            break_on_hyphens=False, replace_whitespace=False) if len(line) > 76 else line)


def choice_rng(keys, entries, seed):
    """Reject conspicuous streaks, without prescribing a fixed answer quota.

    Preview only the shuffled indices. Return a fresh copy of the exact stream
    used in the preview so the menu, CML and offline variants agree.
    """
    if len(keys) == 1:
        # A fixed retry seed must not give every standalone item the same answer slot.
        return random.Random(f"item-{keys[0]}-{seed}")
    groups = [(k.startswith("S"), len(entries[k]["options"]), entries[k].get("count", 1))
              for k in keys if "options" in entries[k]]
    for attempt in range(256):
        candidate = seed if not attempt else f"choices-{seed}-{attempt}"
        rng = random.Random(candidate)
        draws = defaultdict(list)
        for show, size, count in groups:
            order = list(range(size))
            rng.shuffle(order)
            slots = tuple(i for i, original in enumerate(order) if original < count)
            history = draws[show, size, count]
            history.append(slots)
            if len(history) >= 4 and len(set(history[-4:])) == 1:
                break
        else:
            for (_, size, count), answers in draws.items():
                frequencies = Counter(i for answer in answers for i in answer)
                mean = len(answers) * count / size
                if any(abs(frequencies[i] - mean) > max(2, mean * 0.6) for i in range(size)):
                    break
                if count > 1 and max(Counter(answers).values()) > 3:
                    break
            else:
                return random.Random(candidate)
    # A future bank with incompatible constraints must still be playable.
    return random.Random(seed)


def selection(entry, deadline, rng):
    options = list(entry["options"])
    count = entry.get("count", 1)
    correct = set(options[:count])
    rng.shuffle(options)
    display(entry["prompt"])
    for i, option in enumerate(options, 1):
        display(f"  {i}) {option}", "     ")
    label = "Nummer" if count == 1 else f"{count} verschiedene Nummern mit Leerzeichen"
    allowed = {str(i+1) for i in range(len(options))}
    while True:
        value = read_until(clocks(deadline-time.monotonic())+" · "+label+" > ", deadline).strip()
        parts = value.split(",") if "," in value else value.split()
        picks = {item.strip() for item in parts}
        if len(parts) == len(picks) == count and picks <= allowed:
            chosen = {options[int(number)-1] for number in picks}
            return {"Entscheidung" if count == 1 else "Beide Entscheidungen": chosen == correct}
        print("Ungültige Eingabe. Bitte wähle genau", count, "aus den angezeigten Nummern.")


def verify_effect(sprint, challenge, deadline, cml):
    print("\nGegenprobe · Im Sollzustand, auch bei KEEP. Zwei Werte in der gefragten Reihenfolge.")
    display(challenge.prompt)
    print("Mit Leerzeichen in einer Zeile antworten, ohne DONE.")
    while True:
        line = read_until(clocks(deadline-time.monotonic())+" > ", deadline).strip()
        if not cml and line.lower().startswith("run "):
            print(clean(sprint.config.get(line[4:].strip().upper(), "Unbekanntes Gerät oder passiver Switch.")))
            continue
        if len(line.split()) == 2:
            return challenge.grade(line)
        print("Zwei Werte mit Leerzeichen eingeben.")


LIVE_ERROR = "Live-Prüfung nicht möglich. CML-Zugang, Lab-ID, Paramiko, Konsolen und Portstatus prüfen."


def live_incident(lab, options, read):
    """Wait for a binding handoff before running the probes outside exam time."""
    from incident_cml_build import notes

    if options is None:
        return {LIVE_ERROR: False}, 0
    display(notes(lab.case, lab.key, lab.title))
    print("Direkt an den Geräten arbeiten. Konvergenz abwarten, Konsolen freigeben, hier DONE eingeben.")
    while read().strip().upper() != "DONE":
        print("Keine Befehle oder Mitschnitte einfügen. DONE startet die Live-Prüfung.")
    print("Live-Prüfung läuft. Geräte unverändert lassen. Die Uhr pausiert.", flush=True)
    paused = time.monotonic()
    try:
        from incident_cml import check
        checks = check(lab, options)
    except (Exception, SystemExit):
        # The console client also uses sys.exit. Never echo SSH errors or device transcripts.
        checks = {}
    if not isinstance(checks, dict) or not checks or any(type(v) is not bool for v in checks.values()):
        checks = {LIVE_ERROR: False}
    return checks, time.monotonic()-paused


def mode_for(entry, sprint, cml):
    if entry["id"] in sprint_incident.TOPICS:
        return "CML-Fehlersuche" if cml else "Fehlersuche"
    if sprint:
        return "CML" if cml else "Sollzeilen"
    return "Praxis" if "grade" in entry else "Analyse"


def task(entry, sprint, cml, finish, rng):
    key = entry["id"]
    mode = mode_for(entry, sprint, cml)
    start = time.monotonic()
    stop = min(start + window(entry), finish)
    print(f"\n{key} · {mode} · Zeit {clocks(stop-start)}")
    checks = {}
    grading_seconds = 0
    case = entry.get("incident")
    if case and cml:
        from incident_cml_build import mapped
        feedback = ("Mögliche Reparatur · Sollzeilen je Gerät für den Ausgangszustand\n"
                    + mapped(sprint_incident.solution(case)))
    elif case:
        feedback = "Keine gültige Abgabe.\n"+sprint_incident.solution(case)
    elif sprint:
        feedback = sprint.brief.check + "\nSollzeilen für den Ausgangszustand\n" + sprint_grade.answer(sprint)
    else:
        feedback = entry["explanation"]
        if "options" in entry:
            answers = entry["options"][:entry.get("count", 1)]
            feedback = "".join("Richtig · "+item+"\n" for item in answers) + feedback
    try:
        if case:
            def read():
                return read_until(clocks(stop-time.monotonic())+" > ", stop)
            if cml:
                checks, grading_seconds = live_incident(entry["lab"], entry["options_cml"], read)
            else:
                outcome = sprint_incident.work(case, read)
                checks = outcome.checks
                feedback = outcome.feedback(case)
        elif sprint:
            print("Change only", sprint.device, "· preserve all unrelated services.")
            display(sprint.order)
            print("Nach DONE folgt eine offene Gegenprobe im selben Zeitfenster.")
            if cml:
                print("In CML prüfen, ggf. ändern. Dann hier den vollständigen Mitschnitt von")
                print(sprint.device+"# show running-config", "und DONE abgeben. Keine Produktionsdaten.")
                checks = sprint_grade.capture(sprint, block(stop))
            else:
                print(*sprint.links, sep="\n")
                print("\n"+sprint.device+" · Ausgangskonfiguration\n"+clean(sprint.config[sprint.device]))
                print("run NAME zeigt weitere Geräte. Nur fehlende oder korrigierte Sollzeilen")
                print("mit IOS-Kontext eintragen. Im Arbeitsblatt ersetzen sie falsche Zeilen.")
                print("Löschbefehle nur auf ausdrücklichen Auftrag. Falls alles stimmt, KEEP.")
                print("Mit DONE abschließen. Auf dem Gerät alte Regeln separat entfernen.")
                checks = sprint_grade.worksheet(sprint, block(stop, sprint))
            challenge = sprint_proof.proof(sprint)
            feedback += (f"\nGegenprobe · Konfigurationsgerät {sprint.device}\n{challenge.prompt}"
                         f"\nErwartet · {challenge.expected}\n{challenge.explanation}")
            checks.update(verify_effect(sprint, challenge, stop, cml))
        elif "grade" in entry:
            display(entry["prompt"])
            print("Arbeitsprodukt eingeben, dann DONE auf eigener Zeile.")
            checks = entry["grade"](block(stop))
        else:
            checks = selection(entry, stop, rng)
        status = "OK" if checks and all(checks.values()) else "OFFEN"
    except TimeoutError:
        status = "ZEIT"
    except StopIteration:
        status = "ÜBERSPRUNGEN"
    elapsed = time.monotonic()-start-grading_seconds
    return Result(key, entry["topic"], mode, status, elapsed, checks, feedback, grading_seconds)


def report(results, title, seed, elapsed):
    if len(results) == 1:
        elapsed = results[0].seconds
    print(f"\n{title} · {clocks(elapsed)} · {sum(r.status == 'OK' for r in results)} von {len(results)} vollständig")
    for mode in ("CML", "Sollzeilen", "CML-Fehlersuche", "Fehlersuche", "Analyse", "Praxis"):
        part = [r for r in results if r.mode == mode]
        if part:
            print(f"{mode} · {sum(r.status=='OK' for r in part)}/{len(part)}")
    changes = [r for r in results if r.key.startswith("K")]
    if changes:
        def passed(result, proof):
            values = [ok for label, ok in result.checks.items() if label.startswith("Gegenprobe") == proof]
            return bool(values) and all(values)
        print(f"Konfiguration richtig · {sum(passed(r, False) for r in changes)}/{len(changes)}")
        print(f"Beide Prognosen richtig · {sum(passed(r, True) for r in changes)}/{len(changes)}")
    domains = breakdown(results)
    if domains:
        print("\nThemenprofil · vollständige Aufgaben je Bereich")
        for row in domains:
            print(f"{row['domain']} · {row['correct']}/{row['total']} · Themenplan {row['weight']} %")
        print("Trainingswerte. Die Anteile im Themenplan sind keine Punkteformel.")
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
            data = dict(form=title, seed=seed, elapsed=math.ceil(elapsed), domains=domains,
                        results=[r.summary() for r in results])
            with out.open("x", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            print("Ergebnis ohne Eingaben und Gerätekonfigurationen ·", out)
        except OSError:
            print("Ergebnis konnte nicht gespeichert werden. Auswertung oben beachten.")


def variant_plan(numbers, seed):
    """Keep 0–2 healthy tasks and at least eight compound faults per exam."""
    rng = random.Random(f"mix-{numbers[0]}-{seed}")
    compound = {n: [i for i, edits in enumerate(BRIEFS[n-1].changes.split("/")) if len(edits) > 1]
                for n in numbers}
    required = rng.sample([n for n in numbers if compound[n]], 8)
    healthy = rng.sample([n for n in numbers if n not in required], rng.randrange(3))
    return {n: (n in healthy, rng.choice(compound[n]) if n in required else None) for n in numbers}


def draw(number, seed, *, classic=False):
    # A standalone retry and a CML export must reproduce the same task as the exam.
    local_seed = random.Random(f"ENCOR-{number}-{seed}").getrandbits(32)
    if classic:
        return Sprint(number, local_seed)
    for rows in FORMS:
        numbers = sorted(int(k[1:]) for k in " ".join(rows).split() if k.startswith("K"))
        if number in numbers:
            intact, choice = variant_plan(numbers, seed)[number]
            return Sprint(number, local_seed, intact=intact, choice=choice)
    raise ValueError("Unbekannte K-Aufgabe.")


def play(key, entries, seed, folder, *, cml=False, export=False, classic=False, args=None):
    exam = key in ("P1","P2","P3","P4","P5")
    keys = paper(int(key[-1]), entries, classic=classic) if exam else [key]
    rng = choice_rng(keys, entries, seed)
    sprints = {k: draw(int(k[1:]), seed, classic=classic) for k in keys if k.startswith("K")}
    live = {}
    lab = options = None
    if cml or export:
        live = dict(list(sprints.items())[:2])
        ticket = next((k for k in keys if k in sprint_incident.TOPICS), None)
        if ticket:
            from incident_cml_build import build
            live[ticket] = lab = build(ticket, seed)
        if not live:
            raise ValueError("CML ist für K01–K50, T01–T05 und P1–P5 verfügbar.")
    title = key + (" Klassik" if classic else "")
    print(f"ENCOR · {title} · Startwert {seed}")
    for k, obj in live.items():
        path = obj.export(folder)
        print(k, "·", path.resolve())
        if k in sprints and obj.preflight():
            print(obj.preflight())
    if export:
        return 0
    if live:
        print("Als neue CML-Labs importieren. Boot und Startkonvergenz abwarten. Die Uhr startet mit Enter.")
    if live and sprints:
        print("Für die Abgabe terminal length 0 setzen. Die Konfigurationsprüfung ersetzt keinen Verkehrstest.")
    if lab:
        action = ("erzeugt Testverkehr" if lab.key in ("T03", "T05")
                  else "schaltet Verbindungen vorübergehend ab")
        print(f"{lab.key} · Nur im isolierten Übungslab. Die Pflichtprüfung nach DONE {action}.")
        try:
            from incident_cml import settings
            options = settings(args)
        except (ValueError, OSError, ImportError):
            print(LIVE_ERROR)
            if not exam:
                return 2
            print(f"{lab.key} bleibt offen. Die übrigen Aufgaben können bearbeitet werden.")
    if exam:
        print(f"{len(keys)} Aufgaben · 120 Minuten insgesamt · zusätzlich Zeit pro Aufgabe.")
        print("Freie Fehlersuche · bis zu 15 Minuten innerhalb der Gesamtzeit.")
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
            mode = mode_for(entry, s, k in live)
            results.append(Result(k, entry["topic"], mode, "ZEIT", 0, {}, "Nicht bearbeitet."))
            continue
        if exam:
            print(f"\n{i}/{len(keys)} · Gesamtzeit übrig {clocks(finish-time.monotonic())}")
        if lab and k == lab.key:
            entry = dict(entry, incident=lab.case, lab=lab, options_cml=options)
        elif k in sprint_incident.TOPICS:
            entry = dict(entry, incident=sprint_incident.draw(k, seed))
        result = task(entry, s, k in live, finish, rng)
        results.append(result)
        start += result.grading_seconds
        finish += result.grading_seconds
    report(results, title, seed, time.monotonic()-start)
    return 0 if all(r.status=="OK" for r in results) else 1


def menu():
    print("""
ENCOR   /   Kurztraining
  K01–K50     IOS + Gegenprobe   5 bis 7 min
  B01–B40     BGP Best Path           75 s
  S01–S100    Show-Ausgaben           60 s
  D01–D30     Design                  90 s
  SEC01–08    Security                 7 min
  AUT01–08    Automation               7 min
  X01–X57     Zwei Entscheidungen      2 min
  T01–T05     Freie Fehlersuche       15 min
  P1–P5       Abschlussprüfung       120 min

Enter zieht eine Kurzaufgabe. K, T, B, S, D, X, SEC oder AUT zieht aus der Gruppe.
Für den CML-Import CML anhängen, z. B. K07 CML, T03 CML oder P2 CML.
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
    from incident_cml import add_options
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", nargs="?", help="K01–50, T01–05, B01–40, S01–100, D01–30, X01–57, SEC01–08, AUT01–08, P1–5")
    parser.add_argument("--klassisch", action="store_true", help="Frühere Prüfungsverteilung mit acht BGP-Fällen")
    parser.add_argument("--seed", type=int, help="Startwert einer früheren Runde")
    parser.add_argument("--ordner", type=Path, default=Path.cwd()/"Sprint-CML")
    parser.add_argument("--cml", action="store_true", help="K mit Mitschnitt, T mit Live-Prüfung, P mit zwei K und einem T in CML")
    parser.add_argument("--export", action="store_true", help="Nur CML-Dateien erzeugen")
    parser.add_argument("--paket", action="store_true", help="Alle 50 Importdateien mit Startanleitung als ZIP")
    add_options(parser)
    args = parser.parse_args()
    try:
        seed = args.seed if args.seed is not None else secrets.randbits(32)
        if args.paket:
            if args.key or args.export or args.cml or args.klassisch:
                parser.error("--paket erzeugt den gesamten Satz und benötigt keine Einzelaufgabe.")
            return bundle(args.ordner, seed)
        entries = bank()
        key, cml = (args.key.upper(), False) if args.key else menu()
        if key in ("K", "T", "B", "D", "S", "X", "AUT", "SEC"):
            key = random.Random(seed).choice([k for k in entries if k.rstrip("0123456789") == key])
        if key not in entries and key not in ("P1","P2","P3","P4","P5"):
            raise ValueError("Unbekannte Aufgabe. Beispiele für die Eingabe sind K07, S100 und P1.")
        return play(key, entries, seed, args.ordner, cml=cml or args.cml, export=args.export,
                    classic=args.klassisch, args=args)
    except (KeyboardInterrupt, EOFError):
        print("\nAbgebrochen. Keine Gesamtwertung.")
    except FileExistsError:
        print("Die Datei existiert bereits. Wähle einen anderen Ordner mit --ordner.")
    except ModuleNotFoundError as exc:
        if exc.name != "yaml":
            raise
        print("Für den CML-Export zuerst python -m pip install PyYAML ausführen.")
    except (ValueError, OSError) as exc:
        print("Start oder Auswertung fehlgeschlagen.", exc)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
