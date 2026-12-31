"""Replay ENCOR exam changes locally against archived per-command CML output.

Reads private captures only. No controller access, device commands or credentials
are needed. The report contains lab numbers and aggregate scores only.
"""
import argparse
import csv
from itertools import combinations, product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

import yaml

import abnahme
from exam_catalog import CASES, Edit
import mixed_cases as mixed
import pruefmodus


class Splice(NamedTuple):
    fault: int
    position: int
    original: tuple
    changed: tuple


def groups(n):
    if n in CASES:
        for size in (2, 3):
            for subset in combinations(CASES[n].edits, size):
                yield [(edit,) for edit in subset]
    else:
        for selectors in product((0, 1), repeat=3):
            edits = [Edit(host, old.strip(), new.strip(), ctx)
                     for host, ctx, old, new in mixed.exam_edits(n, *selectors)]
            # Port-channel and members change together, not as separate faults.
            if n == 37:
                yield [(edits[0],), edits[1::2], edits[2::2]]
            else:
                yield [(edit,) for edit in edits]


def configs(doc):
    values = {}
    for node in doc["nodes"]:
        cfg = node["configuration"] or ""
        if isinstance(cfg, list):
            cfg = "\n".join(f["content"] for f in cfg)
        values[node["label"]] = cfg
    return values


def targets(n):
    if n in mixed.SLUG:
        return configs(mixed.topology(n, 0))
    good = abnahme.configs(n).copy()
    if n == 18:
        src = abnahme.folder(n) / "topology.yaml"
        base = configs(yaml.safe_load(src.read_text(encoding="utf-8")))
        for host in ("SW1", "SW2"):
            good[host] = base[host]
    return good


def locate(n, lines, fault, edit, archive):
    """Match startup syntax or the equivalent spelling in show running-config."""
    section = None
    found = []
    port = None
    expected = abnahme.norm(edit.line) if archive else edit.line
    for i, line in enumerate(lines):
        if line and not line[0].isspace():
            section = line.strip()
            if section == edit.section:
                port = i
        if edit.section and section != edit.section:
            continue
        command = abnahme.norm(line) if archive else line.strip()
        replacement = edit.replacement
        if archive and section == "ip access-list extended 101" and expected.startswith("access-list 101 "):
            # IOS XE renders numbered ACLs under a named section with sequence numbers.
            command = "access-list 101 " + command
            seq = line.strip().split()[0]
            replacement = (seq + " " if seq.isdigit() else "") + replacement.removeprefix("access-list 101 ")
        if command != expected:
            continue
        if archive and n == 10 and edit.line.startswith("50 deny "):
            replacement = "\n".join(abnahme.norm(x) for x in replacement.splitlines())
        padding = line[:len(line) - len(line.lstrip())]
        new = tuple(padding + x + "\n" for x in replacement.splitlines())
        found.append(Splice(fault, i, (line,), new))
    if archive and n == 37 and edit.line == "no shutdown" and not found and port is not None:
        # IOSvL2 omits the enabled state. Insert the failure within this physical port.
        found.append(Splice(fault, port + 1, (), (" shutdown\n",)))
    if not found:
        raise ValueError(f"Lab {n} · {edit.host} · Störung {fault + 1} passt nicht zur Quelle")
    return found


def inject(n, baseline, faults, archive):
    """Apply edits, retaining individual inverse patches in the resulting coordinates."""
    broken = baseline.copy()
    undo = {}
    for host in {e.host for group in faults for e in group}:
        lines = baseline[host].splitlines(keepends=True)
        patches = []
        for i, group in enumerate(faults):
            for edit in group:
                if edit.host == host:
                    patches.extend(locate(n, lines, i, edit, archive))
        changes = []
        pos = 0
        changed = []
        for fault, at, before, after in sorted(patches, key=lambda x: x.position):
            if at < pos:
                raise ValueError(f"Lab {n} · überlappende Änderungen")
            changed.extend(lines[pos:at])
            changes.append(Splice(fault, len(changed), before, after))
            changed.extend(after)
            pos = at + len(before)
        broken[host] = "".join(changed + lines[pos:])
        undo[host] = changes
    return broken, undo


def repair(broken, undo, mask):
    """Reverse only the selected defects, including adjacent missing lines."""
    result = broken.copy()
    for host, changes in undo.items():
        lines = result[host].splitlines(keepends=True)
        for fault, at, before, after in reversed(changes):
            if not (mask & (1 << fault)):
                continue
            if tuple(lines[at:at+len(after)]) != after:
                raise ValueError(f"{host} · Reparatur passt nicht zum Fehlerbild")
            lines[at:at+len(after)] = before
        result[host] = "".join(lines)
    return result


