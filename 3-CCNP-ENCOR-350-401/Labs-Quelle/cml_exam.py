"""Timed CML assessment on a private, disposable import."""
import argparse
import re
from copy import copy
from blind_pool import CASES, incident, next_lab, topic_results
from itertools import combinations
from urllib.error import HTTPError
import json
import getpass
import os
import secrets
import yaml
import time
from urllib.parse import urlparse

import challenge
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


BRIEFS = tuple(CASES)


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


def console_ready(lab, dev):
    """Confirm privileged EXEC before sending any configuration to a login console."""
    if not lab.get("konsole_login"):
        return
    for node in sorted({f["node"] for f in lab["faults"]}):
        for attempt in range(3):
            output = dev.run(node, "show clock")
            if (re.search(r"\d+:\d\d:\d\d", output)
                    and re.search(r"(?m)^[\w.-]+#\s*\Z", output.rstrip())):
                break
            stale = dev.socks.pop(node, None)
            if stale:
                stale.close()
            if attempt < 2:
                time.sleep(4)
        else:
            raise RuntimeError("Konsole noch nicht im privilegierten Modus. Keine Wertung.")


def baseline_valid(lab, chosen, before):
    if set(before) != set(range(1, len(lab["faults"])+1)):
        return False
    if not all(before[k] in ("offen", "wartet") for k in chosen):
        return False
    # Independent tickets in this lab must have been cleared before the draw.
    if lab.get("num") == "11" and any(v != "gelöst" for k, v in before.items() if k not in chosen):
        return False
    return all(v in ("offen", "wartet", "gelöst") for v in before.values())


def run(args, password):
    blind = getattr(args, "blind", False)
    if args.lab == "auto":
        if not blind:
            raise ValueError("auto erfordert --blind")
        args = copy(args)
        args.lab = next_lab(encor_hub.JOURNAL)
    lab = grader.lab_holen(args.lab)
    expert = getattr(args, "expert", False)
    selection = challenge.draw(lab) if expert else None
    count = len(selection) if expert else blind_count(lab) if blind else args.count
    limit = 900 if expert else 1200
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
        console_ready(lab, dev)
        grader.cml_elternports_pruefen(lab, dev, log=lambda *_: None)
        seed = secrets.randbits(32)
        chosen = grader.zufall_ziehen(lab, dev, count, seed, {}, log=lambda *_:None, selection=selection)
        for attempt in range(3):
            before = grade(lab, dev)
            if args.self_test:
                print("Baseline", chosen, before, flush=True)
            if baseline_valid(lab, chosen, before):
                break
            if attempt < 2:
                time.sleep(30)
                if lab.get("num") == "11":
                    console_ready(lab, dev)
                    chosen = grader.zufall_ziehen(lab, dev, count, seed, {}, log=lambda *_:None, selection=selection)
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
                print(incident(args.lab), f"Verify recovery within {limit//60} minutes.")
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
        if blind and (set(after) != set(range(1, len(lab["faults"])+1)) or
                      any(v not in ("gelöst", "offen", "wartet") for v in after.values())):
            raise RuntimeError("Keine zuverlässige Messung. Keine Wertung.")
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
                        "Zeitlimit": duration <= limit}
            number = int(args.lab)
            if expert and number in challenge.traffic.PLANS and passed and verified:
                try:
                    criteria["Frischer Verkehr und Zähler"] = challenge.verify_traffic(number, dev)
                except ValueError as exc:
                    raise RuntimeError("Verkehrsmessung ungültig. Keine Wertung.") from exc
            passed = all(criteria.values())
            print(" · ".join(f"{k} {'OK' if v else 'offen'}" for k, v in criteria.items()))
        print("Ergebnis nach", duration, "s", after, flush=True)
        for k in chosen:
            print(k, lab["faults"][k-1].get("cause",""))
        if not args.self_test:
            passed = passed and duration <= limit
            if blind:
                print("Weitere betroffene Prüfungen", [k for k, v in after.items() if k not in chosen and v != "gelöst"])
            os.environ["ENCOR_PROFILE"]="1"
            if blind:
                cause = None
                if not passed:
                    cause = ("time" if duration > limit else "impact" if not preserved else
                             "evidence" if not recovered else "constraint" if not criteria["Designprüfungen"] else "verification")
                topics = topic_results(args.lab, before, after, chosen)
                # A failed data-plane check must not turn into a successful practice
                # item just because every individual configuration probe passed.
                if criteria.get("Frischer Verkehr und Zähler") is False:
                    code = CASES[args.lab][0].split()[0]
                    topics = [r for r in topics if r["code"] != code]
                    topics.append({"code": code, "ok": False, "cause": "verification"})
                encor_hub.record(args.lab, passed, "Grader CML Blind", cause,
                                 {"topics": topics, "ms": duration*1000, "expert": expert})
            else:
                encor_hub.record(args.lab, passed, "Grader CML Exam")
        return 0 if passed else 1
    finally:
        try:
            if dev:
                dev.close()
        finally:
            remove_copy(client, ident, rejected)


