"""Prüft eine laufende, isolierte Kopie eines ENCOR-Störungsfalls über CML."""
import argparse
from dataclasses import dataclass, field
import getpass
import os
import re
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Connection:
    controller: str
    user: str
    password: str = field(repr=False)
    insecure: bool = False
    lab_id: str = ""


def add_options(parser):
    parser.add_argument("--controller", help="HTTPS-Adresse des CML-Controllers")
    parser.add_argument("--user", help="CML-Benutzer")
    parser.add_argument("--insecure", action="store_true", help="Selbstsigniertes HTTPS-Zertifikat akzeptieren")
    parser.add_argument("--lab-id", help="Bei mehreren identischen Importen die Lab-ID angeben")


def settings(args=None):
    url = (getattr(args, "controller", None) or os.getenv("CML_URL") or input("CML-URL (https) > ")).strip()
    parts = urlsplit(url)
    if (parts.scheme != "https" or not parts.hostname or parts.path.strip("/") or
            parts.username is not None or parts.query or parts.fragment):
        raise ValueError("Nur die HTTPS-Basisadresse ohne Zugangsdaten angeben.")
    user = getattr(args, "user", None) or os.getenv("CML_USER") or input("CML-Benutzer > ")
    password = os.getenv("CML_PASSWORD") or getpass.getpass("CML-Passwort > ")
    return Connection(url.rstrip("/"), user.strip(), password, getattr(args, "insecure", False),
                      getattr(args, "lab_id", None) or "")


def identify(get, lab, lab_id=""):
    """Match the exact seeded lab, inventory and image families before opening a console."""
    matches = []
    for ident in get("/api/v0/labs?show_all=true"):
        if (lab_id and ident != lab_id) or not re.fullmatch(r"[a-zA-Z0-9_-]+", ident):
            continue
        info = get("/api/v0/labs/"+ident)
        if info.get("lab_title") == lab.title and info.get("state") == "STARTED":
            matches.append(ident)
    if len(matches) != 1:
        raise ValueError(f"{lab.title} muss einmal laufen. Bei Duplikaten --lab-id setzen.")
    ident, = matches
    nodes = get(f"/api/v0/labs/{ident}/nodes?data=true")
    ids = {}
    for node in nodes:
        name, nid = node.get("label"), node.get("id", "")
        if (name not in lab.positions or name in ids or nid in ids.values()
                or not re.fullmatch(r"[a-zA-Z0-9_-]+", nid)
                or node.get("node_definition") != lab.definition(name)):
            raise ValueError("Gerätebestand weicht vom isolierten Import ab. Prüfung gestoppt.")
        if node.get("state") != "BOOTED":
            raise ValueError(f"{name} ist noch nicht hochgefahren.")
        ids[name] = nid
    if ids.keys() != lab.positions.keys():
        raise ValueError("Lab unvollständig. Keine Konsolen geöffnet.")
    return ident, ids


def _sequences(dev, host, target):
    # Read the active list, since show run can hide sequence numbers.
    for name, body in re.findall(r"^ip access-list extended (\S+)\n((?: [^\n]+\n)+)", target, re.M):
        text = dev.run(host, "show ip access-lists " + name).replace("\r", "")
        def sequence(raw):
            return [(int(n), action) for n, action in re.findall(r"^ *(\d+) +(permit|deny) ", raw, re.M)]
        observed, wanted = sequence(text), sequence(body)
        if name == "FEEDS" and observed and observed[-1][1] == "deny" and observed[-1][0] > 20:
            wanted[-1] = observed[-1]  # T05 fixes only the two permit positions.
        if (re.findall(r"^ *Extended IP access list (\S+) *$", text, re.M) != [name]
                or observed != wanted or "--More--" in text):
            return False
    return True


def grade(lab, dev):
    from incident_cml_build import MODULES
    from incident_cml_config import matches

    results = MODULES[lab.key].verify(lab.case, dev)
    if not results or any(type(v) is not bool for v in results.values()):
        raise ValueError("Keine eindeutige Funktionsmessung.")
    for host, target in lab.target.items():
        results[f"{host} · Konfiguration und Grenzen"] = matches(
            host, target, dev.run(host, "show running-config")) and _sequences(dev, host, target)
    if lab.key == "T02":
        vlans = dev.run("LINE", "show vlan brief").replace("\r", "")
        results["LINE · Parking-VLAN ohne Access-Ports"] = (
            re.findall(r"^ *999 +(\S+) +(\S+) *(.*)$", vlans, re.M) == [("PARKING", "active", "")]
            and "--More--" not in vlans)
    return results


def check(lab, options, *, traffic_only=False):
    from incident_cml_console import Console
    from incident_cml_build import MODULES
    from pruefe_lab import cml_api
    if traffic_only and not lab.guests:
        raise ValueError("Die reine Verkehrsmessung steht für T03 und T05 bereit.")
    get = cml_api(options.controller, options.user, options.password, options.insecure)
    ident, ids = identify(get, lab, options.lab_id)
    dev = Console(urlsplit(options.controller).hostname, options.user, options.password, ident,
                  node_ids=ids, guests=lab.guests)
    try:
        if traffic_only:
            return MODULES[lab.key].verify(lab.case, dev)
        return grade(lab, dev)
    except SystemExit as exc:
        # Legacy SSH helper can exit with the raw console transcript.
        raise RuntimeError("CML-Konsole nicht erreichbar. SSH, Paramiko und Zugriffsrechte prüfen.") from exc
    finally:
        dev.close()


def main():
    from incident_cml_build import SEEDS, build
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", type=str.upper, choices=SEEDS)
    parser.add_argument("--seed", type=int, help="Startwert des Imports, sonst mitgeliefertes Lab")
    parser.add_argument("--messung", action="store_true", help="T03/T05 nur Verkehr messen, ohne Konfigurationswertung")
    add_options(parser)
    args = parser.parse_args()
    lab = build(args.key, SEEDS[args.key] if args.seed is None else args.seed)
    print(lab.title, "· Nur im isolierten Lab. Konsolen freigeben.")
    if not lab.guests:
        print("Bei erfolgreicher Grundprüfung werden Verbindungen kurz abgeschaltet und wieder aktiviert.")
    try:
        checks = check(lab, settings(args), traffic_only=args.messung)
    except (KeyboardInterrupt, EOFError, Exception) as exc:
        reason = str(exc) if isinstance(exc, (ValueError, RuntimeError, ImportError)) else type(exc).__name__
        print("Keine Wertung.", reason)
        print("Gerätestatus und gegebenenfalls betroffene Ports laut README kontrollieren.")
        return 2
    for name, ok in checks.items():
        print("OK   " if ok else "OFFEN", "·", name)
    if args.messung:
        print("Verkehrsmessung ohne Gesamtwertung.")
    else:
        print(f"{sum(checks.values())}/{len(checks)} gemessene Kriterien erfüllt.")
    return 0 if checks and all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