def score(n, captures, running=None):
    data = {h: dict(commands) for h, commands in captures.items()}
    for h, cfg in (running or {}).items():
        data[h][mixed.RUN] = cfg
    if n in mixed.SLUG:
        checks = mixed.grade(n, data)
    else:
        checks = abnahme.evaluate(n, {(h, c): text for h, rows in data.items() for c, text in rows.items()})
    if not checks:
        raise ValueError(f"Lab {n} · Leere Wertung")
    return sum(bool(x) for x in checks.values()), len(checks)


def read(folder, n, suffix):
    path = folder / f"{n}{suffix}.txt"
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not data or not all(isinstance(row, dict) for row in data.values()):
        raise ValueError(f"Lab {n} · Ungültiges Mitschnittformat")
    return data


def verify(n, doc, good, faults, captures, running):
    """Check all proper subsets of repairs against identical positive show results."""
    startup, fixes = inject(n, good, faults, False)
    exported = configs(doc)
    if startup != exported:
        raise ValueError(f"Lab {n} · Variante weicht vom geplanten Fehlerbild ab")
    broken, undo = inject(n, running, faults, True)
    full = (1 << len(faults)) - 1
    seen = set()
    for mask in range(full + 1):
        active = repair(broken, undo, mask)
        state = tuple(active.items())
        if state in seen:
            raise ValueError(f"Lab {n} · wirkungslose Teilreparatur")
        seen.add(state)
        value, possible = score(n, captures, active)
        if (value == possible) != (mask == full):
            raise ValueError(f"Lab {n} · Reparaturmaske {mask}/{full} ergibt {value}/{possible}")
        if mask == 0:
            initial = f"{value}/{possible}"
    if active != running or repair(exported, fixes, full) != good:
        raise ValueError(f"Lab {n} · Änderungen nach Reparatur übrig")
    return initial, f"{value}/{possible}", full - 1


def prepare(n, captures):
    """Model the preflight on a copy. Mark absent controls as test fixtures, never live."""
    if n not in (5, 13, 23):
        return captures, 0, 0
    from test_abnahme import trunk_samples
    data = {h: dict(commands) for h, commands in captures.items()}
    enabled = 0
    parent, hosts = abnahme.TRUNKS[n]
    for host in hosts:
        if mixed.RUN not in data.get(host, {}):
            continue
        lines = data[host][mixed.RUN].splitlines(keepends=True)
        active = False
        for i, line in enumerate(lines):
            if line and not line[0].isspace():
                active = line.strip() == "interface " + parent
            if active and line.strip() == "shutdown":
                lines[i] = ""
                enabled += 1
        data[host][mixed.RUN] = "".join(lines)
    added = 0
    for (host, cmd), sample in trunk_samples(n).items():
        if cmd not in data.setdefault(host, {}):
            data[host][cmd] = sample
            added += 1
    return data, enabled, added


def replay(folder, lab_numbers):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "variant.yaml"
        for n in lab_numbers:
            original = read(folder, n, "ok")
            raw, total = score(n, original)
            captures, enabled, added = prepare(n, original)
            for suffix in ("A", "B"):
                negative = read(folder, n, suffix)
                # Recheck with the same modelled start controls so an absent new
                # capture cannot be the only reason an old defect is detected.
                for state in (negative, prepare(n, negative)[0]):
                    points, maximum = score(n, state)
                    if points == maximum:
                        raise ValueError(f"Lab {n} · historische Gegenprobe {suffix} fälschlich grün")
            running = {h: rows[mixed.RUN] for h, rows in captures.items() if mixed.RUN in rows}
            good = targets(n)
            choices = pruefmodus.exam_choices(n)
            for i, (doc, faults) in enumerate(zip(choices, groups(n), strict=True), 1):
                mixed.save(doc, path)
                exported = yaml.safe_load(path.read_text(encoding="utf-8"))
                if exported != doc:
                    raise ValueError(f"Lab {n} · fehlerhafter YAML-Export")
                before, after, partial = verify(n, exported, good, faults, captures, running)
                yield (f"{n:02d}", f"{i:02d}", f"{raw}/{total}", enabled, added, before, after, partial)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Lokales Archiv mit NNok.txt, NNA.txt und NNB.txt")
    parser.add_argument("--csv", type=Path, help="Bericht mit anonymen Punktzahlen")
    parser.add_argument("--lab", type=int, choices=sorted(set(CASES) | set(mixed.SLUG)))
    args = parser.parse_args()
    labs = [args.lab] if args.lab else sorted(set(CASES) | set(mixed.SLUG))
    rows = list(replay(args.archive, labs))
    if args.csv:
        with args.csv.open("x", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(("Lab", "Variante", "Archiv unverändert", "Modellierte Portaktivierungen",
                             "Ergänzte Testausgaben", "Offline vorher", "Offline nachher",
                             "Abgewiesene Teilreparaturen"))
            writer.writerows(rows)
    print(f"Offline · {len(rows)} Varianten · {sum(row[-1] for row in rows)} Teilreparaturen")
    print("Archivierte Betriebsdaten. Keine Live- oder Verkehrsprüfung.")


if __name__ == "__main__":
    main()
