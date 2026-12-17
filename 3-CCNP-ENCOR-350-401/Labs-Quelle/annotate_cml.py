"""Annotate the ENCOR CML canvases with role groups and a short task brief."""
import argparse
from pathlib import Path
import re
import textwrap

import yaml


# Objective and roles describe the intended topology in both variants.
# Pass/fail conditions and ticket causes stay in the learner guide and solutions.
CANVAS = {
    "01": ("Multi-Area-OSPFv2 aufbauen und Nachbarschaften sowie Summaries prüfen.",
           ("Area 0", "R1 R2"), ("Area 1", "SW R3 R4")),
    "02": ("IPv4 mit EIGRP und IPv6 mit OSPFv3 auf demselben Netz vergleichen.",
           ("Dual-Stack-Transit", "R1 R2 R3")),
    "03": ("Direkte eBGP-Sitzungen aufbauen und die Pfadwahl gezielt beeinflussen.",
           ("Standort", "R1"), ("Provider", "R2 R3"), ("Gegenstelle", "R4")),
    "04": ("Den ausgewählten Provider mit IP SLA und Tracking überwachen.",
           ("Client-LAN", "H1 H2 SW"), ("Provider", "R2 R3"), ("Messziele", "R4")),
    "05": ("VLAN-Pfade über 802.1Q, LACP und PAgP aufbauen und prüfen.",
           ("Access-Hosts", "H1 H2 H3"), ("Switching", "SW1 SW2 SW3"), ("Gateway", "R1")),
    "06": ("Mit dem bereitstehenden Trunk-Netz Root-Wahl, MST und Schutzfunktionen üben.",
           ("Distribution", "SW1 SW2"), ("Access", "SW3 SW4"), ("Test-Switch", "SW5")),
    "07": ("Die Gateway-Redundanz der drei VLANs prüfen und Ausfälle beobachten.",
           ("Upstream", "R3"), ("Gateway-Paar", "R1 R2"), ("Client-VLANs", "H1 H2 H3 H4")),
    "08": ("Zeit, Syslog und SNMP vom Quellgerät bis zum Empfänger verifizieren.",
           ("Zeitquelle", "R1"), ("Zwischenstation", "R2"), ("Endpunkt", "R3")),
    "09": ("Inside- und Outside-Verkehr verfolgen und NAT-Übersetzungen nachweisen.",
           ("Client-LAN", "PC1 PC2 SW"), ("Edge", "R1"), ("Außen", "ISP"), ("DMZ", "SRV")),
    "10": ("Datenverkehr und Routerzugriff mit ACL und CoPP unterschiedlich behandeln.",
           ("Client-LAN", "PC1 PC2 SW"), ("Edge", "R1"), ("Außen", "ISP"), ("DMZ", "SRV")),
    "11": ("Lokale Anmeldung, Autorisierung und AAA-Fallback getrennt überprüfen.",
           ("Zielrouter", "R1"), ("Admin-Client", "R2")),
    "12": ("Über dem OSPF-Underlay PIM, IGMP und RPF mit zwei Empfängern untersuchen.",
           ("Quelle", "SRC"), ("PIM-Netz", "R1 R2 R3 R4"), ("Empfänger", "REC1 REC2")),
    "13": ("Überlappende Adressen durch getrennte VRFs transportieren und vergleichen.",
           ("Kunden Site 1", "CR1 CB1"), ("Provider", "R1 R2"), ("Kunden Site 2", "CR2 CB2")),
    "14": ("Underlay zuerst prüfen, dann GRE und IPsec anhand von Routing und SAs belegen.",
           ("Site 1", "CE1"), ("Transport", "ISP"), ("Site 2", "CE2")),
    "15": ("EIDs, RLOCs und den Map-Cache anhand von Verkehr zwischen den Sites erklären.",
           ("Site 1", "H1 xTR1"), ("Transport", "CORE"), ("Site 2", "xTR2 H2"), ("Mapping", "MSMR")),
    "16": ("VTEP-Erreichbarkeit prüfen, danach VLAN, VNI und NVE zusammenführen.",
           ("Site 1", "H1 LEAF1"), ("Site 2", "LEAF2 H2")),
    "17": ("DSCP und MQC-Zähler vor und nach der Policy vergleichen.",
           ("Traffic-Quellen", "H1 H2 H3 SW"), ("Policy-Router", "R1"), ("WAN-Ziel", "R2 SRV")),
    "18": ("NetFlow im Cache und per Link-Capture nachweisen. SPAN laut Notizen bearbeiten.",
           ("Traffic-Quellen", "H1 H2 SW1"), ("Exporter", "R1"), ("Exportziel", "SRV")),
    "19": ("Vom Linux-Client RESTCONF und NETCONF prüfen. Ereignisse auf CSR1 beobachten.",
           ("API-Client", "API-CLIENT"), ("IOS XE", "CSR1"), ("IP-SLA-Ziel", "R2")),
    "23": ("Campus bis Internet prüfen. Für jedes Ticket einen Vorher-Nachher-Beleg sichern.",
           ("Internet", "ISP"), ("Edge", "EDGE"), ("Gateways", "R1 R2"), ("Access", "SW1 SW2 H10 H20")),
    "24": ("Transport, verschlüsseltes Overlay und die Standortpfade schichtweise prüfen.",
           ("Transport", "ISP"), ("Site 1", "R1 H1 H3"), ("Site 2", "R2 H2")),
    "25": ("EIGRP-Nachbarn, Pfadauswahl und Stub-Verhalten gegenüberstellen.",
           ("EIGRP-Domäne", "R1 R2 R3 R4")),
    "26": ("Loopback-Erreichbarkeit prüfen und iBGP-Routen über die internen Peers verfolgen.",
           ("Internes AS", "R1 R2 R3"), ("Provider", "ISP1 ISP2")),
    "27": ("Routen zwischen OSPF und EIGRP übernehmen und Rückverteilung verhindern.",
           ("OSPF-Seite", "R1"), ("Grenzrouter", "R2 R3"), ("EIGRP-Seite", "R4")),
    "28": ("Area-Typen, LSA-Ausgaben und Summaries Schritt für Schritt vergleichen.",
           ("Backbone", "R1 R2"), ("Area 1", "R3"), ("Area 2", "R4")),
    "29": ("Referenzpfade ohne PBR messen und danach Quelle und Anwendung vergleichen.",
           ("Client-LAN", "H1 H2 SW"), ("Branch", "R1"), ("Provider", "R2 R3"), ("Dienst", "R4")),
    "30": ("Routing-Fehler von den Nachbarschaften bis zur Ende-zu-Ende-Route eingrenzen.",
           ("Provider", "ISP"), ("Edge", "R1"), ("Interne Router", "R2 R3 R4")),
    "31": ("MST-Regionen und PVST-Übergang anhand von Root- und Boundary-Port-Ausgaben prüfen.",
           ("Distribution", "DS1 DS2"), ("Access", "AS1 AS2 H1 H2"), ("PVST-Seite", "LEG1 H3")),
    "32": ("SSM, Bidir und Anycast-RP getrennt aufbauen und Multicast-Zustände vergleichen.",
           ("Quelle", "SRC"), ("Multicast-Netz", "R1 R2 R3 R4"), ("Empfänger", "REC")),
    "33": ("Vom Client zum Dienst messen und ICMP-Befunde mit Debug-Ausgaben abgleichen.",
           ("Start", "H1"), ("Transit", "R1 R2 R3"), ("Dienst", "SRV")),
    "34": ("Nachbarschaften, LSDB und Routing-Tabelle beim Filtern getrennt beurteilen.",
           ("Area 1", "R3"), ("ABRs", "R2 R1"), ("Area 2", "R4")),
    "35": ("IP-SLA-Messungen und die Umschaltung zwischen zwei Provider-Pfaden belegen.",
           ("Client", "H1"), ("Messrouter", "R1"), ("Provider", "R2 R3"), ("Messziele", "R4")),
    "36": ("EEM-Applets auslösen und an Konsole, Syslog und Dateisystem verifizieren.",
           ("Applet-Router", "R1"), ("Testpartner", "R2")),
    "37": ("Jedes Filterwerkzeug dort einsetzen, wo es hingehört, und seine Wirkung am Nachbarn belegen.",
           ("ISP-A", "R2"), ("ISP-B", "R3"), ("Standort", "R1 R4")),
}

