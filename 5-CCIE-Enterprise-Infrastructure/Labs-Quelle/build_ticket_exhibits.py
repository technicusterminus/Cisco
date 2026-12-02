"""Refresh the embedded offline show-command samples from isolated lab faults."""
import importlib
import json
import re
from pathlib import Path

from lablib import full_config


# Each ticket pairs local evidence with two observations from the same fault scenario.
# Two fields select a configuration section; three provide a modeled operational excerpt.
CONTROLS = {'C1-1': (('ISP1',
           'show ip bgp 198.51.100.0',
           'BGP routing table entry for 198.51.100.0/24\n  65001\n    10.0.11.2'),
          ('HQ', 'router bgp 65001')),
 'C1-2': (('HQ', 'router bgp 65001'),
          ('HQ',
           'show ip bgp summary',
           'Neighbor       AS      State/PfxRcd\n10.0.12.1      64502   Active')),
 'C1-3': (('NET',
           'show ip bgp 198.51.100.0',
           'BGP routing table entry for 198.51.100.0/24\n  64501 65001\n    10.0.31.1'),
          ('ISP2', 'router bgp 64502')),
 'C1-4': (('HQ', 'show ip bgp 0.0.0.0', '% Network not in table'), ('HQ', 'router bgp 65001')),
 'C1-5': (('HQ', 'route-map ISP1-DEFAULT permit 10'),
          ('HQ',
           'show ip bgp 192.0.2.0',
           'BGP routing table entry for 192.0.2.0/24\n  64502 64600\n    10.0.12.1')),
 'C2-1': (('R3', 'interface GigabitEthernet0/1'), ('R2', 'interface GigabitEthernet0/0')),
 'C2-2': (('R3', 'interface Loopback0'), ('R3', 'ip msdp')),
 'C2-3': (('R2', 'interface Loopback1'), ('R3', 'interface Loopback1')),
 'C2-4': (('R3',
           'show ip rpf 10.1.1.10',
           'RPF information for 10.1.1.10\n  RPF interface: GigabitEthernet0/0\n  RPF neighbor: 10.0.13.1'),
          ('R3', 'show ip pim interface', 'Address      Interface             Ver/Mode\n10.0.23.2    GigabitEthernet0/1    v2/S\n10.3.3.1     GigabitEthernet0/2    v2/S\n10.255.255.255 Loopback1           v2/S')),
 'C2-5': (('RCV', 'interface GigabitEthernet0/0'),
          ('R3',
           'show ip igmp interface GigabitEthernet0/2',
           'GigabitEthernet0/2 is up, line protocol is up\n'
           '  Current IGMP host version is 2\n'
           '  Current IGMP router version is 2')),
 'C3-1': (('R2',
           'show ip ospf interface GigabitEthernet0/1',
           'GigabitEthernet0/1 is up, line protocol is up\n'
           '  Internet Address 10.0.25.1/30, Area 3\n'
           '  Process ID 1, Router ID 2.2.2.2, Network Type BROADCAST'),
          ('R5',
           'show ip ospf interface GigabitEthernet0/0',
           'GigabitEthernet0/0 is up, line protocol is up\n'
           '  Internet Address 10.0.25.2/30, Area 3\n'
           '  Process ID 1, Router ID 5.5.5.5, Network Type POINT_TO_POINT')),
 'C3-2': (('R5', 'show ip route 0.0.0.0', '% Network not in table'), ('R1', 'router ospf 1')),
 'C3-3': (('R2', 'ip prefix-list NO-TEST'),
          ('R5',
           'show ip route 10.1.99.0',
           'Routing entry for 10.1.99.0/24\n  Known via "ospf 1", type inter area')),
 'C3-4': (('R1', 'router ospf 1'), ('R3', 'interface GigabitEthernet0/0')),
 'C3-5': (('R4', 'interface Loopback1'), ('R4', 'interface Loopback2')),
 'C4-1': (('CEA1',
           'show ip route connected | include Loopback1',
           'C    10.100.1.0/24 is directly connected, Loopback1\n'
           'L    10.100.1.1/32 is directly connected, Loopback1'),
          ('CEA1', 'show ip route 10.100.0.0 255.255.0.0', '% Network not in table')),
 'C4-2': (('CEA2', 'router bgp 65100'),
          ('PE2',
           'show bgp vpnv4 unicast vrf A 10.100.1.0',
           'BGP routing table entry for 64500:100:10.100.1.0/24\n  65100\n    10.255.0.1')),
 'C4-3': (('PE1', 'vrf definition A'), ('PE2', 'vrf definition SHARED')),
 'C4-4': (('PE2', 'vrf definition SHARED'), ('PE2', 'vrf definition A')),
 'C4-5': (('PE1', 'vrf definition B'), ('PE1', 'interface Loopback10')),
 'C5-1': (('HUB', 'crypto ikev2 proposal PROP'), ('S1', 'crypto ikev2 policy POL')),
 'C5-2': (('HUB', 'crypto ikev2 keyring KR'), ('S2', 'crypto ikev2 profile IKEV2-DMVPN')),
 'C5-3': (('S1', 'interface Tunnel0'), ('S2', 'interface Tunnel0')),
 'C5-4': (('S1', 'interface Tunnel0'), ('S2', 'interface Tunnel0')),
 'C5-5': (('HUB', 'interface Tunnel0'), ('S2', 'interface Tunnel0')),
 'C6-1': (('R1', 'router eigrp CCIE'),
          ('R2',
           'show ip protocols | include Metric weight',
           '  Metric weight K1=1, K2=1, K3=1, K4=0, K5=0, K6=0')),
 'C6-2': (('R1', 'router eigrp CCIE'), ('R4', 'router eigrp CCIE')),
 'C6-3': (('R4', 'interface Loopback2'), ('R4', 'interface Loopback1')),
 'C6-4': (('R1',
           'show ip eigrp topology 10.4.1.0/24',
           'P 10.4.1.0/24, 1 successors, FD is 19660800\n'
           '  via 10.0.12.2 (19660800/13107200), GigabitEthernet0/0\n'
           '  via 10.0.13.2 (26214400/13107200), GigabitEthernet0/1'),
          ('R1',
           'show ip route 10.4.1.0',
           'Routing entry for 10.4.1.0/24\n'
           '  Known via "eigrp 100"\n'
           '  Routing Descriptor Blocks:\n'
           '  * 10.0.12.2, via GigabitEthernet0/0')),
 'C6-5': (('R4', 'route-map LEAK-DEFAULT permit 10'),
          ('R4',
           'show ip route 0.0.0.0',
           'Routing entry for 0.0.0.0/0\n'
           '  Known via "eigrp 100", distance 170, type external\n'
           '  * 10.0.34.1, via GigabitEthernet0/1'))}


