"""Interactive, offline incident workbench for the ENCOR final exams."""
from collections import defaultdict
from dataclasses import dataclass
import random
import re
import textwrap

from sprint_incident_model import Incident

TOPICS = {
    "T01": "Standortverbund",
    "T02": "Campuszugang",
    "T03": "Dienstzugriff",
    "T04": "WAN-Verbund",
    "T05": "Betriebsüberwachung",
}

HELP = """Freie Fehlersuche · Offline-Modell, keine echte IOS-Sitzung
  MAP              Auftrag, Geräte und Verkabelung erneut anzeigen
  SHOW NAME ?      Verfügbare Ausgaben auf diesem Gerät
  NAME show ...    Ausgabe abrufen, auch SHOW NAME ... ist möglich
  RUN NAME         Konfiguration des Geräts lesen
  TEST             Diensttests mit deinem aktuellen Plan wiederholen
  DEVICE NAME      Ziel für die nächsten Sollzeilen wechseln
  PLAN             Deinen gesamten Entwurf anzeigen
  UNDO             Letzte Zeile im Entwurf zurücknehmen
  RESET NAME       Entwurf für ein Gerät verwerfen, RESET für alle
  DONE             Gesamten Plan verbindlich bewerten
  SKIP / ABBRUCH   Aufgabe überspringen / Durchgang abbrechen

Beispiel mit einem fremden Gerät
  DEVICE LAB9
  interface GigabitEthernet0/2
   ip ospf cost 35
  DEVICE LAB8
  router ospf 1
   passive-interface Loopback8
  TEST
  DONE

Gib nur geänderte oder fehlende Sollzeilen mit vollständigem IOS-Kontext
an. Sie ersetzen die falschen Zeilen. Keine Löschbefehle voranstellen.
RUN, SHOW und TEST verwenden deinen Entwurf nach simulierter Konvergenz.
Die Abfragen verändern ihn nicht. DONE prüft auch ohne vorheriges TEST."""


def draw(key, seed):
    if key in ("T01", "T04"):
        from sprint_incident_routing import t01, t04
        factory = t01 if key == "T01" else t04
    elif key == "T03":
        from sprint_incident_security import t03 as factory
    elif key == "T02":
        from sprint_incident_campus import t02 as factory
    elif key == "T05":
        from sprint_incident_campus import t05 as factory
    else:
        raise ValueError("Unbekannter Störungsfall.")
    return factory(random.Random(f"incident-{key}-{seed}"))


def normalized(line):
    """Keep object names case-sensitive, but allow IOS interface aliases."""
    line = " ".join(line.split())
    line = re.sub(r"^int(?:erface)? +", "interface ", line, flags=re.I)
    line = re.sub(r"\b(?:gi|gig|gigabitethernet) *(?=\d+/)", "GigabitEthernet", line, flags=re.I)
    line = re.sub(r"\b(?:po|port-channel) *(?=\d)", "Port-channel", line, flags=re.I)
    line = re.sub(r"\b(?:lo|loopback) *(?=\d)", "Loopback", line, flags=re.I)
    line = re.sub(r"^interface vlan *(?=\d)", "interface Vlan", line, flags=re.I)
    line = re.sub(r" area 0\.0\.0\.0$", " area 0", line)
    # IOS object names remain significant even when keywords are capitalized.
    fields = line.split()
    names = re.match(r"^(?:ip (?:prefix-list|access-list (?:standard|extended)|access-group|flow monitor)"
                     r"|route-map|flow (?:monitor|exporter|record)) (\S+)", line, re.I)
    if names:
        position = len(line[:names.start(1)].split())
        return " ".join(word if i == position else word.lower() for i, word in enumerate(fields))
    return line.lower()


def solution(case):
    """Produce delayed feedback grouped by device, never used to compare text."""
    lines = []
    for host in sorted({case.faults[i].host for i in case.broken}):
        lines.append("DEVICE "+host)
        previous = ()
        for i in sorted(case.broken):
            f = case.faults[i]
            if f.host != host:
                continue
            for depth, header in enumerate(f.context):
                if previous[:depth+1] != f.context[:depth+1]:
                    lines.append(" "*depth + header)
            lines.append(" "*len(f.context) + f.target)
            previous = f.context
    return "\n".join(lines)


