"""Emit one isolated CML import per seeded incident. No answer key in the export."""
from dataclasses import dataclass
from ipaddress import IPv4Interface
from pathlib import Path
import re
import textwrap

import incident_cml_campus
import incident_cml_flow
import incident_cml_routing
import incident_cml_security
import sprint_incident
from sprint_cml import caption, panel
from sprint_incident_model import Incident

ROOT = Path(__file__).resolve().parents[1] / "CML-Labs" / "Fehlersuche"
SEEDS = {"T01": 99501, "T02": 99708, "T03": 99503, "T04": 99504, "T05": 99732}
MODULES = {"T01": incident_cml_routing, "T02": incident_cml_campus, "T03": incident_cml_security,
           "T04": incident_cml_routing, "T05": incident_cml_flow}
SWITCHES = {"FAB", "HUB", "LINE"}
WARN = "Nur in diesem isolierten Übungslab prüfen. Keine externen Verbindungen ergänzen."
PHYSICAL = {
    "T01": "Probe · LAN-to-LAN traffic and recovery after a temporary transit outage.",
    "T02": "Probe · Management and production traffic with individual bundle members offline.",
    "T03": "Probe · Fresh TCP and UDP exchanges, unauthorized contacts and ACL counter changes.",
    "T04": "Probe · Check both directions again with each provider separately isolated.",
    "T05": "Probe · APP must receive UDP/6000. Both collectors must decode records from both exporters.",
}


def mapped(text):
    # IOSvL2 groups four ports per slot. The offline handoff Gi0/8 is Gi1/0 here.
    return text.replace("GigabitEthernet0/8", "GigabitEthernet1/0").replace("Gi0/8", "Gi1/0")


def ios(key, host, text):
    """Expand platform defaults only. Preserve the faults in the selected input."""
    result = []
    switch = key == "T02" and host in SWITCHES
    for line in mapped(text).splitlines():
        if line.startswith("hostname "):
            result.extend([line, "no ip domain-lookup", "service timestamps log datetime msec",
                           "line con 0", " exec-timeout 0 0", " logging synchronous", " exit"])
            if switch:
                result.extend(["vtp mode transparent", "spanning-tree mode rapid-pvst"])
                if host != "HUB":
                    result.append("no ip routing")
        elif line.startswith("interface "):
            result.extend([line, " no shutdown"])
        elif key == "T03" and line == " 90 deny ip any any":
            # Make the original order survive images which renumber on reload.
            result.append(" 30 deny ip any any" if host in ("WEST", "EAST") else " 20 deny ip any any")
        elif line == " switchport mode trunk":
            result.extend([" switchport trunk encapsulation dot1q", line])
        elif line.startswith("router bgp "):
            result.extend([line, " timers bgp 5 15"])
        elif line == " export-protocol netflow-v9":
            result.extend([line, " template data timeout 1"])
        elif line == " cache timeout inactive 15":
            result.append(" cache timeout inactive 5")
        else:
            result.append(line)
    return "\n".join(result) + "\n"


def ubuntu(name, setup):
    import yaml
    addr, gateway, script = setup
    unit = """[Unit]
Description=Isolated ENCOR lab endpoint
After=network-online.target
Wants=network-online.target
[Service]
ExecStart=/usr/bin/python3 /opt/probe.py serve
Restart=on-failure
RestartSec=3
[Install]
WantedBy=multi-user.target
"""
    data = {"hostname": name.lower(), "manage_etc_hosts": True,
            "system_info": {"default_user": {"name": "cisco"}}, "users": ["default"],
            "password": "cisco", "chpasswd": {"expire": False}, "ssh_pwauth": False,
            "write_files": [{"path": "/opt/probe.py", "permissions": "0644", "content": script},
                            {"path": "/etc/systemd/system/encor-probe.service", "content": unit}],
            "runcmd": [["systemctl", "daemon-reload"],
                       ["systemctl", "enable", "--now", "encor-probe.service"]]}
    network = {"version": 2, "ethernets": {"ens2": {"dhcp4": False, "addresses": [addr],
                                                    "routes": [{"to": "0.0.0.0/0", "via": gateway}]}}}
    return [{"name": "user-data", "content": "#cloud-config\n"+dump(data)},
            {"name": "network-config", "content": yaml.safe_dump(network, sort_keys=False)}]


