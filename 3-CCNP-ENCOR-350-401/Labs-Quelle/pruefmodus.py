"""ENCOR-Prüfmodus für 01–48 mit verdeckten Störungen und Transferfällen."""
import argparse
import os
import random
from copy import deepcopy
from itertools import combinations
from pathlib import Path
import subprocess
import sys
import time

import abnahme
from exam_catalog import CASES
import mixed_cases
import transfer_cases


def change(config, edit):
    """Change all occurrences in scope, including repeated startup stanzas."""
    parent = None
    changed = False
    result = []
    for line in config.splitlines():
        stripped = line.strip()
        if stripped and line == line.lstrip():
            parent = stripped
        if stripped == edit.line and (not edit.section or edit.section == parent):
            changed = True
            indent = line[:len(line) - len(line.lstrip())]
            result.extend(indent + item for item in edit.replacement.splitlines())
        else:
            result.append(line)
    if not changed:
        raise ValueError(f"{edit.host} · Startkonfiguration weicht vom Katalog ab")
    return "\n".join(result) + "\n"


def minutes(n):
    return 30 if n in (15, 16, 19, 23, 24, 27, 30, 32, 34, 48) else 25


SSH_SETUP = ("Vor der Zeitmessung auf CSR1 den vorhandenen RSA-Hostschlüssel prüfen. "
             "Nur falls er fehlt, einen 2048-Bit-Schlüssel erzeugen. SSHv2 aktivieren "
             "und vom API-CLIENT die Anmeldung auf 192.0.2.1 über Port 22 bestätigen.")


def preparation(n):
    if n == 19:
        return SSH_SETUP
    if n in abnahme.TRUNKS:
        port, hosts = abnahme.TRUNKS[n]
        check = (f"Prüfe auf {' und '.join(hosts)} den physischen Port {port}. "
                 "Falls er administrativ abgeschaltet ist, aktiviere ihn vor der Zeitmessung. "
                 "Belasse weitere Störungen für die Diagnose.")
        if n == 23:
            check += " Plane Zeit für die NTP-Synchronisation von R2 ein."
        return check
    return ""


def exam_choices(n):
    if n in mixed_cases.SLUG:
        return mixed_cases.exam_choices(n)
    import yaml
    from exam_canvas import lab_access, render
    case = CASES[n]
    source = abnahme.folder(n)
    doc = yaml.safe_load((source / "topology.yaml").read_text(encoding="utf-8"))
    title = f"ENCOR {n:02d} · {case.title}"
    brief = "Stelle den vereinbarten Betrieb nach dem Wartungsfenster wieder her."
    access = ""
    if n in (11, 16, 19):
        from pruefe_lab import lab_holen
        access = lab_access(lab_holen(str(n)), doc["lab"]["notes"])
    notes = (f"# {title}\n\n**{minutes(n)} Minuten** ab Startkonvergenz. "
             "Notiere vor der ersten Änderung zwei plausible Ursachen und einen Befund, "
             "der sie unterscheidet. Behalte Adressen, Gerätenamen, Verkabelung und Schutzfunktionen bei. "
             "Vermeide Umgehungswege und prüfe nach jeder Änderung erneut.\n\n"
             f"## Betriebsauftrag\n\n{case.target}\n\n## Gegenprobe\n\n{case.control}\n\n"
             "Stelle nach Tests den vorgesehenen Betriebszustand wieder her. "
             "Halte eine verworfene Hypothese und die entscheidenden Messwerte fest. "
             "Die Begründung bewertest du selbst." + access)
    if preparation(n):
        notes = f"**Startkontrolle** · {preparation(n)}\n\n" + notes
    doc["lab"].update(title=title, description=brief, notes=notes)
    render(doc, title, brief, case.target, minutes(n))
    # Keep cloud-init and infrastructure nodes byte-for-byte, including multiple files.
    targets = abnahme.configs(n)
    for node in doc["nodes"]:
        host = node["label"]
        if n == 18 and host in ("SW1", "SW2"):
            continue  # Mirror sessions belong to the separate 18B/C platforms.
        if (source / "solutions" / (host + ".cfg")).is_file():
            set_config(node, targets[host])
    choices = []
    for count in (2, 3):
        for selected in combinations(case.edits, count):
            variant = deepcopy(doc)
            nodes = {node["label"]: node for node in variant["nodes"]}
            for edit in selected:
                node = nodes[edit.host]
                cfg = node["configuration"]
                current = cfg[0]["content"] if isinstance(cfg, list) else cfg
                set_config(node, change(current, edit))
            choices.append(variant)
    return choices


