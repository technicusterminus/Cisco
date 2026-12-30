#!/usr/bin/env python3
"""Erzeugt die Starttopologien für Teil D (Ausbau): CML-Labs/<Lab>/topology-ausbau*.yaml.

Aufruf:  python3 build_ausbau.py          schreibt die Dateien
         python3 build_ausbau.py --check  prüft nur, ob sie aktuell sind (benötigt: pip install pyyaml)

Dazu die Grundlagen zu Lab 03 (GRUNDLAGEN.md): R1 bis R3 aus topology*.yaml, nur mit Adressen.

Startstand = topology.yaml + Musterlösung zu Teil A (solutions/<Gerät>.cfg) + Ergänzungen aus AUSBAU.
Die Aufgaben stehen in AUSBAU.md und werden ohne die aufklappbaren Hinweise in den CML-Guide übernommen.
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CML = os.path.join(os.path.dirname(HERE), "CML-Labs")
G = "GigabitEthernet"
TRUNK = (" switchport trunk encapsulation dot1q\n switchport mode trunk\n switchport nonegotiate\n"
         " switchport trunk native vlan 99\n switchport trunk allowed vlan 10,20\n no shutdown\n")


def v6(*zeilen):
    return "ipv6 unicast-routing\n" + "\n".join(zeilen) + "\n"


def port(name, *zeilen):
    return f"interface {G}{name}\n" + "".join(f" {z}\n" for z in zeilen)


# links: neue Kabel. extra: zusätzliche Startkonfiguration je Gerät. ohne: Geräte ohne Musterlösung.
AUSBAU = {
    "01": dict(links=[("R1", "0/1", "R2", "0/2")], extra={
        "R1": port("0/1", "ip address 10.0.12.5 255.255.255.252", "no shutdown"),
        "R2": port("0/2", "ip address 10.0.12.6 255.255.255.252", "no shutdown")}),
    "03": dict(quellen=("topology.yaml", "topology-iol.yaml")),
    "05": dict(links=[("SW1", "1/1", "SW2", "0/2"), ("SW1", "1/2", "SW2", "0/3"), ("SW1", "1/3", "SW2", "1/1")], extra={
        "SW1": "".join(port(p, "shutdown") for p in ("1/1", "1/2", "1/3")),
        "SW2": "".join(port(p, "shutdown") for p in ("0/2", "0/3", "1/1"))}),
    "06": dict(links=[("SW1", "0/3", "SW4", "0/3")], ohne=("SW5",), extra={
        "SW1": f"interface {G}0/3\n" + TRUNK + " spanning-tree guard root\n",
        "SW4": f"interface {G}0/3\n" + TRUNK}),
    "07": dict(),
    "10": dict(extra={
        "R1": v6(port("0/0", "ipv6 address 2001:DB8:10::1/64").rstrip(), port("0/1", "ipv6 address 2001:DB8:203::1/64").rstrip(),
                 port("0/2", "ipv6 address 2001:DB8:172::1/64").rstrip(), "ipv6 route ::/0 2001:DB8:203::2"),
        "ISP": v6("interface Loopback0", " ipv6 address 2001:DB8:8::8/128", port("0/0", "ipv6 address 2001:DB8:203::2/64").rstrip(),
                  "ipv6 route 2001:DB8:10::/64 2001:DB8:203::1", "ipv6 route 2001:DB8:172::/64 2001:DB8:203::1"),
        "PC1": v6(port("0/0", "ipv6 address 2001:DB8:10::11/64").rstrip(), "ipv6 route ::/0 2001:DB8:10::1"),
        "PC2": v6(port("0/0", "ipv6 address 2001:DB8:10::12/64").rstrip(), "ipv6 route ::/0 2001:DB8:10::1"),
        "SRV": v6(port("0/0", "ipv6 address 2001:DB8:172::10/64").rstrip(), "ipv6 route ::/0 2001:DB8:172::1",
                  "line vty 0 4", " login", " password cisco", " transport input telnet")}),
}


class Text(str):
    pass


yaml.add_representer(Text, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", str(v), style="|"))


def lies(pfad):
    with open(pfad, encoding="utf-8") as f:
        return f.read()


def ordner(num):
    treffer = [p for p in glob.glob(os.path.join(CML, f"{num}-*")) if os.path.exists(os.path.join(p, "AUSBAU.md"))]
    assert len(treffer) == 1, f"Lab {num}: AUSBAU.md fehlt oder ist nicht eindeutig"
    return treffer[0]


def guide(text, datei="AUSBAU.md"):
    text = re.sub(r"<details>.*?</details>\n*", "", text, flags=re.S)
    text = re.sub(r"\n\[Lösung\]\(.*", f"\nGestufte Hinweise stehen in `{datei}`, die Lösung in `solutions/{datei}`.\n", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return "\n".join(z.rstrip() for z in text.splitlines()).strip() + "\n"


def baue(num, quelle):
    plan, pfad = AUSBAU[num], ordner(num)
    doc = yaml.safe_load(lies(os.path.join(pfad, quelle)))
    knoten = {n["label"]: n for n in doc["nodes"]}
    for name, n in knoten.items():
        cfg = n.get("configuration")
        if cfg is None:
            continue
        loesung = os.path.join(pfad, "solutions", f"{name}.cfg")
        teile = [cfg]
        if os.path.exists(loesung) and name not in plan.get("ohne", ()):
            teile.append(lies(loesung))
        teile.append(plan.get("extra", {}).get(name, ""))
        zeilen = [z.rstrip() for t in teile for z in t.splitlines()]
        n["configuration"] = Text("\n".join(z for z in zeilen if z and z != "!") + "\n")
    belegt = {(l[f"n{k}"], l[f"i{k}"]) for l in doc["links"] for k in (1, 2)}
    for a, pa, b, pb in plan.get("links", ()):
        enden = []
        for name, p in ((a, pa), (b, pb)):
            iface = next(i["id"] for i in knoten[name]["interfaces"] if i["label"] == G + p)
            ende = (knoten[name]["id"], iface)
            assert ende not in belegt, f"Lab {num}: {name} {p} ist schon verkabelt"
            belegt.add(ende)
            enden.append(ende)
        doc["links"].append({"id": f"l{len(doc['links'])}", "n1": enden[0][0], "n2": enden[1][0], "i1": enden[0][1],
                             "i2": enden[1][1], "label": f"{a}-{G}{pa}<->{b}-{G}{pb}"})
    text = lies(os.path.join(pfad, "AUSBAU.md"))
    doc["lab"]["title"] = re.sub(r"^# ", "", text.splitlines()[0]).replace(" · Teil D – ", " – ")
    doc["lab"]["description"] = "Teil D: Startstand mit fertigem Teil A. Aufgaben im Guide und in AUSBAU.md."
    doc["lab"]["notes"] = Text(guide(text))
    doc["annotations"] = []
    ziel = os.path.join(pfad, quelle.replace("topology", "topology-ausbau"))
    return ziel, yaml.dump(doc, sort_keys=False, allow_unicode=True, width=10000)


def baue_grundlagen(quelle):
    pfad = ordner("03")
    doc = yaml.safe_load(lies(os.path.join(pfad, quelle)))
    doc["nodes"] = [n for n in doc["nodes"] if n["label"] != "R4"]
    ids = {n["id"] for n in doc["nodes"]}
    doc["links"] = [l for l in doc["links"] if l["n1"] in ids and l["n2"] in ids]
    for n in doc["nodes"]:
        cfg = re.sub(r"interface Loopback10\n .*\n|ip route .*\n", "", n["configuration"])
        n["configuration"] = Text(re.sub(r"interface \S+0/1\n(?: .*\n)+", "", cfg) if n["label"] != "R1" else cfg)
    text = lies(os.path.join(pfad, "GRUNDLAGEN.md"))
    doc["lab"]["title"] = re.sub(r"^# ", "", text.splitlines()[0])
    doc["lab"]["description"] = "Einstieg vor Teil A: Sitzung, Passwort, Peer-Group. Aufgaben im Guide und in GRUNDLAGEN.md."
    doc["lab"]["notes"] = Text(guide(text, "GRUNDLAGEN.md"))
    doc["annotations"] = []
    ziel = os.path.join(pfad, quelle.replace("topology", "topology-grundlagen"))
    return ziel, yaml.dump(doc, sort_keys=False, allow_unicode=True, width=10000)


def alle():
    for quelle in ("topology.yaml", "topology-iol.yaml"):
        yield baue_grundlagen(quelle)
    for num, plan in AUSBAU.items():
        for quelle in plan.get("quellen", ("topology.yaml",)):
            yield baue(num, quelle)


def main():
    veraltet = []
    for ziel, inhalt in alle():
        if "--check" in sys.argv:
            if not os.path.exists(ziel) or lies(ziel) != inhalt:
                veraltet.append(ziel)
            continue
        with open(ziel, "w", encoding="utf-8", newline="\n") as f:
            f.write(inhalt)
        print(os.path.relpath(ziel, CML))
    if veraltet:
        raise SystemExit("Nicht aktuell: " + ", ".join(veraltet))


if __name__ == "__main__":
    main()
