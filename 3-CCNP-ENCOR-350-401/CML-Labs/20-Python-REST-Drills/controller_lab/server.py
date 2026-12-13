"""Lokale Unterrichtsdaten. Ausschließlich an Loopback binden."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

WAN = "/dataservice/device"
BFD = WAN + "/bfd/sessions"
TASK = "/dna/intent/api/v1/task/42"
HEALTH = "/lab/clients"
CONFIG = "/lab/effective"
EDGE = "/lab/path"
ISSUE = "/lab/issue"


def lookup(path, query):
    if path == WAN:
        return 200, {"data": [
            {"host-name": "Lager", "system-ip": "10.255.0.1", "reachability": "reachable"},
            {"host-name": "Filiale", "system-ip": "10.255.0.2", "reachability": "reachable"}]}
    if path == BFD:
        device = query.get("deviceId", [])
        if len(device) != 1:
            return 400, {"error": "Genau eine deviceId angeben"}
        if device[0] not in ("10.255.0.1", "10.255.0.2"):
            return 404, {"error": "System-IP unbekannt"}
        rows = []
        for color in ("mpls", "biz-internet"):
            down = device[0] == "10.255.0.2" and color == "mpls"
            rows.append({"system-ip": "10.255.0.9", "local-color": color,
                         "state": "down" if down else "up", "transitions": 7 if down else 0})
        return 200, {"data": rows}
    if path == EDGE:
        return 200, {"Filiale": {"Ziel": "ERP", "gewählter Transport": "biz-internet",
                                  "Transaktion": "OK", "RTT_ms": 76, "SLA_max_ms": 50},
                     "Lager": {"Ziel": "ERP", "gewählter Transport": "mpls",
                               "Transaktion": "OK", "RTT_ms": 18, "SLA_max_ms": 50}}
    if path == TASK:
        return 200, {"response": {"id": "42", "isError": True, "progress": "Failed",
                                  "failureReason": "VLAN 40 relay update rejected at validation"}}
    if path == ISSUE:
        return 200, {"Stand": "09:12", "KI-Hinweis": "RF-Optimierung in Halle 2 prüfen",
                     "Letzter RF-Messwert": "08:20", "Änderungsauftrag": {"taskId": "42"}}
    if path == HEALTH:
        return 200, {"Stand": "09:11", "Messungen": [
            {"VLAN": 40, "Zugang": "Kabel", "DHCP_ms": 7900},
            {"VLAN": 40, "Zugang": "WLAN", "DHCP_ms": 8100},
            {"VLAN": 41, "Zugang": "WLAN", "DHCP_ms": 210}]}
    if path == CONFIG:
        return 200, {"VLAN40": {"Soll": "192.0.2.8", "Ist": "192.0.2.9"},
                     "VLAN41": {"Soll": "192.0.2.8", "Ist": "192.0.2.8"}}
    return 404, {"error": "Unbekannter Laborpfad"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            status, mime = 200, "text/html"
            data = Path(__file__).with_name("index.html").read_bytes()
        else:
            status, body = lookup(url.path, parse_qs(url.query))
            data = json.dumps(body, ensure_ascii=False).encode()
            mime = "application/json"
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8021), Handler) as server:
        print("Öffne http://127.0.0.1:8021/ im Browser. Ende mit Strg+C.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