PALETTE = (
    ("#2563EBFF", "#60A5FA28"),
    ("#0F766EFF", "#2DD4BF28"),
    ("#A05C10FF", "#FBBF2428"),
    ("#7E22CEFF", "#C084FC28"),
)


def rectangle(left, top, right, bottom, border, fill):
    return {
        "type": "rectangle", "x1": left, "y1": top, "x2": right - left, "y2": bottom - top,
        "color": fill, "border_color": border, "border_style": "", "border_radius": 12,
        "thickness": 2, "rotation": 0, "z_index": 0,
    }


def label(text, x, y, size, *, bold=False, color="#203653FF"):
    return {
        "type": "text", "text_content": text, "x1": x, "y1": y, "color": color,
        "border_color": "#00000000", "border_style": "", "thickness": 1,
        "rotation": 0, "text_bold": bold, "text_italic": False, "text_font": "sans-serif",
        "text_size": size, "text_unit": "pt", "z_index": 1,
    }


def build_annotations(doc, number, repair, guide=None):
    objective, *groups = CANVAS[number]
    positions = {node["label"]: (node["x"], node["y"]) for node in doc["nodes"]}
    left = min(x for x, _ in positions.values()) - 54
    top = min(y for _, y in positions.values()) - 190
    right = max(max(x for x, _ in positions.values()) + 54, left + 800)
    mode = "Teil B · Reparieren" if repair else "Teil A · Bauen"
    tip = ("Tickets im Kasten rechts → Symptom reproduzieren → Fix verifizieren · Details im Tab Notizen"
           if repair else "Aufgabe im Kasten rechts → Ausgangslage prüfen → lösen · Details im Tab Notizen")
    accent = ("#A05C10FF", "#FFF4DEFA") if repair else ("#2563EBFF", "#EAF2FFFA")
    title_lines = textwrap.wrap(doc["lab"]["title"].removesuffix(" (Repair)"), width=69)
    extra_height = 20 * (len(title_lines) - 1)
    top -= extra_height
    annotations = [
        rectangle(left, top, right, top + 120 + extra_height, *accent),
        label(mode, left + 16, top + 9, 10, bold=True),
        label("\n".join(title_lines), left + 16, top + 30, 14, bold=True),
        label(objective, left + 16, top + 62 + extra_height, 11),
        label(tip, left + 16, top + 89 + extra_height, 10),
    ]
    for (name, members), (border, fill) in zip(groups, PALETTE):
        xs, ys = zip(*(positions[node] for node in members.split()))
        x1, y1, x2, y2 = min(xs) - 46, min(ys) - 56, max(xs) + 46, max(ys) + 42
        x2 = max(x2, x1 + 18 + len(name) * 7)
        annotations.extend([
            rectangle(x1, y1, x2, y2, border, fill),
            label(name, x1 + 9, y1 + 7, 10, bold=True),
        ])
    if guide:
        rechts = max(right, max(x for x, _ in positions.values()) + 110)
        annotations += aufgaben_kasten(doc, guide, repair, rechts + 30, top)
    return annotations


