"""Musterloesung Aufgabe 7: SD-WAN-Manager-API."""
import requests


def login(base, user, password):
    s = requests.Session()
    r = s.post(f"{base}/j_security_check", data={"j_username": user, "j_password": password}, timeout=10)
    # Der Statuscode allein sagt nichts: Auch eine abgelehnte Anmeldung kommt mit 200 und der HTML-Anmeldeseite.
    if r.status_code != 200 or not s.cookies.get("JSESSIONID") or b"<html" in r.content.lower():
        raise PermissionError("Anmeldung fehlgeschlagen")
    t = s.get(f"{base}/dataservice/client/token", timeout=10)
    t.raise_for_status()
    s.headers["X-XSRF-TOKEN"] = t.text.strip()
    return s


def get_devices(session, base):
    r = session.get(f"{base}/dataservice/device", timeout=10)
    r.raise_for_status()
    return r.json()["data"]


def unreachable_edges(session, base):
    return sorted(d["system-ip"] for d in get_devices(session, base)
                  if d["device-type"] == "vedge" and d["reachability"] == "unreachable")


def control_connections_up(session, base, system_ip):
    r = session.get(f"{base}/dataservice/device/control/connections", params={"deviceId": system_ip}, timeout=10)
    r.raise_for_status()
    return all(c["state"] == "up" for c in r.json()["data"])


def get_all_alarms(session, base, count=10):
    alarme, params = [], {"count": count}
    while True:
        r = session.get(f"{base}/dataservice/alarms/page", params=params, timeout=10)
        r.raise_for_status()
        body = r.json()
        alarme.extend(body["data"])
        info = body.get("pageInfo", {})
        if not info.get("hasMoreData"):
            return alarme
        params = {"count": count, "scrollId": info["scrollId"]}


def rediscover(session, base, system_ip):
    r = session.post(f"{base}/dataservice/device/action/rediscover",
                     json={"action": "rediscover", "devices": [{"deviceIP": system_ip}]}, timeout=10)
    if r.status_code == 200:
        return r.json()["id"]
    if r.status_code == 403:
        raise PermissionError(r.json()["error"]["message"])
    if r.status_code == 400:
        raise ValueError(r.json()["error"]["message"])
    if r.status_code == 401:
        raise ConnectionError("Sitzung abgelaufen")
    r.raise_for_status()
