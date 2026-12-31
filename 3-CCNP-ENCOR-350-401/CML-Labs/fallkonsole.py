"""Bilingual offline incident console. The CML builder packages one case family per node."""
import json
import random
import sys
import time


def cases(n):
    # Each row combines a measurement, its two possible states, intervention and retest.
    if n == 40:
        return (
            "Campus · SD-Access",
            "Client 10.8.0.7 (SGT 12) → ERP 10.9.0.8 (SGT 30), TCP/443 must pass. "
            "EID = endpoint IP, RLOC = fabric edge. ERP @ Edge-B 10.0.0.2. VN BLUE = VNI 5100.",
            "LISP maps EID → RLOC | VXLAN carries VN | TrustSec filters SGT → SGT",
            [
                ("LISP control-plane + map-cache", "10.9.0.8 → 10.0.0.2", "10.9.0.8 → 10.0.0.9 (old edge)",
                 "ERP-Eintrag am Edge-B neu registrieren und Cache aktualisieren|Register ERP on Edge-B and refresh cache",
                 "ERP EID → Edge-B RLOC"),
                ("VXLAN independent test frame @ Edge-B", "BLUE expects 5100, received 5100", "BLUE expects 5100, received 5101 (unknown VNI)",
                 "BLUE am Quell-Edge auf 5100 setzen|Set BLUE to 5100 on source edge",
                 "BLUE decap counter +1"),
                ("SGACL effective", "12 → 30 tcp/443 permit", "12 → 30 tcp/443 deny",
                 "Nur 12 → 30 HTTPS erlauben|Permit only 12 → 30 HTTPS",
                 "12 → 30 permit counter +1"),
            ], "Guest SGT 99 → ERP tcp/443 DENY · Underlay RLOC ping 5/5")
    if n == 41:
        return (
            "Branch · SD-WAN",
            "VPN 10 · Branch → HQ 10.90.0.0/16 via TLOC 10.0.0.8 / biz-internet. "
            "Branch ↔ Controller → OMP → local policy → RIB.",
            "OMP = route exchange | TLOC = transport endpoint | BFD = data tunnel health",
            [
                ("Control connections", "Controller UP · OMP peer UP", "Controller DOWN · certificate expired · OMP peer DOWN",
                 "Zertifikat des Branch-Edge erneuern|Renew branch edge certificate",
                 "Controller UP + OMP peer UP"),
                ("HQ → Controller · OMP received", "vpn 10 10.90.0.0/16 via 10.0.0.8",
                 "vpn 10 0 prefixes · HQ connected /16 · advertise connected OFF",
                 "Connected-Präfix am HQ in OMP aufnehmen|Advertise HQ connected prefix into OMP",
                 "Controller receives HQ /16"),
                ("Branch · inbound policy preview", "VPN 10 HQ /16 accept", "VPN 10 HQ /16 reject seq 5",
                 "Nur HQ /16 in VPN 10 vor Regel 5 zulassen|Accept HQ /16 in VPN 10 ahead of rule 5",
                 "Local policy preview HQ /16 ACCEPT"),
            ], "VPN 20 → HQ /16 isolated · BFD biz-internet UP")
    if n == 42:
        return (
            "Inventory · Python / REST",
            "GET /inventory → HTTP 200 JSON. Expected stdout ['R1']. "
            "Contract: data = list of objects, up = boolean, name = string.",
            "response → json.loads(body) → list comprehension → stdout",
            [
                ("HTTP", "HTTP 200 application/json", "HTTP 401 application/json · expired token",
                 "Token erneuern und GET wiederholen|Refresh token and retry GET",
                 "HTTP 200 application/json"),
                ("JSON decoder", "json.loads(body)", "json.loads(body)['devices']",
                 "Dekodiertes Objekt ohne devices-Zugriff nutzen|Use decoded object without devices lookup",
                 "type(doc) == dict and 'data' in doc"),
                ("Python filter", "if r['up'] is True", "if r['up'] == 'true'",
                 "Booleschen Wert statt String vergleichen|Compare with boolean True",
                 "stdout ['R1']"),
            ], "Separate control: GET /management → HTTP 403")
    if n == 43:
        return (
            "Design review · Campus",
            "A ↔ B: link confidentiality incl. non-IP. Staff SGT 5 may use ERP across VLANs, "
            "Guest SGT 9 must not. Internet: block FileShare app over shared TCP/443, allow CRM.",
            "MACsec = L2 link encryption | TrustSec = group policy | NGFW = app inspection",
            [
                ("A ↔ B · Ethernet capture", "802.1AE secured, payload encrypted", "plain Ethernet, payload visible",
                 "MACsec auf beiden Ports aktivieren|Enable MACsec on both ports",
                 "Encrypted frames + secure association"),
                ("ERP · group matrix", "SGT 5 permit, 9 deny", "SGT 5 permit, 9 permit",
                 "TrustSec-Regel für Gäste am ERP korrigieren|Correct ERP guest TrustSec rule",
                 "SGT 9 deny, SGT 5 permit"),
                ("Internet · app log", "FileShare deny, CRM permit", "FileShare permit, CRM permit (port rule)",
                 "NGFW nach Anwendung filtern lassen|Use NGFW application policy",
                 "FileShare deny + CRM permit"),
            ], "Voice VLAN unchanged · internal DNS reachable")
    raise ValueError(n)


