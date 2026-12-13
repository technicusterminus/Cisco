# 20B und 21B · Controller-Labor

**Ziele 6.4, 6.5 und 4.5 · 35 Minuten** · Öffne ein Terminal in diesem Ordner. Starte `python server.py` (oder `python3 server.py`) und öffne [das lokale Labor](http://127.0.0.1:8021/). Python ab 3.9 genügt. Mit Strg+C beenden. Der Server lauscht ausschließlich lokal. Beide Fälle sind eigenständig und lassen sich zurücksetzen.

## 20B · SD-WAN Manager

1. Wähle „SD-WAN Manager“ und formuliere deine erste Vermutung. Lies mit GET zuerst `/dataservice/device`. Notiere die **System-IP** jeder Filiale. Diese identifiziert das Gerät in der folgenden Anfrage.
2. Rufe die BFD-Sessions zuerst ohne Parameter ab. Ordne HTTP 400 ein und ergänze den Parameter `deviceId` über das Auswahlmenü. Die deviceId wählt das abgefragte Gerät. In der BFD-Antwort bezeichnet system-ip dagegen die entfernte Gegenstelle. Vergleiche die zwei Geräte getrennt nach `local-color`. Eine Farbe bezeichnet eine Transportart.
3. Prüfe im zusätzlichen Messpunkt `/lab/path` den tatsächlich benutzten Weg und die Antwortzeit. Erkläre den Unterschied zwischen Geräteerreichbarkeit, BFD-Zustand und Dienstqualität. Wähle Diagnose und Gegenprobe. Begründe, weshalb die vorliegenden Daten für die Lokalisierung eines physischen Defekts nicht ausreichen.
4. Transfer in die Shell. Hole außerhalb der Oberfläche dieselben Daten und extrahiere nur die Tunnel im Zustand down. Nutze eine falsche System-IP als Gegenprobe. Welche Verwechslung entsteht, wenn du bei HTTP 404 einfach eine leere Liste annimmst?

```python
import json
from urllib.request import urlopen

base = "http://127.0.0.1:8021"
with urlopen(base + "/dataservice/device/bfd/sessions?deviceId=10.255.0.2") as response:
    rows = json.load(response)["data"]
print([(r["system-ip"], r["local-color"]) for r in rows if r["state"] == "down"])
```

## 21B · Catalyst Center

1. Wähle „Catalyst Center“. Entscheide zunächst, welcher Verdacht plausibel ist. Beginne mit `/lab/issue`. Notiere den Zeitpunkt und die Task-ID.
2. Lies den Task und trenne HTTP-Erfolg vom Ergebnis des Auftrags. Vergleiche die Clientgruppen nach VLAN und Zugangstechnik. Lies zuletzt den Ist-Stand. Notiere die Beobachtung, die gegen eine rein funkbasierte Erklärung spricht.
3. Wähle Diagnose und Gegenprobe. Skizziere vor dem Vergleich mit dem Feedback, was du nach einer kontrollierten Änderung messen würdest. Welche Daten fehlen, um eine Serververzögerung nachzuweisen? Nutze danach [Transfer C](../../Transfer.md).

Die Antworten sind feste, reduzierte Unterrichtsdaten. Die Oberfläche stellt echte GET-Anfragen an den lokalen Simulator. Die Pfade orientieren sich an [SD-WAN Device Realtime Monitoring](https://developer.cisco.com/docs/sdwan/device-realtime-monitoring/) und [Catalyst Center Tasks](https://developer.cisco.com/docs/catalyst-center/asynchronous-api/). `/lab/*` sind eigene Messpunkte. Produktanmeldung, echte Controlleränderungen und eine KI-Inferenz werden nicht simuliert. Der vorherige [REST-Drill](../README.md) behandelt Authentisierung und Schreiboperationen.

**Selbsttest** · `python -m unittest -v test_controller` startet vorübergehend eine eigene lokale Instanz.

## Variante mit zwei CML-Knoten

Importiere [topology.yaml](topology.yaml) in ein eigenes, isoliertes Lab. Der Knoten CONTROLLER stellt dieselben Unterrichtsdaten auf seinem Lab-Interface bereit. Diese Variante hat absichtlich keine externe Anbindung. Auf beiden Ubuntu-Knoten mit `cisco` / `cisco` anmelden und `cloud-init status --wait` abwarten. Prüfe bei Problemen auf CONTROLLER mit `systemctl is-active controller-lab` den Dienst. Die interaktive Oberfläche lässt sich am einfachsten mit der lokalen Variante oben nutzen.

Auf CLIENT zunächst nur die Inventarabfrage ausführen. Ersetze dann bei der BFD-Abfrage die System-IP für die zweite Messung. Ordne in der Campus-Übung die Messwerte dem richtigen VLAN zu.

```sh
ping -c 3 192.0.2.1
base=http://192.0.2.1:8021
curl -i "$base/dataservice/device"
curl -i "$base/dataservice/device/bfd/sessions?deviceId=10.255.0.1"
curl -i "$base/dataservice/device/bfd/sessions?deviceId=10.255.0.2"
curl -i "$base/lab/path"
curl -i "$base/lab/issue"
curl -i "$base/dna/intent/api/v1/task/42"
curl -i "$base/lab/clients"
curl -i "$base/lab/effective"
```

Gegenprobe mit `curl -i "$base/dataservice/device/bfd/sessions"`. Was unterscheidet einen HTTP-Fehler von einem erfolgreichen GET auf einen fehlgeschlagenen Task?

Zur Pflege nach Änderungen an HTML oder Server die YAML mit `python build_cml.py` und installiertem PyYAML neu erzeugen. Das fertige Lab benötigt keine zusätzlichen Downloads.
