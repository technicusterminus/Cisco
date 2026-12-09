#!/usr/bin/env python3
"""Mock einer SD-WAN-Manager-API (vManage) fuer Aufgabe 7. Nur Standardbibliothek.
Start: python3 sdwan_server.py [port]   (Standard 8443, ohne TLS)
Zugangsdaten: admin / Lab#2026!  (netadmin)   operator / View#2026!  (nur lesen)

Was der Mock nachbildet, weil es sich vom Catalyst Center unterscheidet:
- Anmeldung per Formular an /j_security_check. Erfolg setzt das Cookie JSESSIONID.
  Falsche Zugangsdaten liefern trotzdem 200, aber mit der HTML-Anmeldeseite statt eines leeren Bodys.
- Fuer schreibende Aufrufe braucht es zusaetzlich das XSRF-Token aus /dataservice/client/token
  im Header X-XSRF-TOKEN. Fehlt es, antwortet der Server mit 403.
- Antworten stecken unter "data", Metadaten unter "header".
- Paging bei Alarmen ueber scrollId: Die Antwort nennt in pageInfo die scrollId der naechsten Seite
  und hasMoreData.
"""
import json, sys, threading, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

USERS = {"admin": ("Lab#2026!", "netadmin"), "operator": ("View#2026!", "operator")}
LOGIN_PAGE = b"<html><head><title>Cisco SD-WAN Manager</title></head><body>Login</body></html>"
DEVICES = (
    [{"deviceId": "1.1.1.10", "system-ip": "1.1.1.10", "host-name": "vmanage", "device-type": "vmanage",
      "reachability": "reachable", "site-id": "100", "version": "20.12.4"},
     {"deviceId": "1.1.1.20", "system-ip": "1.1.1.20", "host-name": "vsmart", "device-type": "vsmart",
      "reachability": "reachable", "site-id": "100", "version": "20.12.4"},
     {"deviceId": "1.1.1.30", "system-ip": "1.1.1.30", "host-name": "vbond", "device-type": "vbond",
      "reachability": "reachable", "site-id": "100", "version": "20.12.4"}]
    + [{"deviceId": f"10.0.0.{i}", "system-ip": f"10.0.0.{i}", "host-name": f"edge{i:02d}",
        "device-type": "vedge", "reachability": "unreachable" if i == 4 else "reachable",
        "site-id": str(1000 + i), "version": "17.12.4"} for i in range(1, 7)]
)
ALARMS = [{"uuid": f"alarm-{i:02d}", "severity": "Critical" if i % 5 == 0 else "Minor",
           "rule_name_display": "Control_Connection_Down" if i % 5 == 0 else "Interface_State_Change",
           "system-ip": f"10.0.0.{1 + i % 6}"} for i in range(1, 24)]
LOCK = threading.Lock()
STATE = {"sessions": {}, "xsrf": {}, "scroll": {}}


