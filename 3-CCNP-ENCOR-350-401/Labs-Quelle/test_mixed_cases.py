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
                d[m.ROUTE] += f"S    10.{23 if peer==3 else 12}.0.{peer}/32 [1/0] via 10.12.0.2\n"
    if n==45:
        data["R2"][m.BGP] = " *>   10.3.3.3/32   10.23.0.3  0\n *>   10.3.3.33/32  10.23.0.3 0\n"
    if n==48:
        data["R1"][m.SLA] = "Latest operation return code: OK"
        data["R1"][m.TRACK] = "IP SLA 7 reachability\nReachability is Up"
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
        ]:
            data = sample(n)
            data["R2"][cmd] = line + "\n" + data["R2"][cmd]
            self.assertFalse(all(m.grade(n, data).values()))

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
