"""Regression checks for learner evidence, not an IOS emulator."""
import io
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import abnahme as a


class VxlanRules(unittest.TestCase):
    def test_leaf_account_is_not_a_vxlan_ticket(self):
        rules = a.rules(16)
        for host in ("LEAF1", "LEAF2"):
            required, forbidden = rules[host]
            self.assertFalse(any(x[0].startswith("username ") for x in required | forbidden))
            self.assertTrue(any(x[0].startswith("interface ") for x in required))


def neighbors(state):
    return "\n".join(f"10.1.0.{i} 1 {state} 00:00:30 10.0.0.{i} Gi0/{i}" for i in range(1,4))


OK = "Success rate is 100 percent (5/5)"
NO = "Success rate is 0 percent (0/5)"
BGP = "10.12.0.2 4 65010 2 2 1 0 0 00:22:11 1\n10.13.0.2 4 65020 2 2 1 0 0 00:22:11 1"
EIGRP = "1 10.0.13.2 Gi0/1 12\n0 10.0.12.2 Gi0/0 14"
TUN = "Tunnel0 is up, line protocol is up"
TRACK = "Reachability is Up"
BUNDLE = "1 Po1(SU) LACP Gi0/0(P) Gi0/1(P)"
SYNC = "Clock is synchronized, stratum 4, reference is 10.0.12.1"
FULL = neighbors("FULL/DR")
FLOW_CACHE = """Current entries: 2
IPV4 SOURCE ADDRESS:       10.10.10.11
IPV4 DESTINATION ADDRESS:  10.20.20.10
TRNS SOURCE PORT:          0
TRNS DESTINATION PORT:     2048
IP PROTOCOL:               1
counter packets:           5

IPV4 SOURCE ADDRESS:       10.20.20.10
IPV4 DESTINATION ADDRESS:  10.10.10.11
IP PROTOCOL:               1
counter packets:           5"""
SAMPLES = {
 1:[FULL,"Routing entry for 10.1.16.0/22"],2:[EIGRP,FULL],3:[BGP,"""BGP routing table entry for 198.51.100.0/24, version 4
Paths: (2 available, best #1, table default)
    10.12.0.2 from 10.12.0.2 (20.20.20.20)
      Origin IGP, localpref 200, valid, external, best
    10.13.0.2 from 10.13.0.2 (3.3.3.3)
      Origin IGP, localpref 100, valid, external"""],
 4:["GigabitEthernet0/0 PBR",TRACK],5:[BUNDLE],6:["Name [ENCOR]"],7:["Gi0/0.10 10 110 P Active local 10.10.10.3 10.10.10.1"],
 8:["Clock is synchronized, stratum 3, reference is 127.127.1.1", SYNC,
    "Clock is synchronized, stratum 5, reference is 10.0.23.1"],
 9:["--- 203.0.113.10 172.16.0.10 --- ---"],10:[OK,NO],11:["Current privilege level is 15"],
 12:["10.0.12.1 Gi0/0\n10.0.23.2 Gi0/1\n10.0.24.2 Gi0/2"],13:[OK,OK],14:[TUN,"#pkts encaps: 7\n#pkts decaps: 4"],
 15:[OK],16:["nve1 10.255.0.2 Up CP",OK],
 17:["Service-policy output: WAN\n Class-map: VOICE (match-any)\n 5 packets, 570 bytes\n Priority: 20% (400 kbps)"],
 18:[FLOW_CACHE],19:["HTTP secure server status: Enabled","HTTP 200"],
 23:[BUNDLE,SYNC.replace("10.0.12.1","10.255.0.3")],24:[BGP,TUN],25:[EIGRP],26:[BGP],27:["Route tag 1"],28:[FULL],
 29:["route-map PBR, permit, sequence 10\n  Match clauses:\n    ip address (access-lists): H2-ONLY\n"
     "  Set clauses:\n    ip next-hop 10.0.13.2\n  Policy routing matches: 4 packets, 900 bytes"],
 30:[BGP,"B* 0.0.0.0/0 [20/0]"],
 31:["Revision 1"],32:["(192.168.1.10, 232.1.1.1)"],33:[OK,NO],34:[FULL],
 35:[TRACK,"Latest operation return code: OK","Threshold (milliseconds): 500"],36:["REPORT\nOSPF-DOWN\nFLAPGUARD\nNO-DEBUG-ALL"],
}


