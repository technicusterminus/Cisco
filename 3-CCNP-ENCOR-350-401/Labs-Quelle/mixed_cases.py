"""Unknown CML cases with console grading."""
import argparse
from ipaddress import IPv4Address
from itertools import combinations
import policy_checks as policy
import traffic_checks as traffic
import os
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "CML-Labs"
SLUG = {37:"37-Verteiler", 44:"44-Zweigstelle", 45:"45-Partnernetz",
        46:"46-Aussenstelle", 47:"47-Migration", 48:"48-Betriebsuebergabe"}
RUN = "show running-config"
HEADER = """hostname {name}
no ip {domain}
line con 0
 exec-timeout 0 0
 logging synchronous
exit
"""
PORT = """interface {}
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 switchport nonegotiate
{} no shutdown
"""
PORTS = ["Port-channel1","GigabitEthernet0/0","GigabitEthernet0/1"]


def switches():
    base = "spanning-tree mode rapid-pvst\nvtp mode transparent\nvlan 10\nvlan 20\nvlan 30\n"
    base += "".join(PORT.format(p," channel-group 1 mode on\n" if i else "") for i,p in enumerate(PORTS))
    return {f"SW{i}":base + "".join(
        f"interface Vlan{v}\n ip address 10.37.{v}.{i} 255.255.255.0\n no shutdown\n"
        for v in (10,20)) for i in (1,2)}


def changes(n):
    """Four independent edits, with stable IDs for the original three tickets."""
    if n == 48:
        first, second, third = router_changes(n)
        groups = [[x] for x in first + second]
        legacy = [first, second, third]
    else:
        legacy = initial_changes(n)
        extra = {
            37: [("SW2", "interface "+port, " switchport trunk allowed vlan 10,20",
                  " switchport trunk allowed vlan 10") for port in PORTS],
            44: [("R1", "interface Loopback1", " ip ospf 1 area 0", "")],
            45: [("R2", "router bgp 65002", " neighbor 10.23.0.3 remote-as 65003",
                  " neighbor 10.23.0.3 remote-as 65023")],
            46: [("R1", "", "ip route 10.23.0.3 255.255.255.255 10.12.0.2", "")],
            47: [("R3", "interface Loopback3", " ipv6 ospf 1 area 0", "")],
        }
        groups = legacy + [extra[n]]
    variants = list(legacy)
    for count in range(1, len(groups)+1):
        for subset in combinations(groups, count):
            edits = [edit for group in subset for edit in group]
            if not any(set(edits) == set(v) for v in variants):
                variants.append(edits)
    return variants


def initial_changes(n):
    if n == 37:
        def ports(s, old, new):
            return [(s, "interface "+i, old, new) for i in PORTS]
        return [ports("SW2"," switchport nonegotiate",""),
                [("SW1","interface GigabitEthernet0/1"," no shutdown"," shutdown")],
                ports("SW1"," switchport trunk allowed vlan 10,20"," switchport trunk allowed vlan 20")]
    return router_changes(n)


def fixes(n, variant):
    result = {}
    if variant:
        for host, ctx, old, new in changes(n)[variant-1]:
            cmds = result.setdefault(host, [])
            if ctx:
                cmds.append(ctx)
            if new and not new.strip().startswith("no ") and n != 37:
                cmds.append("no " + new.strip())
            if old:
                cmds.append(old.strip())
            if ctx:
                cmds.append("exit")
    return result


