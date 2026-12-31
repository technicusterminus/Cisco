"""Synthetic IOS captures; these tests do not boot a controller."""
import unittest
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import yaml

import mixed_cases as m


def sample(n):
    cfg = {x["label"]:x["configuration"]+"end\n" for x in m.topology(n,0)["nodes"]}
    data = {h:{cmd:"Success rate is 100 percent (5/5)" for cmd in cmds}
            for h,cmds in m.commands(n).items()}
    for h,d in data.items():
        d[m.RUN] = cfg[h]
        if n==37:
            d[m.SUMMARY] = "1   Po1(SU)   -    Gi0/0(P)   Gi0/1(P)"
            d[m.TRUNK] = "Po1 on 802.1q trunking 1\nPo1      10,20"
            for i in range(2):
                d[f"show interfaces gi0/{i} switchport"] = "Negotiation of Trunking: Off"
            continue
        d[m.ROUTE] = "C   10.12.0.0/24 is directly connected, Ethernet0/0\n"
        if n == 46 and h == "R2":
            d[m.ROUTE] += "C   10.23.0.0/24 is directly connected, Ethernet0/1\n"
        if m.DENY in d:
            d[m.DENY] = "Success rate is 0 percent (0/5)"
        if n==47:
            d[m.V6] = "O   2001:DB8:1::1/128 [110/2]\nO   2001:DB8:3::3/128 [110/2]\n"
        elif h!="R2":
            peer = 1 if h=="R3" else 3
            code = "B" if n==45 else "O"
            d[m.ROUTE] += f"{code}    10.{peer}.{peer}.{peer}/32 [110/2] via 10.12.0.2, 00:00:58, Tunnel0\n"
            if n in (44,48):
                d[m.ROUTE] += "O   10.3.3.33/32 [110/2] via 10.12.0.2\n"
            if n==46:
                remote, local = (23,12) if peer == 3 else (12,23)
                d[m.ROUTE] += f"S    10.{remote}.0.{peer}/32 [1/0] via 10.{local}.0.2\n"
    if n==45:
        data["R2"][m.BGP] = " *>   10.3.3.3/32   10.23.0.3  0\n *>   10.3.3.33/32  10.23.0.3 0\n"
    if n==48:
        data["R1"][m.SLA] = "IPSLA operation id: 7\nLatest operation return code: OK"
        data["R1"][m.TRACK] = "Track 7\nIP SLA 7 reachability\nReachability is Up"
    return data


