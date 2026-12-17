#!/usr/bin/env python3
"""Erzeugt CML-Labs/18-NetFlow-SPAN/topology-span.yaml: SPAN, RSPAN und ERSPAN als Live-Übung.

IOSvL2 kann keine Port-Spiegelung. Deshalb nutzt diese Variante IOL-L2-Switches (ioll2-xe) für SPAN und RSPAN
und einen CSR1000v als ERSPAN-Quelle. Den Nachweis liefert der Paketmitschnitt von CML auf den Links zu den
Analyse-Knoten. Wiederholbar: python3 build_span_lab.py
"""
from pathlib import Path

import yaml

from annotate_cml import label, rectangle

ZIEL = Path(__file__).resolve().parents[1] / "CML-Labs" / "18-NetFlow-SPAN" / "topology-span.yaml"
KOPF = "hostname {h}\nno ip domain-lookup\nservice timestamps log datetime msec\nline con 0\n exec-timeout 0 0\n logging synchronous\n"


def iol_ifaces(n=4):
    return [{"id": f"i{i}", "label": f"Ethernet0/{i}", "slot": 0, "type": "physical"} for i in range(n)]


def csr_ifaces():
    return [{"id": f"i{i}", "label": f"GigabitEthernet{i + 1}", "slot": i, "type": "physical"} for i in range(3)]


def switch(h, extra):
    return (KOPF.format(h=h) + "spanning-tree mode rapid-pvst\nvlan 10\n name USERS\n"
            "interface Ethernet0/0\n switchport trunk encapsulation dot1q\n switchport mode trunk\n"
            " switchport trunk allowed vlan 10\n no shutdown\n"
            "interface Ethernet0/1\n switchport mode access\n switchport access vlan 10\n spanning-tree portfast\n no shutdown\n"
            "interface Ethernet0/2\n switchport mode access\n switchport access vlan 10\n no shutdown\n" + extra)


def host(h, ip, gw=None):
    cfg = KOPF.format(h=h) + f"interface Ethernet0/0\n ip address {ip} 255.255.255.0\n no shutdown\n"
    if gw:
        cfg += f"ip route 0.0.0.0 0.0.0.0 {gw}\n"
    return cfg


def sink(h):
    return KOPF.format(h=h) + "interface Ethernet0/0\n no ip address\n no shutdown\n"


CSR = (KOPF.format(h="CSR1") + "interface GigabitEthernet1\n ip address 10.30.0.1 255.255.255.0\n no shutdown\n"
       "interface GigabitEthernet2\n ip address 10.1.1.2 255.255.255.252\n no shutdown\n")
RZ = KOPF.format(h="RZ") + "interface Ethernet0/0\n ip address 10.1.1.1 255.255.255.252\n no shutdown\n"

