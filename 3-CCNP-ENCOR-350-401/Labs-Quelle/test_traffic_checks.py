"""Console fixtures. No controller or privileged access needed."""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import traffic_checks as t
import mixed_cases as m
from test_mixed_cases import sample
from test_abnahme import FLOW_CACHE


def ping(destination, source="", blocked=False):
    return (f"Sending 5, 100-byte ICMP Echos to {destination}, timeout is 1 seconds:\n"
            + (f"Packet sent with a source address of {source}\n" if source else "")
            + ("Success rate is 0 percent (0/5)" if blocked else "Success rate is 100 percent (5/5)"))


def blocks(n):
    parts = outputs(n)
    probes = iter(t.PLANS[n][2])
    for i, part in enumerate(parts):
        if part.startswith("Sending "):
            probe = next(probes)
            parts[i] = f"{probe.sender}#ping {probe.ping} repeat 5 size 100 timeout 1\n"+part
    return parts


def outputs(n):
    if n in (44,48):
        line = "Extended IP access list 101\n 10 deny icmp host 10.1.1.1 host 10.3.3.33 echo"
        return [line, ping("10.3.3.3", "10.1.1.1"), line,
                ping("10.3.3.33", "10.1.1.1", True), line+" (5 matches)"]
    if n == 10:
        def acl(p, d):
            return ("Extended IP access list DMZ-IN\n"
                    f" 6 permit icmp 172.16.0.0 0.0.0.255 192.168.10.0 0.0.0.255 echo-reply ({p} matches)\n"
                    f" 10 deny ip 172.16.0.0 0.0.0.255 192.168.10.0 0.0.0.255 ({d} matches)")
        return [acl(2, 8), ping("172.16.0.10"), acl(7, 8),
                ping("192.168.10.11", blocked=True), acl(7, 13)]
    if n == 14:
        sa = "interface: Tunnel0\n current_peer 203.0.113.1 port 500\n #pkts encaps: {}, #pkts decaps: {}"
        return [sa.format(25,23), ping("192.168.2.1","192.168.1.1"), sa.format(31,28)]
    if n == 17:
        voice = "Service-policy output: WAN\n Class-map: VOICE (match-any)\n {} packets, 700 bytes"
        guest = "Service-policy input: MARK\n Class-map: GUEST-CM (match-all)\n QoS Set\n dscp default\n Packets marked {}"
        return [voice.format(10), guest.format(65), ping("10.0.20.10"), voice.format(15),
                guest.format(65), ping("10.0.20.10"), voice.format(15), guest.format(70)]
    if n == 18:
        return ["Current entries: 0", ping("10.20.20.10"), FLOW_CACHE]
    if n == 29:
        pbr = ("route-map PBR, permit, sequence 10\n  ip address (access-lists): H2-ONLY\n"
               "  Policy routing matches: {} packets, 500 bytes\nroute-map PBR, permit, sequence 20\n"
               "  Policy routing matches: 999 packets, 100000 bytes")
        return [pbr.format(45), ping("192.0.2.44"), pbr.format(50), ping("192.0.2.44"), pbr.format(50)]
    raise ValueError(n)


