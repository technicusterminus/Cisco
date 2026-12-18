"""Positive and single-fault controls for the 18B console parser."""
import io
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import abnahme
import rspan

SW1 = """Session 2
Type : Remote Source Session
Source Ports :
    RX Only : Et0/0
Dest RSPAN VLAN : 901
"""
for vlans in ("10,901", "10", "10,901"):
    SW1 += f"""Port   Vlans allowed on trunk
Et0/3  {vlans}
Port   Vlans allowed and active in management domain
Et0/3  {vlans}
Port   Vlans in spanning tree forwarding state and not pruned
Et0/3  {vlans}
"""
SW2 = """Session 2
Type : Remote Destination Session
Source RSPAN VLAN : 901
Destination Ports : Et0/2
"""
TX = ""
ANA = "listening on eth0, link-type EN10MB (Ethernet)\n"
for n in (51,52,53):
    TX += f"PING 192.0.2.12 (192.0.2.12): {n} data bytes\n"
    for seq in range(4):
        TX += f"{n+8} bytes from 192.0.2.12: seq={seq} ttl=42 time=1 ms\n"
        if n != 52:
            ANA += f"IP 192.0.2.11 > 192.0.2.12: ICMP echo request, id {n}, seq {seq}, length {n+8}\n"
    TX += "4 packets transmitted, 4 packets received, 0% packet loss\n"
ANA += "^C\n8 packets captured\n8 packets received by filter\n0 packets dropped by kernel\n"
BLOCKS = (SW1,SW2,TX,ANA)


class Rspan(unittest.TestCase):
    def test_controls(self):
        self.assertTrue(all(rspan.grade(*BLOCKS).values()))
        for index,old,new in [
            (0,"RX Only","Both"), (0,"Et0/0","Et0/1"), (0,"10\n","10,901\n"),
            (0,"10,901","10"), (1,"901","999"), (1,"Et0/2","Et0/1"),
            (2,"52 data","51 data"), (2,"4 packets received","3 packets received"),
            (2,"60 bytes","59 bytes"), (3,"request","reply"), (3,"seq 2","seq 1"),
            (3,"length 59","length 60"), (3,"0 packets dropped","1 packets dropped"),
            (3,"8 packets captured",""), (3,"192.0.2.11","192.0.2.10"),
        ]:
            with self.subTest(fault=(index,old,new)):
                blocks=list(BLOCKS)
                blocks[index]=blocks[index].replace(old,new,1)
                self.assertFalse(all(rspan.grade(*blocks).values()))
        for bad in ("", ANA+ANA, ANA+"ICMP echo reply", ANA.split("^C")[0]):
            self.assertFalse(all(rspan.grade(SW1,SW2,TX,bad).values()))

    def test_separate_and_full_assessment(self):
        with patch("sys.argv",["abnahme.py","18","--rspan"]), patch.dict(os.environ,ENCOR_PROFILE="1"), \
                patch.object(abnahme,"read_block",side_effect=BLOCKS), redirect_stdout(io.StringIO()):
            self.assertEqual(abnahme.main(),0)
        with patch.object(abnahme,"read_block",side_effect=[""]*2+list(BLOCKS)+[""]*3), \
                patch.object(abnahme,"decide",return_value={"a":True,"b":True}), redirect_stdout(io.StringIO()):
            result=abnahme.assess_ios(18)
        self.assertEqual(len(result),19)
        self.assertEqual(sum(result.values()),9)