def set_config(node, text):
    config = node["configuration"]
    if isinstance(config, list):
        if len(config) != 1:
            raise ValueError("Gerät besitzt mehrere Startdateien")
        config[0]["content"] = text
    else:
        node["configuration"] = text


def collect(prompt):
    while True:
        reply = input(prompt + " > ").strip()
        if reply:
            return reply
        print("Trage deinen Befund ein. Strg+C bricht ab.")


def assessment(n):
    script = Path(__file__).with_name("abnahme.py").resolve()
    cmd = [sys.executable, str(script), str(n)]
    if n == 18:
        cmd.append("--netflow")
    return subprocess.call(cmd, env={**os.environ, "ENCOR_PROFILE": "0", "PYTHONUTF8": "1"})


def session(n, path):
    budget = 60 * minutes(n)
    print(f"Als neues Lab in CML importieren und alle Geräte starten. Zeitbudget {minutes(n)} min.")
    print("Die Uhr umfasst Diagnose, Reparatur und Gegenprobe. Die spätere Eingabe der Mitschnitte ist frei.")
    print("Die Notizen in CML enthalten den Auftrag. Verwende ausschließlich das eigene Lab.")
    if preparation(n):
        print(preparation(n))
    input("Nach der Startkonvergenz Enter drücken. Dann beginnt die Zeit. ")
    start = time.monotonic()
    print("Vor dem ersten Eingriff")
    hypotheses = collect("Welche zwei Ursachen passen zum Fehlerbild?")
    observation = collect("Welcher konkrete Befund unterscheidet sie?")
    left = max(0, int(budget - (time.monotonic() - start)))
    print(f"Restzeit {left // 60:02d}:{left % 60:02d} · Jetzt reparieren und erneut messen.")
    outcome = collect("Welcher Messwert belegt die Wirkung deiner Änderung?")
    control = collect("Welche Gegenprobe schließt eine Scheinlösung aus? Ergebnis angeben")
    elapsed = time.monotonic() - start
    in_time = elapsed <= budget
    print(f"Abgabe nach {int(elapsed // 60):02d}:{int(elapsed % 60):02d} · "
          f"{'im Zeitbudget' if in_time else 'Zeit überschritten'}")
    print("Technische Abnahme · Belege nur aus dem gerade bearbeiteten Lab verwenden.", flush=True)
    code = assessment(n)
    print(f"\nRückblick · {path.name}")
    print("Annahmen ·", hypotheses, "\nUnterscheidung ·", observation)
    print("Wirkung ·", outcome, "\nGegenprobe ·", control)
    print("Selbstkontrolle · Was hat deine zweite Erklärung widerlegt? "
          "Welche bisher intakte Funktion ist nachweislich erhalten?")
    print("Freitext wird weder bewertet noch gespeichert.")
    if code == 0 and in_time:
        print("Technische Abnahme und Zeitvorgabe erfüllt.")
        return 0
    if code != 0:
        print("Technische Abnahme offen. Prüfe die Befunde und wiederhole die Abnahme.")
    if not in_time:
        print("Zeitvorgabe offen. Wiederhole die Übung mit einem neuen Fall.")
    return code or 1


# Alternate hands-on work and evidence review. Each row covers three device
# labs and two decisions. No number occurs twice in the same round.
ROUNDS = {
    "Campus": ((5, 6, 7, 31, 37), (21, 43), (8, 10, 12, 17, 18, 32), (38, 41), (23, 44, 48)),
    "WAN": ((1, 2, 3, 25, 26, 34, 47), (21, 40), (4, 13, 14, 15, 16, 29, 33, 35),
            (41, 43), (24, 27, 28, 30, 45, 46)),
    "Betrieb": ((8, 9, 10, 11, 17, 18), (20, 22, 38), (19, 35, 36), (39, 42), (23, 30, 48)),
}