@dataclass
class Assessment:
    remaining: frozenset
    invalid: bool
    unnecessary: bool
    checks: dict
    probes: tuple

    def feedback(self, case):
        lines = ["Ursachen und Wirkung"]
        for i in sorted(case.broken):
            f = case.faults[i]
            status = "offen" if i in self.remaining else "behoben"
            lines.append(f"{f.host} · {status} · {f.why}")
        if self.invalid:
            lines.append("Der Entwurf enthält nicht zuordenbare Zeilen oder unvollständige Kontexte. "
                         "Der Prüfstand berücksichtigt nur die erkannten Änderungen.")
        if self.unnecessary:
            lines.append("Mindestens eine Änderung war doppelt, unnötig oder betraf einen intakten Dienst.")
        lines.extend(["Diensttests zum Entwurf", observations(self.probes),
                      "Mögliche Reparatur", solution(case)])
        return "\n".join(lines)


def assess(case: Incident, lines):
    """Match (device, full context, setting), then evaluate the resulting topology."""
    headers = defaultdict(set)
    commands = {}
    for i, f in enumerate(case.faults):
        ctx = tuple(map(normalized, f.context))
        for end in range(1, len(ctx)+1):
            headers[f.host].add(ctx[:end])
        for cmd in (f.target, *f.aliases):
            commands[f.host, ctx, normalized(cmd)] = i, True
        if f.wrong:
            commands[f.host, ctx, normalized(f.wrong)] = i, False

    device, context = "", ()
    invalid = unnecessary = pending = False
    submitted = set()
    remaining = set(case.broken)
    for row in lines:
        cmd = normalized(row)
        if not cmd:
            continue
        if cmd.upper().startswith("DEVICE "):
            invalid |= pending
            device, context, pending = cmd.split(" ", 1)[1].upper(), (), True
            continue
        if cmd in ("end", "!", "exit", "exit-address-family", "configure terminal", "conf t"):
            if cmd not in ("configure terminal", "conf t"):
                invalid |= pending
                context = context[:-1] if cmd.startswith("exit") else ()
            continue
        paths = headers[device]
        if (cmd,) in paths:
            invalid |= pending and bool(context)
            context, pending = (cmd,), True
            continue
        if context + (cmd,) in paths:
            context, pending = context + (cmd,), True
            continue
        if context and context[:-1] + (cmd,) in paths:
            invalid |= pending
            context, pending = context[:-1] + (cmd,), True
            continue
        key = (device, context, cmd)
        if key not in commands and context and (device, (), cmd) in commands:
            invalid |= pending
            context = ()
            key = (device, context, cmd)
        if key not in commands:
            invalid = True
            continue
        i, correct = commands[key]
        unnecessary |= i in submitted or i not in case.broken
        submitted.add(i)
        pending = False
        if correct:
            remaining.discard(i)
        else:
            remaining.add(i)
    invalid |= pending
    remaining = frozenset(remaining)
    probes = case.probes(remaining)
    checks = {
        "Geräte, IOS-Kontexte und Sollzeilen gültig": not invalid and bool(submitted),
        "Nur notwendige Änderungen": not unnecessary,
    }
    for host in sorted({case.faults[i].host for i in case.broken}):
        checks["Reparatur · "+host] = not any(case.faults[i].host == host for i in remaining)
    for i, p in enumerate(probes, 1):
        checks[f"Diensttest {i} · {p.label}"] = p.ok
    return Assessment(remaining, invalid, unnecessary, checks, probes)


def observations(probes):
    return "\n".join(f"  {p.label}  |  {p.observed}" for p in probes)


def describe(case, devices):
    for line in case.mission.splitlines():
        print(textwrap.fill(line, width=76, break_long_words=False, break_on_hyphens=False))
    for line in case.topology.splitlines():
        print(textwrap.fill(line, width=76, break_long_words=False, break_on_hyphens=False) if len(line) > 76 else line)
    print("Geräte · "+"  ".join(devices))