NOTES = """## Lab 18 – Live-Variante: SPAN, RSPAN und ERSPAN

**Wozu diese Datei:** Die Haupttopologie nutzt IOSvL2, und das kann keine Ports spiegeln. Hier übernehmen IOL-L2-Switches (`ioll2-xe`) die Aufgabe, ein CSR1000v (IOS XE) spielt die ERSPAN-Quelle. Starte alle Knoten. Der CSR1000v braucht einige Minuten länger als die IOL-Knoten.

**Auftrag:** Spiegle den Verkehr von H1 erst lokal auf SW1, dann über ein Remote-VLAN zu SW2 und zuletzt per ERSPAN vom CSR1 an RZ. Beweise jede Kopie mit einem Mitschnitt.

**Erfolgskriterium:** Die Mitschnitte auf den Links zu ANA1, ANA2 und RZ zeigen die erwarteten Pakete, `show monitor session` zeigt jede Session aktiv.

### Lernziele und Blueprint

**Am Ende kannst du:**

- Lokales SPAN, RSPAN über ein Remote-VLAN und ERSPAN über GRE konfigurieren.
- Mit `show monitor session` und einem Paketmitschnitt beweisen, dass die Kopien am richtigen Ort ankommen.
- Begründen, welches Verfahren in welchem Netz passt.

**Blueprint-Bezug (ENCOR 350-401):**

- **4.3** · SPAN, RSPAN und ERSPAN. Die Prüfung verlangt: SPAN/RSPAN/ERSPAN konfigurieren und verifizieren.

### Topologie und Adressen

```
  H1 ── Et0/1 SW1 Et0/0 ══ trunk (VLAN 10, später 999) ══ Et0/0 SW2 Et0/1 ── H2
              Et0/2                                            Et0/2
               │                                                 │
              ANA1                                              ANA2

  H3 ── Gi1 CSR1 Gi2 ── RZ
```

| Gerät | Schnittstelle | Adresse |
|---|---|---|
| H1 | Et0/0 | 10.10.10.11/24, VLAN 10 an SW1 Et0/1 |
| H2 | Et0/0 | 10.10.10.12/24, VLAN 10 an SW2 Et0/1 |
| ANA1, ANA2 | Et0/0 | ohne Adresse, nur Empfänger der Kopien |
| CSR1 | Gi1 / Gi2 | 10.30.0.1/24 / 10.1.1.2/30 |
| H3 | Et0/0 | 10.30.0.2/24, Gateway 10.30.0.1 |
| RZ | Et0/0 | 10.1.1.1/30, Ziel der ERSPAN-Kopien |

**So beweist du die Kopien:** Klicke in CML auf den Link zum Analyse-Knoten und starte unter **Packet Capture** einen Mitschnitt. Die Analyse-Knoten selbst zeigen nichts an, sie sind nur das Ende der Leitung.

### Schritt für Schritt

1. **Ausgangslage.** H1 pingt H2 (`ping 10.10.10.12 repeat 20`).
   - **Prüfen:** Der Ping klappt. Ein Mitschnitt auf dem Link SW1–ANA1 bleibt leer.
2. **Lokales SPAN.** Auf SW1: `monitor session 1 source interface Ethernet0/1 both` und `monitor session 1 destination interface Ethernet0/2`.
   - **Erst vorhersagen:** Sieht ANA1 danach Echo Requests, Echo Replies oder beides?
   - **Prüfen:** `show monitor session 1` nennt Et0/1 als Quelle (Both) und Et0/2 als Ziel. Der Mitschnitt auf SW1–ANA1 zeigt Echo Requests und Echo Replies zwischen 10.10.10.11 und 10.10.10.12.
   - **Denkfrage:** Was geschieht mit Verkehr, den ANA1 selbst in den Zielport sendet?
3. **Nur eine Richtung.** Ändere die Quelle auf `rx`.
   - **Erst vorhersagen:** Welche der beiden ICMP-Arten bleibt im Mitschnitt übrig?
   - **Prüfen:** Der neue Mitschnitt zeigt nur noch die Echo Requests von H1. Stelle danach wieder `both` ein.
4. **RSPAN vorbereiten.** Lege auf SW1 und SW2 `vlan 999` mit `remote-span` an und erlaube VLAN 999 zusätzlich auf dem Trunk Et0/0.
   - **Prüfen:** `show vlan remote-span` listet VLAN 999 auf beiden Switches. `show interfaces trunk` führt 999 als erlaubt und aktiv.
5. **RSPAN aufbauen.** SW1: `monitor session 2 source interface Ethernet0/1 both` und `monitor session 2 destination remote vlan 999`. SW2: `monitor session 2 source remote vlan 999` und `monitor session 2 destination interface Ethernet0/2`. Entferne vorher Session 1 auf SW1, falls das Image nur eine Session gleichzeitig zulässt.
   - **Erst vorhersagen:** Auf welchem Link findest du die Kopien von H1 jetzt, und welchen VLAN-Tag tragen sie auf dem Trunk?
   - **Prüfen:** Ein Mitschnitt auf SW2–ANA2 zeigt den Ping zwischen H1 und H2. Ein Mitschnitt auf dem Trunk zeigt dieselben Pakete zusätzlich mit 802.1Q-Tag 999.
   - **Denkfrage:** Warum darf VLAN 999 nirgends einen Access-Port mit Endgerät haben?
6. **ERSPAN-Quelle auf dem CSR1.** Konfiguriere:

   ```
   monitor session 3 type erspan-source
    source interface GigabitEthernet1 both
    destination
     erspan-id 10
     ip address 10.1.1.1
     origin ip address 10.1.1.2
    no shutdown
   ```

   Lass danach H3 mit `ping 10.30.0.1 repeat 20` Verkehr erzeugen.
   - **Erst vorhersagen:** Welches IP-Protokoll siehst du auf dem Link CSR1–RZ, und welche Adressen stehen im äußeren Header?
   - **Prüfen:** `show monitor session 3` meldet die Session als aktiv mit ERSPAN-ID 10. Der Mitschnitt auf CSR1–RZ zeigt GRE (IP-Protokoll 47) von 10.1.1.2 an 10.1.1.1. Darin stecken die ICMP-Pakete zwischen H3 und CSR1.
   - **Denkfrage:** RZ verwirft die GRE-Pakete, weil auf ihm keine ERSPAN-Zielsession läuft. Warum ist der Nachweis trotzdem vollständig, und was müsste ein echtes Ziel zusätzlich können?
7. **Einordnen.** Vergleiche die drei Verfahren.
   - **Prüfen:** Du nennst für SPAN, RSPAN und ERSPAN je den Transportweg der Kopien und eine Grenze.

### Kontrolle

```
show monitor session all
show vlan remote-span
show interfaces trunk
show monitor session 3
```

| Befehl | Das solltest du sehen |
|---|---|
| `show monitor session 1` auf SW1 | Quelle Et0/1 (Both), Ziel Et0/2 |
| `show monitor session 2` auf SW2 | Quelle Remote VLAN 999, Ziel Et0/2 |
| Mitschnitt SW2–ANA2 | ICMP zwischen 10.10.10.11 und 10.10.10.12 |
| Mitschnitt CSR1–RZ | GRE von 10.1.1.2 an 10.1.1.1 mit ICMP im Inneren |

### Hilfe und Lösung

Die Aufgabe steht vollständig hier. Die fertigen Konfigurationen und die Antworten auf die Denkfragen stehen in `solutions/SPAN-LIVE.md` im Lab-Ordner. Öffne sie erst nach deinem eigenen Versuch."""


