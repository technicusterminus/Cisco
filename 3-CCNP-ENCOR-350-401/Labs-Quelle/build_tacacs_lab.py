#!/usr/bin/env python3
"""Erzeugt CML-Labs/11-Zugriff-AAA/topology-tacacs.yaml: AAA mit einem echten TACACS+-Server.

Der Server ist `CML-Labs/11-Zugriff-AAA/tacacs/tacacs_server.py` (reine Standardbibliothek). Er läuft per
cloud-init auf einem Ubuntu-Knoten, das Lab braucht keinen Internetzugang. Wiederholbar: python3 build_tacacs_lab.py
"""
from pathlib import Path

import yaml

from annotate_cml import label, rectangle

class Literal(str):
    pass


yaml.add_representer(Literal, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s, style="|"),
                     Dumper=yaml.SafeDumper)

LAB = Path(__file__).resolve().parents[1] / "CML-Labs" / "11-Zugriff-AAA"
ZIEL = LAB / "topology-tacacs.yaml"
KOPF = "hostname {h}\nno ip domain-lookup\nservice timestamps log datetime msec\nline con 0\n exec-timeout 0 0\n logging synchronous\n"

R1 = (KOPF.format(h="R1")
      + "interface Loopback0\n ip address 1.1.1.1 255.255.255.255\n no shutdown\n"
      "interface GigabitEthernet0/0\n ip address 10.0.12.1 255.255.255.252\n no shutdown\n"
      "interface GigabitEthernet0/1\n ip address 10.0.13.1 255.255.255.0\n no shutdown\n"
      "username admin privilege 15 algorithm-type scrypt secret Adm1nSecret\n"
      "username helpdesk privilege 5 algorithm-type scrypt secret Help1Secret\n"
      "username gesperrt privilege 15 algorithm-type scrypt secret Lokal1Secret\n"
      "enable algorithm-type scrypt secret EnableSecret1\n"
      "line vty 0 4\n login local\n transport input telnet\n exec-timeout 5 0\n")
R2 = (KOPF.format(h="R2")
      + "interface Loopback0\n ip address 2.2.2.2 255.255.255.255\n no shutdown\n"
      "interface GigabitEthernet0/0\n ip address 10.0.12.2 255.255.255.252\n no shutdown\n"
      "ip route 1.1.1.1 255.255.255.255 10.0.12.1\n")

UNIT = """[Unit]
Description=TACACS+-Server fuer das ENCOR-Lab 11
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/usr/bin/python3 /opt/encor/tacacs_server.py --key TacKey123 --log /var/log/tacacs-mini.log
Restart=always

[Install]
WantedBy=multi-user.target
"""


def user_data():
    server = (LAB / "tacacs" / "tacacs_server.py").read_text(encoding="utf-8")
    doc = {
        "hostname": "tac",
        "system_info": {"default_user": {"name": "cisco"}},
        "users": ["default"],
        "password": "cisco",
        "chpasswd": {"expire": False},
        "write_files": [
            {"path": "/opt/encor/tacacs_server.py", "permissions": "0755", "content": Literal(server)},
            {"path": "/etc/systemd/system/tacacs-mini.service", "permissions": "0644", "content": Literal(UNIT)},
        ],
        "runcmd": [["systemctl", "daemon-reload"], ["systemctl", "enable", "--now", "tacacs-mini.service"]],
    }
    return "#cloud-config\n" + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=10000)


NETWORK = "version: 2\nethernets:\n  ens2:\n    dhcp4: false\n    addresses:\n      - 10.0.13.10/24\n"