CURRICULUM = Path(__file__).resolve().parents[1] / "CML-Labs" / "AUFGABEN.md"


def readme_section(readme, title):
    """Text eines `## <title>`-Abschnitts der README ohne die Überschrift. Leer, wenn es ihn nicht gibt."""
    m = re.search(rf"^## {re.escape(title)}[^\n]*\n([\s\S]*?)(?=^## |\Z)", readme, re.M)
    return m.group(1).strip() if m else ""


def ohne_antworten(text):
    """Entfernt die aufklappbaren Antworten, denn im Lab steht nur die Aufgabe."""
    text = re.sub(r"<details>[\s\S]*?</details>", "", text)
    text = text.replace("Die Antworten auf die Denkfragen stehen am Ende von Teil A.",
                        "Die Antworten stehen im README des Lab-Ordners. Öffne sie erst nach deinem eigenen Versuch.")
    text = text.replace("Die Auflösung steht ebenfalls bei den Antworten.", "Die Auflösung steht ebenfalls im README.")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def blueprint_faehigkeiten():
    """Ziel -> verlangte Fähigkeit aus der Abdeckungsmatrix des Curriculums."""
    pfad = CURRICULUM.with_name("CURRICULUM.md")
    if not pfad.exists():
        return {}
    text = pfad.read_text(encoding="utf-8")
    muster = r"^\| (\d\.\d(?:\.[a-z])?) \| ([^|]+) \| [^|]+ \| [^|]+ \| [^|]+ \|$"
    return {m.group(1): m.group(2).strip() for m in re.finditer(muster, text, re.M)}


