"""Independent synthetic ERSPAN II frames for Lab 18C."""
import io
import os
import struct
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import abnahme
import erspan
import test_abnahme
import test_rspan

CSR = "".join(f"""Session 1
Type                     : ERSPAN Source Session
Status                   : Admin {state}
Source Ports             :
    RX Only              : Gi2
Destination IP Address   : 198.51.100.2
Destination ERSPAN ID    : 10
Origin IP Address        : 198.51.100.1
""" for state in ("Enabled", "Disabled", "Enabled"))
TX = test_rspan.TX.replace("192.0.2.12", "192.0.2.1")


def packet(size, seq, sid=10, icmp=8):
    ethernet = bytes(12) + b"\x08\x00"
    inner = (ethernet + bytes.fromhex("4500") + struct.pack("!H", size+20)
             + bytes.fromhex("0000 4000 4001 0000 c000 0202 c000 0201")
             + struct.pack("!BBHHH", icmp, 0, 0, size, seq) + bytes(size-8))
    gre = struct.pack("!HHIHHI", 0x1000, 0x88be, seq, 0x1001, sid, 0) + inner
    return (ethernet + bytes.fromhex("4500") + struct.pack("!H", len(gre)+20)
            + bytes.fromhex("0000 4000 ff2f 0000 c633 6401 c633 6402") + gre)


def dump(packets):
    lines = ["listening on eth0, link-type EN10MB (Ethernet)"]
    for frame in packets:
        for pos in range(0, len(frame), 16):
            lines.append(f"\t0x{pos:04x}:  {frame[pos:pos+16].hex(' ', -2)}")
    return "\n".join(lines + ["^C", f"{len(packets)} packets captured", "0 packets dropped by kernel"])


PACKETS = [packet(size, i) for size in (59,61) for i in range(4)]
CAP = dump(PACKETS)
BLOCKS = (CSR, TX, CAP)


class Erspan(unittest.TestCase):
    def test_controls(self):
        self.assertTrue(all(erspan.grade(*BLOCKS).values()))
        for index, old, new in [
            (0,"RX Only","Both"), (0,"Gi2","Gi1"), (0,"Disabled","Enabled"),
            (0,"198.51.100.2","198.51.100.3"), (0,"ID    : 10","ID    : 11"),
            (1,"60 bytes","61 bytes"), (1,"4 packets received","3 packets received"),
            (2,"0 packets dropped","1 packets dropped"), (2,"8 packets captured","7 packets captured"),
            (2,"88be","22eb"), (2,"c633","c634"), (2,"0202","0203"),
            (2,"0x0010","0x0020"), (2,"4001","4002"),
        ]:
            with self.subTest(fault=(index,old,new)):
                blocks = list(BLOCKS)
                self.assertIn(old, blocks[index])
                blocks[index] = blocks[index].replace(old,new,1)
                self.assertFalse(all(erspan.grade(*blocks).values()))
        for bad in (packet(59,0,sid=11), packet(59,0,icmp=0), packet(59,1),
                    packet(60,0), PACKETS[0][:-1]):
            self.assertFalse(all(erspan.grade(CSR,TX,dump([bad]+PACKETS[1:])).values()))
        for bad in ("", CAP+CAP, CAP.split("^C")[0], dump(PACKETS + [packet(60,0)])):
            self.assertFalse(all(erspan.grade(CSR,TX,bad).values()))

    def test_cli_and_full_lab(self):
        with patch("sys.argv",["abnahme.py","18","--erspan"]), patch.dict(os.environ,ENCOR_PROFILE="1"), \
                patch.object(abnahme,"read_block",side_effect=BLOCKS), redirect_stdout(io.StringIO()):
            self.assertEqual(abnahme.main(),0)
        inputs = []
        for block in test_abnahme.evidence(18).values():
            inputs.extend([*block.splitlines(), "DONE"])
        from test_traffic_checks import blocks
        for block in blocks(18):
            inputs.extend([*block.splitlines(), "DONE"])
        inputs.extend(["1","1"])
        for block in test_rspan.BLOCKS + BLOCKS:
            inputs.extend([*block.splitlines(), "DONE"])
        with patch("sys.argv",["abnahme.py","18"]), patch.dict(os.environ,ENCOR_PROFILE="0"), \
                patch("random.SystemRandom.shuffle"), patch("random.randint", side_effect=[5,100]), \
                patch("builtins.input",side_effect=inputs), \
                redirect_stdout(io.StringIO()) as output:
            self.assertEqual(abnahme.main(),0)
            self.assertIn("19 / 19", output.getvalue())