NOTES = """## Lab 11 – Live-Variante: AAA mit einem echten TACACS+-Server

**Wozu diese Datei:** In der Haupttopologie ist der TACACS+-Server absichtlich nicht erreichbar, damit du das Fallback siehst. Hier antwortet ein echter Server. Du erlebst die drei Fälle, die die Prüfung unterscheidet: Der Server lässt dich hinein, der Server lehnt dich ab, der Server antwortet gar nicht. Starte alle Knoten. Der Ubuntu-Knoten TAC braucht ein bis zwei Minuten, bis cloud-init den Server gestartet hat.

**Laborkonten:** R1 lokal: `admin` / `Adm1nSecret` (Level 15), `helpdesk` / `Help1Secret` (Level 5), `gesperrt` / `Lokal1Secret` (Level 15), Enable `EnableSecret1`. Auf dem Server: `netadmin` / `Tac#Admin2026` (Level 15), `netops` / `Tac#Ops2026` (Level 5), `gesperrt` wird immer abgelehnt. Schlüssel `TacKey123`. Linux-Konsole von TAC: `cisco` / `cisco`. Die Konten gelten nur für dieses Übungslab.

**Auftrag:** Binde R1 an den TACACS+-Server auf TAC an: Anmeldung, Exec-Autorisierung und Accounting für die vty-Lines, mit lokalem Fallback.

**Erfolgskriterium:** Server-Benutzer kommen mit dem Level vom Server hinein, abgelehnte Benutzer nicht, und bei gestopptem Server hilft nur das lokale Konto. Das Serverprotokoll belegt jede Anmeldung.

### Lernziele und Blueprint

**Am Ende kannst du:**

- Authentisierung, Exec-Autorisierung und Accounting gegen einen TACACS+-Server konfigurieren.
- Am Ergebnis einer Anmeldung erkennen, ob der Server geantwortet hat oder das lokale Fallback gegriffen hat.
- Erklären, warum eine Ablehnung durch den Server kein Fallback auslöst, ein Ausfall des Servers aber schon.

**Blueprint-Bezug (ENCOR 350-401):**

- **5.1.b** · AAA. Die Prüfung verlangt: AAA-Authentisierung und -Autorisierung mit lokaler Datenbank und RADIUS/TACACS+ konfigurieren und verifizieren.

### Topologie und Adressen

```
  R2 (Admin-PC) Gi0/0 ── 10.0.12.0/30 ── Gi0/0 R1 Gi0/1 ── 10.0.13.0/24 ── ens2 TAC (TACACS+-Server)
  10.0.12.2                              .1        .1                       10.0.13.10
```

| Gerät | Schnittstelle | Adresse |
|---|---|---|
| R1 | Gi0/0 / Gi0/1 / Lo0 | 10.0.12.1/30 / 10.0.13.1/24 / 1.1.1.1 |
| R2 | Gi0/0 | 10.0.12.2/30, meldet sich per `telnet 10.0.12.1` an |
| TAC | ens2 | 10.0.13.10/24, TACACS+ auf TCP 49 |

### Schritt für Schritt

1. **Server erreichen.** Pinge von R1 `10.0.13.10`. Prüfe auf TAC mit `sudo systemctl status tacacs-mini`, ob der Dienst läuft.
   - **Prüfen:** Der Ping klappt, der Dienst ist `active (running)`. `sudo ss -ltn` zeigt einen Listener auf Port 49.
2. **Server und Gruppe anlegen.** Auf R1: `aaa new-model`, `aaa authentication login default local` (damit die Konsole lokal bleibt), `tacacs server TAC1` mit `address ipv4 10.0.13.10` und `key TacKey123`, dazu `aaa group server tacacs+ TACGRP` mit `server name TAC1` und `ip tacacs source-interface GigabitEthernet0/1`.
   - **Prüfen:** `show tacacs` listet 10.0.13.10 mit Port 49.
3. **Methodenlisten für die vty-Lines.** `aaa authentication login VTY_LIST group TACGRP local`, `aaa authorization exec VTY_LIST group TACGRP local` und `aaa accounting exec default start-stop group TACGRP`. Unter `line vty 0 4`: `login authentication VTY_LIST` und `authorization exec VTY_LIST`.
   - **Prüfen:** `show running-config | section aaa` zeigt alle drei Listen.
4. **Anmeldung über den Server.** Melde dich von R2 mit `telnet 10.0.12.1` als `netadmin` an, danach als `netops`.
   - **Erst vorhersagen:** In welchem Prompt landet `netops`, obwohl R1 diesen Benutzer lokal gar nicht kennt?
   - **Prüfen:** `netadmin` landet in `R1#`, `netops` in `R1>`, und `show privilege` meldet Level 5. Auf TAC zeigt `sudo tail /var/log/tacacs-mini.log` je ein `AUTHEN PASS` und ein `AUTHOR PASS` mit `priv-lvl`. `show tacacs` auf R1 zählt die Pakete.
5. **Ablehnung durch den Server.** Melde dich als `gesperrt` an, mit dem Kennwort, das lokal auf R1 gilt. Danach als `admin`.
   - **Erst vorhersagen:** Kommt `gesperrt` über das lokale Konto hinein? Und `admin`?
   - **Prüfen:** Beide Anmeldungen scheitern. Das Serverprotokoll zeigt `AUTHEN REJECT` bzw. `AUTHEN FAIL`.
   - **Denkfrage:** Warum greift `local` in der Liste hier nicht, obwohl beide Konten lokal existieren?
6. **Server fällt aus.** Halte auf TAC den Dienst an (`sudo systemctl stop tacacs-mini`). Melde dich von R2 als `admin` mit dem lokalen Kennwort an, danach als `netadmin`.
   - **Erst vorhersagen:** Welches der beiden Konten kommt jetzt hinein, und warum dauert die Anmeldung länger?
   - **Prüfen:** `admin` kommt nach einer kurzen Wartezeit in `R1#`, `netadmin` scheitert. Starte den Dienst danach wieder (`sudo systemctl start tacacs-mini`).
7. **Accounting lesen.** Melde dich als `netadmin` an und wieder ab.
   - **Prüfen:** Das Serverprotokoll enthält zu dieser Sitzung ein `ACCT START` und ein `ACCT STOP` mit Benutzer, Port und Quelladresse 10.0.12.2.
   - **Denkfrage:** Wozu dient das Accounting im Betrieb, und warum reicht ein lokales Syslog dafür oft nicht?

### Kontrolle

```
show tacacs
show running-config | section aaa
show privilege
show users
debug aaa authentication          ! kurz einschalten, danach undebug all
```

| Prüfung | Das solltest du sehen |
|---|---|
| `netadmin` / `netops` per Telnet | `R1#` / `R1>` mit Level 5 |
| `gesperrt`, `admin` bei laufendem Server | Anmeldung abgelehnt, kein Fallback |
| `admin` bei gestopptem Server | Anmeldung nach Wartezeit lokal erfolgreich |
| Serverprotokoll | `AUTHEN PASS/REJECT`, `AUTHOR PASS` mit `priv-lvl`, `ACCT START/STOP` |

### Hilfe und Lösung

Die Aufgabe steht vollständig hier. Die fertige Konfiguration von R1 und die Antworten auf die Denkfragen stehen in `solutions/TACACS-LIVE.md`, der Server selbst in `tacacs/tacacs_server.py`. Öffne sie erst nach deinem eigenen Versuch."""