def inspect(views, host, command):
    """Resolve unambiguous show abbreviations only against this device's data."""
    data = views.get(host)
    if not data:
        print("Unbekanntes Gerät. MAP zeigt die Namen.")
        return
    words = command.lower().split()
    if words and words[0] in ("show", "sh"):
        words.pop(0)
    if not words or words == ["?"]:
        print(host+" · Verfügbare Ausgaben\n  "+"\n  ".join(data))
        return
    if "show ip access-lists" in data and words in (["access-lists"], ["access-list"]):
        words = ["ip", "access-lists"]
    choices = []
    query = "show "+" ".join(words)
    for key in data:
        full = key.lower().split()
        if full == query.split():
            choices = [key]
            break
        if len(full) == len(words)+1 and all(b.startswith(a) for a, b in zip(words, full[1:])):
            choices.append(key)
    if len(choices) == 1:
        key = choices[0]
        print(f"{host}# {key}\n{data[key]}")
    else:
        print("Keine eindeutige Ausgabe. Verfügbar auf "+host+"\n  "+"\n  ".join(data))


def work(case, read):
    """One edit buffer and one shared deadline for all devices and observations."""
    original = case.views(case.broken)
    devices = sorted(original)
    describe(case, devices)
    print("Diensttests · Ausgangslage\n"+observations(case.probes(case.broken)))
    print("RUN NAME, SHOW NAME ? und NAME show ... zur Diagnose. MAP für die Topologie.")
    print("DEVICE NAME, dann nur korrigierte Sollzeilen mit IOS-Kontext. Pro Gerät wiederholen.")
    print("TEST prüft den Entwurf. PLAN, UNDO, RESET [NAME] zum Bearbeiten. HELP für ein Beispiel.")
    print("DONE bewertet den gesamten Fall. Alle Geräte teilen sich eine Frist.")
    lines = []
    blocked = False
    while True:
        line = read().strip()
        if not line:
            continue
        parts = line.split()
        action = parts[0].upper()
        if action == "DONE" and len(parts) == 1:
            return assess(case, lines)
        if action in ("HELP", "?"):
            print(HELP)
        elif action == "MAP":
            describe(case, devices)
        elif action == "PLAN":
            print("\n".join(lines) or "Noch keine Änderungen.")
        elif action == "UNDO":
            print("Entfernt · "+lines.pop() if lines else "Noch keine Änderungen.")
        elif action == "RESET":
            if len(parts) == 1:
                lines.clear()
            elif len(parts) == 2 and parts[1].upper() in devices:
                keep = True
                retained = []
                for item in lines:
                    if item.startswith("DEVICE "):
                        keep = item != "DEVICE "+parts[1].upper()
                    if keep:
                        retained.append(item)
                lines = retained
            else:
                print("RESET oder RESET NAME eingeben.")
                continue
            print("Entwurf aktualisiert. PLAN zeigt alle verbleibenden Zeilen.")
        elif (action in ("RUN", "SHOW", "TEST")
              or len(parts) >= 2 and parts[1].lower() in ("show", "sh")):
            state = assess(case, lines)
            if state.invalid:
                print("Entwurf unvollständig oder im Modell nicht abbildbar. PLAN, UNDO oder RESET nutzen.")
                print("Angezeigt wird die Ausgangslage.")
            bad = case.broken if state.invalid else state.remaining
            if action == "TEST":
                print("Diensttests · Simulation\n"+observations(case.probes(bad)))
                continue
            if action in ("RUN", "SHOW") and len(parts) < 2:
                print("Gerätenamen angeben. MAP zeigt alle Geräte.")
                continue
            if action in ("RUN", "SHOW"):
                host = parts[1].upper()
                command = "running-config" if action == "RUN" else " ".join(parts[2:])
            else:
                host, command = action, " ".join(parts[1:])
            inspect(case.views(bad), host, command)
        elif len(lines) >= 200 or len(line) > 512:
            print("Grenze für den Entwurf erreicht. PLAN und RESET prüfen.")
        elif action == "DEVICE":
            if len(parts) != 2 or parts[1].upper() not in devices:
                blocked = True
                print("Gerät unbekannt. Neue Sollzeilen erst nach DEVICE NAME. MAP zeigt alle Geräte.")
                continue
            blocked = False
            lines.append("DEVICE "+parts[1].upper())
        elif blocked or not lines:
            print("Keine Übernahme. Wähle mit DEVICE NAME ein Gerät für deine Sollzeilen.")
        else:
            lines.append(line)
