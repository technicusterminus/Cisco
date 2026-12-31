"""Seeded, single-device ENCOR change windows. All transformations are local."""
from copy import deepcopy
from functools import lru_cache
import random
import re
import textwrap

try:
    import yaml
except ModuleNotFoundError:
    yaml = None

import abnahme as a
import mixed_cases
from pruefmodus import change, preparation
from sprint_catalog import BRIEFS, selected


@lru_cache(None)
def source(n):
    if yaml is None:
        raise ValueError("Für K-Aufgaben und Abschlussprüfungen zuerst python -m pip install PyYAML ausführen.")
    return yaml.safe_load((a.folder(n) / "topology.yaml").read_text(encoding="utf-8"))


def expanded(text):
    """Expand physical ranges so each member can move independently."""
    def expand(m):
        return "".join(f"interface {m[1]}{i}\n{m[4]}" for i in range(int(m[2]), int(m[3])+1))
    return re.sub(r"^interface range (GigabitEthernet\d+/)(\d+) *- *(\d+) *\n((?: +[^\n]*\n)+)",
                  expand, text, flags=re.M)


def startup(text, lab):
    """Collapse inherited duplicates before applying faults to these templates."""
    if lab not in (6, 12, 26, 29, 31):
        return text
    blocks = re.findall(r"^\S[^\n]*(?:\n[ \t]+[^\n]*)*", text, re.M)
    modes = [i for i, block in enumerate(blocks) if block.startswith("spanning-tree mode ")]
    seen = set()
    output = []
    for i, block in enumerate(blocks):
        if i in modes and i != modes[-1]:
            continue
        if block.startswith(("interface ", "ip route ", "vlan ", "router ospf ")):
            if block in seen:
                continue
            seen.add(block)
            if block.startswith("vlan "):
                seen.add(block.splitlines()[0])
        output.append(block)
    return "\n".join(output) + "\n"


def omit_empty_reentries(text):
    """A removed command must not leave a pointer to the faulty port."""
    configured = set(re.findall(r"^(interface [^\n]+)\n(?=[ \t])", text, re.M))
    return re.sub(r"^interface [^\n]+\n(?![ \t])",
                  lambda m: "" if m[0].rstrip() in configured else m[0], text, flags=re.M)


def rotate(ports, rng):
    if len(ports) < 2:
        return dict(zip(ports, ports))
    rng.shuffle(ports)
    return dict(zip(ports, ports[1:] + ports[:1]))


def substitute(text, mapping):
    if not mapping:
        return text
    # Match complete objects. Never substitute R1 in FROM-R1 or an AS in an IP.
    pattern = r"(?<![\w-])(" + "|".join(map(re.escape, sorted(mapping, key=len, reverse=True))) + r")(?![\w-])"
    return re.sub(pattern, lambda m: mapping[m[1]], text)


def reverse(mapping):
    return {new: old for old, new in mapping.items()}


def clean(text):
    """Hide credential values in the read-only local view."""
    return "\n".join(" " * (len(line)-len(line.lstrip())) + "[lab authentication omitted]"
                     if re.search(r"\b(?:key-string|password|secret|authentication mode hmac|isakmp key|message-digest-key)\b", line, re.I)
                     else line for line in text.splitlines())


