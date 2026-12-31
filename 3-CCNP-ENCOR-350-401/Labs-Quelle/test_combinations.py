"""Independent offline combinations. Keep other observations positive on purpose."""
import io
import unittest
from contextlib import redirect_stdout
from itertools import combinations
from unittest.mock import patch

import abnahme as a
import mixed_cases as m
from policy_checks import prefix_policy
from test_abnahme import evidence
from test_mixed_cases import sample


# Each case specifies three independent omissions. Exercise each by itself and
# each pair, so a working check cannot mask a second ineffective check.
OMIT = {
    1: ("R1 ip ospf hello-interval 3", "R2 area 1 range 10.1.16.0 255.255.252.0", "R2 ip ospf dead-interval 12"),
    2: ("R1 network 1.1.1.1 0.0.0.0", "R1 network 10.0.13.0 0.0.0.3", "R2 network 2.2.2.2 0.0.0.0"),
    3: ("R1 match as-path 1", "R1 set as-path prepend 65001", "R1 set local-preference 200"),
    4: ("R1 match ip address H1-ONLY", "R1 match ip address TO-9", "R1 ip sla schedule 1 life forever start-time now"),
    5: ("SW2 switchport trunk native vlan 99", "SW2 switchport trunk allowed vlan 10,20", "SW3 switchport trunk allowed vlan 10,20"),
    6: ("SW2 name ENCOR", "SW3 revision 1", "SW4 name ENCOR"),
    7: ("R1 standby 10 preempt", "R1 standby 10 priority 110", "R2 vrrp 20 priority 110"),
    8: tuple(f"R{i} logging source-interface Loopback0" for i in (1,2,3)),
    9: ("R1 ip nat inside", "R1 ip nat outside", "R1 access-list 1 permit 192.168.10.0 0.0.0.255"),
    10: ("R1 ip access-group OUTSIDE-IN in", "R1 service-policy input COPP", "R1 match access-group name ICMP-ACL"),
    11: ("R1 authorization exec VTY_LIST", "R1 login authentication VTY_LIST", "R1 login block-for 60 attempts 3 within 30"),
    12: tuple(f"R{i} ip pim rp-address 10.255.0.2" for i in (1,3,4)),
    13: ("R1 network 10.0.12.0 0.0.0.3 area 0", "R2 network 10.2.2.0 0.0.0.3 area 0", "R1 network 10.1.1.0 0.0.0.3 area 0"),
    14: ("CE1 ip mtu 1400", "CE2 ip tcp adjust-mss 1360", "CE1 tunnel protection ipsec profile PROF"),
    15: ("xTR1 ipv4 itr map-resolver 10.0.99.1", "xTR2 ipv4 itr map-resolver 10.0.99.1", "xTR2 ip route 0.0.0.0 0.0.0.0 10.0.2.2"),
    16: ("LEAF1 mtu 9216", "LEAF2 vn-segment 10010", "LEAF1 peer-ip 10.255.0.2"),
    17: ("R1 service-policy input MARK", "R1 priority percent 20", "R1 bandwidth percent 30"),
    18: ("R1 destination 10.20.20.10", "R1 transport udp 2055", "R1 ip flow monitor MON output"),
    19: ("CSR1 event track 1 state down", "CSR1 ip sla schedule 1 life forever start-time now", "CSR1 track 1 ip sla 1 reachability"),
    23: ("EDGE ip nat inside", "EDGE ip nat outside", "R2 ip access-group V20-IN in"),
    24: ("ISP ip prefix-list FROM-R1 seq 5 permit 198.51.100.0/30", "ISP ip prefix-list FROM-R2 seq 5 permit 203.0.113.0/30", "R1 ip mtu 1400"),
    25: ("R1 network 172.16.0.0 0.0.3.255", "R1 network 10.0.12.0 0.0.0.3", "R1 network 10.0.13.0 0.0.0.3"),
    26: ("R1 neighbor 10.255.0.2 route-reflector-client", "R1 neighbor 10.255.0.3 route-reflector-client", "R1 neighbor 10.255.0.3 send-community"),
    27: ("R2 set tag 1", "R2 set tag 2", "R2 set metric 20"),
    28: ("R4 ip route 172.31.0.0 255.255.255.0 Null0", "R2 area 1 range 192.168.0.0 255.255.252.0", "R2 area 2 nssa"),
    29: ("R1 match ip address H2-ONLY", "R1 match ip address WEB", "R1 ip policy route-map PBR"),
    30: tuple(f"ISP ip route {route} 198.51.100.1" for route in ("10.0.0.0 255.0.0.0", "172.20.0.0 255.255.0.0", "192.168.0.0 255.255.0.0")),
    31: ("AS2 name CAMPUS", "AS1 revision 1", "DS1 name CAMPUS"),
    32: ("R2 ip pim ssm default", "R2 ip msdp originator-id Loopback0", "R3 ip msdp originator-id Loopback0"),
    33: ("R3 ip access-group TRANSIT in", "R3 ip mtu 1400", "R3 permit ospf any any"),
    34: ("R1 area 2 filter-list prefix A2-IN in", "R2 area 1 filter-list prefix A1-OUT out", "R3 distribute-list prefix NO-21 in"),
    35: tuple(f"R1 ip sla schedule {i} life forever start-time now" for i in (1,2,3)),
    36: ('R1 action 2.0 cli command "show ip ospf neighbor"', 'R1 action 3.0 puts "$_cli_result"', 'R1 action 2.0 cli command "copy running-config flash:backup.cfg"'),
}