def replay(fault):
    body = json.dumps({"data": [{"name": "R1", "up": True}, {"name": "R2", "up": False}]})
    if fault == 0:
        return '{"error":"expired token"} · raise_for_status() → HTTPError 401'
    doc = json.loads(body)
    if fault == 1:
        try:
            doc = doc["devices"]
        except KeyError as exc:
            return body + " · KeyError " + str(exc)
    names = [r["name"] for r in doc["data"] if (r["up"] == "true" if fault == 2 else r["up"] is True)]
    return body + " · stdout " + repr(names)


def score(fault, answers, seen):
    evidence, action, test, control = answers
    inspected = seen >= {0, 1, 2}
    return (inspected and evidence == fault, inspected and action == fault,
            inspected and test == fault, control == 3 and 3 in seen)


def run(n, lang, rng, fault):
    def tr(s):
        return s.split("|")[int(lang == "en")] if "|" in s else s

    def choose(title, labels, allowed=None):
        ids = list(range(len(labels))) if allowed is None else list(allowed)
        if allowed is None:
            rng.shuffle(ids)
        print("\n" + tr(title))
        for i, idx in enumerate(ids, 1):
            print(i, tr(labels[idx]))
        while True:
            s = input("> ").strip()
            if s in map(str, range(1, len(ids) + 1)):
                return ids[int(s) - 1]
            print(tr("Nummer aus der Liste wählen|Enter a listed number"))

    title, target, model, rows, guard = cases(n)
    start = time.monotonic()
    print(n, title, "· 12 min\n", target, "\n", model)
    print(tr("Prüfe die Meldung. Auch ein intakter Zustand ist möglich. Öffne alle vier Messpunkte. Danach erscheint Abgeben.|Validate the alert. A healthy state is possible. Inspect all four panels to unlock Submit."))
    labels = [r[0] for r in rows] + ["Baseline"]
    seen = set()
    while True:
        i = choose("Messpunkt öffnen|Inspect evidence", labels + ["Abgeben|Submit"], range(5 if len(seen) == 4 else 4))
        if i == 4:
            break
        seen.add(i)
        print(labels[i], "→", guard if i == 3 else rows[i][1 + int(i == fault)])
        if n == 41 and i == 3:
            print("HQ TLOC 10.0.0.8 / biz-internet · Branch VPN 10 HQ /16:",
                  "OMP installed · ping 5/5" if fault == 3 else "absent · ping 0/5")
        if n == 42 and i == 0:
            print(replay(fault))
        print(tr("Gelesen|Read"), ", ".join(labels[x] for x in sorted(seen)))
    answers = [
        choose("Wo weicht der Befund ab?|Which observation deviates?", labels[:3] + ["Keine Abweichung|No deviation"]),
        choose("Kleinster Eingriff?|Smallest change?", [r[3] for r in rows] + ["Unverändert lassen|Leave unchanged"]),
        choose("Direkter Nachweis für genau diesen Eingriff?|Direct verification of that change?",
               [r[4] for r in rows] + ["Alle drei Sollwerte erneut bestätigen|Recheck all three targets"]),
        choose("Welche unabhängige Gegenprobe muss erhalten bleiben?|Which independent control must be preserved?",
               [r[4] for r in rows] + [guard]),
    ]
    result = score(fault, answers, seen)
    elapsed = int(time.monotonic() - start)
    print(sum(result), "/ 4 ·", elapsed, "s", "· >12 min" if elapsed > 720 else "")
    for name, ok in zip(["Befund|Evidence", "Maßnahme|Action", "Nachweis|Retest", "Gegenprobe|Control"], result):
        print(tr(name), "OK" if ok else "—")
    if fault == 3:
        print(tr("Alle drei Sollwerte stimmen überein.|All three targets match."))
    else:
        row = rows[fault]
        print(row[0], row[2], "→", tr(row[3]), "→", row[4])
    if not result[2] or not result[3]:
        print(tr("Nachweis und Gegenprobe trennen. Der Nachweis prüft die Änderung. Die Gegenprobe muss unverändert bleiben.|Separate the retest of the change from the control that must remain unchanged."))
    print("Baseline:", guard)


if __name__ == "__main__":
    number = int(sys.argv[1])
    language = sys.argv[2] if len(sys.argv) > 2 else "de"
    generator = random.SystemRandom()
    pool = list(range(4))
    while pool:
        run(number, language, generator, pool.pop(generator.randrange(len(pool))))
        if not pool or input("Noch ein Fall? / Next case? [j/y] > ").lower() not in ("j", "y"):
            break