def dump(data):
    import yaml

    class TextDumper(yaml.SafeDumper):
        pass
    TextDumper.add_representer(str, lambda d, value: d.represent_scalar(
        "tag:yaml.org,2002:str", value, style="|" if "\n" in value else None))
    return yaml.dump(data, Dumper=TextDumper, sort_keys=False, allow_unicode=True, width=5000)


def mission(case):
    return case.mission.replace("MILL cannot fetch its tool file from STORE.",
                                "MILL cannot reach the service IP on STORE (Loopback0).")


def notes(case, key, title):
    legend = mapped(case.topology).split("Probe labels identify")[0].split("One-way UDP test")[0].rstrip()
    legend = legend.replace(" Unbundled members are suspended.", "")
    rows = [title, "", mission(case), "", "```", legend, "```", "", PHYSICAL[key], "",
            "Diagnose first. Only repair the service, preserve unrelated settings.",
            "Console access only. Wait for convergence before assessment. " + WARN]
    if key in ("T01", "T04"):
        rows.append("PC-* nodes act as hosts. Keep their static default routes unchanged.")
    if key in ("T03", "T05"):
        rows.extend(["Ubuntu · cisco / cisco · cloud-init status --wait · systemctl is-active encor-probe",
                     "Use show ip access-lists for the active sequence numbers. IOS may renumber on boot.",
                     "Run from the ENCOR folder on your workstation to generate and measure traffic",
                     f"`python Labs-Quelle/incident_cml.py {key} --seed {title.split()[-1]} --messung`"])
    if key == "T05":
        rows.append("The listed permit numbers apply at handoff. If a number is occupied, resequence "
                    "or rebuild the list in order. The final deny may use any later number.")
    return "\n".join(rows)


def artwork(positions, guests, key, title, mission):
    """Keep instructions off links and colour by role, never by fault status."""
    left = min(x for x, _ in positions.values()) - 90
    right = max(x for x, _ in positions.values()) + 90
    width = max(880, right-left)
    left -= (width-(right-left)) // 2
    top = min(y for _, y in positions.values()) - 90
    rows = textwrap.wrap(" ".join(mission.split()), width=95)
    y = top - (104+len(rows)*20)
    panels = [panel(left, y, width, top-y, "#E4EFFAFF"),
              caption(left+18, y+14, title, 14),
              caption(left+18, y+46, "\n".join(rows), 11),
              caption(left+18, top-31, "Inventory & addressing in Lab Notes   /   "+PHYSICAL[key], 10)]
    for h, (x, yy) in positions.items():
        end = h in guests or h.startswith("PC-") or (key == "T02" and h in ("MILL", "STORE"))
        panels.append(panel(x-74, yy-46, 148, 105, "#14B8A621" if end else "#3B82F61E"))
    if key == "T02":
        panels.append(caption(208, 77, "Po12    /    Gi0/1 + Gi0/2 on both sides", 10))
    return panels


