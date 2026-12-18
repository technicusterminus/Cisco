"""Lab 18B – offline grading of four CML console transcripts."""
import re


def field(text, key, value):
    return re.findall(rf"^[ \t]*{key}[ \t]*:[ \t]*(.*)$", text, re.M) == [value]


def trunks(text, heading):
    return re.findall(rf"^Port\s+{heading}\s+Et0/3[ \t]+(\S+)$", text, re.M)


def ping_series(text, size, target="192.0.2.12"):
    replies = re.findall(rf"^(\d+) bytes from {re.escape(target)}: seq=(\d+) ", text, re.M)
    return (text.startswith(f"{target} ({target}): {size} data bytes\n")
            and replies == [(str(size + 8), str(i)) for i in range(4)]
            and text.count("packets transmitted") == 1
            and "4 packets transmitted, 4 packets received, 0% packet loss" in text)


def grade(sw1, sw2, tx, ana2):
    sw1, sw2, tx, ana2 = (
        "\n".join(line.rstrip() for line in block.splitlines())
        for block in (sw1, sw2, tx, ana2)
    )
    source = (re.findall(r"^Session (\d+)$", sw1, re.M) == ["2"]
              and field(sw1, "Type", "Remote Source Session")
              and field(sw1, "RX Only", "Et0/0")
              and not re.search(r"^\s*(Both|TX Only)\s*:", sw1, re.M)
              and field(sw1, "Dest RSPAN VLAN", "901"))
    dest = (re.findall(r"^Session (\d+)$", sw2, re.M) == ["2"]
            and field(sw2, "Type", "Remote Destination Session")
            and field(sw2, "Source RSPAN VLAN", "901")
            and field(sw2, "Destination Ports", "Et0/2"))
    stages = ["10,901", "10", "10,901"]
    transport = all(trunks(sw1, heading) == stages for heading in (
        "Vlans allowed on trunk", "Vlans allowed and active in management domain",
        "Vlans in spanning tree forwarding state and not pruned"))
    bursts = re.split(r"^PING ", tx, flags=re.M)[1:]
    original = len(bursts) == 3 and all(ping_series(b, n) for b, n in zip(bursts, (51,52,53)))
    frames = re.findall(
        r"^IP 192\.0\.2\.11 > 192\.0\.2\.12: ICMP echo request, id (\d+), seq (\d+), length (\d+)$",
        ana2, re.M)
    expected = [(str(i), length) for length in ("59","61") for i in range(4)]
    copies = ([(seq, size) for _, seq, size in frames] == expected
              and len({row[0] for row in frames[:4]}) == len({row[0] for row in frames[4:]}) == 1
              and frames[0][0] != frames[4][0])
    capture = (ana2.count("listening on ") == 1 and "listening on eth0," in ana2
               and ana2.count("ICMP") == 8
               and re.findall(r"(\d+) packets captured", ana2) == ["8"]
               and re.findall(r"(\d+) packets dropped by kernel", ana2) == ["0"]
               and ana2.index("listening on ") < ana2.index("ICMP")
               and ana2.rindex("ICMP") < ana2.index("8 packets captured"))
    return {
        "SW1 · Session 2, nur Eingang Et0/0 nach VLAN 901": source,
        "SW2 · Session 2, VLAN 901 nach Et0/2": dest,
        "SW1 · VLAN 901 weitergeleitet, entfernt und wiederhergestellt, VLAN 10 bleibt": transport,
        "TX · drei vollständige Ping-Serien mit je vier Antworten": original,
        "ANA2 · genau acht Pakete in einem vollständigen Mitschnitt ohne Drops": capture,
        "ANA2 · nur Requests der ersten und letzten Serie mit Sequenzen 0–3": copies and capture,
        "Gegenprobe · Originalverkehr bleibt, Kopien nur mit Transport-VLAN": (
            transport and original and capture and copies),
    }


def assess(read_block):
    print("18B · Pro Konsole nur diesen Durchgang einfügen, mit DONE auf eigener Zeile beenden.")
    blocks = []
    for prompt in (
        "SW1 · show monitor session 2 und dreimal show interfaces trunk in Reihenfolge",
        "SW2 · show monitor session 2",
        "TX · drei Ping-Ausgaben mit 51, 52 und 53 Datenbytes",
        "ANA2 · ein tcpdump von listening on eth0 bis packets dropped by kernel",
    ):
        print(prompt)
        blocks.append(read_block())
    return grade(*blocks)
