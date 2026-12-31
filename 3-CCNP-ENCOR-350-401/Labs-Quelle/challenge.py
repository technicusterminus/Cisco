"""Challenge mode on isolated repair topologies. No production endpoints."""
from itertools import combinations
import random
import re
import secrets
import time

from blind_pool import CASES
import traffic_checks as traffic


def draw(lab):
    """Choose a compatible set of up to three faults spanning as many goals as possible."""
    faults = lab["faults"]
    codes = CASES[lab["num"]][0].split()
    if len(codes) == 1:
        codes *= len(faults)
    ids = list(range(1, len(faults) + 1))
    candidates = []
    for count in range(min(3, len(ids)), 1, -1):
        for group in combinations(ids, count):
            if any(set(group).intersection(faults[k-1].get("nicht_mit", ())) for k in group):
                continue
            width = len({codes[k-1] for k in group})
            candidates.append((width, group))
        if candidates:
            break
    if not candidates:
        raise ValueError("Keine kompatible Mehrfachstörung")
    width = max(score for score, _ in candidates)
    return secrets.choice([group for score, group in candidates if score == width])


def verify_traffic(number, dev):
    """Probe the isolated data plane after submission using fresh traffic and counter deltas."""
    host, commands, probes = traffic.PLANS[number]

    def snapshot():
        return [v for label, command in commands for v in traffic.counters(label, dev.run(host, command))]

    for probe in probes:
        if probe.success:
            dev.run(probe.sender, f"ping {probe.ping} repeat 2 timeout 1")
    time.sleep(3)
    for probe in probes:
        before = snapshot()
        count, size = random.randint(3, 7), random.randint(80, 140)
        output = dev.run(probe.sender, f"ping {probe.ping} repeat {count} size {size} timeout 1")
        output = output.replace("\r", "")
        if not re.search(r"Success rate is \d+ percent \(\d+/\d+\)", output):
            raise ValueError("Keine vollständige Ping-Antwort")
        if not traffic.ping_ok(output, probe, count, size):
            return False
        for attempt in range(5):
            time.sleep(2)
            after = snapshot()
            if len(before) != len(probe.expected) or len(after) != len(before):
                raise ValueError("Messwerte unvollständig")
            delta = [b-a for a, b in zip(before, after)]
            if any(v < 0 for v in delta):
                raise ValueError("Zähler während der Messung zurückgesetzt")
            if any(v != 0 and expected is False for v, expected in zip(delta, probe.expected)):
                return False
            if all(v >= count or expected is not True for v, expected in zip(delta, probe.expected)):
                break
        else:
            return False
    return True
