"""Timed CML assessment on a private, disposable import."""
import argparse
from itertools import combinations
from urllib.error import HTTPError
import json
import getpass
import os
import secrets
import yaml
import time
from urllib.parse import urlparse

import autortest_cml as api
import encor_hub
import pruefe_lab as grader


def wait(check, limit=1200):
    end = time.monotonic() + limit
    while time.monotonic() < end:
        if check():
            return
        time.sleep(6)
    raise TimeoutError("CML hat den erwarteten Zustand nicht erreicht.")


def grade(lab, dev):
    rows = grader.pruefe_teil_b(lab, dev, log=lambda *_: None)
    return {n: status for n, status, _ in rows}


def restore(lab, dev, tickets):
    for k in tickets:
        fault = lab["faults"][k - 1]
        time.sleep(fault.get("vorlauf", 0))
        grader.ticket_konfigurieren(dev, fault, "revert")
        for node, lines, _ in fault.get("auch", []):
            dev.config(node, lines)
    time.sleep(max(lab["faults"][k - 1].get("settle", 15) for k in tickets))


def blind_count(lab):
    """Sample only sizes compatible with the available fault combinations."""
    faults = lab["faults"]
    sizes = [n for n in range(1, min(3, len(faults)) + 1)
             if any(all(not set(faults[k - 1].get("nicht_mit", [])).intersection(group)
                        for k in group)
                    for group in combinations(range(1, len(faults) + 1), n))]
    if not sizes:
        raise ValueError("Keine kompatible Störung verfügbar")
    return secrets.choice(sizes)


def remove_copy(client, ident, rejected=False):
    endpoint = "/api/v0/labs/" + ident
    if not rejected or client.zustand(ident) != "DEFINED_ON_CORE":
        client.rufen("PUT", endpoint+"/stop", timeout=300)
        wait(lambda: client.zustand(ident) in ("STOPPED", "DEFINED_ON_CORE"), 600)
        if client.zustand(ident) == "STOPPED":
            client.rufen("PUT", endpoint+"/wipe", timeout=300)
    client.rufen("DELETE", endpoint, timeout=300)
    print("Testkopie entfernt", ident, flush=True)


BRIEFS = {
    "05": "Following a change window, the branch reports degraded access or reduced resilience. "
          "Restore gateway access from H1 and H3 to 10.10.10.1 and H2 to 10.10.20.1. "
          "Keep the existing segment boundaries and redundant paths intact.",
    "01": "After a change window, the site reports degraded inter-site routing. "
          "R1 must learn the site aggregate 10.1.16.0/22 and the external network 198.51.100.0/24. "
          "Keep authenticated links and the existing primary and standby roles intact.",
    "03": "After a change window, external route exchange is degraded. "
          "R3 must see 203.0.113.0/24 and 198.51.100.0/24. At R1 prefer 10.12.0.2 for "
          "198.51.100.0/24 with the agreed preference of 200. Preserve outbound filtering.",
}


def incident(number):
    return BRIEFS.get(number, "Following a change window, service quality has degraded. "
                      "Restore normal operation while preserving existing design constraints and healthy paths.")


def blind_copy(raw, title, brief):
    """Only change the disposable workbench, never the training topology."""
    data = yaml.safe_load(raw)
    data["lab"].update(title=title, description=brief, notes="")
    data["annotations"] = []
    for node in data["nodes"]:
        node["tags"] = []
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False)


def verify_services(lab, dev):
    # Independent acceptance tests can catch a broken service despite green fault probes.
    checks = grader.pruefe_teil_a(lab, dev)
    for probe, ok, _ in checks:
        if not ok:
            print("Funktionsprüfung offen ·", probe[0], "·", probe[1], flush=True)
    return bool(checks) and all(ok for _, ok, _ in checks)