def check_imports(args, password):
    """Check real controller imports, even when all VM slots are busy."""
    client = api.Cml(args.url, args.user, password, args.insecure)
    labs = {lab["num"]: lab for lab in grader.load_labs([], alt=True)}
    failed = []
    for number in sorted(CASES):
        path = api.variante(api.ROOT / "CML-Labs" / labs[number]["slug"] / "topology-repair.yaml")
        title = "Import check " + secrets.token_hex(6)
        data = blind_copy(path.read_text(encoding="utf8"), title, incident(number))
        source = yaml.safe_load(data)
        ident = client.importieren(data, title)
        if not ident:
            raise RuntimeError("Keine Import-ID")
        endpoint = "/api/v0/labs/" + ident
        try:
            nodes = client.knoten(ident)
            links = client.rufen("GET", endpoint + "/links")
            valid = (sorted(n["label"] for n in nodes) == sorted(n["label"] for n in source["nodes"])
                     and len(links) == len(source["links"]))
            print(number, len(nodes), "Geräte", len(links), "Verbindungen", "OK" if valid else "abweichend", flush=True)
            if not valid:
                failed.append(number)
        finally:
            if client.zustand(ident) != "DEFINED_ON_CORE":
                raise RuntimeError("Status der Testkopie geändert. Bitte prüfen " + ident)
            client.rufen("DELETE", endpoint, timeout=300)
    print("Importprüfung", len(CASES), "· Abweichungen", failed, flush=True)
    return int(bool(failed))


def run_all(args, password):
    """Sequential, profile-free end-to-end tests on isolated imports only."""
    if not (args.self_test and args.blind):
        raise ValueError("all erfordert --blind --self-test")
    failed = []
    for number in sorted(CASES):
        current = copy(args)
        current.lab = number
        print("Selbsttest", number, flush=True)
        if run(current, password):
            failed.append(number)
    print("Geprüft", len(CASES), "· Fehlgeschlagen", failed, flush=True)
    return int(bool(failed))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab")
    parser.add_argument("url", nargs="?")
    parser.add_argument("--user")
    parser.add_argument("--insecure",action="store_true")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--self-test",action="store_true")
    action.add_argument("--check-imports",action="store_true",help="Verify all blind imports without starting nodes")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--count",type=int,choices=(1,2,3),default=2)
    selection.add_argument("--blind",action="store_true",help="Random fault count and no diagnostic hints")
    selection.add_argument("--expert",action="store_true",help="Blind challenge with combined faults and a 15-minute limit")
    args=parser.parse_args()
    args.blind = args.blind or args.expert
    args.lab=args.lab.zfill(2)
    if not args.url:
        address = input("CML-Server (IP oder HTTPS-Adresse): ").strip().rstrip("/")
        args.url = address if "://" in address else "https://" + address
        args.insecure = input("Lokales Testsystem mit selbstsigniertem Zertifikat ohne Zertifikatsprüfung verbinden? [j/N] ").strip().lower() == "j"
    if not args.user:
        args.user = input("CML-Benutzer: ").strip()
    if not args.user or not urlparse(args.url).hostname or urlparse(args.url).scheme!="https":
        parser.error("HTTPS required")
    if args.check_imports and (args.lab != "all" or not args.blind):
        parser.error("--check-imports requires all --blind")
    runner = check_imports if args.check_imports else run_all if args.lab == "all" else run
    raise SystemExit(runner(args,os.environ.get("CML_PASSWORD") or getpass.getpass()))