def lernziele_abschnitt(readme):
    """Lernziele und Blueprint-Bezug: Wozu dient die Aufgabe, und was verlangt die Prüfung dazu?"""
    teile = []
    ziele = re.search(r"\*\*Lernziele:\*\*[^\n]*\n\n((?:- .+\n?)+)", readme)
    if ziele:
        teile.append("**Am Ende kannst du:**\n\n" + ziele.group(1).strip())
    faehig = blueprint_faehigkeiten()
    zeilen = []
    for m in re.finditer(r"^\| `Ziel::([\w.]+)` \| ([^|]+) \|", readme, re.M):
        nr, thema = m.group(1), m.group(2).strip()
        zusatz = f" Die Prüfung verlangt: {faehig[nr]}." if nr in faehig else ""
        zeilen.append(f"- **{nr}** · {thema}.{zusatz}")
    if zeilen:
        teile.append("**Blueprint-Bezug (ENCOR 350-401):**\n\n" + "\n".join(zeilen))
    return ["### Lernziele und Blueprint\n\n" + "\n\n".join(teile)] if teile else []


def gemeinsame_abschnitte(readme):
    """Lernziele, Topologie und Adressen gehören in beide Varianten ins Lab."""
    text = readme_section(readme, "Topologie")
    return lernziele_abschnitt(readme) + ([f"### Topologie und Adressen\n\n{text}"] if text else [])


def abschluss_abschnitte(readme):
    """Kontrollbefehle und Plattformhinweise, ebenfalls für beide Varianten."""
    teile = []
    kontrolle = readme_section(readme, "Verifikation")
    if kontrolle:
        teile.append("### Kontrolle\n\nMit diesen Befehlen prüfst du deinen Stand.\n\n" + kontrolle)
    for titel in ("Hinweis zur Plattform", "Hinweis zum Image"):
        text = readme_section(readme, titel)
        if text:
            teile.append(f"### {titel}\n\n{text}")
    return teile


HILFE_BAU = ("### Hilfe und Lösung\n\nDie Aufgabe steht vollständig hier. Antworten auf die Denkfragen, Übungsfragen "
             "und Lösungswege stehen in `README.md` im Lab-Ordner, die fertigen Konfigurationen unter `solutions/`. "
             "Öffne sie erst nach deinem eigenen Versuch.")