@dataclass
class Lab:
    key: str
    seed: int
    case: Incident
    title: str
    positions: dict
    links: list
    guests: dict
    start: dict
    target: dict

    def definition(self, name):
        if name in self.guests:
            return "ubuntu"
        return "iosvl2" if self.key == "T02" and name in SWITCHES else "iosv"

    def document(self):
        import lablib
        nodes, ports, wires = [], {}, []
        for i, (name, (x, y)) in enumerate(self.positions.items()):
            definition = self.definition(name)
            if name in self.guests:
                interfaces = [dict(id="i0", label="ens2", slot=0, type="physical")]
                config = ubuntu(name, self.guests[name])
            else:
                interfaces = lablib.interfaces("l2" if definition == "iosvl2" else "router")
                config = self.start[name]
            node_id = f"n{i}"
            nodes.append(dict(id=node_id, label=name, node_definition=definition, x=x, y=y,
                              tags=[], configuration=config, interfaces=interfaces))
            for port in interfaces:
                if port["type"] == "physical":
                    short = port["label"].replace("GigabitEthernet", "Gi")
                    ports[name, short] = node_id, port["id"]
        for i, (a, pa, b, pb) in enumerate(self.links):
            n1, i1 = ports.pop((a, pa))
            n2, i2 = ports.pop((b, pb))
            wires.append(dict(id=f"l{i}", n1=n1, i1=i1, n2=n2, i2=i2,
                              label=f"{a} {pa} — {b} {pb}"))
        lab = dict(title=self.title, description=mission(self.case),
                   notes=notes(self.case, self.key, self.title), version="0.2.0")
        return dict(lab=lab, nodes=nodes, links=wires,
                    annotations=artwork(self.positions, self.guests, self.key, self.title, mission(self.case)))

    def export(self, folder, *, publish=False):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / ("topology.yaml" if publish else f"sprint-{self.key}-{self.seed}.yaml")
        body = dump(self.document())
        if path.exists() and path.read_text(encoding="utf-8") == body:
            return path
        with path.open("w" if publish else "x", encoding="utf-8", newline="\n") as out:
            out.write(body)
        return path


def build(key, seed):
    case = sprint_incident.draw(key, seed)
    module = MODULES[key]
    positions, links, guests = module.layout(case)
    extra = module.endpoints(case) if module is incident_cml_routing else {}

    def configs(bad):
        raw = {host: views["show running-config"] for host, views in case.views(bad).items()}
        return {host: ios(key, host, text) for host, text in {**raw, **extra}.items()}

    title = f"ENCOR {key} - {seed}"
    lab = Lab(key, seed, case, title, positions, links, guests, configs(case.broken), configs(frozenset()))
    validate(lab)
    return lab


def validate(lab):
    """No disconnected hosts, accidental duplicate ports or mismatched L3 wires."""
    if set(lab.start) | set(lab.guests) != set(lab.positions) or lab.start.keys() & lab.guests.keys():
        raise ValueError("Geräteplan unvollständig")
    used, seen, addresses = set(), {next(iter(lab.positions))}, {}
    for h, cfg in lab.start.items():
        if not cfg.startswith("hostname "+h+"\n"):
            raise ValueError("Hostname passt nicht zum Gerät")
        for port, body in re.findall(r"^interface (\S+)\n((?: [^\n]+\n)+)", cfg, re.M):
            addr = re.search(r"^ ip address (\S+) (\S+)", body, re.M)
            if addr:
                addresses[h, port.replace("GigabitEthernet", "Gi")] = IPv4Interface("/".join(addr.groups()))
    for h, (addr, gw, _) in lab.guests.items():
        addresses[h, "ens2"] = a = IPv4Interface(addr)
        if IPv4Interface(gw).ip not in a.network:
            raise ValueError("Gast ohne erreichbares Gateway")
    if len({a.ip for a in addresses.values()}) != len(addresses):
        raise ValueError("Doppelte IP-Adresse")
    for a, pa, b, pb in lab.links:
        if a == b or (a, pa) in used or (b, pb) in used:
            raise ValueError("Unzulässige Portbelegung")
        used.update(((a, pa), (b, pb)))
        left, right = addresses.get((a, pa)), addresses.get((b, pb))
        if left and right and left.network != right.network:
            raise ValueError(f"{a} und {b} haben unterschiedliche Linknetze")
        for h, p in ((a, pa), (b, pb)):
            if h not in lab.guests and "\ninterface "+p.replace("Gi", "GigabitEthernet")+"\n" not in lab.start[h]:
                raise ValueError(f"{h} {p} fehlt in der Startkonfiguration")
    for _ in lab.positions:
        for a, _, b, _ in lab.links:
            if a in seen or b in seen:
                seen.update((a, b))
    if seen != set(lab.positions):
        raise ValueError("Topologie nicht zusammenhängend")


if __name__ == "__main__":
    for ticket, start in SEEDS.items():
        print(build(ticket, start).export(ROOT / ticket, publish=True))