class Sprint:
    def __init__(self, number, seed, *, choice=None, intact=None):
        if not 1 <= number <= len(BRIEFS):
            raise ValueError("Kurzaufgabe außerhalb von 01–50")
        self.number, self.seed = number, seed
        self.id = f"K{number:02d}"
        self.brief = b = BRIEFS[number-1]
        self.lab = n = b.lab
        self.minutes = 5 + (number - 1) % 3
        rng = random.Random(seed)
        self.edits = selected(b, rng.randrange(len(b.changes.split("/"))) if choice is None else choice)
        self.host = self.edits[0].host
        self.intact = rng.randrange(8) == 0 if intact is None else intact
        self.doc = deepcopy(source(n))
        self.base = {host: startup(text, n) for host, text in a.configs(n).items()}
        if n == 18:
            for node in self.doc["nodes"]:
                if node["label"].startswith("SW"):
                    self.base[node["label"]] = node["configuration"]
        self.names = {h: f"{rng.choice(['BER','MUC','HAM','FRA','CGN','STR'])}{rng.randrange(10,99)}-{h}"
                      for h in self.base}
        self.device = self.names[self.host]
        self.ports = {}
        for node in self.doc["nodes"]:
            host = node["label"]
            ports = [p["label"] for p in node["interfaces"] if p["label"].startswith("GigabitEthernet")]
            self.ports[host] = rotate(ports, rng) if node["node_definition"] != "unmanaged_switch" else {}
        # Change entire /16 blocks together to preserve aggregation and wildcard matches.
        self.blocks = dict(zip(("0", "1", "2", "3", "10", "12", "13", "20", "24", "34", "255"),
                               map(str, rng.sample(range(48, 200), 11))))
        self.private = f"172.{rng.randrange(24,31)}."
        self.vlans = {}
        if n in (5, 6, 31):
            offset = rng.randint(1, 8)*100
            self.vlans = {str(k): str(k+offset) for k in (10,20,30,40,99)}
        self.asns = dict(zip(("65000", "65001", "65010", "65020", "65100", "65200"),
                             map(str, rng.sample(range(64520,64990),6)))) if n in (3, 26, 30) else {}
        self.order = self.translate(b.order, self.host, prose=True)
        self.start = dict(self.base)
        if not self.intact:
            for edit in self.edits:
                self.start[self.host] = change(self.start[self.host], edit)
        self._wire(rng)

    def translate(self, text, host, back=False, prose=False):
        ports, blocks, vlans, asns = self.ports[host], self.blocks, self.vlans, self.asns
        if back:
            ports, blocks, vlans, asns = map(reverse, (ports, blocks, vlans, asns))
        aliases = {p.replace("GigabitEthernet", "Gi"): v.replace("GigabitEthernet", "Gi")
                   for p, v in ports.items()}
        text = substitute(text, {**ports, **aliases})
        text = substitute(text, asns)
        text = re.sub(r"(?<![\d.])10\.(\d+)\.(\d+)\.(\d+)(?!\d)",
                      lambda m: m[0] if m[0] == "10.0.0.0" else
                      f"10.{blocks.get(m[1],m[1])}.{m[2]}.{m[3]}", text)
        old, new = (self.private, "192.168.") if back else ("192.168.", self.private)
        text = re.sub(r"(?<![\d.])"+re.escape(old)+r"(?=\d+\.\d+)", new, text)
        if vlans:
            if prose:
                text = substitute(text, vlans)
            else:
                def vlan(m):
                    return m[1]+",".join(vlans.get(v,v) for v in m[2].split(","))
                text = re.sub(r"(?i)(\bvlan *|\bdot1Q +|\bGigabitEthernet\d+/\d+\.)(\d+(?:,\d+)*)", vlan, text)
        if prose:
            return substitute(text, self.names)
        return re.sub(r"^hostname +\S+ *$", "hostname "+(host if back else self.names[host]), text, flags=re.M)

    def _wire(self, rng):
        nodes = {node["id"]: node for node in self.doc["nodes"]}
        tagged = {}
        self.links = []
        self.config = {}
        mirrored = rng.choice((-1, 1))
        for ident, node in nodes.items():
            h = node["label"]
            node["label"] = self.names[h]
            node["tags"] = []
            node["x"] = mirrored * round(node["x"] * 1.55)
            node["y"] = round(node["y"] * 1.6)
            if node["node_definition"] != "unmanaged_switch":
                node["configuration"] = self.translate(omit_empty_reentries(expanded(self.start[h])), h)
                self.config[node["label"]] = node["configuration"]
            labels = {p["label"]: p["id"] for p in node["interfaces"]}
            for port in node["interfaces"]:
                moved = self.ports[h].get(port["label"], port["label"])
                tagged[ident,port["id"]] = (labels[moved], node["label"]+" "+moved)
        for link in self.doc["links"]:
            sides = []
            for side in ("1","2"):
                port, label = tagged[link["n"+side],link["i"+side]]
                link["i"+side] = port
                sides.append(label.replace("GigabitEthernet","Gi"))
            link["label"] = " — ".join(sides)
            self.links.append(link["label"])
        # A carrier handoff may replace one direct router-to-router cable.
        # Its two ports share the existing segment. Never split switch bundles.
        candidates = [link for link in self.doc["links"]
                      if all(nodes[link[side]]["node_definition"] == "iosv" for side in ("n1","n2"))]
        if candidates and rng.randrange(2):
            link = rng.choice(candidates)
            left, right = nodes[link["n1"]], nodes[link["n2"]]
            bridge = deepcopy(next(x for x in source(1)["nodes"] if x["node_definition"] == "unmanaged_switch"))
            bridge.update(id="n"+str(1+max(int(k[1:]) for k in nodes)), label=f"Metro-{rng.randrange(10,99)}")
            x, y = ((left[axis]+right[axis])//2 for axis in ("x", "y"))
            for dx, dy in ((0,0), (0,130), (0,-130), (165,0), (-165,0), (0,270)):
                if all(abs(x+dx-n["x"]) > 158 or abs(y+dy-n["y"]) > 123 for n in nodes.values()):
                    bridge.update(x=x+dx, y=y+dy)
                    break
            else:
                bridge.update(x=x,y=max(n["y"] for n in nodes.values())+150)
            self.doc["nodes"].append(bridge)
            nodes[bridge["id"]] = bridge
            first, second = link["label"].split(" — ")
            index = self.links.index(link["label"])
            tail = {**link, "id": "l"+str(1+max(int(k["id"][1:]) for k in self.doc["links"])),
                    "n1":bridge["id"], "i1":"i1", "label":bridge["label"]+" port1 — "+second}
            link.update(n2=bridge["id"], i2="i0", label=first+" — "+bridge["label"]+" port0")
            self.doc["links"].append(tail)
            self.links[index] = link["label"]
            self.links.append(tail["label"])
        info = self.doc["lab"]
        description = "Change only "+self.device+". Preserve addressing, cabling and unrelated services."
        info.update(title=f"ENCOR {self.id} · {self.device}", description=description,
                    notes=f"# {self.id} · {self.minutes} min\n\n{description}\n\n{self.order}\n\n"
                    "Verify the current state first. If it already meets the order, leave it unchanged.\n\n"
                    + self.preflight() + "\n\n" + "\n\n".join(self.links))
        x = min(v["x"] for v in nodes.values()) - 90
        y = min(v["y"] for v in nodes.values()) - 270
        sheets = []
        for v in nodes.values():
            color = "#F59E0B45" if v["label"] == self.device else "#0D948820"
            sheets.append(panel(v["x"]-74, v["y"]-52, 148, 112, color))
        sheets.extend([panel(x,y,795,172,"#DCEBFEFF"),
                       caption(x+18,y+14, f"{self.id}    /    {self.minutes} min    /    {self.device}",14),
                       caption(x+18,y+54,textwrap.fill(self.order, 79, break_on_hyphens=False),11),
                       caption(x+18,y+141,"Only the amber node is writable. Verify first. A change may be unnecessary.",10)])
        self.doc["annotations"] = sheets

    def preflight(self):
        return substitute(preparation(self.lab), self.names) if self.lab not in a.TRUNKS else (
            "Vor dem Start physische Trunk-Ports prüfen und nur bei administrativer Abschaltung aktivieren. " +
            " · ".join(self.names[h]+" "+self.ports[h][a.TRUNKS[self.lab][0]] for h in a.TRUNKS[self.lab][1]))

    def export(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"sprint-{self.id}-{self.seed}.yaml"
        if path.is_file() and not path.is_symlink() and yaml.safe_load(
                path.read_text(encoding="utf-8")) == self.doc:
            return path
        mixed_cases.save(self.doc, path, exclusive=True)
        return path


def panel(x,y,w,h,color):
    return dict(type="rectangle", x1=x,y1=y,x2=w,y2=h,color=color,border_color="#465C79FF",
                border_radius=12,border_style="",rotation=0,thickness=1,z_index=0)


def caption(x,y,text,size):
    return dict(type="text",x1=x,y1=y,text_content=text,color="#173351FF",border_color="#00000000",
                border_style="",rotation=0,thickness=1,text_bold=size>=14,text_italic=False,
                text_font="sans-serif",text_size=size,text_unit="pt",z_index=1)
