"""Erzeuge die isolierte Controller-Übung mit Python 3 und PyYAML."""
from pathlib import Path
from textwrap import indent

import yaml

ROOT = Path(__file__).resolve().parent


class Dumper(yaml.SafeDumper):
    pass


def literal(dumper, value):
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


Dumper.add_representer(str, literal)


def cloud(name):
    user = f"""#cloud-config
hostname: {name}
system_info:
  default_user:
    name: cisco
users: [default]
password: cisco
chpasswd:
  expire: false
"""
    if name == "client":
        return user
    user += "write_files:\n"
    files = {f: (ROOT / f).read_text(encoding="utf8") for f in ("server.py", "index.html")}
    files["start.py"] = """from server import Handler, ThreadingHTTPServer
with ThreadingHTTPServer(("192.0.2.1", 8021), Handler) as http:
    http.serve_forever()
"""
    files["controller-lab.service"] = """[Unit]
Description=ENCOR isolated API exercise
After=network-online.target
Wants=network-online.target
[Service]
DynamicUser=yes
ExecStart=/usr/bin/python3 -B /opt/controller/start.py
Restart=on-failure
RestartSec=5
[Install]
WantedBy=multi-user.target
"""
    for filename, text in files.items():
        directory = "/etc/systemd/system" if filename.endswith(".service") else "/opt/controller"
        user += f"  - path: {directory}/{filename}\n    content: |\n" + indent(text.rstrip(), "      ") + "\n"
    return user + """runcmd:
  - systemctl daemon-reload
  - systemctl enable --now controller-lab
"""


def topology():
    nodes = []
    for idx, name in enumerate(("controller", "client")):
        net = f"""version: 2
ethernets:
  ens2:
    dhcp4: false
    addresses: [192.0.2.{idx + 1}/30]
"""
        nodes.append(dict(id=f"n{idx}", label=name.upper(), node_definition="ubuntu",
                          x=100 + 400 * idx, y=150, tags=[],
                          interfaces=[dict(id="i0", label="ens2", slot=0, type="physical")],
                          configuration=[dict(name="user-data", content=cloud(name)),
                                         dict(name="network-config", content=net)]))
    notes = """Simulierte Controller-APIs. Isoliertes Netz, keine externen Verbindungen.
Ubuntu auf beiden Seiten mit cisco / cisco. Warte auf cloud-init status --wait.
Auf CLIENT zuerst ping -c 3 192.0.2.1, dann curl -i http://192.0.2.1:8021/dataservice/device
Vergleiche beide deviceId-Abfragen aus dem README. Ordne bei der zweiten Übung HTTP-Code, Task-Ergebnis und Gerätezustand getrennt ein.
"""
    return dict(lab=dict(title="20B und 21B · Controller-APIs", version="0.3.0",
                         description=notes.splitlines()[0], notes=notes),
                nodes=nodes, links=[dict(id="l0", n1="n0", i1="i0", n2="n1", i2="i0")],
                annotations=[])


if __name__ == "__main__":
    with (ROOT / "topology.yaml").open("w", encoding="utf8", newline="\n") as target:
        yaml.dump(topology(), target, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=150)