def topology(n, variant):
    configs = switches() if n == 37 else routers(n)
    if variant:
        for host, ctx, old, new in changes(n)[variant-1]:
            cfg = configs[host]
            k = cfg.index(ctx + "\n") if ctx else 0
            assert old + "\n" in cfg[k:], (host, ctx, old)
            configs[host] = cfg[:k] + cfg[k:].replace(old+"\n",new+"\n" if new else "",1)
    nodes, links, annotations = [], [], []
    for j,(host,cfg) in enumerate(configs.items()):
        x = 300*j
        kinds = ["GigabitEthernet%d/%d"%(i//4,i%4) for i in range(16)] if n==37 else ["Ethernet0/%d"%i for i in range(4)]
        base = 0 if n == 37 else 1
        interfaces = [] if not base else [dict(id="i0",label="Loopback0",type="loopback")]
        interfaces += [dict(id="i"+str(i+base), label=l, type="physical", slot=i) for i,l in enumerate(kinds)]
        header = HEADER.format(name=host, domain="domain-lookup" if n == 37 else "domain lookup")
        nodes.append(dict(id=f"n{j}",label=host,node_definition="iosvl2" if n==37 else "iol-xe",
                          configuration=header+cfg, x=x, y=0,tags=[],interfaces=interfaces))
        style = dict(border_style="", rotation=0)
        annotations.append(dict(type="rectangle",x1=x-95,y1=-110,x2=190,y2=190,
                                color=["#2563EB24","#0D948824","#D9770624"][j],border_color="#475569FF",
                                border_radius=15, thickness=2,z_index=0,**style))
        title = (["A · Distribution", "B · Distribution"] if n==37 else
                 ["A · Client","B · Transit","C · Service"])[j]
        annotations.append(dict(type="text",x1=x-82,y1=-94,text_content=title,color="#1E293BFF",
                                border_color="#00000000",thickness=1,text_bold=True,text_italic=False,
                                text_font="sans-serif",text_size=12,text_unit="pt",z_index=1,**style))
    for i,(a,b,c,d) in enumerate([(0,0,1,0),(0,1,1,1)] if n==37 else [(0,1,1,1),(1,2,2,1)]):
        links.append(dict(id=f"l{i}",n1=f"n{a}",i1=f"i{b}",n2=f"n{c}",i2=f"i{d}",label=f"Link {i+1}"))
    lab = dict(title="ENCOR "+SLUG[n],description="Blind ticket · 15 min",
               notes=readme(n),version="0.2.0")
    return dict(lab=lab,nodes=nodes, links=links, annotations=annotations)


def save(doc, path):
    import yaml
    class Dumper(yaml.SafeDumper):
        pass
    Dumper.add_representer(str, lambda d,s: d.represent_scalar("tag:yaml.org,2002:str",s,style="|" if "\n" in s else None))
    path.write_text(yaml.dump(doc,Dumper=Dumper,sort_keys=False,allow_unicode=True,width=160),encoding="utf-8")


def build(n):
    folder = ROOT/SLUG[n]
    folder.mkdir(exist_ok=True)
    save(topology(n,1),folder/"topology.yaml")
    (folder/"README.md").write_text(readme(n),encoding="utf-8")


TASK = {37:(
"""SW1 und SW2 verbinden zwei Verteiler. Prüfe zuerst auf SW1 mit 'show etherchannel summary', welche Ports wirklich gebündelt sind. (P) bedeutet gebündelt. Vergleiche beide Seiten mit 'show interfaces gi0/0 switchport' und 'show interfaces trunk'.

Gi0/0 und Gi0/1 gehören auf beiden Seiten statisch zu Po1 (kein LACP oder PAgP). Alle drei Schnittstellen tragen ausschließlich VLAN 10 und 20 als feste dot1q-Trunks ohne DTP. VLAN 30 bleibt lokal. Beide VLAN-Interfaces von SW1 (10.37.10.1 und 10.37.20.1) erreichen jeweils die .2 auf SW2. Ein Ping allein sagt nichts über den zweiten Link oder DTP aus.""",
"""Start on SW1 with 'show etherchannel summary'. (P) means bundled. Compare 'show interfaces gi0/0 switchport' and 'show interfaces trunk' on both sides. Require a static Po1 with Gi0/0 and Gi0/1, fixed dot1q trunks carrying only VLANs 10 and 20, DTP disabled throughout. Keep VLAN 30 local. Verify that both SW1 SVIs (10.37.10.1 and 10.37.20.1) reach their .2 peers on SW2. A ping cannot prove redundancy or DTP state.""")}


def readme(n):
    de,en = TASK[n]
    if n == 37:
        de += """

**IOSvL2-Startcheck vor der Bewertung** · Prüfe 'show vlan brief' und 'show ip interface brief' auf beiden Seiten. Sind VLAN 10 und 20 aktiv und laut 'show interfaces trunk' auf Po1 bereits forwarding, aber ein SVI bleibt down/down, aktualisiere nur dieses SVI mit 'configure terminal', 'interface Vlan10' bzw. 'interface Vlan20', 'shutdown', 'no shutdown', 'end'. Warte auf up/up. Das virtuelle Image kann den ersten Zustandswechsel verpassen. Sende je einen Aufwärm-Ping für ARP vor der Erfassung."""
        en += """

**IOSvL2 preflight** · Check 'show vlan brief' and 'show ip interface brief' on both sides. If VLANs are active and forwarding on Po1 but an SVI stays down/down, enter 'configure terminal', select the affected 'interface Vlan10' or 'interface Vlan20', issue 'shutdown', 'no shutdown' and 'end'. Wait for up/up. Warm up ARP with one ping per destination before grading."""
    else:
        de += """

Warte nach dem Start aller Router mindestens 90 Sekunden. Prüfe vor der Messung auch den Rückweg. Sende einen Aufwärm-Ping je Ziel. Ein Timeout allein belegt keine Filterwirkung."""
        en += """

Allow at least 90 seconds after all routers boot. Check the return path and warm up ARP or ND before grading. A timeout alone cannot prove filtering."""
    if n in (44, 48):
        de += "\n\nNach erfolgreicher Grundprüfung fordert das Programm frische Pings von R1 und die ACL-Zähler von R2 an. Nur beim gesperrten Ziel darf der Deny-Zähler steigen."
        en += "\n\nAfter the initial checks, follow the prompts for fresh R1 pings and R2 ACL counters. Only the blocked destination should increment the deny counter."
    return f"""# ENCOR {SLUG[n]} · 15 min

Importiere 'topology.yaml' als neues Lab, starte alle Knoten und warte auf die Konvergenz. Öffne die Konsole und wechsle mit 'enable' zu '#'. Starte jetzt die Uhr. Ein Ticket kann unbegründet sein. Notiere vor jeder Änderung Hypothese, Befund und Gegenprobe. Behalte Verkabelung, Adressen und Gerätenamen bei. Ändere nur, was du belegen kannst.

{de}

## English

Import 'topology.yaml' into a new lab, start all nodes and wait for convergence. Open the console and use 'enable' for privileged mode. Start your timer. There may be no fault. Record hypothesis, evidence and a countercheck before changing anything. Preserve cabling, addresses and hostnames.

{en}

## Automatische Auswertung · Automatic grading

Im Lab-Ordner mit Python 3.10+ ausführen. Nach Änderungen abwarten, bis Routing und Messungen stabil sind. Wiederhole die Pingprobe nach der ersten ARP-Auflösung. Run from this lab directory. Allow convergence and repeat pings after initial ARP resolution.

'''text
python ../../Labs-Quelle/mixed_cases.py {n} grade
'''

Kopiere je Gerät den angezeigten Befehlsblock in die CML-Konsole. Füge den vollständigen Mitschnitt samt Befehlen und Prompts in das Programm ein. Schließe jedes Gerät mit einer eigenen Zeile 'DONE' ab. Nur vollständige Punktzahl besteht. Bei fehlenden Messwerten die Erfassung wiederholen.

For each node, run the displayed commands in CML. Paste the complete console transcript including commands and prompts into the grader and enter 'DONE' on a new line. Repeat incomplete captures. All checks must pass.

Neue Runde mit PyYAML ('python -m pip install pyyaml'). Importiere die erzeugte Datei in ein frisches Lab. Aus vier Störungen entstehen 16 Ausgangslagen einschließlich eines intakten Kontrollfalls. Prüfe nach jedem Eingriff erneut den Hinweg, den Rückweg und die Gegenprobe. Ein Fehler kann den nächsten verdecken.

New round with 16 possible starting states including a healthy control. Import the generated file separately. Recheck both directions after each change. One fault can hide another.

'''text
python ../../Labs-Quelle/mixed_cases.py {n} new
'''
""".replace("'",chr(96))


def routers(n):
    cfg = {}
    for i in (1,2,3):
        lines = []
        if n == 47:
            lines += ["ipv6 unicast-routing", "ipv6 router ospf 1", f" router-id {i}.{i}.{i}.{i}", "exit"]
        if n in (44,48) or (n==46 and i!=2):
            lines += ["router ospf 1", f" router-id {i}.{i}.{i}.{i}", "exit"]
        for port,subnet in {1:[(0,12)],2:[(0,12),(1,23)],3:[(0,23)]}[i]:
            lines += [f"interface Ethernet0/{port}",f" ip address 10.{subnet}.0.{i} 255.255.255.0"," no shutdown"]
            if n in (44,48):
                lines.append(" ip ospf 1 area 0")
                if i == 2 and port == 0:
                    lines.append(" ip access-group 101 in")
            if n == 47:
                lines += [f" ipv6 address 2001:DB8:{subnet}::{i}/64"," ipv6 ospf 1 area 0"]
        if n in (44,48) and i == 2:
            lines += ["access-list 101 deny icmp host 10.1.1.1 host 10.3.3.33 echo",
                      "access-list 101 permit ip any any","access-list 102 permit ip any any"]
        if n == 46 and i != 2:
            other = 3 if i == 1 else 1
            remote, local = (23,12) if i == 1 else (12,23)
            lines += [f"ip route 10.{remote}.0.{other} 255.255.255.255 10.{local}.0.2",
                      "interface Tunnel0",f" ip address 172.16.13.{i} 255.255.255.0",
                      " tunnel source Ethernet0/0",f" tunnel destination 10.{remote}.0.{other}"," ip ospf 1 area 0"]
        if i != 2:
            for idx in ([3,33] if i == 3 and n in (44,45,48) else [i]):
                lines += [f"interface Loopback{idx}",f" ip address 10.{i}.{i}.{idx} 255.255.255.255"]
                if n == 47:
                    lines += [f" ipv6 address 2001:DB8:{i}::{i}/128"," ipv6 ospf 1 area 0"]
                elif n != 45:
                    lines.append(" ip ospf 1 area 0")
        if n == 45:
            if i == 2:
                lines += ["ip prefix-list EXPORT seq 10 permit 10.3.3.3/32"]
            lines += [f"router bgp 6500{i}"," bgp log-neighbor-changes"]
            for peer in {1:[2],2:[1,3],3:[2]}[i]:
                ip = f"10.{min(i,peer)}{max(i,peer)}.0.{peer}"
                lines.append(f" neighbor {ip} remote-as 6500{peer}")
                if i==2 and peer==1:
                    lines.append(f" neighbor {ip} prefix-list EXPORT out")
            if i != 2:
                lines += [f" network 10.{i}.{i}.{idx} mask 255.255.255.255" for idx in ([3,33] if i == 3 else [1])]
        if n == 48 and i == 1:
            lines += ["ip sla 7"," icmp-echo 10.3.3.3 source-interface Loopback1"," frequency 10",
                      "exit","ip sla schedule 7 life forever start-time now","track 7 ip sla 7 reachability"]
        cfg[f"R{i}"] = "\n".join(lines)+"\n"
    return cfg


def router_changes(n):
    area = ("R3","interface Ethernet0/0"," ip ospf 1 area 0"," ip ospf 1 area 1")
    leak = ("R2","interface Ethernet0/0"," ip access-group 101 in"," ip access-group 102 in")
    lo = ("R3","interface Loopback3"," ip ospf 1 area 0","")
    if n == 44:
        return [[area],[leak],[lo]]
    if n == 45:
        return [[("R2","router bgp 65002"," neighbor 10.12.0.1 prefix-list EXPORT out","")],
                [("R3","router bgp 65003"," network 10.3.3.3 mask 255.255.255.255","")],
                [("R1","router bgp 65001"," neighbor 10.12.0.2 remote-as 65002"," neighbor 10.12.0.2 remote-as 65022")]]
    if n == 46:
        return [[("R1","interface Tunnel0"," tunnel destination 10.23.0.3"," tunnel destination 10.23.0.30")],
                [("R3","","ip route 10.12.0.1 255.255.255.255 10.23.0.2","")],[lo]]
    if n == 47:
        return [[("R2","interface Ethernet0/1"," ipv6 ospf 1 area 0"," ipv6 ospf 1 area 1")],
                [("R1","interface Loopback1"," ipv6 ospf 1 area 0","")],
                [("R3","interface Ethernet0/0"," ipv6 ospf 1 area 0","")]]
    sla = ("R1","","ip sla schedule 7 life forever start-time now","")
    return [[lo,leak],[area,sla],[sla,leak]]


TASK.update({
44:("Auf R1 zuerst 'show ip route 10.3.3.3'. R1–R2–R3 nutzen OSPF 1 in Area 0. Beide Service-Adressen 10.3.3.3 und 10.3.3.33 müssen als OSPF-Hostrouten auf R1 stehen. Von Lo1 (10.1.1.1) aus darf nur .3 auf Ping antworten. R2 filtert am Eingang von R1 mit ACL 101 und lässt übrigen Verkehr durch. Unterscheide fehlende Route und gewollte Sperre.",
"Start on R1 with 'show ip route 10.3.3.3'. R1–R2–R3 run OSPF 1 area 0. R1 needs OSPF host routes for both 10.3.3.3 and 10.3.3.33. From Lo1 (10.1.1.1) only .3 should answer pings. R2 uses inbound ACL 101 facing R1, allowing other traffic. Distinguish missing routes from intended filtering."),
45:("Beginne auf R1 mit 'show ip bgp summary'. R1/2/3 verwenden AS 65001/2/3 über direkte eBGP-Nachbarn. R3 kündigt 10.3.3.3 und 10.3.3.33 als /32 an R2 an. R2 exportiert mit EXPORT ausschließlich .3 an R1. R1 kündigt 10.1.1.1/32 an. Prüfe Hin- und Rückweg ab Lo1. Vermeide statische Routen.",
"Start with 'show ip bgp summary' on R1. R1/2/3 use AS 65001/2/3 over direct eBGP sessions. R3 advertises 10.3.3.3 and 10.3.3.33 as /32s to R2. R2 uses EXPORT to advertise only .3 to R1. R1 advertises 10.1.1.1/32. Verify both directions from Lo1. No static routes."),
46:("Prüfe auf R1 zuerst den Transport zu 10.23.0.3. R2 kennt nur die beiden Direktnetze 10.12.0.0/24 und 10.23.0.0/24. R1 erreicht 10.23.0.3 über 10.12.0.2 und R3 erreicht 10.12.0.1 über 10.23.0.2, jeweils per statischer Hostroute. GRE Tunnel0 (172.16.13.1 ↔ .3) trägt OSPF 1 Area 0 zwischen den Loopbacks 10.1.1.1 und 10.3.3.3. Beide müssen sich erreichen. Keine Loopback-Route auf R2.",
"Start on R1 by checking transport to 10.23.0.3. R2 knows only its connected 10.12.0.0/24 and 10.23.0.0/24 networks. R1 reaches 10.23.0.3 via 10.12.0.2 and R3 reaches 10.12.0.1 via 10.23.0.2 using static host routes. GRE Tunnel0 (172.16.13.1 ↔ .3) carries OSPF 1 area 0 for 10.1.1.1 and 10.3.3.3. Verify loopback reachability without a loopback route on R2."),
47:("Pinge auf R2 zuerst 2001:db8:12::1 und 2001:db8:23::3, damit der IPv6-Nachbarcache Einträge erhält. Vergleiche dann den Cache mit den OSPFv3-Nachbarn. R1–R2–R3 sollen über Prozess 1, Area 0 die Loopbacks 2001:db8:1::1/128 und 2001:db8:3::3/128 austauschen. Prüfe den Ping zwischen diesen Adressen. Die IPv4-Loopbacks bleiben lokal, statische Umwege sind ausgeschlossen.",
"Ping 2001:db8:12::1 and 2001:db8:23::3 from R2 to populate the IPv6 neighbor cache, then compare it with OSPFv3 peers. R1–R2–R3 should exchange 2001:db8:1::1/128 and 2001:db8:3::3/128 via process 1 area 0. Ping between these addresses. IPv4 loopbacks stay local. No static shortcuts."),
48:("Beginne mit dem Zustand von Track 7 auf R1. Ein grünes Monitoring allein genügt nicht. R1–R2–R3 nutzen OSPF 1 Area 0 für 10.1.1.1/32, 10.3.3.3/32 und 10.3.3.33/32. IP SLA 7 prüft von Lo1 alle 10 s dauerhaft .3 per ICMP. Track 7 meldet Erreichbarkeit. R2 sperrt per ACL 101 am Eingang von R1 nur Echo von Lo1 nach .33. Mehrere Abweichungen können zusammenwirken.",
"Start with track 7 on R1. Healthy monitoring alone is insufficient. R1–R2–R3 run OSPF 1 area 0 for 10.1.1.1/32, 10.3.3.3/32 and 10.3.3.33/32. IP SLA 7 continuously probes .3 via ICMP from Lo1 every 10 seconds. Track 7 monitors reachability. R2 uses inbound ACL 101 facing R1 to block only Lo1 echo requests to .33. Multiple deviations may interact.")
})


SUMMARY = "show etherchannel summary"
TRUNK = "show interfaces trunk"
ROUTE = "show ip route"
V6 = "show ipv6 route"
SLA = "show ip sla statistics 7"
TRACK = "show track 7"
BGP = "show ip bgp"
PING = "ping 10.3.3.3 source 10.1.1.1"
DENY = "ping 10.3.3.33 source 10.1.1.1"
V6PING = "ping ipv6 2001:DB8:3::3 source 2001:DB8:1::1"


def commands(n):
    if n == 37:
        result = {host:[RUN,SUMMARY,TRUNK,"show interfaces gi0/0 switchport",
                        "show interfaces gi0/1 switchport"] for host in switches()}
        result["SW1"] += ["ping 10.37.10.2","ping 10.37.20.2"]
        return result
    result = {host:[RUN,ROUTE] for host in routers(n)}
    if n == 45:
        result["R2"].append(BGP)
    if n == 47:
        for h in result:
            result[h].append(V6)
    if n == 48:
        result["R1"] += [SLA,TRACK]
    result["R1"].append(V6PING if n == 47 else PING)
    if n in (44,45,48):
        result["R1"].append(DENY)
    return result



def has(text, pattern):
    return bool(re.search(pattern, text, re.I | re.M))


def block(text, header):
    m = re.search("^"+re.escape(header)+r" *\n((?:[ \t]+[^\n]*\n)*)", text+"\n", re.I | re.M)
    return m.group(1) if m else ""


def ospf_enabled(cfg, body):
    """Allow an equivalent network statement for this interface on process 1."""
    direct = re.findall(r"^ +ip ospf \d+ area (\S+) *$", body, re.M)
    if direct:
        return bool(re.search(r"^ +ip ospf 1 area (?:0|0\.0\.0\.0) *$", body, re.M))
    address = re.search(r"^ +ip address ([\d.]+) ", body, re.M)
    if not address:
        return False
    process = block(cfg, "router ospf 1")
    if has(process, r"^ +shutdown *$"):
        return False
    areas = set()
    for network, wildcard, area in re.findall(
            r"^ +network ([\d.]+) ([\d.]+) area (\S+) *$", process, re.M):
        try:
            ip, net, mask = (int(IPv4Address(x)) for x in
                             (address[1], network, wildcard))
        except ValueError:
            return False
        if not (ip ^ net) & ~mask:
            areas.add(area)
    return bool(areas) and areas <= {"0", "0.0.0.0"}


def routing_config(n, out):
    """A stale route is insufficient when its required source has gone."""
    for host, target in routers(n).items():
        actual = out[host][RUN]
        section = ""
        for line in target.splitlines():
            if not line.startswith(" "):
                section = line
                continue
            cmd = line.strip()
            if cmd.startswith(("ip ospf ", "ipv6 ospf ", "tunnel source ", "neighbor ", "network ")):
                body = block(actual, section)
                if has(body, r"^ +shutdown *$"):
                    return False
                if cmd == "ip ospf 1 area 0":
                    if not ospf_enabled(actual, body):
                        return False
                elif not has(body, "^ +"+re.escape(cmd)+" *$"):
                    return False
        if n == 46:
            def routes(cfg):
                return {" ".join(line.split()) for line in cfg.splitlines() if line.startswith("ip route ")}
            if routes(actual) != routes(target):
                return False
    return True


def ping_result(text, expected):
    # A single failed probe or conflicting pasted runs cannot prove filtering.
    return re.findall(r"Success rate is (\d+) percent \((\d+)/(\d+)\)", text) == [
        ("100", "5", "5") if expected else ("0", "0", "5")]


def grade(n, captures):
    out = {h:{cmd:captures.get(h,{}).get(cmd,"").replace("\r","") for cmd in cmds}
           for h,cmds in commands(n).items()}
    score = {}
    for h, outputs in out.items():
        score[h+" · Erfassung / capture"] = (
            re.findall(r"^hostname[ \t]+(\S+)[ \t]*$", outputs[RUN], re.M) == [h] and
            has(outputs[RUN], "^end *$") and
            all(v.strip() and not has(v,r"% *(Invalid|Incomplete|Ambiguous)|--More--") for v in outputs.values()))
    if n == 37:
        # Both ends and all members must agree, including the implicit VLAN 1.
        def native(cfg, port):
            match = re.search(r"^ +switchport trunk native vlan (\d+) *$",
                              block(cfg, "interface "+port), re.M)
            return match[1] if match else "1"
        native_vlans = {native(data[RUN], p) for data in out.values() for p in PORTS}
        for host,data in out.items():
            cfg = data[RUN]
            summary = data[SUMMARY]
            score[host+" · Po1 static"] = has(summary,r"Po1\(SU\)\s+-\s+") and all(
                has(summary,rf"Gi0/{p}\(P\)") and has(block(cfg,"interface "+PORTS[p+1]),
                r"^ +channel-group 1 mode on *$") for p in (0,1))
            score[host+" · DTP"] = all(has(data[f"show interfaces gi0/{i} switchport"],
                r"Negotiation of Trunking:\s*Off\b") for i in (0,1)) and all(
                has(block(cfg,"interface "+p),r"^ +switchport nonegotiate *$") for p in PORTS)
            score[host+" · VLAN 10,20 only"] = (has(cfg,r"^vlan (?:\d+,)*30(?:,| |$)") and
                len(native_vlans) == 1 and
                has(data[TRUNK],rf"^ *Po1\s+on\s+802\.1q\s+trunking\s+{native(cfg, PORTS[0])} *$") and
                has(data[TRUNK],r"^\s*Po1\s+10,20 *$")) and all(
                has(block(cfg,"interface "+p),r"^ +switchport trunk allowed vlan 10,20 *$") and
                has(block(cfg,"interface "+p),r"^ +switchport mode trunk *$") and
                not has(block(cfg,"interface "+p),r"^ +shutdown *$") for p in PORTS)
        for v in (10,20):
            score[f"VLAN {v} · ICMP"] = ping_result(out["SW1"][f"ping 10.37.{v}.2"], True)
        return score
    a,b,c = [out[h] for h in ("R1","R2","R3")]
    routing = routing_config(n, out)
    score["Lo1 -> Lo3"] = ping_result(a[V6PING if n==47 else PING], True)
    if n in (44,45,48):
        score["Lo1 -X- Lo33"] = ping_result(a[DENY], False)
    def route(d,code,addr):
        return has(d[ROUTE],r"^ *"+code+r"\s+"+re.escape(addr)+r"(?:/32)?\s+\[")
    def absent(d, addr):
        return has(d[ROUTE],r"^ *C\s+10\.") and not has(d[ROUTE],r"^ *[A-Z* ]+\s+"+re.escape(addr)+r"(?:/32)?\s")
    if n != 46:
        score["Keine statische Route / no static route"] = all(
            not has(d[RUN],r"^(?:ip|ipv6) route ") for d in out.values())
    if n in (44,46,48):
        score["OSPF · Lo1 <-> Lo3"] = routing and route(a,"O","10.3.3.3") and route(c,"O","10.1.1.1")
    if n in (44,48):
        score["Lo33 · OSPF"] = route(a,"O","10.3.3.33")
        # A failed ping cannot prove enforcement when the destination has no route.
        score["Lo1 -X- Lo33"] &= score["Lo33 · OSPF"] and score["Lo1 -> Lo3"]
        acl = block(b[RUN],"ip access-list extended 101").splitlines()
        rules = [re.sub(r"^\d+ +","",s.strip()) for s in acl] if acl else re.findall(
            r"^access-list 101 (.*)$",b[RUN],re.M)
        score["R2 · ACL 101"] = (has(block(b[RUN],"interface Ethernet0/0"),r"^ +ip access-group 101 in *$")
            and [policy.acl_line(" ".join(s.split())) for s in rules if not s.startswith("remark ")] ==
            ["deny icmp host 10.1.1.1 host 10.3.3.33 echo","permit ip any any"])
    if n == 45:
        score["eBGP · Lo1 <-> Lo3"] = routing and route(a,"B","10.3.3.3") and route(c,"B","10.1.1.1")
        score["R2 · beide Präfixe / both prefixes"] = all(
            has(b[BGP],rf"^ *\*> +10\.3\.3\.{i}/32\s+10\.23\.0\.3\s") for i in (3,33))
        # A second permit can leak future routes even with a clean RIB today.
        try:
            exported = policy.prefix_policy(b[RUN]).get("EXPORT")
        except ValueError:
            exported = None
        expected = policy.prefix_policy("ip prefix-list EXPORT permit 10.3.3.3/32")["EXPORT"]
        score["R1 · Exportgrenze / export boundary"] = (
            exported == expected and absent(a,"10.3.3.33")
            and has(b[RUN],r"^ +neighbor 10\.12\.0\.1 prefix-list EXPORT out *$"))
        score["Lo1 -X- Lo33"] &= score["Lo1 -> Lo3"] and score["R2 · beide Präfixe / both prefixes"]
    if n == 46:
        connected = set(re.findall(r"^ *C +(\d+\.\d+\.\d+\.\d+/\d+) +is directly connected", b[ROUTE], re.M))
        def addresses(cfg):
            return sorted(" ".join(line.split()) for line in cfg.splitlines()
                          if line.strip().startswith("ip address "))
        score["Transit · kein Dienst / no service"] = (
            addresses(b[RUN]) == addresses(routers(n)["R2"])
            and connected == {"10.12.0.0/24", "10.23.0.0/24"}
            and not has(b[RUN], r"^ip route ")
            and all(absent(b,x) for x in ("10.3.3.3","10.1.1.1"))
            and not has(b[ROUTE],r"^ *(?:S|O|D|B|R)\*? +(?:[A-Z0-9]+ +)?\d+\."))
        score["GRE · Tunnel0"] = all(has(d[ROUTE],r"^O +10\.[13]\.[13]\.[13](?:/32)? .+Tunnel0")
            and has(block(d[RUN],"interface Tunnel0"),r"tunnel destination "+re.escape(dst)+r"\b")
            and route(d,"S",dst) for d,dst in [(a,"10.23.0.3"),(c,"10.12.0.1")])
    if n == 47:
        score["OSPFv3 · Lo1 <-> Lo3"] = routing and all(has(d[V6],rf"^ *O +2001:DB8:{i}::{i}/128 ")
            for d,i in [(a,3),(c,1),(b,1),(b,3)])
        score["IPv4 · lokal / local"] = absent(a,"10.3.3.3") and absent(c,"10.1.1.1")
    if n == 48:
        score["SLA 7 · Quelle und Takt / source and interval"] = has(a[RUN],
            r"^ip sla 7\s+icmp-echo 10\.3\.3\.3 source-interface Loopback1\s+frequency 10\b") and has(
            a[RUN],r"^ip sla schedule 7 life forever start-time now")
        score["SLA 7 · live"] = has(a[SLA],r"Latest operation return code:\s*OK\b")
        score["Track 7"] = (has(a[RUN],r"^track 7 ip sla 7 reachability *$")
                            and has(a[TRACK],r"IP SLA 7 reachability")
                            and has(a[TRACK],r"Reachability is Up"))
    return score


def parse(host,text):
    parts = re.split("^"+host+r"# *([^\n]*)\n",text.replace("\r","")+"\n",flags=re.M)
    return {k.strip():v for k,v in zip(parts[1::2],parts[2::2])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("number",type=int,choices=SLUG)
    p.add_argument("action",choices=["grade","new","build"])
    args = p.parse_args()
    n = args.number
    if args.action == "build":
        build(n)
        return
    if args.action == "new":
        f = Path(f"ticket-{n}-{random.getrandbits(32):08x}.yaml")
        # Avoid an immediate repeat, including the checked-in first round.
        previous = max(Path.cwd().glob(f"ticket-{n}-????????.yaml"),
                       key=lambda p:p.stat().st_mtime_ns, default=ROOT/SLUG[n]/"topology.yaml")
        import yaml
        last = yaml.safe_load(previous.read_text(encoding="utf-8"))
        choices = [topology(n,v) for v in range(1 + len(changes(n)))]
        save(random.choice([d for d in choices if d["nodes"] != last["nodes"]]), f)
        print(f.resolve())
        return
    captures = {}
    for h,cmds in commands(n).items():
        print(f"\n{h}# · CML\nterminal length 0\nterminal width 240")
        print(*cmds,sep="\n")
        print("\nMitschnitt / paste transcript + DONE")
        captures[h] = parse(h,"\n".join(iter(input,"DONE")))
        missing = set(cmds)-captures[h].keys()
        if missing:
            print("Fehlt / missing:",*sorted(missing),sep="\n")
    score = grade(n,captures)
    if n in traffic.PLANS and all(score.values()):
        traffic.require(n, score, "Lo1 -X- Lo33", lambda: "\n".join(iter(input, "DONE")))
    for k,v in score.items():
        print("OK  " if v else "FAIL",k)
    print(sum(score.values()),"/",len(score))
    if os.environ.get("ENCOR_PROFILE") == "1":
        from encor_hub import record
        record(n, bool(score) and all(score.values()), "Mixed")
    return 0 if all(score.values()) else 1


if __name__=="__main__":
    raise SystemExit(main())
