#!/usr/bin/env python3
"""Trägt die Tickets aus CML-Fehlerlisten und lab_NN.py in ../Trainer/ticket-trainer.html ein (wiederholbar)."""
from grader_dateien import variante
from pathlib import Path
import glob, importlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), "Trainer", "ticket-trainer.html")


def const(src, name):
    m = re.search(r"const " + name + r"=(\[.*?\]);\n", src, re.S)
    return m, json.loads(m.group(1))


def markdown_labs(generated):
    """Lies die nummerierten CML-Labs ohne eigene Python-Definition."""
    root = Path(HERE).parent / "CML-Labs"
    for path in sorted(root.glob("[0-9][0-9]-*/solutions/FAULTS.md")):
        folder = path.parents[1]
        number = folder.name[:2]
        if number in generated:
            continue
        path = variante(path)
        guide = variante(folder / "README.md").read_text(encoding="utf-8")
        blocks = re.split(r"^## Ticket ", path.read_text(encoding="utf-8"), flags=re.M)[1:]
        if len(blocks) != len(re.findall(r"^\*\*Ticket \d+", guide, re.M)):
            raise ValueError(f"Ticketzahl in {folder} stimmt nicht überein")
        tickets, faults = [], []
        for index, block in enumerate(blocks, 1):
            header = re.match(r"(\d+) \((.*?)\)", block)
            if not header or int(header[1]) != index:
                raise ValueError(f"{path} · Kopf für Ticket {index} fehlt")
            fields = dict(re.findall(r"^- \*\*(.+?):\*\* (.+)$", block, re.M))
            if "Entscheidung" in fields:
                # Eine gültige Konfiguration kann die richtige Diagnose sein.
                fields.update({
                    "Symptom": fields["Erwartung"] + " Muss die Konfiguration geändert werden?",
                    "So findest du es": fields["Beleg"],
                    "Ursache": "Kein weiterer Fehler. Die vorhandene Zuordnung funktioniert.",
                    "Fix": fields["Entscheidung"],
                })
            diff = re.search(r"```diff\n(.*?)\n```", block, re.S)
            tickets.append(fields["Symptom"])
            faults.append(dict(node=header[2], find=fields["So findest du es"],
                               cause=fields["Ursache"], fix=fields["Fix"],
                               diff=diff[1] if diff else ""))
        yield dict(num=number, title=guide.splitlines()[0].split(" – ", 1)[-1],
                   tickets=tickets, faults=faults)


def main():
    labs = [importlib.import_module(os.path.basename(f)[:-3]).LAB
            for f in sorted(glob.glob(os.path.join(HERE, "lab_[0-9]*.py")))]
    src = open(PATH, encoding="utf-8").read()
    labs = list(markdown_labs({l["num"] for l in labs})) + labs
    for name in ("LABS", "T"):
        m, data = const(src, name)
        if name == "LABS":
            data = [{"n": l["num"], "t": l["title"]} for l in labs]
        else:
            data = []
            for l in labs:
                for k, f in enumerate(l["faults"], 1):
                    d = "\n".join(p + v for p, v in (("-", f.get("old")), ("+", f.get("new"))) if v is not None)
                    data.append({"l": l["num"], "n": k, "dev": f["node"], "s": l["tickets"][k - 1], "h": f["find"],
                                 "u": f["cause"], "f": f["fix"], "d": f.get("diff", d)})
            total = len(data)
        src = src[:m.start(1)] + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + src[m.end(1):]
    open(PATH, "w", encoding="utf-8").write(src)
    print(f"{total} Tickets im Trainer")


if __name__ == "__main__":
    main()
