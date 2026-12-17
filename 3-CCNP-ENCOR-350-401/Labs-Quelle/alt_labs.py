#!/usr/bin/env python3
"""Prüfdefinitionen für die älteren Labs (01 bis 31), die nur als fertige Dateien vorliegen.

Die Labs 32 und höher werden aus `lab_NN.py` erzeugt. Die älteren Labs haben handgeschriebene READMEs und
Fehlerlisten, die nicht überschrieben werden dürfen. Für sie liegt in `pruefung/pruef_NN.py` nur das, was
nicht schon in den Dateien steht: die Endkontrollen (Teil A) und je Ticket die Prüfung samt Auslöser und
Rücknahme. Alles andere liest dieses Modul zur Laufzeit aus dem Lab-Ordner:

  Titel, Nodes         aus README.md und topology.yaml
  Ticket-Text          aus den Zeilen `**Ticket n:** …` im README
  Weg, Ursache, Fix    aus solutions/FAULTS.md (So findest du es / Ursache / Fix)

So bleibt eine Quelle je Aussage: Ändert sich ein Ticket im README, ändert sich die Prüfung mit.
"""
from grader_dateien import variante
import glob, importlib.util, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CML = os.path.join(ROOT, "CML-Labs")
KEINE_KONSOLE = {"unmanaged_switch", "external_connector"}


def _datei(pfad):
    with open(pfad, encoding="utf-8") as f:
        return f.read()


def _tickets(readme):
    """{n: Text} aus `**Ticket n:** …`; ein Ticket reicht bis zur nächsten Leerzeile mit anderem Anfang."""
    out = {}
    for m in re.finditer(r"^\*\*Ticket (\d+):\*\*[ \t]*(.*?)(?=\n\*\*Ticket \d+:\*\*|\n## |\Z)", readme, re.S | re.M):
        text = re.sub(r"\n{3,}", "\n\n", m.group(2)).strip()
        out.setdefault(int(m.group(1)), text)
    return out


def _fehlerliste(text):
    """{n: dict(node, find, cause, fix)} aus FAULTS.md."""
    out = {}
    for m in re.finditer(r"^## Ticket (\d+) \(([^)]+)\)\n(.*?)(?=^## Ticket |\Z)", text, re.S | re.M):
        feld = {}
        for schluessel, name in (("So findest du es", "find"), ("Ursache", "cause"), ("Fix", "fix")):
            f = re.search(rf"- \*\*{schluessel}:\*\*\s*(.*?)(?=\n- \*\*|\n```|\Z)", m.group(3), re.S)
            feld[name] = f.group(1).strip() if f else ""
        out[int(m.group(1))] = dict(node=m.group(2).split(",")[0].strip(), **feld)
    return out


def _nodes(pfad):
    import yaml
    d = yaml.safe_load(_datei(pfad))
    return [dict(name=n["label"], type=n["node_definition"]) for n in d["nodes"]
            if n["node_definition"] not in KEINE_KONSOLE]


def lade(pfad_def):
    """Das vollständige Lab-dict zu einer `pruef_NN.py`."""
    spec = importlib.util.spec_from_file_location(os.path.basename(pfad_def)[:-3], pfad_def)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lab = dict(mod.LAB)
    num = lab["num"]
    ordner = glob.glob(os.path.join(CML, f"{num}-*"))
    if not ordner or not os.path.isdir(ordner[0]):
        raise SystemExit(f"Lab {num}: kein Ordner CML-Labs/{num}-… gefunden")
    ordner = ordner[0]
    lab["slug"] = os.path.basename(ordner)
    readme = _datei(variante(os.path.join(ordner, "README.md")))
    lab["title"] = re.sub(r"^Lab \d+\s*[–-]\s*", "", readme.splitlines()[0].lstrip("# ").strip())
    lab["nodes"] = _nodes(variante(os.path.join(ordner, "topology-repair.yaml")))
    tickets = _tickets(readme)
    fehler = _fehlerliste(_datei(variante(os.path.join(ordner, "solutions", "FAULTS.md"))))
    faults = [dict(f) for f in lab["faults"]]
    for k, f in enumerate(faults, 1):
        if k not in fehler or k not in tickets:
            raise SystemExit(f"Lab {num}: Ticket {k} fehlt im README oder in FAULTS.md")
        f.update({s: v for s, v in fehler[k].items() if s not in f})
    lab["faults"] = faults
    lab["tickets"] = [tickets[k] for k in range(1, len(faults) + 1)]
    lab["alt"] = True
    return lab


def alle():
    return [lade(p) for p in sorted(glob.glob(os.path.join(HERE, "pruefung", "pruef_[0-9]*.py")))]
