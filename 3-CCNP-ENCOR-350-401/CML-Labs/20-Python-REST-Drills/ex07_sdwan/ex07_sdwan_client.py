"""Aufgabe 7: SD-WAN-Manager-API (Ziel 6.4) im Vergleich zur Catalyst-Center-API aus Aufgabe 3. `pip install requests`.
Mock starten (eigenes Terminal): python3 ../mock_api/sdwan_server.py 8443  -- oder einfach die Tests laufen lassen.
Tests: python3 -m unittest -v test_ex07   (im Ordner ex07_sdwan)

Der SD-WAN Manager arbeitet anders als das Catalyst Center:
- Anmeldung als Formular (application/x-www-form-urlencoded) an /j_security_check mit j_username und j_password.
  Erfolg erkennt man am Cookie JSESSIONID. Falsche Zugangsdaten liefern ebenfalls 200, aber eine HTML-Seite.
- Danach holt GET /dataservice/client/token das XSRF-Token (reiner Text). Es gehoert bei jedem
  schreibenden Aufruf in den Header X-XSRF-TOKEN.
- Nutzdaten stehen im Schluessel "data".
"""
import requests


def login(base, user, password):
    """Meldet sich an und gibt eine requests.Session zurueck, die das Cookie JSESSIONID traegt
    und deren Header X-XSRF-TOKEN bereits gesetzt ist.
    Falsche Zugangsdaten (200 mit HTML, kein JSESSIONID) -> PermissionError("Anmeldung fehlgeschlagen")."""
    raise NotImplementedError


def get_devices(session, base):
    """GET {base}/dataservice/device. Rueckgabe: Liste der Geraete (Schluessel 'data')."""
    raise NotImplementedError


def unreachable_edges(session, base):
    """Rueckgabe: sortierte Liste der system-ip aller Geraete mit device-type 'vedge' und reachability 'unreachable'."""
    raise NotImplementedError


def control_connections_up(session, base, system_ip):
    """GET {base}/dataservice/device/control/connections?deviceId=<system_ip>.
    Rueckgabe: True, wenn alle Eintraege in 'data' den state 'up' haben, sonst False."""
    raise NotImplementedError


def get_all_alarms(session, base, count=10):
    """GET {base}/dataservice/alarms/page?count=<count>, danach mit &scrollId=<pageInfo.scrollId>,
    solange pageInfo.hasMoreData wahr ist. Rueckgabe: Liste aller Alarme in der Reihenfolge des Servers."""
    raise NotImplementedError


def rediscover(session, base, system_ip):
    """POST {base}/dataservice/device/action/rediscover mit JSON
    {"action": "rediscover", "devices": [{"deviceIP": system_ip}]}.
    Erfolg: 200 -> Rueckgabe der Aktions-ID (Schluessel 'id').
    403 -> PermissionError, 400 -> ValueError, 401 -> ConnectionError."""
    raise NotImplementedError