HILFE_REPAIR = ("### Hilfe und Lösung\n\nDie Aufgabe steht vollständig hier. Gestufte Hinweise und Lösungen je Ticket "
                "stehen in `solutions/FAULTS.md` im Lab-Ordner, die Sollkonfigurationen daneben in `solutions/`. "
                "Nimm dir erst einen eigenen Versuch vor, dann die Hinweise, zuletzt die Lösung.")
VORGEHEN = ("### Vorgehen pro Ticket\n\n"
            "1. **Symptom nachstellen.** Erzeuge die Meldung selbst, bevor du etwas änderst.\n"
            "2. **Ursache eingrenzen.** Gehe Schicht für Schicht vor, von der Verbindung über Nachbarschaft und "
            "Routing bis zur Anwendung.\n"
            "3. **Beheben.** Ändere nur, was kaputt ist.\n"
            "4. **Beweisen.** Zeige mit einem Befehl, dass das Symptom weg ist, und halte Vorher und Nachher fest.")


VERWEISE = (
    # Die Teile stehen jetzt im Lab selbst, nicht mehr im README. Alte Verweise der Aufgabentexte werden umgebogen.
    ("Bauvariante: Öffne Teil A im Lab-README für den geführten Aufbau.",
     "Bauvariante: Der geführte Aufbau steht weiter unten unter „Schritt für Schritt“."),
    ("im Topologieabschnitt des README", "im Abschnitt „Topologie und Adressen“ weiter unten"),
    ("im Abschnitt Topologie des Lab-README", "im Abschnitt „Topologie und Adressen“ weiter unten"),
    ("steht in der Aufgabentabelle des Lab-README", "steht im Abschnitt „Kontrolle“ weiter unten"),
    ("Beginne dann mit der Arbeitsfolge im Reparatur-Guide.", "Beginne dann mit dem Vorgehen pro Ticket weiter unten."),
    ("Orientiere dich an den Symptomen im Guide.", "Orientiere dich an den Symptomen der Tickets in der Reparatur-Variante."),
)


MUSTER = (
    # Man steht schon im Lab: Aufforderungen zum Import und Verweise auf Aufklappbares gibt es in CML nicht.
    (r"Importiere `topology(?:-repair|-iol|-repair-iol)?\.yaml`(?: als neues CML-Lab)?\. ", ""),
    (r"bevor du die Antwort aufklappst", "bevor du die Antwort im README nachliest"),
    (r"mit dem Prüfungsbezug unten", "mit dem Prüfungsbezug im README"),
    (r"\[ABR-Übung\]\(OSPFv3-ABR\.md\)", "ABR-Übung (`OSPFv3-ABR.md` und `ospfv3-abr.yaml` im Lab-Ordner)"),
    (r"\[`python/`\]\(python/\)", "`python/` im Lab-Ordner"),
)


def verweise_anpassen(text):
    for alt, neu in VERWEISE:
        text = text.replace(alt, neu)
    for muster, neu in MUSTER:
        text = re.sub(muster, neu, text)
    return text