class Traffic(unittest.TestCase):
    def run_measurement(self, n, data):
        with patch("random.randint", side_effect=[5,100,5,100]), redirect_stdout(io.StringIO()):
            return t.measure(n, iter(data).__next__)

    def test_good_stale_and_truncated(self):
        for n in t.PLANS:
            with self.subTest(lab=n):
                data = blocks(n)
                self.assertTrue(self.run_measurement(n, data))
                length = len(t.PLANS[n][1])
                stale = data[:]
                stale[length+1:2*length+1] = data[:length]
                if n in (44,48):
                    stale[-1] = stale[0]
                self.assertFalse(self.run_measurement(n, stale))
                self.assertFalse(self.run_measurement(n, data[:-1]+["--More--"]))
                self.assertFalse(self.run_measurement(n, data[:-1]))

    def test_present_counter_prompt_must_match_console(self):
        for n, (host, commands, _) in t.PLANS.items():
            with self.subTest(lab=n):
                data = blocks(n)
                data[0] = f"{host}#{commands[0][1]}\n" + data[0]
                self.assertTrue(self.run_measurement(n, data))
                data[0] = data[0].replace(host + "#", "OTHER#", 1)
                self.assertFalse(self.run_measurement(n, data))

    def test_equivalent_marking_and_acl_notation(self):
        data = [part.replace("dscp default", "dscp 0") for part in blocks(17)]
        self.assertTrue(self.run_measurement(17, data))
        for n in (44, 48):
            data = [part.replace("host 10.3.3.33", "10.3.3.33 0.0.0.0") for part in blocks(n)]
            self.assertTrue(self.run_measurement(n, data))
            for suffix in (" log", " log-input"):
                with self.subTest(lab=n, suffix=suffix):
                    logged = [part.replace(" echo", " echo" + suffix) for part in data]
                    self.assertTrue(self.run_measurement(n, logged))
                    logged[-1] = logged[0]
                    self.assertFalse(self.run_measurement(n, logged))

    def test_control_traffic_and_source(self):
        for n, i, old, new in [(17,6,"15 packets","20 packets"), (29,4,"50 packets","55 packets"),
                               (17,2,"tos 184","tos 0"), (17,5,"H3#","H1#"),
                               (10,4,"13 matches","12 matches"), (14,2,"28","0"),
                               (44,1,"10.1.1.1","10.1.1.2"), (48,1,"100-byte","99-byte"),
                               (18,1,"10.20.20.10","10.20.20.11")]:
            data = blocks(n)
            self.assertIn(old, data[i])
            data[i] = data[i].replace(old,new)
            self.assertFalse(self.run_measurement(n, data), n)

    def test_scoped_counter_evidence(self):
        # A matching number elsewhere in the output is not evidence for the
        # selected ACL, tunnel, service policy, NetFlow record or PBR clause.
        for n, i, old, new in [
                (10, 4, "DMZ-IN", "DMZ-IN\nExtended IP access list OLD"),
                (14, 2, "#pkts encaps", "interface: Tunnel9\n current_peer 203.0.113.9 port 500\n #pkts encaps"),
                (17, 3, "VOICE (", "VOICE-OLD ("),
                (17, 6, "output: WAN", "output: WAN-BACKUP"),
                (17, 7, "dscp default", "dscp ef"),
                (18, 2, "IP PROTOCOL:", "IP PROTOCOL: 17\nIP PROTOCOL:"),
                (29, 2, "H2-ONLY", "H2-ONLY\n  ip address (access-lists): ALL"),
                (44, 4, "list 101", "list 101\nExtended IP access list 102"),
                (48, 4, "list 101", "list 101\nExtended IP access list 102")]:
            with self.subTest(lab=n, change=old):
                data = blocks(n)
                self.assertIn(old, data[i])
                data[i] = data[i].replace(old, new)
                self.assertFalse(self.run_measurement(n, data))

    def test_qos_staff_does_not_increment_guest(self):
        data = blocks(17)
        data[4] = data[4].replace("marked 65", "marked 70")
        data[7] = data[7].replace("marked 70", "marked 75")
        self.assertFalse(self.run_measurement(17, data))

    def test_incomplete_ping_is_not_valid_evidence(self):
        for n, (_, commands, _) in t.PLANS.items():
            with self.subTest(lab=n):
                data = blocks(n)
                data[len(commands)] += "\n--More--"
                self.assertFalse(self.run_measurement(n, data))

    def test_stale_counters_block_full_credit(self):
        for n in t.PLANS:
            score = {"first": True, "second": True}
            data = blocks(n)
            if n in (44,48):
                data[-1] = data[0]
            else:
                width = len(t.PLANS[n][1])
                data[width+1:2*width+1] = data[:width]
            with patch("random.randint", side_effect=[5,100,5,100]), redirect_stdout(io.StringIO()):
                t.require(n, score, "first", iter(data).__next__)
            self.assertEqual(len(score), 2)
            self.assertEqual(sum(score.values()), 1)

    def test_ospf_network_and_acl_alias(self):
        for n in (44,46,48):
            data = sample(n)
            cfg = data["R1"][m.RUN].replace("interface Loopback1\n ip address 10.1.1.1 255.255.255.255\n ip ospf 1 area 0",
                                            "interface Loopback1\n ip address 10.1.1.1 255.255.255.255")
            data["R1"][m.RUN] = cfg.replace("router ospf 1\n", "router ospf 1\n network 10.1.1.1 0.0.0.0 area 0\n")
            if n != 46:
                data["R2"][m.RUN] = data["R2"][m.RUN].replace("host 10.3.3.33","10.3.3.33 0.0.0.0")
            self.assertTrue(all(m.grade(n,data).values()),n)
            data["R1"][m.RUN] = data["R1"][m.RUN].replace("0.0.0.0 area 0","0.0.0.0 area 1")
            self.assertFalse(all(m.grade(n,data).values()),n)
