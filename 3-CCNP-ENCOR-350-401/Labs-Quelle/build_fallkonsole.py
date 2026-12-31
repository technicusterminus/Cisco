"""Build isolated Ubuntu consoles. Run with python -X utf8 and PyYAML."""
from pathlib import Path
from textwrap import indent
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1] / "CML-Labs"
sys.path.insert(0, str(ROOT))
from fallkonsole import cases

def build(n, slug):
    folder = ROOT / f"{n}-{slug}"
    folder.mkdir(exist_ok=True)
    title, target, model, *_ = cases(n)
    cmd = f"python3 /opt/case.py {n}"
    note = f"""OPS · cisco / cisco → cloud-init status --wait → {cmd}
English: {cmd} en
12 min · Simulierte Messwerte / simulated evidence. Read all four panels, then submit.
{target}"""
    link = ("[Campus & WAN](../../Trainer/architektur.html) · 21 interaktive Fälle zu Architektur, QoS, SD-Access und SD-WAN mit Gegenproben und Prüfungsmodus.\n\n" if n in (40, 41) else "")
    (folder / "README.md").write_text(f"""# {n} · {title}

{link}**12 Minuten · Befundsimulation** · [Zur Übersicht](../Pruefstrecke.md)

{target}

{model}

### Einstieg

Importiere `topology.yaml` in CML. Öffne OPS, melde dich mit `cisco` / `cisco` an
und warte mit `cloud-init status --wait`. Starte `{cmd}`.
Offline genügt aus diesem Ordner `python ../fallkonsole.py {n}` mit Python 3.

Lies zuerst den Auftrag als Sollzustand. Öffne alle vier Ansichten per Nummer, auch
Baseline. Notiere jeweils Soll und Ist. Wähle dann **Abgeben** und entscheide über
Befund, kleinsten Eingriff, direkten Nachweis und unabhängige Gegenprobe.
Bei einem intakten Fall bleibt alles unverändert. Vier Punkte sind das Ziel.
Die Zeit wird separat ausgewiesen. Mit j ziehst du ohne Wiederholung bis zu vier Fälle.

### English

Import `topology.yaml`, open OPS (cisco / cisco), wait for `cloud-init status --wait`,
then run `{cmd} en`. Offline run `python ../fallkonsole.py {n} en`.
Read the expected state, inspect all four panels including Baseline, then submit.
Identify the deviation, minimal intervention, direct retest and independent control.
A healthy case requires no change. Aim for 4/4 within 12 min. Type y for a new case.

Die Konsole spielt isolierte Unterrichtsdaten ein. Sie bewertet Entscheidungen,
keine produktiven Controller oder Geräte. / Simulated evidence, no live controller.
""", encoding="utf8")
    cloud = """#cloud-config
hostname: ops
system_info:
  default_user:
    name: cisco
users: [default]
password: cisco
chpasswd:
  expire: false
write_files:
  - path: /opt/case.py
    content: |
""" + indent((ROOT / "fallkonsole.py").read_text(encoding="utf8"), "      ")
    node = dict(id="n0", label="OPS", node_definition="ubuntu", x=240, y=160,
                interfaces=[dict(id="i0", label="ens2", slot=0, type="physical")],
                configuration=[dict(name="user-data", content=cloud),
                               dict(name="network-config", content="version: 2\nethernets:\n  ens2: {dhcp4: false, optional: true}\n")])
    box = dict(type="rectangle", x1=30, y1=65, x2=420, y2=155, color="#0D948824",
               border_color="#0F766EFF", border_style="", border_radius=12,
               thickness=2, rotation=0, z_index=0)
    def label(y, text):
        return dict(type="text", x1=46, y1=y, text_content=text, color="#203653FF",
                    border_color="#00000000", border_style="", thickness=1, rotation=0,
                    text_bold=True, text_italic=False, text_font="sans-serif", text_size=11,
                    text_unit="pt", z_index=1)
    doc = dict(lab=dict(title=f"{n} · {title}", version="0.3.0", notes=note,
                        description="Offline case console · simulated evidence"),
               nodes=[node], links=[], annotations=[box, label(77, title + "   /   12 min"),
               label(99, "cisco / cisco    →    " + cmd + " [en]")])
    (folder / "topology.yaml").write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False,
                                         default_style=None, width=110), encoding="utf8")

if __name__ == "__main__":
    for num, name in enumerate(["SDA", "SDWAN", "REST", "Security-Design"], 40):
        build(num, name)