def sections(lines):
    blocks = {}
    for line in lines:
        if not line.strip() or line.strip() == "!":
            continue
        if not line.startswith(" "):
            header = line
            blocks.setdefault(header, [])
        else:
            blocks[header].append(line)
    return blocks


def exhibit(lines, scope):
    if scope.startswith("interface "):
        command = "show running-config " + scope
        output = [scope, *sections(lines)[scope]]
    elif scope.startswith(("router ", "vrf ", "crypto ", "route-map ")):
        command = "show running-config | section ^" + scope + "$"
        output = [scope, *sections(lines)[scope]]
    else:
        command = "show running-config | include ^" + scope
        output = [line for line in lines if line.startswith(scope)]
    return {"cmd": command, "out": "\n".join(output)}


def make_sample(lab, fault, ticket):
    node = next(n for n in lab["nodes"] if n["name"] == fault["node"])
    good = full_config(node, True)
    bad = full_config(node, True, [fault])
    before, after = sections(good), sections(bad)
    changed = next(key for key in before if before[key] != after.get(key))
    if changed.startswith("ip "):
        changed = " ".join(changed.split()[:2])
    primary = exhibit(bad, changed)
    assert primary != exhibit(good, changed)
    samples = [dict(primary, dev=node["name"], kind="Konfigurationsauszug")]
    nodes = {n["name"]: n for n in lab["nodes"]}
    for device, scope, *output in CONTROLS[ticket]:
        if output:
            assert device in nodes and scope.startswith("show ")
            sample = {"cmd": scope, "out": output[0], "kind": "Modellierter Betriebszustand"}
        else:
            lines = full_config(nodes[device], True, [fault])
            sample = exhibit(lines, scope)
            assert sample["out"]
            sample["kind"] = "Konfigurationsauszug"
        samples.append(dict(sample, dev=device))
    assert len({(item["dev"], item["cmd"]) for item in samples}) == 3
    return samples


def main():
    samples = {}
    for number in range(1, 7):
        lab = importlib.import_module(f"lab_c{number}").LAB
        for index, fault in enumerate(lab["faults"], 1):
            ticket = f"C{number}-{index}"
            samples[ticket] = make_sample(lab, fault, ticket)
    page = Path(__file__).resolve().parents[1] / "Trainer" / "ticket-trainer.html"
    source = page.read_text(encoding="utf-8")
    data = json.dumps(samples, ensure_ascii=False, indent=2)
    source, count = re.subn(r"/\* exhibits:start \*/.*?/\* exhibits:end \*/",
                            lambda _: "/* exhibits:start */\nconst samples = " + data + ";\n/* exhibits:end */",
                            source, flags=re.S)
    assert count == 1
    page.write_text(source, encoding="utf-8")


if __name__ == "__main__":
    main()