def run(args, password):
    blind = getattr(args, "blind", False)
    if args.lab == "auto":
        if not blind:
            raise ValueError("auto erfordert --blind")
        args.lab = secrets.choice(tuple(BRIEFS))
    lab = grader.lab_holen(args.lab)
    count = blind_count(lab) if blind else args.count
    path = api.variante(api.ROOT / "CML-Labs" / lab["slug"] / "topology-repair.yaml")
    client = api.Cml(args.url, args.user, password, args.insecure)
    title = ("Incident " if blind else "ENCOR Exam " + args.lab + " ") + secrets.token_hex(5)
    raw = path.read_text(encoding="utf8")
    if blind:
        raw = blind_copy(raw, title, incident(args.lab))
    ident = client.importieren(raw, title)
    if not ident:
        raise RuntimeError("Keine Import-ID")
    endpoint = "/api/v0/labs/" + ident
    print("Import", title, ident, flush=True)
    dev = None
    rejected = False
    try:
        try:
            client.rufen("PUT", endpoint+"/start", timeout=300)
        except HTTPError as err:
            rejected = True
            try:
                reason = json.loads(err.read()).get("description", err.reason)
            except (ValueError, AttributeError):
                reason = err.reason
            finally:
                err.close()
            raise SystemExit(f"CML-Start abgelehnt ({err.code}) · {reason}") from None

        def ready():
            nodes = client.knoten(ident)
            return bool(nodes) and all(n["state"] == "BOOTED" for n in nodes)

        wait(ready, 2100 if args.lab == "16" else 1200)
        time.sleep(240 if args.lab == "16" else 90)
        dev = grader.CmlKonsole(urlparse(args.url).hostname, args.user, password, ident,
                               node_ids={n["label"]:n["id"] for n in client.knoten(ident)})
        dev.LOGIN = lab.get("konsole_login")
        grader.cml_elternports_pruefen(lab, dev, log=lambda *_: None)
        chosen = grader.zufall_ziehen(lab, dev, count, secrets.randbits(32), {}, log=lambda *_:None)
        for attempt in range(3):
            before = grade(lab, dev)
            if args.self_test:
                print("Baseline", chosen, before, flush=True)
            if all(before.get(i) in ("offen", "wartet") for i in chosen) and all(
                    status in ("offen", "wartet", "gelöst") for status in before.values()):
                break
            if attempt < 2:
                time.sleep(30)
        else:
            if blind and not args.self_test:
                raise RuntimeError("Ausgangszustand nicht bestätigt. Keine Wertung.")
            raise RuntimeError(f"Fehler nicht vollständig reproduziert. Keine Wertung. {chosen} {before}")
        if not blind:
            print("Baseline verified", len(chosen), flush=True)
        start = time.monotonic()
        if args.self_test:
            restore(lab, dev, chosen)
        else:
            if blind:
                print(incident(args.lab), "Verify recovery within 20 minutes.")
            else:
                print("Restore the intended state in the imported workbench. Check all services. 20 minutes.")
                for k in chosen:
                    print(lab["faults"][k-1]["node"], lab["faults"][k-1]["probe"][1])
            input("Press Enter to submit and remove this copy: ")
        duration = int(time.monotonic()-start)
        after = grade(lab, dev)
        if any(v != "gelöst" for v in after.values()):
            time.sleep(30)
            after = grade(lab, dev)
        passed = len(after)==len(lab["faults"]) and all(v=="gelöst" for v in after.values())
        if blind:
            recovered = all(after.get(i) == "gelöst" for i in chosen)
            preserved = all(after.get(i) == "gelöst" for i, state in before.items() if state == "gelöst")
            verified = verify_services(lab, dev)
            if not verified:
                time.sleep(20)
                verified = verify_services(lab, dev)
            criteria = {"Störung behoben": recovered, "Zuvor intakte Prüfungen erhalten": preserved,
                        "Designprüfungen": passed, "Unabhängige Funktionskontrolle": verified,
                        "Zeitlimit": duration <= 1200}
            passed = all(criteria.values())
            print(" · ".join(f"{k} {'OK' if v else 'offen'}" for k, v in criteria.items()))
        print("Ergebnis nach", duration, "s", after, flush=True)
        for k in chosen:
            print(k, lab["faults"][k-1].get("cause",""))
        if not args.self_test:
            passed = passed and duration <= 1200
            if blind:
                print("Weitere betroffene Prüfungen", [k for k, v in after.items() if k not in chosen and v != "gelöst"])
            os.environ["ENCOR_PROFILE"]="1"
            if blind and not passed:
                cause = ("time" if duration > 1200 else "impact" if not preserved else
                         "evidence" if not recovered else "constraint" if not criteria["Designprüfungen"] else "verification")
                encor_hub.record(args.lab, False, "Grader CML Exam", cause)
            else:
                encor_hub.record(args.lab, passed, "Grader CML Exam")
        return 0 if passed else 1
    finally:
        try:
            if dev:
                dev.close()
        finally:
            remove_copy(client, ident, rejected)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab")
    parser.add_argument("url")
    parser.add_argument("--user",required=True)
    parser.add_argument("--insecure",action="store_true")
    parser.add_argument("--self-test",action="store_true")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--count",type=int,choices=(1,2,3),default=2)
    selection.add_argument("--blind",action="store_true",help="Random fault count and no diagnostic hints")
    args=parser.parse_args()
    args.lab=args.lab.zfill(2)
    if urlparse(args.url).scheme!="https":
        parser.error("HTTPS required")
    raise SystemExit(run(args,os.environ.get("CML_PASSWORD") or getpass.getpass()))