def practice(n, folder, export_only=False):
    if n in transfer_cases.CASES:
        return transfer_cases.run(n)
    folder.mkdir(parents=True, exist_ok=True)
    path = mixed_cases.export_exam(n, exam_choices(n), folder)
    print(f"Lab {n:02d} · {path.resolve()}")
    return 0 if export_only else session(n, path)


def circuit(folder):
    rng = random.SystemRandom()
    theme = rng.choice(list(ROUNDS))
    plan = [rng.choice(options) for options in ROUNDS[theme]]
    print(f"Trainingsrunde · {theme} · 3 Gerätelabs und 2 Analysefälle")
    print("Jeder Abschnitt hat ein eigenes Zeitbudget. Vor dem Wechsel das vorige Lab stoppen.")
    results = {}
    for step, n in enumerate(plan, 1):
        input(f"\nAbschnitt {step} von {len(plan)} · Enter zum Start, Strg+C zum Abbruch ")
        result = practice(n, folder)
        if result not in (0, 1):
            print("Runde unvollständig. Keine Gesamtwertung.")
            return 2
        results[n] = result == 0
    print(f"\nAuswertung · {sum(results.values())} von {len(plan)} Abschnitten erfüllt")
    for n, ok in results.items():
        print(f"Lab {n:02d} ·", "erfüllt" if ok else "wiederholen")
    print("Nachbesprechung · Welche Beobachtung hätte deine ursprüngliche Diagnose "
          "falsifiziert? Erkläre an zwei Fällen, wann Erreichbarkeit allein nicht genügt.")
    return 0 if all(results.values()) else 1


def menu():
    print("ENCOR · Verdeckte Prüfungsaufträge")
    print("01–48  Einzelnes Lab     Enter  Zufall     R  Trainingsrunde")
    print("T      Kurztraining · 50 IOS-Aufträge, Praxisfälle und Abschlussprüfungen")
    while True:
        choice = input("Auswahl > ").strip().lower()
        if choice == "t":
            return "sprint", False
        if choice in ("", "r"):
            return None, choice == "r"
        if choice.isascii() and choice.isdecimal() and len(choice) <= 2 and 1 <= int(choice) <= 48:
            return int(choice), False
        print("Wähle eine Labnummer von 01 bis 48, R, T oder Enter.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("lab", nargs="?", type=int, choices=range(1, 49), metavar="01–48",
                      help="Ohne Nummer wird ein Lab ausgelost.")
    mode.add_argument("--runde", action="store_true", help="Fünf Abschnitte mit getrennter Wertung")
    mode.add_argument("--menue", action="store_true", help="Interaktive Auswahl")
    parser.add_argument("--ordner", type=Path, default=Path.cwd(), help="Zielordner für CML-Dateien")
    parser.add_argument("--nur-datei", action="store_true", help="CML-Datei ohne Zeitmessung erzeugen")
    args = parser.parse_args()
    if args.nur_datei and (args.runde or args.menue):
        parser.error("--nur-datei ist für einzelne CML-Aufträge vorgesehen.")
    try:
        if args.menue:
            args.lab, args.runde = menu()
            if args.lab == "sprint":
                return subprocess.call([sys.executable, "-X", "utf8", str(Path(__file__).with_name("sprint.py"))])
        if args.runde:
            return circuit(args.ordner)
        pool = sorted(set(CASES) | set(mixed_cases.SLUG)) if args.nur_datei else range(1, 49)
        n = args.lab or random.SystemRandom().choice(pool)
        if n in transfer_cases.CASES and args.nur_datei:
            parser.error("Die Vertiefung zu diesem Lab ist ein Konsolenfall. Starte ohne --nur-datei.")
        return practice(n, args.ordner, args.nur_datei)
    except (KeyboardInterrupt, EOFError):
        print("\nAbgebrochen. Keine vollständige Auswertung.")
        return 2
    except ImportError as exc:
        print(exc, "· Abhängigkeiten gemäß CML-Labs/Pruefmodus.md installieren.")
        return 2
    except (OSError, ValueError) as exc:
        print("Prüfmodus konnte nicht ausgeführt werden.", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