class Combined(unittest.TestCase):
    def test_independent_and_paired_omissions(self):
        self.assertEqual(set(OMIT), set(a.IOS))
        for n, faults in OMIT.items():
            for size in (1, 2):
                for subset in combinations(faults, size):
                    with self.subTest(lab=n, faults=subset):
                        data = evidence(n)
                        for fault in subset:
                            host, cmd = fault.split(" ", 1)
                            key = host, "show running-config"
                            lines = data[key].splitlines()
                            self.assertIn(cmd, [s.strip() for s in lines])
                            data[key] = "\n".join(s for s in lines if s.strip() != cmd)
                        self.assertFalse(all(a.evaluate(n, data).values()))

    def test_specific_false_positives(self):
        for n, good, bad in [
            (3, "access-list 1 permit ^$", "access-list 1 permit .*"),
            (10, " 50 deny ip any any log", " 45 permit tcp any any eq 23\n 50 deny ip any any log"),
            (17, "permit ip host 192.168.10.13", "permit ip host 192.168.10.12"),
            (17, "priority percent 20", "priority percent 1"),
            (29, " permit ip host 10.1.0.12", " deny ip any any\n permit ip host 10.1.0.12"),
            (34, "ip prefix-list A2-IN seq 5 deny", "ip prefix-list A2-IN seq 3 permit 10.1.18.0/24\nip prefix-list A2-IN seq 5 deny"),
        ]:
            with self.subTest(lab=n, fault=bad):
                data = evidence(n)
                key = "R1", "show running-config"
                self.assertIn(good, data[key])
                data[key] = data[key].replace(good, bad)
                self.assertFalse(all(a.evaluate(n, data).values()))

    def test_other_live_edits_one_at_a_time(self):
        # Changes which are not simple omissions in OMIT. Keep the old show
        # outputs, especially when their counters would still look convincing.
        for n, host, old, new in [
            (1, "R4", "ip ospf priority 100", "ip ospf priority 0"),
            (1, "R3", "ip ospf priority 200", "ip ospf priority 0"),
            (1, "R2", "ip ospf priority 0", "ip ospf priority 255"),
            (3, "R1", "set local-preference 200", "set local-preference 50"),
            (4, "R1", "set ip next-hop verify-availability 10.0.13.2 10 track 1", ""),
            (4, "R1", "ip route 0.0.0.0 0.0.0.0 10.0.12.2", ""),
            (5, "SW2", "interface Port-channel1\n", "interface Port-channel1\n shutdown\n"),
            (6, "SW4", "revision 1", "revision 2"),
            (6, "SW4", "name ENCOR", "name OTHER"),
            (7, "R1", "standby 10 priority 110", "standby 10 priority 90"),
            (9, "R1", "ip nat inside source list 1 interface GigabitEthernet0/1 overload", ""),
            (10, "R1", " 10 permit icmp any any echo-reply", " 5 permit udp any any\n 10 permit icmp any any echo-reply"),
            (11, "R1", "exec-timeout 5 0", "exec-timeout 0 0"),
            (14, "CE2", "ip mtu 1400", ""),
            # Both the startup and solution templates contain the MTU.
            (16, "LEAF2", "mtu 9216", "mtu 1500"),
            (13, "R1", "network 10.0.12.0 0.0.0.3 area 0\nrouter ospf", "\nrouter ospf"),
            (13, "R1", "router-id 1.1.1.2\n network 10.1.1.0 0.0.0.3 area 0\n network 10.0.12.0 0.0.0.3 area 0",
             "router-id 1.1.1.2\n network 10.1.1.0 0.0.0.3 area 0"),
            (16, "LEAF2", "interface nve1\n  no shutdown", "interface nve1\n  shutdown"),
            (18, "R1", "destination 10.20.20.10", "destination 10.20.20.99"),
            (18, "R1", "transport udp 2055", "transport udp 9999"),
            (19, "CSR1", 'action 2.0 cli command "enable"', 'action 2.0 cli command "show clock"'),
            (23, "EDGE", "ip nat inside source list 1 interface GigabitEthernet0/2 overload", ""),
            (24, "ISP", "ip prefix-list FROM-R1 seq 5", "ip prefix-list FROM-R1 seq 1 permit 0.0.0.0/0 le 32\nip prefix-list FROM-R1 seq 5"),
            (24, "ISP", "ip prefix-list FROM-R2 seq 5", "ip prefix-list FROM-R2 seq 20 permit 0.0.0.0/0 le 32\nip prefix-list FROM-R2 seq 5"),
            (27, "R2", "set metric 20", "set metric 100"),
            (29, "R1", "ip access-list extended WEB", "ip access-list extended WEB\n permit ip any any"),
            (29, "R1", "set ip next-hop 10.0.13.2", ""),
            (31, "AS2", "revision 1", "revision 7"),
            (31, "AS1", "name CAMPUS", "name OTHER"),
            (33, "R3", "ip access-list extended TRANSIT", "ip access-list extended TRANSIT\n permit ip any any"),
            (34, "R2", "ip prefix-list A1-OUT seq 5", "ip prefix-list A1-OUT seq 1 permit 10.1.19.0/24\nip prefix-list A1-OUT seq 5"),
            (34, "R3", "ip prefix-list NO-21 seq 5", "ip prefix-list NO-21 seq 1 permit 10.2.21.0/24\nip prefix-list NO-21 seq 5"),
            (35, "R1", "ip route 0.0.0.0 0.0.0.0 10.0.12.2 track 1", ""),
            (35, "R1", "ip route 0.0.0.0 0.0.0.0 10.0.13.2 10", ""),
        ]:
            with self.subTest(lab=n, host=host, old=old):
                data = evidence(n)
                key = host, "show running-config"
                self.assertIn(old, data[key])
                data[key] = data[key].replace(old, new, 1)
                self.assertFalse(all(a.evaluate(n, data).values()))

    def test_vxlan_cml_default_mtu_and_peer_still_up(self):
        # NX-OS suppressed the default MTU and the inactive NVE's no shutdown.
        # LEAF1 still reported Up in both faulty snapshots.
        for phase, expected in (("ok", 6), ("A", 4), ("B", 3)):
            with self.subTest(phase=phase):
                data = evidence(16)
                data["LEAF1", "show nve peers"] = "nve1  10.255.0.2  Up  DP  00:00:39 n/a"
                for host in {"ok": (), "A": ("LEAF1", "LEAF2"), "B": ("LEAF1",)}[phase]:
                    key = host, "show running-config"
                    data[key] = data[key].replace("  mtu 9216\n", "")
                if phase == "B":
                    key = "LEAF2", "show running-config"
                    data[key] = data[key].replace("interface nve1\n  no shutdown\n", "interface nve1\n")
                    data["H1", "ping 10.10.10.12"] = "Success rate is 0 percent (0/5)"
                scores = a.evaluate(16, data)
                self.assertEqual(len(scores), 6)
                self.assertEqual(sum(scores.values()), expected)

    def test_valid_variants(self):
        for n, good, other in [
            (34, "A2-IN seq 5 deny", "A2-IN seq 4 deny"),
            (10, "eq www", "eq 80"),
            (17, "host 192.168.10.13", "192.168.10.13 0.0.0.0"),
            (29, "eq 80", "eq www"),
        ]:
            data = evidence(n)
            key = "R1", "show running-config"
            self.assertIn(good, data[key])
            data[key] = data[key].replace(good, other)
            self.assertTrue(all(a.evaluate(n, data).values()), n)
        rule = "ip prefix-list X seq 10 permit 10.0.0.0/8 ge 16 le 24"
        split = "\n".join("ip prefix-list X permit "+ip+"/9 ge 16 le 24"
                          for ip in ("10.0.0.0", "10.128.0.0"))
        self.assertEqual(prefix_policy(rule), prefix_policy(split))
        self.assertNotEqual(prefix_policy(rule), prefix_policy(split.replace("le 24", "le 25")))

    def test_ticket_changes_individually_with_stale_outputs(self):
        # Reproduce one change at a time, leaving RIBs, pings and counters green.
        for n, host, old, new in [
            (37, "SW2", " no shutdown", " shutdown"),
            (37, "SW1", "allowed vlan 10,20", "allowed vlan 10"),
            (37, "SW1", "interface Port-channel1", "interface Port-channel1\n switchport trunk native vlan 20"),
            (44, "R2", "end\n", "ip route 10.3.3.33 255.255.255.255 Null0\nend\n"),
            (44, "R2", " ip access-group 101 in\n", ""),
            (44, "R2", " ip ospf 1 area 0\naccess-list", "access-list"),
            (45, "R2", "end\n", "ip prefix-list EXPORT seq 20 permit 192.0.2.0/24\nend\n"),
            (45, "R1", "end\n", "ip route 10.3.3.33 255.255.255.255 Null0\nend\n"),
            (45, "R2", " neighbor 10.12.0.1 prefix-list EXPORT out\n", ""),
            (46, "R2", "end\n", "interface Loopback99\n ip address 10.99.99.99 255.255.255.255\nend\n"),
            (46, "R1", "interface Tunnel0", "interface Tunnel0\n shutdown"),
            (46, "R1", "end\n", "ip route 10.3.3.3 255.255.255.255 10.12.0.2\nend\n"),
            (47, "R1", "end\n", "ip route 10.3.3.3 255.255.255.255 10.12.0.2\nend\n"),
            (47, "R2", " ipv6 ospf 1 area 0\n", ""),
            (47, "R2", " ipv6 ospf 1 area 0\nend", "end"),
            (48, "R1", "ip sla schedule 7 life forever start-time now\n", ""),
            (48, "R2", " ip access-group 101 in\n", ""),
            (48, "R1", "track 7 ip sla 7 reachability\n", ""),
        ]:
            with self.subTest(lab=n, host=host, line=old, change=new):
                data = sample(n)
                cfg = data[host][m.RUN]
                self.assertIn(old, cfg)
                data[host][m.RUN] = cfg.replace(old, new, 1)
                self.assertFalse(all(m.grade(n, data).values()))

    def test_paired_mixed_tickets(self):
        self.assertEqual(set(m.SLUG), {37,44,45,46,47,48})
        for n in m.SLUG:
            baseline = sample(n)
            original = {h: d[m.RUN] for h, d in baseline.items()}
            # Retain completely healthy route tables and ping results.
            for ticket in (1, 2, 3):
                with self.subTest(lab=n, ticket=ticket):
                    data = sample(n)
                    for node in m.topology(n, ticket)["nodes"]:
                        data[node["label"]][m.RUN] = node["configuration"]+"end\n"
                    self.assertFalse(all(m.grade(n, data).values()), n)
                    h = "SW1" if n == 37 else "R1"
                    cmd = "ping 10.37.10.2" if n == 37 else m.V6PING if n == 47 else m.PING
                    data[h][cmd] += "\nSuccess rate is 0 percent (0/5)"
                    self.assertFalse(all(m.grade(n, data).values()), n)
                    for host, cfg in original.items():
                        data[host][m.RUN] = cfg
                    self.assertFalse(all(m.grade(n, data).values()), n)

    def test_paired_decisions(self):
        for n in (21, 22):
            length = len(a.DECISIONS[n])
            for wrong in ((0, 1), (2, length+1)):
                answers = ["1"] * (length+2)
                for i in wrong:
                    answers[i] = "2"
                with patch("builtins.input", side_effect=answers), patch("random.SystemRandom.shuffle"), \
                        redirect_stdout(io.StringIO()):
                    scores = a.decide(n)
                self.assertEqual(sum(scores.values()), length-2)

    def test_hierarchical_qos_iosv_indentation(self):
        data = evidence(17)
        key = "R1", "show running-config"
        data[key] = data[key].replace("  service-policy QUEUE", "   service-policy QUEUE")
        self.assertTrue(all(a.evaluate(17, data).values()))
        data[key] = data[key].replace("   service-policy QUEUE", "   service-policy OTHER")
        self.assertFalse(all(a.evaluate(17, data).values()))

    def test_contradictory_outputs(self):
        for n in a.IOS:
            for host, cmd, *_ in a.OPS[n]:
                if cmd.startswith("ping "):
                    data = evidence(n)
                    data[host, cmd] += "\nSuccess rate is 80 percent (4/5)"
                    self.assertFalse(all(a.evaluate(n, data).values()), (n, cmd))
        data = evidence(29)
        key = ("R1", "show route-map PBR")
        first = data[key]
        data[key] = (first.replace("4 packets", "0 packets") + "\n" +
                     first.replace("sequence 10", "sequence 20").replace("H2-ONLY", "WEB"))
        self.assertFalse(all(a.evaluate(29, data).values()))

    def test_pasted_configurations_cannot_be_combined(self):
        for n in a.IOS:
            data = evidence(n)
            key = next(iter(a.rules(n))), "show running-config"
            data[key] += "\n" + data[key]
            self.assertFalse(all(a.evaluate(n, data).values()), n)
        for n in m.SLUG:
            data = sample(n)
            device = next(iter(data.values()))
            device[m.RUN] += "\n" + device[m.RUN]
            self.assertFalse(all(m.grade(n, data).values()), n)

    def test_real_control_formats(self):
        self.assertTrue(a.control_ok("absent", "% Subnet not in table\nR4#"))
        self.assertFalse(a.control_ok("summary", 'Routing entry for 10.1.16.0/23\n'
                                              ' Known via "ospf 1", type intra area'))
        good = " *>   203.0.113.0  0.0.0.0   0   32768 i\nTotal number of prefixes 1"
        self.assertTrue(a.control_ok("export", good))
        for bad in (good.replace("0.0.0.0", "10.12.0.2"), good.replace("*>", "* "),
                    good.replace("113.0 ", "113.0/25 "), good + "\n" + good):
            self.assertFalse(a.control_ok("export", bad))

    def test_controls(self):
        for n, h, cmd, bad in [
            (3, "R1", "show ip bgp neighbors 10.13.0.2 advertised-routes",
             " *> 203.0.113.0/24 0.0.0.0\n *> 198.51.100.0/24 10.12.0.2\nTotal number of prefixes 2"),
            (17, "R1", "show policy-map interface Gi0/1",
             "Service-policy output: WAN\nClass-map: VOICE\n 5 packets,\nPriority: 1%\nClass-map: OTHER\nPriority: 20%"),
            (17, "R1", "show policy-map interface Gi0/0",
             "Service-policy input: MARK\nClass-map: GUEST-CM\n 5 packets,\nPackets marked 0\nClass-map: OTHER\nPackets marked 5"),
            (29, "R1", "show access-lists H2-ONLY",
             "Extended IP access list H2-ONLY\n 5 deny ip any any (5 matches)\n"
             " 10 permit ip host 10.1.0.12 any (45 matches)"),
            (34, "R4", "show ip route 10.1.18.0", "Routing entry for 10.1.18.0/24"),
            (34, "R4", "show ip route 10.1.16.0", "% Network not in table"),
        ]:
            data = evidence(n)
            data[h, cmd] = bad
            self.assertFalse(all(a.evaluate(n, data).values()), n)