def trunk_samples(n):
    """Synthetic positive controls for the additional end-to-end checks."""
    result = {}
    if n == 13:
        for vrf in ("RED", "BLUE"):
            cmd = f"ping vrf {vrf} 192.168.2.1 source 10.1.1.1"
            result["R1", cmd] = (f"R1#{cmd}\nSending 5, 100-byte ICMP Echos to 192.168.2.1, "
                                 "timeout is 2 seconds:\n!!!!!\n" + OK)
    if n == 23:
        result["R1", "show running-config"] = a.configs(n)["R1"] + "\nend\n"
        result["R1", "show standby brief"] = (
            "Gi0/0.10   10 110 P Active local 10.10.10.3 10.10.10.1\n"
            "Gi0/0.20   20 110 P Active local 10.10.20.3 10.10.20.1")
        result["R2", "show standby brief"] = (
            "Gi0/0.10   10 100 P Standby 10.10.10.2 local 10.10.10.1\n"
            "Gi0/0.20   20 100 P Standby 10.10.20.2 local 10.10.20.1")
    endpoints = {5: [("H1", 10), ("H2", 20), ("H3", 10)], 23: [("H10", 10), ("H20", 20)]}
    for host, vlan in endpoints.get(n, []):
        target = f"10.10.{vlan}.1"
        result[host, f"ping {target}"] = (
            f"Sending 5, 100-byte ICMP Echos to {target}, timeout is 2 seconds:\n!!!!!\n" + OK)
    return result


def evidence(n):
    results = {(h,"show running-config"):a.configs(n)[h]+"\nend\n" for h in a.rules(n)}
    keys = dict.fromkeys(row[:2] for row in a.OPS[n])
    results.update(zip(keys,SAMPLES[n],strict=True))
    results.update(trunk_samples(n))
    if n == 3:
        for peer in ("10.12.0.2", "10.13.0.2"):
            results["R1", f"show ip bgp neighbors {peer} advertised-routes"] = (
                " *>   203.0.113.0/24 0.0.0.0 0 32768 i\nTotal number of prefixes 1")
    if n == 17:
        results["R1", "show policy-map interface Gi0/0"] = (
            "Service-policy input: MARK\n Class-map: GUEST-CM (match-all)\n"
            " 5 packets, 500 bytes\n QoS Set\n dscp default\n Packets marked 5")
    if n == 29:
        results["R1", "show access-lists H2-ONLY"] = (
            "Extended IP access list H2-ONLY\n    10 permit ip host 10.1.0.12 any (4 matches)")
    if n == 34:
        results["R4", "show ip route 10.1.18.0"] = "% Network not in table"
        results["R4", "show ip route 10.1.16.0"] = (
            'Routing entry for 10.1.16.0/23\n Known via "ospf 1", distance 110, metric 4, type inter area')
    return results