def main():
    nodes = [
        ("SW1", "ioll2-xe", 300, 200, switch("SW1", ""), iol_ifaces()),
        ("SW2", "ioll2-xe", 600, 200, switch("SW2", ""), iol_ifaces()),
        ("H1", "iol-xe", 150, 200, host("H1", "10.10.10.11"), iol_ifaces()),
        ("H2", "iol-xe", 750, 200, host("H2", "10.10.10.12"), iol_ifaces()),
        ("ANA1", "iol-xe", 300, 350, sink("ANA1"), iol_ifaces()),
        ("ANA2", "iol-xe", 600, 350, sink("ANA2"), iol_ifaces()),
        ("H3", "iol-xe", 150, 500, host("H3", "10.30.0.2", "10.30.0.1"), iol_ifaces()),
        ("CSR1", "csr1000v", 400, 500, None, csr_ifaces()),
        ("RZ", "iol-xe", 650, 500, RZ, iol_ifaces()),
    ]
    doc_nodes, idx = [], {}
    for i, (name, nd, x, y, cfg, ifs) in enumerate(nodes):
        idx[name] = f"n{i}"
        n = {"id": f"n{i}", "label": name, "node_definition": nd, "x": x, "y": y}
        n["configuration"] = [{"name": "iosxe_config.txt", "content": CSR}] if nd == "csr1000v" else cfg
        n.update(tags=[], interfaces=ifs)
        doc_nodes.append(n)
    verb = [("SW1", 0, "SW2", 0), ("SW1", 1, "H1", 0), ("SW1", 2, "ANA1", 0), ("SW2", 1, "H2", 0),
            ("SW2", 2, "ANA2", 0), ("H3", 0, "CSR1", 0), ("CSR1", 1, "RZ", 0)]
    ifname = {n["label"]: n["interfaces"] for n in doc_nodes}
    links = [{"id": f"l{k}", "n1": idx[a], "n2": idx[b], "i1": f"i{ia}", "i2": f"i{ib}",
              "label": f"{a}-{ifname[a][ia]['label']}<->{b}-{ifname[b][ib]['label']}"}
             for k, (a, ia, b, ib) in enumerate(verb)]
    from annotate_cml import aufgaben_kasten
    annotations = aufgaben_kasten(None, NOTES, False, 930, 40) + [
        rectangle(96, 40, 896, 150, "#2563EBFF", "#EAF2FFFA"),
        label("Teil A · Live-Variante SPAN", 112, 49, 10, bold=True),
        label("Lab 18 – SPAN, RSPAN und ERSPAN", 112, 70, 14, bold=True),
        label("Kopien per Mitschnitt auf den Links zu ANA1, ANA2 und RZ nachweisen.", 112, 102, 11),
        label("Aufgabe im Tab Notizen lesen → konfigurieren → Mitschnitt starten", 112, 129, 10),
    ]
    doc = {"lab": {"title": "Lab 18 – SPAN, RSPAN und ERSPAN (Live, IOL-L2 und CSR1000v)",
                   "description": "Port-Spiegelung live: lokales SPAN und RSPAN auf IOL-L2, ERSPAN-Quelle auf einem CSR1000v. "
                                  "Nachweis per Paketmitschnitt in CML.",
                   "notes": NOTES, "version": "0.2.0"},
           "nodes": doc_nodes, "links": links, "annotations": annotations}

    class Literal(str):
        pass

    def literal(dumper, data):
        return dumper.represent_scalar("tag:yaml.org,2002:str", data, style="|")

    yaml.add_representer(Literal, literal, Dumper=yaml.SafeDumper)

    def wandle(o):
        if isinstance(o, dict):
            return {k: wandle(v) for k, v in o.items()}
        if isinstance(o, list):
            return [wandle(v) for v in o]
        if isinstance(o, str) and "\n" in o:
            return Literal(o)
        return o

    text = yaml.safe_dump(wandle(doc), allow_unicode=True, sort_keys=False, width=10000)
    assert yaml.safe_load(text)["lab"]["notes"] == NOTES
    ZIEL.write_text(text, encoding="utf-8", newline="\n")
    print(ZIEL)


if __name__ == "__main__":
    main()
