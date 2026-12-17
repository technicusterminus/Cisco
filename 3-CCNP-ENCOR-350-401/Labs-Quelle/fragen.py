#!/usr/bin/env python3
"""Fragen eines Labs lesen und eigene Antworten gegen die Musterantwort abgleichen.

Quelle ist das README des Labs, für alle Labs gleich aufgebaut:
  Teil C   `1. Frage` gefolgt von `<details><summary>Antwort</summary> … </details>`          -> Id C1, C2, …
  Teil A   `**Denkfrage:** …` in Schritt N, Antwort unter `- **Zu N:** …` am Ende von Teil A -> Id A1, A2, …

Bewertung: Schlüsselbegriffe aus der Musterantwort (Befehle in Backticks und fett gesetzte Wörter zählen
dreifach, höchstens sechs weitere, möglichst spezifische Wörter einfach) werden in der Antwort gesucht, mit Wortstamm statt
Wortlaut. Begriffe, die schon in der Frage stehen, zählen nicht. Das ist ein Abgleich von Begriffen und
kein Verständnistest: Gute Antworten in anderen Worten können zu wenig Treffer haben, und eine
Aufzählung der richtigen Stichwörter ohne Zusammenhang bekommt Punkte. Deshalb gibt es zu jeder Frage
die Musterantwort zum Vergleichen (`loesung`).
"""
from grader_dateien import variante
import glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CML = os.path.join(os.path.dirname(HERE), "CML-Labs")

STOPP = set("""aber alle allem allen aller alles also andere anderen auch dabei dafür dann dass daher damit dann
dazu dein deine denn derselben diese diesem diesen dieser dieses doch durch eigene eigenen eigener einem einen einer
eines einfach erst etwa euch gibt gleich haben hast hatte hier ihre ihren jede jeden jeder jedes kann können
machen mehr meist muss müssen nach nicht noch nur ohne oder schon sein seine sich sind sollte somit sonst steht
stehen über unter viel vom von vor wann warum was welche welcher welches wenn werden wie wieder wird wirst
wobei wozu würde zwar zwei zwischen zuerst zum zur dort immer dies bleibt bleiben bis bei beim""".split())

PUNKTE_FRAGE = 5
SCHWELLE_VOLL, SCHWELLE_TEIL = 0.5, 0.25
MIN_WOERTER = 4


def _norm(s):
    s = s.lower().replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "ss")
    return s


def stamm(wort):
    w = _norm(wort)
    return w[:5] if len(w) > 5 and w.isalpha() else w


def woerter(text):
    return re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß0-9\-]*|\d+", text)


def lab_ordner(num):
    treffer = [p for p in glob.glob(os.path.join(CML, f"{num.zfill(2)}-*")) if os.path.isfile(os.path.join(p, "README.md"))]
    return next((p for p in treffer if "37-Routenfilter-" in p), treffer[0] if treffer else None)


def _abschnitt(text, kopf):
    m = re.search(rf"^## {kopf}.*?\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def lade(num):
    """[dict(id, frage, antwort)] aus dem README des Labs; leer, wenn es keine Fragen gibt."""
    ordner = lab_ordner(num)
    if not ordner:
        return []
    with open(variante(os.path.join(ordner, "README.md")), encoding="utf-8") as f:
        text = f.read()
    out = []
    teil_a = _abschnitt(text, "Teil A")
    antworten = {int(n): a.strip() for n, a in re.findall(
        r"^- \*\*Zu (\d+):\*\*\s*(.*?)(?=^- \*\*Zu |\n</details>|\Z)", teil_a, re.S | re.M)}
    schritt = 0
    for zeile in teil_a.splitlines():
        m = re.match(r"^(\d+)\.\s+\*\*", zeile)
        if m:
            schritt = int(m.group(1))
        d = re.search(r"\*\*Denkfrage:\*\*\s*(.+)", zeile)
        if d and schritt in antworten:
            out.append(dict(id=f"A{schritt}", frage=d.group(1).strip(), antwort=antworten[schritt]))
    teil_c = _abschnitt(text, "Teil C")
    for n, frage, antwort in re.findall(
            r"^(\d+)\.\s+(.+?)\n<details><summary>Antwort</summary>\s*(.*?)\s*</details>", teil_c, re.S | re.M):
        out.append(dict(id=f"C{n}", frage=frage.strip(), antwort=antwort.strip()))
    return out


def schluesselbegriffe(frage, antwort):
    """[(Anzeige, Muster, Gewicht)] aus der Musterantwort, ohne Begriffe aus der Frage."""
    fragestaemme = {stamm(w) for w in woerter(frage)}
    gewicht, anzeige = {}, {}

    def merke(wort, g):
        s = stamm(wort)
        if s in fragestaemme or _norm(wort) in STOPP or (len(wort) < 5 and not re.search(r"\d", wort)):
            return
        gewicht[s] = max(gewicht.get(s, 0), g)
        anzeige.setdefault(s, wort)

    for befehl in re.findall(r"`([^`]+)`", antwort):
        for w in woerter(befehl):
            merke(w, 3)
    for fett in re.findall(r"\*\*(.+?)\*\*", antwort):
        for w in woerter(fett):
            merke(w, 3)
    fest = set(gewicht)
    # Gewöhnliche Wörter: nur die spezifischsten (längsten), damit Füllwörter nicht mitzählen.
    rest = sorted({stamm(w): w for w in woerter(re.sub(r"[*`]", " ", antwort)) if len(w) >= 6}.items(),
                  key=lambda x: (-len(x[1]), x[1]))
    for st, w in rest:
        if st not in fest and sum(1 for g in gewicht.values() if g == 1) < 6:
            merke(w, 1)
    ranking = sorted(gewicht, key=lambda s: (-gewicht[s], s))[:14]
    return [(anzeige[s], s, gewicht[s]) for s in ranking]


def bewerte(frage, antwort, eingabe):
    """(Abdeckung 0..1, [fehlende Begriffe]). Gewichtete Trefferquote der Schlüsselbegriffe."""
    begriffe = schluesselbegriffe(frage, antwort)
    if not begriffe:
        return 1.0, []
    gegeben = {stamm(w) for w in woerter(eingabe)}
    treffer = sum(g for _, s, g in begriffe if s in gegeben)
    gesamt = sum(g for _, _, g in begriffe)
    return treffer / gesamt, [a for a, s, _ in begriffe if s not in gegeben]


def urteil(abdeckung):
    return "voll" if abdeckung >= SCHWELLE_VOLL else "teilweise" if abdeckung >= SCHWELLE_TEIL else "noch nicht"


def punkte_fuer(abdeckung, loesung_gesehen=False):
    p = PUNKTE_FRAGE if abdeckung >= SCHWELLE_VOLL else 3 if abdeckung >= SCHWELLE_TEIL else 0
    return min(p, 1) if loesung_gesehen and p else p


def bewertbar(frage, antwort):
    """Eine Frage lässt sich nur abgleichen, wenn die Musterantwort mindestens zwei Schlüsselbegriffe hergibt."""
    return len(schluesselbegriffe(frage, antwort)) >= 2


def gesamtpunkte(qs):
    return sum(PUNKTE_FRAGE for q in qs if bewertbar(q["frage"], q["antwort"]))