def klartext(text):
    """Markdown-Auszeichnung für den Canvas entfernen, dort wird nichts gerendert."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", lambda m: m.group(1), text)
    return text.replace("**", "").replace("`", "").replace("*", "")


def umbrechen(text, einzug="", breite=84):
    return textwrap.fill(klartext(text), width=breite, subsequent_indent=einzug, break_on_hyphens=False)


def aufgaben_text(guide, repair):
    """Kurzfassung der Aufgabe für den Canvas: Auftrag und Schritte bzw. alle Tickets."""
    zeilen = []
    if repair:
        tickets = re.findall(r"^\*\*(Ticket \d+(?: \(Papier\))?):\*\* (.+)$", guide, re.M)
        zeilen.append("Repariere diese Fehler. Pro Ticket: Symptom nachstellen, Ursache eingrenzen,")
        zeilen.append("nur das Kaputte ändern, Wirkung beweisen.")
        zeilen.append("")
        for name, text in tickets:
            zeilen.append(umbrechen(f"{name}: {text}", "    "))
    else:
        for feld in ("Auftrag", "Erfolgskriterium"):
            m = re.search(rf"^\*\*{feld}:\*\* (.+)$", guide, re.M)
            if m:
                zeilen.append(umbrechen(f"{feld}: {m.group(1)}", "    "))
                zeilen.append("")
        schritte = guide.split("### Schritt für Schritt", 1)
        if len(schritte) == 2:
            teil = re.split(r"^### ", schritte[1], maxsplit=1, flags=re.M)[0]
            titel = re.findall(r"^(\d+)\. \*\*(.+?)\*\*", teil, re.M)
            if titel:
                zeilen.append("Schritte:")
                zeilen += [umbrechen(f"{n}. {t.rstrip('.')}", "    ") for n, t in titel]
    zeilen.append("")
    zeilen.append("Prüfen, Denkfragen, Adressen und Kontrollbefehle: Tab Notizen.")
    return chr(10).join(zeilen)


def aufgaben_kasten(doc, guide, repair, left, top):
    """Aufgabenkasten rechts neben der Topologie, damit die Aufgabe ohne Klick sichtbar ist."""
    text = aufgaben_text(guide, repair)
    zeilen = text.count(chr(10)) + 1
    hoehe = 44 + zeilen * 17
    breite = 640
    border, fill = ("#A05C10FF", "#FFFBF2FA") if repair else ("#2563EBFF", "#F6F9FFFA")
    return [
        rectangle(left, top, left + breite, top + hoehe, border, fill),
        label("Deine Aufgabe", left + 16, top + 10, 12, bold=True),
        label(text, left + 16, top + 34, 10),
    ]


def learner_guide(readme, number, repair):
    curriculum = CURRICULUM.read_text(encoding="utf-8")
    task = re.search(rf"^## Lab {number} — [^\n]+\n[\s\S]*?(?=^## Lab |\Z)", curriculum, re.M)
    if not task:
        raise ValueError(f"Keine Curriculum-Aufgabe für Lab {number}")
    login = re.search(r"^\*\*Erstanmeldung in beiden Varianten:\*\* .+$", readme, re.M)
    login_note = login.group() + "\n\n" if login else ""
    recovery = re.search(r"^\*\*Nach einem unterbrochenen Start\*\* .+$", readme, re.M)
    if recovery:
        login_note = recovery.group() + "\n\n" + login_note
    if repair:
        table = CURRICULUM.with_name("DIAGNOSE.md").read_text(encoding="utf-8")
        row = re.search(rf"^\| {number} \| ([^|]+) \| ([^|]+) \|$", table, re.M)
        if not row:
            raise ValueError(f"Diagnoseeinstieg fehlt für Lab {number}")
        start = f"**Erste Messung** auf {row[1]}\n\n**Gegenprobe** – {row[2]}\n\n"
        tickets = re.findall(r"^\*\*Ticket \d+(?: \(Papier\))?:\*\* .+$", readme, re.M)
        brief = task.group().strip() + "\n\n" if number in {"23", "24", "30"} else ""
        bootstrap = ("Bei Lab 19 zuerst den dokumentierten Client- und SSH-Bootstrap ausführen.\n\n"
                     if number == "19" else "")
        sequence = re.search(r"^Arbeitsfolge für den gemeinsamen Startstand: .+$", readme, re.M)
        access = re.search(r"^\*\*Laborkonten im Reparaturimport:\*\* .+$", readme, re.M)
        if access:
            bootstrap += access.group() + "\n\n"
        reset = sequence.group() if sequence else "Nimm vorübergehende Testeingriffe zurück. Halte fest, welche Reparaturen du für das nächste Ticket brauchst."
        return verweise_anpassen(brief + "## Reparieren\n\n" + login_note + bootstrap + "Importiere diese Datei als separates Lab. Reproduziere pro "
                "Ticket das Symptom, dokumentiere den Befund und belege die Wirkung der Korrektur. "
                + reset + "\n\n"
                + start
                + "\n\n".join(tickets) + "\n\n"
                + "\n\n".join(gemeinsame_abschnitte(readme) + [VORGEHEN] + abschluss_abschnitte(readme) + [HILFE_REPAIR]))
    guide = task.group().strip()
    if number in {"23", "24", "30"}:
        guide = re.sub(r"^\*\*Erster Durchgang:\*\* .+$", "Bauvariante: Öffne Teil A im Lab-README für den geführten Aufbau. Für den eigenständigen Abschlussfall importiere topology-repair.yaml separat.", guide, flags=re.M)
        guide = re.sub(r"^\*\*Start:\*\* .+$", "**Start:** Für den Aufbau gelten die Basisadressen im Topologieabschnitt des README.", guide, flags=re.M)
    if number == "02":
        guide = re.sub(r"^\[OSPFv3-ABR:.*$", "Im heruntergeladenen Ordner 02-EIGRP-OSPFv3 findest du OSPFv3-ABR.md und ospfv3-abr.yaml. Öffne die Anleitung dort und importiere die YAML separat.", guide, flags=re.M)
    teil_a = ohne_antworten(readme_section(readme, "Teil A – Bauen"))
    teile = [login_note + guide] + gemeinsame_abschnitte(readme)
    if teil_a:
        teile.append("### Schritt für Schritt\n\n" + teil_a)
    teile += abschluss_abschnitte(readme) + [HILFE_BAU]
    return verweise_anpassen("\n\n".join(teile))


def annotate(path):
    original = path.read_text(encoding="utf-8")
    doc = yaml.safe_load(original)
    repair = path.name == "topology-repair.yaml"
    number = path.parent.name[:2]
    guide = learner_guide((path.parent / "README.md").read_text(encoding="utf-8"), number, repair)
    notes = "  notes: |-\n" + "\n".join("    " + line if line else "" for line in guide.splitlines())
    # Preserve existing CLI and link formatting when adding notes and visual annotations.
    changed, count = re.subn(r"^  notes:[^\n]*\n(?:    [^\n]*\n|\n)*",
                             lambda _: notes + "\n", original, count=1, flags=re.M)
    if not count:
        raise ValueError(f"Kein lab.notes-Feld in {path}")
    # Remove the previous generated block on repeat runs.
    changed = re.split(r"^annotations:\s*$", changed, maxsplit=1, flags=re.M)[0].rstrip()
    data = {"annotations": build_annotations(doc, path.parent.name[:2], repair, guide)}
    changed += "\n" + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=10000)
    result = yaml.safe_load(changed)
    if result["lab"]["notes"].strip() != guide or result["nodes"] != doc["nodes"] or result["links"] != doc["links"]:
        raise ValueError(f"Anmerkungen oder Topologie stimmen nicht: {path}")
    if changed != original:
        path.write_text(changed, encoding="utf-8", newline="\n")


def write_iol_variant(path):
    """Preserve the eBGP exercise and its faults while mapping the router model."""
    source = path.read_text(encoding="utf-8")
    variant = source.replace("node_definition: iosv", "node_definition: iol-xe")
    variant = variant.replace("GigabitEthernet", "Ethernet")
    variant = re.sub(r"\bGi(?=\d+/\d+)", "Et", variant)
    variant = re.sub(r"^  title: (.+)$", r"  title: \1 (IOL XE)", variant, count=1, flags=re.M)
    for original in ("topology.yaml", "topology-repair.yaml"):
        variant = variant.replace(original, original.replace(".yaml", "-iol.yaml"))
    target = path.with_name(path.stem + "-iol.yaml")
    if not target.exists() or target.read_text(encoding="utf-8") != variant:
        target.write_text(variant, encoding="utf-8", newline="\n")


def abr_zusatzlab(cml):
    """Lab 02 hat eine eigene ABR-Übung: volle Aufgabe aus OSPFv3-ABR.md in die Notizen, Kurzfassung auf den Canvas."""
    ordner = cml / "02-EIGRP-OSPFv3"
    pfad, md = ordner / "ospfv3-abr.yaml", (ordner / "OSPFv3-ABR.md").read_text(encoding="utf-8")
    text = re.sub(r"<details>[\s\S]*?</details>", "", md)
    text = re.sub(r"\n\[Hinweise, Beispielkonfiguration und Abnahmematrix\]\([^)]*\)\s*", "\n", text)
    text = text.replace("Importiere [ospfv3-abr.yaml](ospfv3-abr.yaml) separat, starte", "Starte")
    text = re.sub(r"^# (.+)$", r"## Lab 02 – \1", text, count=1, flags=re.M)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    text += ("\n\n### Hilfe und Lösung\n\nDie Aufgabe steht vollständig hier. Eine CLI-Hilfe steht in `OSPFv3-ABR.md`, "
             "Hinweise, Beispielkonfiguration und Abnahmematrix in `solutions/OSPFv3-ABR.md` im Lab-Ordner. "
             "Öffne sie erst nach deinem eigenen Versuch.")
    schritte = re.findall(r"^\*\*(\d)\. (.+?)\.\*\*", text, re.M)
    kurz = ("Auftrag: Fasse am ABR R2 zwei von drei Dienstadressen aus Area 1 zusammen, filtere danach nur die "
            "Zusammenfassung Richtung Area 0 und nimm beides einzeln zurück. Belege jeden Stand an LSDB, "
            "Routingtabelle und drei Pings.")
    zeilen = [umbrechen(kurz, "    "), "", "Schritte:"] + [f"{n}. {t}" for n, t in schritte]
    zeilen += ["", "Adressen, Gegenproben und Prüfpunkte: Tab Notizen."]
    original = pfad.read_text(encoding="utf-8")
    doc = yaml.safe_load(original)
    doc["lab"]["notes"] = text
    xs = [n["x"] for n in doc["nodes"]]
    ys = [n["y"] for n in doc["nodes"]]
    alt = [a for a in doc.get("annotations", []) if a.get("text_content") != "Deine Aufgabe"
           and not (a["type"] == "text" and a.get("text_content", "").startswith("Auftrag:"))
           and not (a["type"] == "rectangle" and a.get("color") == "#F6F9FFFA")]
    links = max(xs) + 140
    oben = min(ys) - 60
    inhalt = chr(10).join(zeilen)
    hoehe = 44 + (inhalt.count(chr(10)) + 1) * 17
    doc["annotations"] = alt + [rectangle(links, oben, links + 640, oben + hoehe, "#2563EBFF", "#F6F9FFFA"),
                                label("Deine Aufgabe", links + 16, oben + 10, 12, bold=True),
                                label(inhalt, links + 16, oben + 34, 10)]
    neu = yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=10000)
    if yaml.safe_load(neu)["nodes"] != yaml.safe_load(original)["nodes"]:
        raise ValueError("ospfv3-abr.yaml: Knoten verändert")
    if neu != original:
        pfad.write_text(neu, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("labs", nargs="*", help="Optionale Lab-Nummern, z. B. 06 18")
    args = parser.parse_args()
    cml = Path(__file__).resolve().parents[1] / "CML-Labs"
    for name in ("topology.yaml", "topology-repair.yaml"):
        for path in sorted(cml.glob(f"*/{name}")):
            if path.parent.name[:2].isdigit() and (path.parent.name[:2] < "37" or path.parent.name.startswith("37-Routenfilter-")) and (not args.labs or path.parent.name[:2] in args.labs):
                annotate(path)
                if path.parent.name.startswith("03-"):
                    write_iol_variant(path)
    if not args.labs or "02" in args.labs:
        abr_zusatzlab(cml)


if __name__ == "__main__":
    main()