class Cases(unittest.TestCase):
    def test_new_round_and_console_cli(self):
        cwd = Path.cwd()
        for n in m.SLUG:
            with TemporaryDirectory() as scratch, redirect_stdout(StringIO()):
                try:
                    os.chdir(scratch)
                    with patch("sys.argv", ["mixed_cases.py",str(n),"new"]):
                        m.main()
                    generated = next(Path().glob("ticket-*.yaml"))
                    doc = yaml.safe_load(generated.read_text(encoding="utf-8"))
                    self.assertNotEqual(doc["nodes"],m.topology(n,1)["nodes"])
                finally:
                    os.chdir(cwd)
                transcript = []
                for h,d in sample(n).items():
                    for cmd,output in d.items():
                        transcript.extend([h+"#"+cmd,*output.splitlines()])
                    transcript.extend([h+"#","DONE"])
                if n in (44,48):
                    from test_traffic_checks import blocks
                    for part in blocks(n):
                        transcript.extend([*part.splitlines(), "DONE"])
                with patch("sys.argv",["mixed_cases.py",str(n),"grade"]), \
                        patch("random.randint", side_effect=[5,100,5,100]), \
                        patch("builtins.input",side_effect=transcript):
                    self.assertEqual(m.main(),0)

    def test_variants(self):
        for n in m.SLUG:
            folder = m.ROOT/m.SLUG[n]
            self.assertEqual(yaml.safe_load((folder/"topology.yaml").read_text(encoding="utf-8")),m.topology(n,1))
            self.assertEqual((folder/"README.md").read_text(encoding="utf-8"),m.readme(n))
            cases = set()
            self.assertEqual(len(m.changes(n)), 15)
            for i in range(16):
                doc = m.topology(n,i)
                configs = tuple(x["configuration"] for x in doc["nodes"])
                captures = sample(n)
                for node in doc["nodes"]:
                    captures[node["label"]][m.RUN] = node["configuration"]+"end\n"
                self.assertEqual(all(m.grade(n, captures).values()), i == 0, (n, i))
                for j,cfg in enumerate(configs,1):
                    if n in (44,47,48) or (n==46 and j!=2):
                        protocol = "ipv6 router ospf 1" if n==47 else "router ospf 1"
                        self.assertIn(f" router-id {j}.{j}.{j}.{j}",m.block(cfg,protocol))
                self.assertNotIn(configs,cases)
                cases.add(configs)
                self.assertEqual(bool(m.fixes(n,i)),bool(i))
                self.assertEqual(doc["lab"],m.topology(n,0)["lab"])
                ports = {(x["id"],p["id"]) for x in doc["nodes"]
                         for p in x["interfaces"] if p["type"]=="physical"}
                for link in doc["links"]:
                    for j in "12":
                        ports.remove((link["n"+j],link["i"+j]))

    def test_transcripts(self):
        for n in m.SLUG:
            data = sample(n)
            captures = {h:m.parse(h,"".join(f"{h}#{cmd}\r\n{output}\r\n" for cmd,output in d.items())+h+"#")
                        for h,d in data.items()}
            score = m.grade(n,captures)
            self.assertTrue(all(score.values()), (n,score))
            for h,d in data.items():
                for cmd in d:
                    captures[h][cmd] = ""
                    self.assertFalse(all(m.grade(n,captures).values()), (n,h,cmd))
                    captures[h][cmd] = d[cmd]

    def test_unexpected_routes(self):
        for n, cmd, line in [
            (45, m.RUN, "ip prefix-list EXPORT seq 20 permit 192.0.2.0/24"),
            (46, m.ROUTE, "C   10.99.99.99/32 is directly connected, Loopback99"),
            (47, m.ROUTE, "O   10.1.1.1/32 [110/2] via 10.12.0.1, Ethernet0/0"),
            (47, m.ROUTE, "D   10.3.3.0/24 [90/10] via 10.23.0.3, Ethernet0/1"),
        ]:
            data = sample(n)
            data["R2"][cmd] = line + "\n" + data["R2"][cmd]
            self.assertFalse(all(m.grade(n, data).values()))

    def test_partial_repairs_with_stale_good_measurements(self):
        for n, host, cmd, before, after in [
            (37,"SW1",m.RUN,"vlan 30\n","vlan 30\n state suspend\n"),
            (37,"SW2",m.RUN,"ip address 10.37.10.2 ","ip address 10.37.10.22 "),
            (37,"SW1",m.SUMMARY,"Gi0/1(P)","\n2   Po2(SU)   -   Gi0/1(P)"),
            (44,"R2",m.RUN,"router ospf 1","router ospf 1\n shutdown"),
            (44,"R3",m.RUN,"router ospf 1","router ospf 1\n passive-interface Ethernet0/0"),
            (45,"R2",m.RUN,"router bgp 65002","router bgp 65002\n neighbor 10.12.0.1 shutdown"),
            (46,"R1",m.RUN,"ip route 10.23.0.3 255.255.255.255 10.12.0.2\n",""),
            (46,"R3",m.RUN,"ip route 10.12.0.1 255.255.255.255 10.23.0.2\n",""),
            (46,"R1",m.RUN,"ip address 172.16.13.1 ","ip address 172.16.13.2 "),
            (46,"R3",m.RUN,"interface Tunnel0","interface Tunnel0\n tunnel mode ipip"),
            (46,"R3",m.ROUTE,"via 10.23.0.2","via 10.23.0.4"),
            (47,"R2",m.RUN,"ipv6 unicast-routing","no ipv6 unicast-routing"),
            (47,"R3",m.RUN,"ip address 10.3.3.3 255.255.255.255","no ip address"),
            (47,"R1",m.RUN,"ipv6 router ospf 1","ipv6 router ospf 1\n passive-interface default"),
            (48,"R1",m.SLA,"operation id: 7","operation id: 17"),
            (48,"R1",m.TRACK,"Track 7","Track 8"),
            (48,"R1",m.SLA,"code: OK","code: OK\nLatest operation return code: Timeout"),
            (48,"R1",m.TRACK,"is Up","is Up\nReachability is Down"),
            (48,"R1",m.RUN," frequency 10"," frequency 30\nip sla 8\n frequency 10"),
        ]:
            with self.subTest(lab=n,host=host,change=after):
                data = sample(n)
                self.assertIn(before,data[host][cmd])
                data[host][cmd] = data[host][cmd].replace(before,after,1)
                self.assertFalse(all(m.grade(n,data).values()))

    def test_equivalent_repairs_keep_credit(self):
        for n, host, before, after in [
            (37,"SW1","vlan 10\nvlan 20\nvlan 30","vlan 10,20,30"),
            (44,"R2","router ospf 1","router ospf 1\n passive-interface default\n"
                 " no passive-interface Ethernet0/0\n no passive-interface Ethernet0/1"),
            (44,"R3","router ospf 1","router ospf 1\n passive-interface Loopback3"),
            (44,"R2","host 10.3.3.33 echo","10.3.3.33 0.0.0.0 echo log-input"),
            (46,"R1","tunnel source Ethernet0/0","tunnel source 10.12.0.1"),
            (46,"R3","255.255.255.255 10.23.0.2","255.255.255.255 Ethernet0/0 10.23.0.2"),
            (47,"R2","ipv6 ospf 1 area 0","ipv6 ospf 1 area 0.0.0.0"),
            (48,"R1","source-interface Loopback1","source-ip 10.1.1.1"),
            (48,"R1"," frequency 10"," threshold 900\n frequency 10"),
        ]:
            with self.subTest(lab=n,host=host,change=after):
                data = sample(n)
                self.assertIn(before,data[host][m.RUN])
                data[host][m.RUN] = data[host][m.RUN].replace(before,after)
                score = m.grade(n,data)
                self.assertTrue(all(score.values()),score)

    def test_ospfv3_address_family_syntax(self):
        data = sample(47)
        cfg = data["R2"][m.RUN].replace("ipv6 router ospf 1","router ospfv3 1")
        cfg = cfg.replace("ipv6 ospf 1 area 0","ospfv3 1 ipv6 area 0")
        data["R2"][m.RUN] = cfg
        self.assertTrue(all(m.grade(47,data).values()))
        data["R2"][m.RUN] = cfg.replace("ospfv3 1 ipv6 area 0","ospfv3 1 ipv6 area 1",1)
        self.assertFalse(all(m.grade(47,data).values()))

    def test_false_positives(self):
        for n,h,cmd,text in [
            (37,"SW1",m.TRUNK,"Po1 on 802.1q trunking 20\nPo1 10,20"),
            (37,"SW1",m.SUMMARY,"1   Po1(SU)   -    Gi0/0(P)   Gi0/1(D)"),
            (37,"SW2","show interfaces gi0/0 switchport","Negotiation of Trunking: On"),
            (44,"R1",m.DENY,"Success rate is 100 percent (5/5)"),
            (45,"R2",m.BGP," *>   10.3.3.3/32   10.23.0.3  0"),
            (46,"R2",m.ROUTE,"C    10.12.0.0/24\nS    10.3.3.3/32 [1/0] via 10.23.0.3"),
            (47,"R2",m.V6,"S    2001:DB8:1::1/128 [1/0]"),
            (48,"R1",m.SLA,"Latest operation return code: Timeout")
        ]:
            data = sample(n)
            data[h][cmd] = text
            self.assertFalse(all(m.grade(n,data).values()), (n,h,cmd))


if __name__=="__main__":
    unittest.main()
