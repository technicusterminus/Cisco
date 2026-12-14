"""Generate the isolated CML management stations. Run from any directory with PyYAML."""
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
LABS = HERE.parent / 'CML-Labs'
BASE = next(LABS.glob('19-*/topology-repair.yaml'))
ROUTER = """hostname CSR1
no ip domain lookup
username admin privilege 15 secret Lab#2026!
ip domain name lab.local
aaa new-model
aaa authentication login default local
aaa authorization exec default local
line con 0
 exec-timeout 0 0
 logging synchronous
 exit
line vty 0 4
 transport input ssh
 exit
interface GigabitEthernet1
 ip address 192.0.2.1 255.255.255.252
 no shutdown
 exit
interface Loopback38
 description BLUE
 ip address 10.38.0.1 255.255.255.255
 exit
interface Loopback39
 description GREEN
 ip address 10.39.0.1 255.255.255.255
 exit
"""
SNMP = """snmp-server group OBS v3 auth read LAB
snmp-server view LAB iso included
snmp-server user observer OBS v3 auth sha Monitor38
"""
NET = """netconf-yang
"""
for num, slug, title, config in [
    (38, 'SNMPv3', 'SNMPv3 · Monitoring', SNMP),
    (39, 'NETCONF', 'NETCONF · YANG', NET)
]:
    folder = LABS / f'{num}-{slug}'
    folder.mkdir(exist_ok=True)
    topology = yaml.safe_load(BASE.read_text(encoding='utf8'))
    topology['nodes'] = topology['nodes'][:2]
    client, router = topology['nodes']
    router['configuration'][0]['content'] = ROUTER + config
    client['label'] = 'OPS'
    client['x'], router['x'] = 110, 490
    cloud = client['configuration'][0]
    data = yaml.safe_load(cloud['content'])
    data['hostname'] = 'ops'
    script = HERE / f'ops{num}.py'
    data['write_files'] = [dict(path='/opt/lab.py', permissions='0644',
                                content=script.read_text(encoding='utf8'))]
    class CloudDumper(yaml.SafeDumper):
        pass
    def literal(dumper, value):
        return dumper.represent_scalar('tag:yaml.org,2002:str', value,
                                       style='|' if '\n' in value else None)
    CloudDumper.add_representer(str, literal)
    def dump(obj):
        return yaml.dump(obj, Dumper=CloudDumper, width=120, allow_unicode=True, sort_keys=False)
    cloud['content'] = '#cloud-config\n' + dump(data)
    topology['links'] = topology['links'][:1]
    topology['links'][0]['label'] = 'OPS-ens2<->CSR1-GigabitEthernet1'
    guide = folder / 'README.md'
    topology['lab'].update(title=f'Lab {num} – {title}', description='OPS ↔ CSR1 · 192.0.2.0/30',
                           notes=guide.read_text(encoding='utf8'))
    a = topology['annotations'] = topology['annotations'][:9]
    a[0]['x2'] = 625
    for element, label in zip(a[1:5]+[a[6],a[8]], [
        'ENCOR   /   15 min', title, 'OPS   •   cisco / cisco     →     ping -c 3 192.0.2.1',
        'CSR1   •   README / Notes     →     OPS   •   python3 /opt/lab.py',
        'OPS  .2', 'CSR1  .1']):
        element['text_content'] = label
    for elem, offset in zip(a[5:9], [60,60,190,190]):
        elem['x1'] += offset
    (folder / 'topology.yaml').write_text(dump(topology), encoding='utf8')