def reset():
    with LOCK:
        STATE.update(sessions={}, xsrf={}, scroll={})


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _raw(self, code, data, ctype, headers=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if data:
            self.wfile.write(data)

    def _json(self, code, body):
        self._raw(code, json.dumps(body).encode(), "application/json")

    def _data(self, rows, extra=None):
        body = {"header": {"generatedOn": 1765281600000, "title": "Mock SD-WAN Manager"}, "data": rows}
        body.update(extra or {})
        self._json(200, body)

    def _session(self):
        cookie = self.headers.get("Cookie") or ""
        for teil in cookie.split(";"):
            name, _, wert = teil.strip().partition("=")
            if name == "JSESSIONID" and wert in STATE["sessions"]:
                return wert
        return None

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n)

    def do_POST(self):
        u = urlparse(self.path)
        raw = self._body()
        if u.path == "/j_security_check":
            form = parse_qs(raw.decode(errors="replace"))
            user, pw = form.get("j_username", [""])[0], form.get("j_password", [""])[0]
            if user in USERS and USERS[user][0] == pw:
                sid = uuid.uuid4().hex
                with LOCK:
                    STATE["sessions"][sid] = USERS[user][1]
                return self._raw(200, b"", "text/html", {"Set-Cookie": f"JSESSIONID={sid}; Path=/; HttpOnly"})
            return self._raw(200, LOGIN_PAGE, "text/html")
        if u.path == "/__reset":
            reset()
            return self._json(200, {"ok": True})
        sid = self._session()
        if sid is None:
            return self._json(401, {"error": {"message": "Sitzung fehlt oder abgelaufen"}})
        if self.headers.get("X-XSRF-TOKEN") != STATE["xsrf"].get(sid):
            return self._json(403, {"error": {"message": "XSRF-Token fehlt oder falsch"}})
        if u.path == "/dataservice/device/action/rediscover":
            if STATE["sessions"][sid] != "netadmin":
                return self._json(403, {"error": {"message": "Rolle darf keine Aktionen ausloesen"}})
            if "application/json" not in (self.headers.get("Content-Type") or ""):
                return self._json(415, {"error": {"message": "Content-Type application/json erforderlich"}})
            try:
                body = json.loads(raw or b"{}")
                ips = [d["deviceIP"] for d in body["devices"]]
            except (ValueError, KeyError, TypeError):
                return self._json(400, {"error": {"message": "Erwartet: {\"action\": \"rediscover\", \"devices\": [{\"deviceIP\": ...}]}"}})
            bekannt = {d["system-ip"] for d in DEVICES}
            if not ips or any(ip not in bekannt for ip in ips):
                return self._json(400, {"error": {"message": "Unbekannte System-IP"}})
            return self._json(200, {"id": f"rediscover-{uuid.uuid4().hex[:12]}"})
        self._json(404, {"error": {"message": "Pfad unbekannt"}})

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/logout":
            sid = self._session()
            with LOCK:
                STATE["sessions"].pop(sid, None)
                STATE["xsrf"].pop(sid, None)
            return self._raw(200, b"", "text/html")
        sid = self._session()
        if sid is None:
            return self._json(401, {"error": {"message": "Sitzung fehlt oder abgelaufen"}})
        if u.path == "/dataservice/client/token":
            tok = uuid.uuid4().hex.upper()
            with LOCK:
                STATE["xsrf"][sid] = tok
            return self._raw(200, tok.encode(), "text/plain")
        if u.path == "/dataservice/device":
            return self._data(DEVICES)
        if u.path == "/dataservice/device/control/connections":
            ip = q.get("deviceId", [""])[0]
            dev = next((d for d in DEVICES if d["system-ip"] == ip), None)
            if dev is None:
                return self._json(400, {"error": {"message": "deviceId fehlt oder unbekannt"}})
            state = "down" if dev["reachability"] == "unreachable" else "up"
            return self._data([{"peer-type": p, "state": state, "system-ip": ip} for p in ("vsmart", "vbond", "vmanage")])
        if u.path == "/dataservice/alarms/page":
            count = int(q.get("count", ["10"])[0])
            scroll = q.get("scrollId", [None])[0]
            start = 0
            if scroll is not None:
                if scroll not in STATE["scroll"]:
                    return self._json(400, {"error": {"message": "scrollId unbekannt"}})
                start = STATE["scroll"].pop(scroll)
            rows = ALARMS[start:start + min(count, 10)]
            ende = start + len(rows)
            mehr = ende < len(ALARMS)
            naechste = uuid.uuid4().hex if mehr else None
            if mehr:
                with LOCK:
                    STATE["scroll"][naechste] = ende
            return self._data(rows, {"pageInfo": {"scrollId": naechste, "hasMoreData": mehr, "count": len(rows)}})
        self._json(404, {"error": {"message": "Pfad unbekannt"}})


def make_server(port=0):
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8443
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    print(f"SD-WAN-Manager-Mock auf http://127.0.0.1:{port}  (Strg+C beendet)")
    srv.serve_forever()
