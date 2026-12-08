"""Baut encor-pruefungssimulation.html aus kopf.html, app.js, dem Fragenpool und den Ergänzungen.

Der Fragenpool steht weiterhin in der HTML-Datei (BUILTIN.questions), damit update_simulation.py
und eigene Korrekturen direkt dort wirken. Dieses Skript
  1. liest den Pool aus der HTML-Datei,
  2. vergibt beim ersten Lauf die Lernziele aus lernziele.TAGS (Feld "z"),
  3. ergänzt oder ersetzt Fragen aus fragen_*.py (Schlüssel: Fragetext),
  4. prüft jede Frage und schreibt die HTML-Datei neu.

Aufruf:  python build.py          (schreibt die HTML)
         python build.py --check  (prüft nur, gibt die Abdeckung je Lernziel aus)
"""
import glob
import importlib.util
import json
import os
import re
import sys
from collections import Counter

HIER = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HIER)
HTML = os.path.join(SIM, "encor-pruefungssimulation.html")
CML = os.path.join(SIM, "..", "CML-Labs")
sys.path.insert(0, HIER)
import lernziele  # noqa: E402

EXAM_N, EXAM_SEC = 100, 7200  # echte Prüfung: rund 100 Fragen in 120 Minuten


def pool_lesen():
    s = open(HTML, encoding="utf-8").read()
    i = s.index("questions:[") + len("questions:")
    qs, _ = json.JSONDecoder().raw_decode(s[i:])
    return qs


def ergaenzungen():
    neu = []
    for f in sorted(glob.glob(os.path.join(HIER, "fragen_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        neu += m.FRAGEN
    return neu


def pruefen(q, n):
    t = q.get("t", "choice")
    assert q.get("q"), f"{n}: q fehlt"
    assert q.get("z") in lernziele.OBJ, f"{n}: Lernziel {q.get('z')!r} unbekannt"
    assert str(q.get("d")) == q["z"][0], f"{n}: Domäne {q.get('d')} passt nicht zu Lernziel {q['z']}"

    def wahl(x, m):
        o, c = x.get("o"), x.get("c")
        assert isinstance(o, list) and len(o) >= 2, f"{m}: o"
        assert isinstance(c, list) and c and all(0 <= k < len(o) for k in c), f"{m}: c"
        assert len(set(c)) == len(c), f"{m}: c doppelt"
        assert len(set(o)) == len(o), f"{m}: Antworten doppelt"
        assert x.get("e"), f"{m}: Erklärung fehlt"

    if t == "choice":
        wahl(q, n)
    elif t == "order":
        assert len(q["o"]) >= 2, n
    elif t == "match":
        assert len(q["c"]) == len(q["l"]) and all(0 <= k < len(q["o"]) for k in q["c"]), n
    elif t == "sim":
        assert q.get("dev"), f"{n}: dev"
        for g, cmds in q["dev"].items():
            assert cmds and all(isinstance(v, str) for v in cmds.values()), f"{n}: {g}"
        for k, s in enumerate(q["s"]):
            wahl(s, f"{n}/{k + 1}")
    else:
        raise AssertionError(f"{n}: Typ {t}")


def obj_js():
    ordner = {e.split("-")[0][:2]: e for e in os.listdir(CML) if re.match(r"\d\d-", e)}
    out = {}
    for z, name in lernziele.OBJ.items():
        labs = []
        for nr in lernziele.LABS.get(z, []):
            e = ordner[nr]
            labs.append([nr, f"../CML-Labs/{e}" + ("" if e.endswith(".md") else "/README.md")])
        out[z] = {"n": name, "labs": labs}
    return json.dumps(out, ensure_ascii=False, separators=(",", ":"))


def main():
    qs = pool_lesen()
    if not any("z" in q for q in qs):
        assert len(qs) == len(lernziele.TAGS), f"Pool hat {len(qs)} Fragen, TAGS kennt {len(lernziele.TAGS)}"
        for i, q in enumerate(qs):
            q["z"] = lernziele.TAGS[i]
            # Domäne folgt dem Blueprint: NTP ist 3.3.a, NETCONF/RESTCONF 4.6, API-Sicherheit 5.3 usw.
            q["d"] = int(q["z"][0])
    idx = {q["q"]: i for i, q in enumerate(qs)}
    for q in ergaenzungen():
        if q["q"] in idx:
            qs[idx[q["q"]]] = q
        else:
            idx[q["q"]] = len(qs)
            qs.append(q)
    for i, q in enumerate(qs):
        pruefen(q, f"Frage {i + 1} ({q['q'][:50]})")
    dup = [k for k, v in Counter(q["q"] + "|" + q.get("x", "") for q in qs).items() if v > 1]
    assert not dup, f"doppelt: {dup[:3]}"

    zc = Counter(q["z"] for q in qs)
    print(f"{len(qs)} Fragen, {sum(q.get('t') == 'sim' for q in qs)} Simlets")
    duenn = sorted((n, z) for z in lernziele.OBJ if (n := zc.get(z, 0)) < 6)
    print("unter 6 Fragen:", ", ".join(f"{z} ({n})" for n, z in duenn) or "keins")
    if "--check" in sys.argv:
        return

    kopf = open(os.path.join(HIER, "kopf.html"), encoding="utf-8").read().rstrip()
    app = open(os.path.join(HIER, "app.js"), encoding="utf-8").read().strip()
    builtin = ("const BUILTIN={title:'CCNP ENCOR 350-401 v1.2 · Prüfungssimulation',"
               "domains:{1:'Architektur',2:'Virtualisierung',3:'Infrastruktur',4:'Network Assurance',5:'Security',6:'Automation'},"
               f"weights:{{1:15,2:10,3:30,4:10,5:20,6:15}},examN:{EXAM_N},examSec:{EXAM_SEC},questions:"
               + json.dumps(qs, ensure_ascii=False) + "};")
    html = "\n".join([
        kopf,
        '<input type="file" id="file" accept=".json,application/json" class="hide">',
        '<input type="file" id="stand" accept=".json,application/json" class="hide">',
        "<script>",
        builtin,
        "const OBJ=" + obj_js() + ";",
        app,
        "</script></body></html>",
        "",
    ])
    with open(HTML, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("geschrieben:", os.path.relpath(HTML))


if __name__ == "__main__":
    main()
