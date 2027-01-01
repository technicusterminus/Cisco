"""Grade a scoped target-state worksheet or an actual console configuration."""
import re

import abnahme as a


def target_rows(s):
    """Desired rows are keyed by the complete IOS configuration scope."""
    expected = []
    for edit in s.edits:
        matches = [t for t in a.facts(s.base[s.host]) if t[-1] == a.norm(edit.line)
                   and (not edit.section or t[0] == edit.section)]
        if len(matches) != 1:
            raise ValueError(f"{s.id} · Zielkontext nicht eindeutig")
        context = matches[0][:-1]
        # Removing a surplus ACE is the whole action here. Keep sequence 50.
        cmd = "no 45" if s.lab == 10 and edit.line.startswith("50 deny ") else edit.line
        expected.append(tuple(s.translate(x, s.host) for x in (*context, cmd)))
    return expected


def answer(s):
    """Reference worksheet for delayed feedback only. Never embedded in the YAML."""
    if s.intact:
        return "KEEP"
    lines = []
    previous = ()
    for row in target_rows(s):
        for i, line in enumerate(row):
            if i < len(row)-1 and previous[:i+1] == row[:i+1]:
                continue
            lines.append(" " * i + line)
        previous = row[:-1]
    return "\n".join(lines)


def normalized(line):
    text = a.norm(line.lower())
    text = re.sub(r"^int ", "interface ", text)
    text = re.sub(r"\b(?:gi|gig|gigabitethernet) *(?=\d+/)", "gigabitethernet", text)
    text = re.sub(r"^interface (?:po|port-channel) *(?=\d)", "interface port-channel", text)
    text = re.sub(r"^interface (?:lo|loopback) *(?=\d)", "interface loopback", text)
    text = re.sub(r"^interface (?:tu|tunnel) *(?=\d)", "interface tunnel", text)
    text = re.sub(r"^(neighbor \S+ send-community) standard$", r"\1", text)
    text = re.sub(r"^spanning-tree portfast edge$", "spanning-tree portfast", text)
    text = re.sub(r"^(permit tcp any any eq )www$", r"\g<1>80", text)
    text = re.sub(r"^ip route (.*) null 0$", r"ip route \1 null0", text)
    return re.sub(r" area 0\.0\.0\.0$", " area 0", text)


def worksheet(s, text):
    """Accept unindented CLI blocks, any section order and common aliases."""
    if s.intact or text.strip().upper() == "KEEP":
        return {"Änderungsbedarf korrekt erkannt": s.intact and text.strip().upper() == "KEEP"}
    expected = [tuple(map(normalized, row)) for row in target_rows(s)]
    headers = {row[:i] for row in expected for i in range(1,len(row))}
    ctx = ()
    seen = set()
    invalid = False
    for raw in text.splitlines():
        cmd = normalized(raw)
        if not cmd or cmd in ("conf t", "configure terminal"):
            continue
        if cmd in ("exit", "exit-address-family", "exit-af-interface"):
            ctx = ctx[:-1]
            continue
        if cmd in ("!", "end"):
            ctx = ()
            continue
        if (cmd,) in headers:
            ctx = (cmd,)
            continue
        if ctx + (cmd,) in headers:
            ctx += (cmd,)
            continue
        if ctx and ctx[:-1] + (cmd,) in headers:
            # Compact running-config style with several sibling classes.
            ctx = ctx[:-1] + (cmd,)
            continue
        if ctx + (cmd,) in expected:
            seen.add(ctx + (cmd,))
        elif (cmd,) in expected:
            ctx = ()
            seen.add((cmd,))
        else:
            invalid = True
    scores = {f"Teilziel {i} im passenden Kontext": row in seen for i,row in enumerate(expected, 1)}
    scores["Nur benötigte Sollzeilen"] = not invalid
    return scores


def capture(s, text):
    """Assess one actual show run without inventing operational measurements."""
    text = text.replace("\r", "")
    full = (re.findall(r"^hostname +(\S+) *$", text, re.M) == [s.device]
            and len(re.findall(r"^end *$", text, re.M)) == 1
            and not a.INVALID.search(text))
    if not full:
        return {"Vollständiger Mitschnitt des Zielgeräts": False}
    host = s.host
    cfg = s.translate(text, host, back=True)
    data = a.facts(cfg)
    # A translated-back config alone would also accept the unmodified IPs
    # or ASNs of the donor lab. Reject those collisions in the forward pass.
    # IOSvL2 can add "edge" to the classic PortFast spelling.
    actual = a.facts(re.sub(r"(?m)^( +spanning-tree portfast) edge *$", r"\1", text))
    target = a.facts(s.translate(s.base[host], host))
    reference = a.facts(s.base[host])
    required, forbidden = a.rules(s.lab)[host]
    scores = {}
    for i, edit in enumerate(s.edits, 1):
        wanted = next(x for x in reference if x[-1] == a.norm(edit.line)
                      and (not edit.section or x[0] == edit.section))
        translated = tuple(s.translate(x,host) for x in wanted)
        ok = translated in actual
        if wanted[0].startswith("ip prefix-list "):
            ok = not a.policy.policy_errors(s.lab, host, s.base[host], cfg)
        if edit.replacement:
            for repl in edit.replacement.splitlines():
                if a.norm(repl) != wanted[-1]:
                    bad = (*wanted[:-1], a.norm(repl))
                    ok &= bad not in data
        scores[f"Teilziel {i}"] = ok
    addresses = {x for x in target if x[-1].startswith(("ip address ", "ipv6 address "))}
    address_lines = {(x[0], x[-1].lower()) for x in actual if x[-1].startswith(("ip address ", "ipv6 address "))}
    unchanged = (address_lines == {(x[0], x[-1].lower()) for x in addresses}
                 and all((x[0], "shutdown") not in actual for x in addresses))
    extra_routes = {x for x in data-reference if x[0].startswith(("ip route ", "ipv6 route "))}
    scores["Adressierung und Weiterleitung erhalten"] = unchanged and not extra_routes
    scores["Abhängigkeiten und Filter"] = (required <= data and not forbidden.intersection(data)
                                            and not a.policy.policy_errors(s.lab, host, s.base[host], cfg))
    return scores