def main():
    iosv = [{"id": "i0", "label": "Loopback0", "type": "loopback"}] + [
        {"id": f"i{k + 1}", "label": f"GigabitEthernet0/{k}", "slot": k, "type": "physical"} for k in range(4)]
    nodes = [
        {"id": "n0", "label": "R1", "node_definition": "iosv", "x": 350, "y": 200,
         "configuration": Literal(R1), "tags": [], "interfaces": iosv},
        {"id": "n1", "label": "R2", "node_definition": "iosv", "x": 100, "y": 200,
         "configuration": Literal(R2), "tags": [], "interfaces": iosv},
        {"id": "n2", "label": "TAC", "node_definition": "ubuntu", "x": 600, "y": 200,
         "configuration": [{"name": "user-data", "content": Literal(user_data())},
                           {"name": "network-config", "content": Literal(NETWORK)}],
         "tags": [], "interfaces": [{"id": "i0", "label": "ens2", "slot": 0, "type": "physical"}]},
    ]
    links = [
        {"id": "l0", "n1": "n0", "n2": "n1", "i1": "i1", "i2": "i1", "label": "R1-GigabitEthernet0/0<->R2-GigabitEthernet0/0"},
        {"id": "l1", "n1": "n0", "n2": "n2", "i1": "i2", "i2": "i0", "label": "R1-GigabitEthernet0/1<->TAC-ens2"},
    ]
    from annotate_cml import aufgaben_kasten
    annotations = aufgaben_kasten(None, NOTES, False, 880, 0) + [
        rectangle(46, 0, 846, 120, "#2563EBFF", "#EAF2FFFA"),
        label("Teil A · Live-Variante TACACS+", 62, 9, 10, bold=True),
        label("Lab 11 – AAA mit echtem TACACS+-Server", 62, 30, 14, bold=True),
        label("Zulassen, Ablehnen und Serverausfall an derselben Anmeldung unterscheiden.", 62, 62, 11),
        label("Aufgabe im Tab Notizen lesen → konfigurieren → Serverprotokoll auf TAC lesen", 62, 89, 10),
    ]
    doc = {"lab": {"title": "Lab 11 – AAA mit TACACS+-Server (Live)",
                   "description": "R1 authentisiert, autorisiert und protokolliert Telnet-Anmeldungen von R2 an einem echten "
                                  "TACACS+-Server auf einem Ubuntu-Knoten. Ohne Internetzugang.",
                   "notes": Literal(NOTES), "version": "0.2.0"},
           "nodes": nodes, "links": links, "annotations": annotations}
    text = yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=10000)
    geladen = yaml.safe_load(text)
    assert geladen["lab"]["notes"] == NOTES
    assert "def main" in geladen["nodes"][2]["configuration"][0]["content"]
    ZIEL.write_text(text, encoding="utf-8", newline="\n")
    print(ZIEL)


if __name__ == "__main__":
    main()
