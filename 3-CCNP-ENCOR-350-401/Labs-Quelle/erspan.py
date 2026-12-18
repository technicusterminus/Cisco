"""Lab 18C – offline checks for a CSR1000v and Alpine tcpdump -xx."""
from collections import Counter
from ipaddress import IPv4Address
import re

from rspan import field, ping_series


def frames(text):
    """Read Ethernet frames and reject gaps in tcpdump's hexadecimal offsets."""
    packets = []
    for offset, words in re.findall(r"(?m)^[ \t]*0x([0-9a-f]+):[ \t]*(.*)$", text):
        if int(offset, 16) == 0:
            packets.append(bytearray())
        if not packets or len(packets[-1]) != int(offset, 16):
            raise ValueError("Lücke im Hexdump")
        packets[-1].extend(bytes.fromhex(words))
    return packets


def ipv4(frame):
    if len(frame) < 34 or frame[12:14] != b"\x08\x00":
        raise ValueError("Ethernet/IPv4 fehlt")
    ip = frame[14:]
    length = int.from_bytes(ip[2:4], "big")
    header = (ip[0] & 15) * 4
    if ip[0] >> 4 != 4 or not 20 <= header <= length <= len(ip):
        raise ValueError("IPv4-Länge")
    if int.from_bytes(ip[6:8], "big") & 0x3fff:
        raise ValueError("Fragment")
    return (str(IPv4Address(bytes(ip[12:16]))), str(IPv4Address(bytes(ip[16:20]))),
            ip[9], ip[header:length])


def decode(frame):
    src, dst, proto, gre = ipv4(frame)
    # The lab uses sequence-numbered GRE, eight bytes of ERSPAN II, then Ethernet.
    if (src, dst, proto) != ("198.51.100.1", "198.51.100.2", 47):
        raise ValueError("Transport")
    if gre[:4] != b"\x10\x00\x88\xbe" or len(gre) < 30 or gre[8] >> 4 != 1:
        raise ValueError("GRE/ERSPAN II")
    session = int.from_bytes(gre[10:12], "big") & 0x3ff
    inner = gre[16:]
    if inner[12:14] == b"\x08\x06":  # ARP from the source port
        return session, None
    sender, target, protocol, echo = ipv4(inner)
    if protocol != 1:  # e.g. DHCP from Alpine
        return session, None
    if len(echo) < 8:
        raise ValueError("ICMP abgeschnitten")
    if (sender, target) != ("192.0.2.2", "192.0.2.1") or echo[:2] != b"\x08\x00":
        return session, "unexpected"
    return session, (len(echo), int.from_bytes(echo[6:8], "big"), bytes(echo[4:6]))


def grade(csr, tx, cap, report=None):
    csr, tx, cap = (
        "\n".join(line.rstrip() for line in block.splitlines())
        for block in (csr, tx, cap)
    )
    sessions = re.split(r"(?m)^Session 1$", csr)[1:]
    source = len(sessions) == 3 and all(
        field(s, "Type", "ERSPAN Source Session")
        and field(s, "RX Only", "Gi2")
        and not re.search(r"^\s*(Both|TX Only)\s*:", s, re.M)
        for s in sessions)
    destination = len(sessions) == 3 and all(
        field(s, "Destination IP Address", "198.51.100.2")
        and field(s, "Origin IP Address", "198.51.100.1")
        and field(s, "Destination ERSPAN ID", "10") for s in sessions)
    states = len(sessions) == 3 and all(
        field(s, "Status", "Admin " + status)
        for s, status in zip(sessions, ("Enabled", "Disabled", "Enabled")))
    bursts = re.split(r"^PING ", tx, flags=re.M)[1:]
    original = len(bursts) == 3 and all(
        ping_series(b, n, "192.0.2.1") for b, n in zip(bursts, (51,52,53)))

    capture = transport = mirrored = False
    try:
        packets = frames(cap)
        capture = (len(packets) >= 8 and cap.count("listening on ") == 1
                   and "listening on eth0," in cap
                   and re.findall(r"(\d+) packets captured", cap) == [str(len(packets))]
                   and re.findall(r"(\d+) packets dropped by kernel", cap) == ["0"]
                   and cap.index("listening on ") < cap.index("0x0000:")
                   and cap.rindex("0x0000:") < cap.index("packets captured")
                   < cap.index("packets dropped by kernel"))
        decoded = [decode(packet) for packet in packets]
        transport = capture and all(sid == 10 for sid, _ in decoded)
        echoes = [echo for _, echo in decoded if isinstance(echo, tuple)]
        unexpected = sum(echo == "unexpected" for _, echo in decoded)
        if report:
            counts = Counter(e[0] for e in echoes)
            series = " / ".join(str(counts[n]) for n in (59,60,61))
            report(f"CAP · Requests A / B / C = {series} · abweichende ICMP-Pakete = {unexpected}")
            if decoded:
                report("ERSPAN-IDs im Mitschnitt · " + ", ".join(map(str, sorted({s for s, _ in decoded}))))
        mirrored = (capture and not unexpected and [(size, seq) for size, seq, _ in echoes] ==
                    [(size, seq) for size in (59,61) for seq in range(4)]
                    and len({e[2] for e in echoes[:4]}) == len({e[2] for e in echoes[4:]}) == 1
                    and echoes[0][2] != echoes[4][2])
    except ValueError as exc:
        # Partial or malformed console output must never prove a negative.
        if report:
            report(f"CAP · Hexdump prüfen ({exc})")
    return {
        "CSR · Session 1 nur Gi2 RX": source,
        "CSR · Ursprung, Ziel und ERSPAN-ID 10": destination,
        "CSR · Enabled → Disabled → Enabled": states,
        "TX · dreimal 4/4 Antworten von 192.0.2.1": original,
        "CAP · ein vollständiger Hexdump ohne Kernel-Drops": capture,
        "CAP · 198.51.100.1 → 198.51.100.2, GRE 0x88be, ERSPAN II und ID 10": transport,
        "Gegenprobe · 4/0/4 Requests ohne Replies bei laufendem Originalverkehr":
            states and original and mirrored,
    }


def assess(read_block):
    print("18C · Je Konsole einen Block einfügen, mit DONE auf eigener Zeile beenden.")
    blocks = []
    for prompt in (
        "CSR · dreimal show monitor session 1 in Reihenfolge A, B, C",
        "TX · drei Ping-Ausgaben mit 51, 52 und 53 Datenbytes an 192.0.2.1",
        "CAP · tcpdump -xx von listening on eth0 bis packets dropped by kernel",
    ):
        print(prompt)
        blocks.append(read_block())
    return grade(*blocks, report=print)
