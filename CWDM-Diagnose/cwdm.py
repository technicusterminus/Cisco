"""Abschnittsdiagnose für eine lineare, doppelseitig angebundene CWDM-Trasse."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import time


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def token(value, pattern):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ValueError(f"Ungültiger Inventarwert: {value!r}")
    return value


def links(inv):
    sites = inv["standorte"]
    if not isinstance(sites, list) or not sites:
        raise ValueError("Mindestens einen Zwischenstandort angeben.")
    hosts = [inv["links"], *(s["host"] for s in sites), inv["rechts"]]
    for host in hosts:
        token(host, r"[A-Za-z0-9][A-Za-z0-9.:-]*")
    if len(set(h.lower() for h in hosts)) != len(hosts):
        raise ValueError("Gerätenamen müssen eindeutig sein.")
    result = []
    ports = set()
    for index, site in enumerate(sites, 1):
        for side, core in (("links", hosts[0]), ("rechts", hosts[-1])):
            pair = site[side]
            ends = [(core, pair["core_port"]), (site["host"], pair["switch_port"])]
            for host, port in ends:
                token(port, r"[A-Za-z][A-Za-z-]*[0-9]+(?:/[0-9]+)*")
                key = (host.lower(), expanded(port))
                if key in ports:
                    raise ValueError(f"Port mehrfach zugeordnet: {host} {port}")
                ports.add(key)
            result.append((index, side, ends))
    return hosts, result


def expanded(port):
    prefix, num = re.fullmatch(r"([A-Za-z-]+)([0-9/]+)", port).groups()
    aliases = {"gi": "gigabitethernet", "te": "tengigabitethernet",
               "tw": "twogigabitethernet", "twe": "twentyfivegige",
               "fo": "fortygigabitethernet", "hu": "hundredgige", "fa": "fastethernet"}
    return aliases.get(prefix.lower(), prefix.lower()) + num


def parse_output(port, output):
    for line in output.splitlines():
        m = re.match(r"^([A-Za-z-]+[0-9/]+) is (administratively down|down|up)"
                     r"(?: \([^)]*\))?, line protocol is (down|up)\b", line.strip(), re.I)
        if m and expanded(m[1]) == expanded(port):
            if re.search(r"err-disabled|error.disabled|suspended", line, re.I):
                return {"state": "admin", "detail": line.strip()}
            physical, protocol = m[2].lower(), m[3].lower()
            state = {"administratively down": "admin", "up": "up", "down": "down"}[physical]
            return {"state": state, "detail": f"{physical}, line protocol {protocol}"}
    return {"state": "unknown", "detail": "Kein passender physischer Interface-Header"}


def collect(endpoint, user):
    host, port = endpoint
    command = ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
               "-o", "ConnectTimeout=6"]
    if user:
        command.extend(["-l", user])
    command.extend([host, "show interfaces " + port])
    try:
        run = subprocess.run(command, capture_output=True, timeout=14)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"state": "unknown", "detail": type(exc).__name__}
    if run.returncode:
        return {"state": "unknown", "detail": f"SSH fehlgeschlagen (Code {run.returncode})"}
    return parse_output(port, run.stdout.decode(errors="replace"))


def classify(states):
    if not set(states) <= {"up", "down", "admin", "unknown"}:
        raise ValueError("Unbekannter Portzustand.")
    evidence = set(states) - {"unknown"}
    if "admin" in evidence or evidence == {"up", "down"}:
        return "unklar"
    if evidence == {"up"}:
        return "up"
    if evidence == {"down"}:
        return "down"
    return "unklar"


def port_pairs(network):
    return [[" ".join(ep) for ep in ends] for _, _, ends in network]


def candidates(site_count, observations):
    if "down" not in observations.values():
        return []
    return [gap for gap in range(site_count + 1)
            if all(state == "unklar" or (state == "down") ==
                   (gap < index if side == "links" else gap >= index)
                   for (index, side), state in observations.items())]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inventar")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--ssh", action="store_true")
    mode.add_argument("--messung", help="Gespeicherte Messung auswerten")
    mode.add_argument("--ausgaben", type=Path, help="Ordner mit zeitgleichen show-interfaces-Textausgaben je Gerät")
    cli.add_argument("--user", help="SSH-Benutzer (sonst OpenSSH-Konfiguration)")
    cli.add_argument("--speichern", help="Neue SSH-Messung als JSON sichern")
    args = cli.parse_args()
    hosts, network = links(read_json(args.inventar))
    endpoints = [ep for _, _, ends in network for ep in ends]
    if args.ausgaben:
        if not args.ausgaben.is_dir():
            cli.error("Ausgabeordner fehlt")
        readings = {}
        for host in hosts:
            token(host, r"[A-Za-z0-9][A-Za-z0-9.\-]*")
            file = args.ausgaben / (host + ".txt")
            output = file.read_text(encoding="utf-8-sig") if file.is_file() else ""
            for device, port in endpoints:
                if device == host:
                    readings[host + " " + port] = parse_output(port, output)
        snapshot = {"start": "Textimport (Zeitfenster anhand der Erfassung prüfen)",
                    "dauer_s": "unbekannt", "reihenfolge": hosts, "ports": readings}
    elif args.ssh:
        if args.user:
            token(args.user, r"[\w.@\\-]+")
        start = time.monotonic()
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with ThreadPoolExecutor(max_workers=4) as pool:
            readings = dict(zip((" ".join(ep) for ep in endpoints),
                                pool.map(lambda ep: collect(ep, args.user), endpoints)))
        snapshot = {"start": timestamp, "dauer_s": round(time.monotonic()-start, 1),
                    "reihenfolge": hosts, "ports": readings}
    else:
        if args.speichern:
            cli.error("--speichern erfordert --ssh oder --ausgaben")
        snapshot = read_json(args.messung)
        if snapshot["reihenfolge"] != hosts:
            raise ValueError("Standortreihenfolge passt nicht zur Messung.")
        if "portpaare" in snapshot and snapshot["portpaare"] != port_pairs(network):
            raise ValueError("Die Portzuordnung hat sich seit der Messung geändert.")
        if "portpaare" not in snapshot:
            print("Messung ohne gespeicherte Portpaare. Zuordnung im Inventar prüfen.")
        readings = snapshot["ports"]
        if set(readings) - {" ".join(ep) for ep in endpoints}:
            raise ValueError("Messung enthält Ports außerhalb des Inventars.")
    if args.speichern:
        snapshot["portpaare"] = port_pairs(network)
        with open(args.speichern, "x", encoding="utf-8") as out:
            json.dump(snapshot, out, ensure_ascii=False, indent=2)
    print(f"Messung: {snapshot['start']} | Zeitfenster: {snapshot['dauer_s']} s")
    observations = {}
    for index, side, ends in network:
        rows = [readings.get(" ".join(ep), {"state": "unknown", "detail": "fehlt"}) for ep in ends]
        state = classify([r["state"] for r in rows])
        observations[index, side] = state
        details = []
        for (host, port), row in zip(ends, rows):
            detail = f" ({row['detail']})" if row.get("detail") else ""
            details.append(f"{host} {port}: {row['state']}{detail}")
        print(f"{hosts[index]} nach {side}: {state} | " + " | ".join(details))
    gaps = candidates(len(hosts)-2, observations)
    if gaps:
        print("Passende Abschnitte im Modell eines vollständigen Einzelbruchs:")
        for gap in gaps:
            print(f"  {hosts[gap]} -- {hosts[gap+1]}")
        if "unklar" in observations.values() or any(
                readings.get(" ".join(ep), {}).get("state", "unknown") == "unknown" for ep in endpoints):
            print("Unvollständige oder widersprüchliche Messung: betroffene Portpaare separat prüfen.")
    elif "down" in observations.values():
        print("Kein vollständiger Einzelbruch erklärt alle verwertbaren Portzustände.")
    else:
        print("Kein verwertbarer physischer Down-Befund für die Abschnittssuche.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as error:
        raise SystemExit(f"Fehler: {error}")