class Assessment(unittest.TestCase):
    def test_preserve_working_configuration(self):
        # Keep the operational outputs green, remove one pre-existing setting.
        for n, (primary, *context) in a.PRESERVE.items():
            self.assertIn(tuple(context), a.facts(a.configs(n)[primary]))
            for host in a.rules(n):
                with self.subTest(lab=n, host=host):
                    data = evidence(n)
                    key = host, "show running-config"
                    if tuple(context) not in a.facts(data[key]):
                        continue
                    data[key] = "\n".join(line for line in data[key].splitlines()
                                          if a.norm(line) != context[-1])
                    self.assertNotIn(tuple(context), a.facts(data[key]))
                    self.assertFalse(all(a.evaluate(n, data).values()))

    def test_ipsec_profile_precedes_binding_on_both_ends(self):
        for h in ("CE1", "CE2"):
            cfg = a.configs(14)[h]
            binding = "tunnel protection ipsec profile PROF"
            self.assertLess(cfg.index("\ncrypto ipsec profile PROF"), cfg.index(binding))
            data = evidence(14)
            data[h, "show running-config"] = cfg.replace(binding, "") + "\nend\n"
            self.assertFalse(all(a.evaluate(14, data).values()))

    def test_election_and_policy(self):
        data = evidence(1)
        for priority, valid in [(0, False), (50, True), (201, False)]:
            data["R4", "show running-config"] = a.configs(1)["R4"].replace(
                "ip ospf priority 100", f"ip ospf priority {priority}") + "\nend\n"
            self.assertEqual(all(a.evaluate(1, data).values()), valid)
        data = evidence(3)
        key = "R1", "show ip bgp 198.51.100.0"
        good = data[key]
        for bad in [good.replace(", best\n", "\n") + ", best",
                    good.replace("localpref 200", "localpref 50"), good.splitlines()[0],
                    good.replace("best #1", "best #2"), good.replace("198.51.100.0", "192.0.2.0")]:
            data[key] = bad
            self.assertFalse(all(a.evaluate(3, data).values()))
        data = evidence(29)
        key = "R1", "show running-config"
        data[key] = data[key].replace("permit ip host 10.1.0.12 any",
                                      "permit ip host 10.1.0.12 any\n 20 permit ip any any")
        self.assertFalse(all(a.evaluate(29, data).values()))

    def test_live_ios_notation(self):
        for mask,expected in [("",True),(" mask 255.255.255.0",True),(" mask 255.255.255.128",False)]:
            seen = a.facts("router bgp 65100\n network 198.51.100.0"+mask)
            self.assertEqual(("router bgp 65100","network 198.51.100.0 mask 255.255.255.0") in seen,expected)
        for wildcard,expected in [("",True),(" 0.0.0.255",True),(" 0.0.0.127",False)]:
            seen = a.facts("router eigrp 100\n network 192.168.4.0"+wildcard)
            self.assertEqual(("router eigrp 100","network 192.168.4.0 0.0.0.255") in seen,expected)
        data = evidence(8)
        data["R3","show ntp status"] = SYNC
        self.assertFalse(all(a.evaluate(8,data).values()))

    def test_entry_points(self):
        for n in range(1,49):
            with self.subTest(lab=n), patch.object(sys,"argv",["abnahme.py",str(n)]), redirect_stdout(io.StringIO()):
                place = a.folder(n)
                guide = place if place.is_file() else place/"README.md"
                if n <= 36:
                    self.assertIn(f"abnahme.py {n:02}",guide.read_text(encoding="utf8"))
                if n in a.IOS:
                    with patch.object(a,"assess_ios",return_value={"test":True}) as assess:
                        self.assertEqual(a.main(),0)
                        assess.assert_called_once_with(n)
                elif n <= 22:
                    with patch.object(a,"programming" if n==20 else "decide",return_value={"test":False}):
                        self.assertEqual(a.main(),1)
                elif n in (38,39):
                    self.assertEqual(a.main(),2)
                    self.assertIn("/opt/lab.py",(place/"topology.yaml").read_text(encoding="utf8"))
                else:
                    with patch("subprocess.call",return_value=0) as launch:
                        self.assertEqual(a.main(),0)
                        command = launch.call_args.args[0]
                        self.assertTrue((a.ROOT/command[1]).is_file())
                        self.assertEqual(command[2],str(n))

    def test_programming_with_reference_in_temporary_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/"20-test"
            shutil.copytree(a.folder(20),root)
            solutions = root/"solutions"
            for n in (2,3,4):
                src = next(solutions.glob(f"ex{n:02}_*.py"))
                shutil.copyfile(src,next(root.glob(f"ex{n:02}_*"))/src.name)
            for src, dst in [("ex06_interfaces.j2","interfaces.j2"),("ex06_playbook_fixed.yml","playbook_broken.yml")]:
                shutil.copyfile(solutions/src,root/"ex06_templates"/dst)
            ex7 = root/"ex07_verifikation"
            shutil.copyfile(solutions/"ex07_sdwan_client.py", root/"ex07_sdwan/ex07_sdwan_client.py")
            code = (ex7/"loesung.md").read_text(encoding="utf8").split("```python")[1].split("```")[0]
            (ex7/"pruefen.py").write_text(code,encoding="utf8")
            answers = []
            # Use the published answers so a changed script cannot validate itself.
            guide = (solutions/"ex01_answers.md").read_text(encoding="utf8")
            blocks = re.findall(r"^## (p[1-8])\s+```\n(.*?)\n```", guide, re.M | re.S)
            self.assertEqual([name for name, _ in blocks], [f"p{i}" for i in range(1,9)])
            for _, out in blocks:
                answers.extend([*out.splitlines(),"DONE"])
            with patch.object(a,"ROOT",Path(temp)), patch("random.SystemRandom.shuffle"), patch("builtins.input",side_effect=answers+["1"]*4), redirect_stdout(io.StringIO()):
                results = a.programming()
            self.assertEqual(len(results),19)
            self.assertIn("test_ex07", results)
            self.assertTrue(all(results.values()),results)
            for index, yang in ((0, 0), (1, 2)):
                inputs = answers[:] + ["1"] * 4
                inputs[0 if not index else inputs.index("DONE")+1] += "wrong"
                inputs[len(answers)+yang] = "2"
                with patch.object(a, "ROOT", Path(temp)), patch("random.SystemRandom.shuffle"), \
                        patch("builtins.input", side_effect=inputs), redirect_stdout(io.StringIO()):
                    results = a.programming()
                self.assertEqual({k for k,v in results.items() if not v},
                                 {f"p{index+1}.py", f"YANG {yang+1}"})

    def test_every_main_lab(self):
        self.assertEqual(set(a.OPS),set(a.IOS))
        for n in a.IOS:
            with self.subTest(lab=n):
                data = evidence(n)
                self.assertTrue(a.rules(n))
                scores = a.evaluate(n,data)
                self.assertTrue(all(scores.values()),scores)
                for key in data:
                    for bad in ("", "--More--", "% Invalid input detected"):
                        self.assertFalse(all(a.evaluate(n,{**data,key:bad}).values()), (n,key))
                for h in a.rules(n):
                    bad = a.configs(n,True)[h]+"\nend\n"
                    self.assertFalse(all(a.evaluate(n,{**data,(h,"show running-config"):bad}).values()), (n,h))

    def test_active_lacp_peer(self):
        data = evidence(23)
        key = ("SW2","show running-config")
        self.assertIn("channel-group 1 mode passive", data[key])
        data[key] = data[key].replace("channel-group 1 mode passive","channel-group 1 mode active")
        self.assertTrue(all(a.evaluate(23,data).values()))

    def test_operational_negatives(self):
        for n, idx, output in [(2,1,neighbors("INIT")), (3,0,BGP.replace(" 1\n"," Idle\n")),
                               (5,0,BUNDLE.replace("Gi0/1(P)","Gi0/1(D)")),
                               (5,0,BUNDLE.replace("LACP","PAgP")), (23,1,SYNC),
                               (17,0,"Service-policy output: WAN\n Class-map: VOICE\n 0 packets, 0 bytes\n Class-map: class-default\n 10 packets, 990 bytes"),
                               (6,0,"Name      [Encor]"), (16,1,NO),
                               (7,0,"Gi0/0.10 10 110 P Active local unknown 10.10.10.1"),
                               (8,1,"Clock is unsynchronized"), (10,1,OK),
                               (14,1,"#pkts encaps: 7\n#pkts decaps: 0"),
                               (17,0,"Service-policy output: WAN\n0 packets, 0 bytes"),
                               (19,1,"HTTP 401"), (33,1,OK), (35,1,"Timeout")]:
            data = evidence(n)
            data[a.OPS[n][idx][:2]] = output
            self.assertFalse(all(a.evaluate(n,data).values()),n)

    def test_netflow_requires_both_h1_directions_in_one_snapshot(self):
        data = evidence(18)
        key = ("R1", "show flow monitor MON cache")
        for bad in (
            "Current entries: 2",
            FLOW_CACHE.replace("10.10.10.11", "10.10.10.12"),
            FLOW_CACHE.replace("10.20.20.10", "10.20.20.11", 1),
            FLOW_CACHE.replace("PROTOCOL:               1", "PROTOCOL:               6", 1),
            FLOW_CACHE.replace("packets:           5", "packets:           0", 1),
            FLOW_CACHE.rsplit("counter packets:", 1)[0],
            FLOW_CACHE + "\n" + FLOW_CACHE,
        ):
            with self.subTest(cache=bad):
                self.assertEqual(sum(a.evaluate(18, {**data, key: bad}).values()), 2)

    def test_netflow_wide_terminal(self):
        cache = """Current entries: 2
IPV4 SRC ADDR    IPV4 DST ADDR    TRNS SRC PORT  TRNS DST PORT  IP PROT       bytes        pkts
===============  ===============  =============  =============  =======  ==========  ==========
10.10.10.11      10.20.20.10                  0           2048        1        1000          10
10.20.20.10      10.10.10.11                  0              0        1        1000          10
R1#"""
        self.assertTrue(a.h1_server_flows(cache))
        for bad in (cache.replace("entries: 2", "entries: 3"), cache + "\n" + cache,
                    cache.replace("10.10.10.11", "10.10.10.12", 1),
                    cache.replace("1        1000", "6        1000", 1),
                    cache.replace(" 10\n", " 0\n", 1), cache.replace("pkts", "bytes")):
            self.assertFalse(a.h1_server_flows(bad))

    def test_archived_cml(self):
        archive = json.loads((a.ROOT/"Live-Pruefung/Funktionsproben.json").read_text(encoding="utf8"))
        for n in (3,4,5,9,12,17,23,25,29,30):
            record = list(archive[a.folder(n).name+"/topology.yaml"].values())[-1]
            key = record["geraet"],record["befehl"].replace("GigabitEthernet","Gi")
            data = evidence(n)
            self.assertIn(key,data)
            data[key] = record["ausgabe"]
            # Only two PIM neighbors in 12, background traffic but no EF in VOICE in 17.
            self.assertEqual(all(a.evaluate(n,data).values()),n not in (12,17),n)

    def test_questions(self):
        for n, count in [(18,2),(20,4),(21,10),(22,8)]:
            for value, expected in [("1",count),("2",0)]:
                with patch("random.SystemRandom.shuffle"), patch("builtins.input",return_value=value), redirect_stdout(io.StringIO()):
                    self.assertEqual(sum(a.decide(n).values()),expected)


if __name__ == "__main__":
    unittest.main()
